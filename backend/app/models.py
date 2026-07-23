from sqlmodel import Field, SQLModel
from sqlalchemy import JSON, Column
from datetime import datetime


class Deck(SQLModel, table=True):
    id: int|None = Field(default=None, primary_key=True)
    name: str
    lang_from: str = "ru"
    lang_to: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DeckCreate(SQLModel):
    name: str
    lang_from: str = "ru"
    lang_to: str

class Card(SQLModel, table=True):
    id: int|None = Field(default=None, primary_key=True)
    deck_id: int = Field(foreign_key="deck.id")
    front: str
    answers: list[str] = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CardCreate(SQLModel):
    front: str
    answers: list[str]
    note: str | None = None

class AnswerCheck(SQLModel):
    answer: str 

class ResultCreate(SQLModel):
    card_id: int
    correct: bool

class Result(SQLModel, table=True):
    id: int|None = Field(default=None, primary_key=True)
    card_id: int = Field(foreign_key="card.id")
    deck_id: int = Field(foreign_key="deck.id")
    correct: bool
    created_at: datetime = Field(default_factory=datetime.utcnow)


class DeckImport(SQLModel):
    name: str
    lang_to: str
    lang_from: str = "ru"
    text: str