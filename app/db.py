import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def get_db_url():
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "bankdb")
    user = os.getenv("DB_USER", "root")
    pw   = os.getenv("DB_PASS", "9591")
    return f"mysql+pymysql://{user}:{pw}@{host}:{port}/{name}"

engine = create_engine(
    get_db_url(),
    pool_pre_ping=True,
    future=True,
    isolation_level="READ COMMITTED",
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
