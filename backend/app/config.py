import uuid
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .env fica na raiz do repositório (duas pastas acima deste arquivo)
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    # Seguro por padrão: sem APP_ENV explícito, assume produção
    app_env: str = "production"
    database_url: str
    test_database_url: str | None = None

    # TEMPORÁRIO (Fase 2): usuário fixo de desenvolvimento, removido na Fase 3
    dev_user_id: uuid.UUID | None = None


settings = Settings()