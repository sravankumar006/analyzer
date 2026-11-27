from pathlib import Path
from typing import List, Optional
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), ".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    # Application Branding & Identity (Configurable)
    APP_NAME: str = "CAT Intelligence"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000"
    ]

    # Database Configuration (PostgreSQL / SQLite fallback for unit tests)
    DATABASE_URL: str = "sqlite+aiosqlite:///./cat_intelligence.db"

    # Supabase Configuration
    NEXT_PUBLIC_SUPABASE_URL: Optional[str] = None
    NEXT_PUBLIC_SUPABASE_ANON_KEY: Optional[str] = None
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None
    SUPABASE_JWT_SECRET: Optional[str] = None

    # Google Gemini API
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL_FAST: str = "gemini-1.5-flash"
    GEMINI_MODEL_PRO: str = "gemini-1.5-pro"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"

    # Storage Buckets
    STORAGE_BUCKET_PRIVATE_PAPERS: str = "cat-papers-private"
    STORAGE_BUCKET_ASSETS: str = "cat-learning-assets"

    @property
    def jwks_url(self) -> Optional[str]:
        if self.NEXT_PUBLIC_SUPABASE_URL:
            base = self.NEXT_PUBLIC_SUPABASE_URL.rstrip("/")
            return f"{base}/auth/v1/.well-known/jwks.json"
        return None


settings = Settings()
