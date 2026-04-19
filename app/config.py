from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./helpdesk.sqlite"
    admin_token: str = "dev-admin-token"
    default_sla_hours: int = 24
    dev_mode: bool = True


settings = Settings()
