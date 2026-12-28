from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app_config import AppSettings
from models import Base

url = AppSettings().database_url
# Untuk pengumpulan tugas isi DATABASE_URL dengan PostgreSQL; SQLite hanya untuk uji lokal.
if url.startswith("memory://"): url = "sqlite:///booking.db"
engine = create_engine(url, pool_pre_ping=True)
if url.startswith("sqlite"):
    event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
Session = sessionmaker(engine)
Base.metadata.create_all(engine)
