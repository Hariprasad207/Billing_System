from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

settings = get_settings()

if not settings.database_url:
    raise RuntimeError("DATABASE_URL is not configured. Check your .env file")

engine = create_engine(settings.database_url,pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush = False , expire_on_commit =  False)