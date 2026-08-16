from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Gov-Guide AI"
    OPENAI_API_KEY: str
    FIRECRAWL_API_KEY: str
    QDRANT_URL: str = "http://localhost:6333"
    
    class Config:
        env_file = ".env"

settings = Settings()