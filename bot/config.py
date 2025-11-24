from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    API_URL: str = "http://localhost:8000/"
    WEBAPP_URL: str = "https://clergylike-rocky-collegiately.ngrok-free.dev"
    
    ADMIN_IDS: List[int] = [8189860290]  # .env da: ADMIN_IDS=123456789,987654321
    
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()