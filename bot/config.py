from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str
    database_url: str
    gemini_api_key: str
    webapp_url: str | None = None
    bug_report_chat_id: int | None = None


settings = Settings()
