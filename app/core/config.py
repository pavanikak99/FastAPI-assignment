# app/core/config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DB_NAME: str = "nocode_backend"
    DB_USER: str = "backend_user"
    DB_PASSWORD: str = "backend123"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")      # put in .env
    SERPAPI_KEY: str = ""          # optional
    CHROMA_PERSIST_DIR: str = "chroma_data"
    EMBEDDING_MODEL: str = "text-embedding-3-small"  # good + cheap

    class Config:
        env_file = ".env"
