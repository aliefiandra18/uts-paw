import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Membaca file .env yang berada di folder backend
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL belum ditemukan di file .env")

# Membuat koneksi ke PostgreSQL
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

# Membuat Session untuk mengelola transaksi database
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base untuk seluruh model database
class Base(DeclarativeBase):
    pass


# Dependency untuk FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()