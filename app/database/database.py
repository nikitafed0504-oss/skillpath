from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite — файловая база, создаётся автоматически рядом с проектом
DATABASE_URL = "sqlite:///./skillpath.db"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},  # нужно для SQLite + FastAPI
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Зависимость FastAPI — даёт сессию БД на один запрос."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()