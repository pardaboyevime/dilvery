from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # App
    APP_NAME: str = "EVOS Delivery API"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./evos.db"
    
    # Security
    SECRET_KEY: str = "$2b$12$gbhmKo2EdyZYrCfJSQoDDOaDqMCkB7q3jyn6QFt7gEVODvt6q7QU2"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_WEBAPP_URL: str = "https://tomi-uncontrolled-supernumerously.ngrok-free.dev"
    
    # Payment (optional)
    CLICK_MERCHANT_ID: Optional[str] = None
    CLICK_SECRET_KEY: Optional[str] = None
    PAYME_MERCHANT_ID: Optional[str] = None
    PAYME_SECRET_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()