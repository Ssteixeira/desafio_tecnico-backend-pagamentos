from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Application
    app_name: str = "PayFlow API"
    app_env: str = "development"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./app.db"

    # Pagsmile
    pagsmile_base_url: str = "https://gateway-test.pagsmile.com"
    pagsmile_app_id: str = ""
    pagsmile_token: str = ""
    pagsmile_notify_url: str = ""
    pagsmile_timeout: int = 30


settings = Settings()