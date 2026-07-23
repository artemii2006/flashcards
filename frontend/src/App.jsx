import { useState, useEffect } from "react";
import { getDecks, createDeck, getCards, createCard, checkAnswer, recordResult, getStats, deleteCard, deleteDeck, importDeck} from "./api/client";
import Timer from "./components/Timer";

function App() {
  const [decks, setDecks] = useState([]);
  const [name, setName] = useState("");
  const [langTo, setLangTo] = useState("");

  const [selectedDeck, setSelectedDeck] = useState(null);
  const [cards, setCards] = useState([]);

  const [front, setFront] = useState("");
  const [answersText, setAnswersText] = useState("");

  const [view, setView] = useState("deck");  
  const [cardIndex, setCardIndex] = useState(0); 
  const [revealed, setRevealed] = useState(false); 

  const [answer, setAnswer] = useState(""); 
  const [feedback, setFeedback] = useState(null); 
  const [score, setScore] = useState(0);          

  const [stats, setStats] = useState(null);
  const [importText, setImportText] = useState("");

  useEffect(() => {
    getDecks().then(setDecks);
  }, []);

  function startStudy() {
    setCardIndex(0);
    setRevealed(false);
    setView("study");
  }

  function startSprint() {
    setCardIndex(0);
    setScore(0);
    setAnswer("");
    setFeedback(null);
    setView("sprint");
  }

  async function handleCreate() {
    const deck = await createDeck({ name, lang_to: langTo });
    setDecks([...decks, deck]);
    setName("");
    setLangTo("");
  }

  async function handleAddCard() {
    const answers = answersText.split(',').map((s) => s.trim()).filter((s) => s.length > 0);
    const card = await createCard(selectedDeck.id, {front, answers});
    setCards([...cards, card]);
    setFront("");
    setAnswersText("");

  }

  async function openDeck(deck) {
    setSelectedDeck(deck);
    setCards(await getCards(deck.id));
  }

  function handleNext() {
    setRevealed(false)
    if (cardIndex === cards.length - 1) {
      setView("deck");
    }
    else {
      setCardIndex(cardIndex + 1);
    }
    setAnswer("")
    setFeedback(null)
  }


  async function handleSubmitAnswer() {
    const card = cards[cardIndex];
    const result = await checkAnswer(card.id, answer);
    await recordResult(card.id, result.correct);
    if (result.correct === true) {
      setFeedback("correct");
      setScore(score + 1);
    }
    else{
      setFeedback("wrong")
    }
 
  }

  function handleTimeout() {
    const card = cards[cardIndex];
    recordResult(card.id, false);
    setFeedback("wrong");

  }

  async function openStats() {
    const stats = await getStats(selectedDeck.id);
    setStats(stats);
    setView('stats');

  }

  async function handleImport() {
    const deck = await importDeck({name, lang_to: langTo, text: importText});
    setDecks([...decks, deck]);
    setName("");
    setLangTo("");
    setImportText("");

  }

  async function handleDeleteCard(cardId) {
    await deleteCard(cardId);
    setCards(cards.filter((c) => c.id !== cardId));
  }

  async function handleDeleteDeck(deckId) {
    await deleteDeck(deckId);
    setDecks(decks.filter((d) => d.id !== deckId));
  }



  if (selectedDeck && view === "sprint") {
    if (cards.length === 0) {
      return (
        <div>
          <button onClick={() => setView("deck")}>← Назад</button>
          <p>В колоде нет карточек.</p>
        </div>
      );
    }
  
    const card = cards[cardIndex];
  
    return (
      <div>
        <button onClick={() => setView("deck")}>← Назад</button>
        <p>Карточка {cardIndex + 1} из {cards.length} · счёт: {score}</p>
  
        <h2>{card.front}</h2>
  
        {feedback === null ? (
          <>
            <Timer
              key={cardIndex}
              seconds={15}
              onExpire={handleTimeout}
           />

           

            <input
              placeholder="Перевод"
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
            />
            <button onClick={handleSubmitAnswer}>Проверить</button>
          </>
        ) : (
          <>
            <p className={feedback === "correct" ? "feedback-correct" : "feedback-wrong"}>
            {feedback === "correct" ? "Верно ✓" : "Неверно ✗"}
             </p>
            <p>Правильный ответ: {card.answers.join(", ")}</p>
            <button onClick={handleNext}>Дальше</button>
          </>
        )}
      </div>
    );
  }

  if (selectedDeck && view === "stats") {
    return (
      <div>
        <button onClick={() => setView("deck")}>← Назад</button>
        <h1>Статистика: {selectedDeck.name}</h1>
  
        {stats === null ? (
          <p>Загрузка…</p>
        ) : stats.total === 0 ? (
          <p>Пока нет попыток. Пройди спринт, чтобы накопить статистику.</p>
        ) : (
          <div>
            <p>Всего попыток: {stats.total}</p>
            <p>Верных: {stats.correct}</p>
            <p>Точность: {Math.round(stats.accuracy * 100)}%</p>
            <table>
              <thead>
                <tr>
                  <th>Слово</th>
                  <th>Точность</th>
                  <th>Попытки</th>
                </tr>
              </thead>
              <tbody>
                {stats.breakdown.map((row) => (
                  <tr key={row.front}>
                    <td>{row.front}</td>
                    <td> {Math.round(row.accuracy * 100) + "%"}</td>
                    <td> {row.attempts}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    );
  }

  if (selectedDeck && view === "study") {
    if (cards.length === 0) {
      return (
        <div>
          <button onClick={() => setView("deck")}>← Назад</button>
          <p>В колоде нет карточек.</p>
        </div>
      );
    }
  
    const card = cards[cardIndex];
  
    return (
      <div>
        <button onClick={() => setView("deck")}>← Назад</button>
        <p>Карточка {cardIndex + 1} из {cards.length}</p>
  
        <h2>{card.front}</h2>
  
        {revealed ? (
          <p className = "answer-reveal" >{card.answers.join(", ")}</p>
        ) : (
          <button onClick={() => setRevealed(true)}>Показать ответ</button>
        )}
  
        {revealed && <button onClick={handleNext}>Дальше</button>}
      </div>
    );
  }

  // ЭКРАН 1: карточки выбранной колоды
  if (selectedDeck) {
    return (
      <div>
        <button onClick={() => setSelectedDeck(null)}>← Назад</button>
        <h1>{selectedDeck.name}</h1>
        <button onClick={startStudy}>Учить</button>

        <button onClick={startSprint}>Спринт</button>

        <button onClick={openStats}>Статистика</button>
  
        <input placeholder="Слово (рус.)" value={front}
               onChange={(e) => setFront(e.target.value)} />
        <input placeholder="Переводы через запятую" value={answersText}
               onChange={(e) => setAnswersText(e.target.value)} />
        <button onClick={handleAddCard}>Добавить карточку</button>
  
        <ul>
          {cards.map((card) => (
            <li  key={card.id}>
              {card.front} → {card.answers.join(", ")}
              <button  className = "card-delete" onClick={() => handleDeleteCard(card.id)}>✕</button>
            </li>
          ))}
        </ul>
      </div>
    );
  }

  // ЭКРАН 2: список колод
  return (
    <div>
      <h1>Flashcards</h1>
      <input placeholder="Название колоды" value={name}
             onChange={(e) => setName(e.target.value)} />
      <input placeholder="Язык" value={langTo}
             onChange={(e) => setLangTo(e.target.value)} />
             <div style={{ marginTop: "1.5rem" }}>
    <textarea
    placeholder={"Импорт: по строке на карточку\nder Hund - собака\ndie Katze - кошка"}
    value={importText}
    onChange={(e) => setImportText(e.target.value)}
    rows={6}
    style={{ width: "100%", fontFamily: "inherit", fontSize: "1rem", padding: "0.6rem" }}
  />
  <button onClick={handleImport}>Импортировать</button>
</div>
      <button onClick={handleCreate}>Создать</button>
      <ul>
        {decks.map((deck) => (
          <li key={deck.id}>
            <button onClick={() => openDeck(deck)}>
              {deck.name} ({deck.lang_from} → {deck.lang_to})
            </button>
            <button className = "card-delete" onClick={() => handleDeleteDeck(deck.id)}>✕</button>
          </li>
        ))}
      </ul>
    </div>
    
  );
}



export default App;