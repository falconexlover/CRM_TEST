from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Используем SQLite. check_same_thread=False нужен именно для SQLite в многопоточном приложении
SQLALCHEMY_DATABASE_URL = "sqlite:///./mini_crm.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Функция-генератор для получения сессии БД в эндпоинтах
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()