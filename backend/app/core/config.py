from functools import lru_cache
from pathlib import Path
from typing import List
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_BACKEND_ENV_FILE = str(_BACKEND_ROOT / ".env")
_DEFAULT_CA_CERT_PATH = str(_BACKEND_ROOT / "certs" / "prod-ca-2021.crt")


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    APP_NAME: str = "SWAPSPEAR API"
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/skillswap_ai",
        validation_alias=AliasChoices("DATABASE_URL", "SUPABASE_DB_URL"),
    )
    DATABASE_SSL: bool = True
    DATABASE_SSL_CA_CERT: str = _DEFAULT_CA_CERT_PATH
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_TIMEOUT: int = 10

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    FRONTEND_URL: str = "http://localhost:5173"

    JWT_SECRET_KEY: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    AUTH_COOKIE_NAME: str = "skillswap_access_token"
    CSRF_COOKIE_NAME: str = "skillswap_csrf"
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"

    PASSWORD_RESET_EXPIRE_MINUTES: int = 15

    # Optional SMTP settings for password recovery emails
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""

    # Modular AI Provider Configuration (never exposed to frontend)
    AI_PROVIDER: str = "openai"
    AI_API_KEY: str = ""
    AI_MODEL: str = "gpt-4o-mini"
    AI_BASE_URL: str = "https://api.openai.com/v1"
    AI_TIMEOUT_SECONDS: int = 30
    AI_DAILY_MESSAGE_LIMIT: int = 50
    REQUIRE_CERTIFICATE_FOR_COURSE_CREATION: bool = False

    # Optional S3-Compatible Object Storage (never exposed to frontend)
    S3_BUCKET: str = ""
    S3_REGION: str = "us-east-1"
    S3_ENDPOINT_URL: str = ""
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=(".env", _BACKEND_ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def async_database_url(self) -> str:
        """Normalize postgres:// or postgresql:// URLs to postgresql+asyncpg:// and strip sslmode query arg."""
        url = self.DATABASE_URL.strip()
        if url.startswith("postgres://"):
            url = "postgresql+asyncpg://" + url[len("postgres://"):]
        elif url.startswith("postgresql://"):
            url = "postgresql+asyncpg://" + url[len("postgresql://"):]

        parsed = urlparse(url)
        if parsed.query:
            filtered_qs = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k.lower() != "sslmode"]
            url = urlunparse(parsed._replace(query=urlencode(filtered_qs)))
        return url

    @property
    def resolved_ssl_ca_cert(self) -> str:
        """Resolve DATABASE_SSL_CA_CERT reliably regardless of current working directory."""
        raw = (self.DATABASE_SSL_CA_CERT or "").strip()
        if not raw:
            return _DEFAULT_CA_CERT_PATH
        candidate = Path(raw)
        if candidate.is_absolute():
            return str(candidate)
        if (_BACKEND_ROOT / candidate).is_file():
            return str((_BACKEND_ROOT / candidate).resolve())
        if (_BACKEND_ROOT.parent / candidate).is_file():
            return str((_BACKEND_ROOT.parent / candidate).resolve())
        return str(candidate.resolve())

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_cookie_secure(self) -> bool:
        """Use Secure cookies in production or when explicitly enabled."""
        return self.COOKIE_SECURE or self.APP_ENV.lower() == "production"

    @property
    def is_smtp_configured(self) -> bool:
        """Return True only when SMTP credentials are configured."""
        return bool(self.SMTP_HOST and self.SMTP_USER and self.SMTP_PASSWORD)

    @property
    def is_storage_configured(self) -> bool:
        """Return True only when S3-compatible object storage credentials are configured."""
        return bool(self.S3_BUCKET and self.S3_ACCESS_KEY_ID and self.S3_SECRET_ACCESS_KEY)

    @property
    def is_ai_configured(self) -> bool:
        """Return True only when AI provider credentials are configured."""
        return bool(self.AI_API_KEY.strip())


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
