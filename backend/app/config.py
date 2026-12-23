from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .env fica na raiz do repositório (duas pastas acima deste arquivo)
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    # Seguro por padrão: sem configuração explícita, assume produção
    app_env: str = "production"
    database_url: str
    test_database_url: str | None = None

    # Cookie de sessão: "Secure" exige HTTPS (em desenvolvimento local, use false)
    cookie_secure: bool = True
    session_ttl_hours: int = 168  # 7 dias
    # Cadastro fechado por padrão; abra só quando for criar contas
    registration_open: bool = False


settings = Settings()