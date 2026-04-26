from pydantic_settings import BaseSettings
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str = "secret"

    class Config:
        env_file = ".env"

settings = Settings()

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def query_df(sql: str):
    """Exécute une requête SQL et retourne un DataFrame pandas."""
    import pandas as pd
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)
