"""import os
from dotenv import load_dotenv
load_dotenv()

APP_NAME = "Document Intelligence API"
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Document Intelligence API"

ENVIRONMENT = os.getenv("APP_ENV", "development")

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

APP_ENV = os.getenv("APP_ENV", "development")
AI_API_KEY = os.getenv("AI_API_KEY")

# fail fast if the AI_API_KEY is not set
if not AI_API_KEY:
    raise ValueError("AI_API_KEY is missing")"""


from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    app_name: str = "Document Intelligence API"
    app_env: str = "development"
    debug: bool = False
    ai_api_key: str
    groq_api_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()


