from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Используем SQLite. check_same_thread=False нужен именно для SQLite в многопоточном приложении
SQLALCHEMY_DATABASE_URL = "sqlite:///./mini_crm.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# В простом тестовом окружении заменяем миграции проверкой/добавлением недостающих колонок.
def ensure_sqlite_schema(engine):
    url = str(engine.url)
    if not url.startswith("sqlite"):
        return

    with engine.begin() as connection:
        columns = {
            row[1] for row in connection.execute(text("PRAGMA table_info(interactions);"))
        }
        if "message" not in columns:
            connection.execute(text("ALTER TABLE interactions ADD COLUMN message TEXT"))

# Функция-генератор для получения сессии БД в эндпоинтах
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()