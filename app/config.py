from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения."""
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: int
    
    redis_url: str = "redis://redis:6379/0"
    deribit_base_url: str = "https://www.deribit.com/api/v2"
    debug: bool = False
    
    @property
    def database_url(self) -> str:
        """Сформировать URL подключения к базе данных."""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


@lru_cache()
def get_settings() -> Settings:
    """Получить закэшированный экземпляр настроек."""
    return Settings()
