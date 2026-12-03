import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker


POSTGRES_HOST = os.getenv("POSTGRES_HOST")

if POSTGRES_HOST:
    POSTGRES_USER = os.getenv("POSTGRES_USER")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "eventsdb")

    if not POSTGRES_USER or not POSTGRES_PASSWORD:
        raise RuntimeError(
            "POSTGRES_USER and POSTGRES_PASSWORD must be configured"
        )

    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg2",
        username=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        host=POSTGRES_HOST,
        port=5432,
        database=POSTGRES_DB,
    )

    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )

else:
    # SQLite fallback for local development and existing tests
    DB_DIR = "/app/data" if os.path.isdir("/app/data") else os.getcwd()

    DATABASE_URL = f"sqlite:///{os.path.join(DB_DIR, 'events.db')}"

    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()