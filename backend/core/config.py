from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Core settings loaded from environment variables."""

    app_env: str = "development"

    # Google OAuth2
    google_client_id: str = ""

    # Internal JWT
    jwt_secret_key: str = "CHANGE-ME-IN-PRODUCTION"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 8

    # CORS
    frontend_origin: str = "http://localhost:4000"
    frontend_origins: list[str] = ["http://localhost:4000"]

    # Database (Supabase PostgreSQL)
    database_url: str = ""
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_timeout: int = 30
    db_pool_recycle: int = 1800

    # Jira Cloud API
    jira_base_url: str = ""
    jira_email: str = ""
    jira_token: str = ""
    jira_timeout_seconds: float = 30.0
    jira_max_retries: int = 3
    jira_backoff_seconds: float = 1.0

    # Corporate domains allowlist
    allowed_domains: list[str] = ["pgmais.com.br", "ciclo.com.br"]

    model_config = {"env_file": ".env", "extra": "ignore"}

    @field_validator("frontend_origins", "allowed_domains", mode="before")
    @classmethod
    def _parse_csv_list(cls, value):
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def _validate_security(self):
        if self.app_env.lower() == "production" and self.jwt_secret_key == "CHANGE-ME-IN-PRODUCTION":
            raise ValueError("JWT_SECRET_KEY must be configured in production.")
        return self

    @property
    def cors_origins(self) -> list[str]:
        return self.frontend_origins or [self.frontend_origin]


settings = Settings()