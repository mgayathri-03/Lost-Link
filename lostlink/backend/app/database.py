import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# Example free-tier DATABASE_URL formats:
#   Local dev:  postgresql://lostlink:lostlink@localhost:5432/lostlink
#   Render:     postgresql://user:pass@dpg-xxxx.render.com/lostlink
#   Neon:       postgresql://user:pass@ep-xxxx.neon.tech/lostlink?sslmode=require
#   Supabase:   postgresql://postgres:pass@db.xxxx.supabase.co:5432/postgres
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://lostlink:lostlink@localhost:5432/lostlink")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
