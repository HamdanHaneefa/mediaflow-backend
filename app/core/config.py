from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Mediaflow CRM API"
    API_V1_STR: str = "/api/v1"
    
    # Database Settings
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "mediaflow_crm"
    POSTGRES_PORT: str = "5432"
    
    @property
    def DATABASE_URL(self) -> str:
        import os
        env_url = os.getenv("DATABASE_URL")
        if env_url:
            # Render and Heroku use 'postgres://' which SQLAlchemy 1.4+ / 2.0 deprecated.
            # We automatically convert it to 'postgresql://'.
            if env_url.startswith("postgres://"):
                env_url = env_url.replace("postgres://", "postgresql://", 1)
            return env_url
            
        if os.getenv("USE_SQLITE", "true").lower() == "true":
            return "sqlite:///./mediaflow_crm.db"
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # JWT Settings (Placeholder defaults, to be overridden by env variables)
    SECRET_KEY: str = "SUPER_SECRET_KEY_MEDIAFLOW_CRM_API_DEV_TOKEN_12345"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    # CORS Settings
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000", # Next.js local dev port
        "http://localhost:5173", # Vite reference port
    ]

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
