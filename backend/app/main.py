from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select
from fastapi.middleware.cors import CORSMiddleware
from app.checking import check_answer
from app.parsing import parse_deck_text
from app.database import get_session, init_db
from app.models import Deck, DeckCreate, Card, CardCreate, AnswerCheck, ResultCreate, Result, DeckImport

init_db()

app = FastAPI(title="Flashcards")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/health')
def health():
    return {"status": "ok"}

@app.post("/decks", response_model=Deck)
def create_deck(deck_in: DeckCreate, session: Session = Depends(get_session)):
    deck = Deck(**deck_in.model_dump())
    session.add(deck)
    session.commit()
    session.refresh(deck)
    return deck


@app.get("/decks", response_model=list[Deck])
def list_decks(session: Session = Depends(get_session)):
    return session.exec(select(Deck)).all()


@app.post("/decks/{deck_id}/cards", response_model=Card)
def create_card(deck_id: int, card_in: CardCreate, session: Session = Depends(get_session)):
    deck = session.get(Deck, deck_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    card = Card(deck_id=deck_id, **card_in.model_dump())
    session.add(card)
    session.commit()
    session.refresh(card)
    return card

@app.get("/decks/{deck_id}/cards", response_model=list[Card])
def list_cards(deck_id: int, session: Session = Depends(get_session)):
    return session.exec(select(Card).where(Card.deck_id == deck_id)).all()

@app.post("/cards/{card_id}/check")
def check_card(card_id: int, payload: AnswerCheck, session: Session = Depends(get_session)):
    card = session.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    correct = check_answer(payload.answer, card.answers)
    return {"correct": correct}

@app.post("/results", response_model=Result)
def create_result(payload: ResultCreate, session: Session = Depends(get_session)):
    card = session.get(Card, payload.card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    result = Result(card_id=card.id, deck_id=card.deck_id, correct=payload.correct)
    session.add(result)
    session.commit()
    session.refresh(result)
    return result

@app.get("/decks/{deck_id}/stats")
def deck_stats(deck_id: int, session: Session = Depends(get_session)):
    results = session.exec(
        select(Result).where(Result.deck_id == deck_id)
    ).all()

    per_card = {}   # card_id -> {"attempts": int, "correct": int}
    for r in results:
        bucket = per_card.setdefault(r.card_id, {"attempts": 0, "correct": 0})
        bucket["attempts"] += 1
        bucket["correct"] += r.correct 

    cards = session.exec(select(Card).where(Card.deck_id == deck_id)).all()
    card_by_id = {c.id: c for c in cards}

    breakdown = []
    for card_id, b in per_card.items():
        card = card_by_id.get(card_id)
        if card is None:
            continue
        breakdown.append({
            "front": card.front,        # текст слова из card_by_id
            "attempts": b["attempts"],
            "correct": b["correct"],
            "accuracy":  b["correct"] / b["attempts"],     # b["correct"] / b["attempts"]
        })

    breakdown.sort(key=lambda x: x["accuracy"])

    total = len(results)
    correct = sum(result.correct for result in results)   # сколько из results имеют correct == True
    accuracy = correct / max(1, total)  # доля верных; но осторожно с делением на ноль!

    return {
        "total": total,
        "correct": correct,
        "accuracy": accuracy,
        "breakdown": breakdown,
    }



@app.post("/decks/import", response_model=Deck)
def import_deck(payload: DeckImport, session: Session = Depends(get_session)):
    parsed = parse_deck_text(payload.text)
    if not parsed:
        raise HTTPException(status_code=400, detail="No valid cards found in text")

    deck = Deck(name=payload.name, lang_to=payload.lang_to, lang_from=payload.lang_from)
    session.add(deck)
    session.commit()
    session.refresh(deck)

    for item in parsed:
        card = Card(deck_id=deck.id, front=item["front"], answers=item["answers"])
        session.add(card)
    session.commit()

    session.refresh(deck)

    return deck

@app.delete("/cards/{card_id}")
def delete_card(card_id: int, session: Session = Depends(get_session)):
    card = session.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    results = session.exec(select(Result).where(Result.card_id == card_id)).all()
    for r in results:
        session.delete(r)

    session.delete(card)

    session.commit()
    return {"ok": True}

@app.delete("/decks/{deck_id}")
def delete_deck(deck_id: int, session: Session = Depends(get_session)):
    deck = session.get(Deck, deck_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")

    # 1. удалить все результаты колоды — одним фильтром по deck_id
    results = session.exec(select(Result).where(Result.deck_id == deck_id)).all()
    for r in results:
        session.delete(r)

    cards = session.exec(select(Card).where(Card.deck_id == deck_id)).all()
    for c in cards:
        session.delete(c)

    session.delete(deck)

    session.commit()
    return {"ok": True}
