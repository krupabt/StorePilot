"""Settings loaded from environment."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./storepilot.db"
    jwt_secret_key: str = "change-me-to-a-random-secret"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 1440
    frontend_url: str = "http://localhost:5173"
    mcp_oauth_client_id: str = "storepilot-mcp"
    mcp_oauth_client_secret: str = "change-me"
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
