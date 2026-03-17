from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SigmaLens API"
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/sigmalens"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
