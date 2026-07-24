# base settings converts .env into class 
from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    ALLOWED_FILE_TYPES: list[str]
    MAX_FILE_SIZE: int
    FILE_DEFAULT_CHUNK_SIZE: int

    MONGODB_URL:str
    MONGODB_DATABASE:str
    
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()