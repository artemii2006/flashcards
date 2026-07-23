from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:///./data/app.db"

engine = create_engine(
    DATABASE_URL,
    echo=True,                                  # печатает SQL в терминал — удобно для обучения
    connect_args={"check_same_thread": False},  # нужно для связки SQLite + FastAPI
)

def init_db() -> None:
    from app import models  # noqa: F401 — чтобы модели зарегистрировались перед созданием таблиц
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session