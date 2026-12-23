import uuid
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.config import settings

BACKEND_DIR = Path(__file__).resolve().parents[1]

# Trava de segurança: os testes APAGAM dados, então só rodam em banco "*_test"
if not settings.test_database_url:
    pytest.exit("Defina TEST_DATABASE_URL (banco exclusivo para testes).", returncode=2)
if not (make_url(settings.test_database_url).database or "").endswith("_test"):
    pytest.exit("O banco de TEST_DATABASE_URL deve terminar em _test.", returncode=2)

# A partir daqui, o app inteiro passa a usar o banco de testes.
# Os módulos do app só são importados depois disto (dentro das fixtures).
settings.database_url = settings.test_database_url
settings.cookie_secure = False  # o cliente de teste usa http
settings.registration_open = True


@pytest.fixture(scope="session", autouse=True)
def _migrated_database():
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")


@pytest.fixture(autouse=True)
def _clean_tables(_migrated_database):
    yield
    from app.db import SessionLocal

    with SessionLocal() as db:
        # Os lançamentos caem em cascata; as categorias fixas permanecem
        db.execute(text("DELETE FROM users"))
        db.commit()


@pytest.fixture
def client():
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_user():
    from app.db import SessionLocal
    from app.models import User

    def _make(email: str) -> uuid.UUID:
        with SessionLocal() as db:
            user = User(email=email, password_hash="hash-de-teste")
            db.add(user)
            db.commit()
            return user.id

    return _make


@pytest.fixture
def as_user(client):
    from app.deps import get_current_user_id
    from app.main import app

    def _as(user_id: uuid.UUID) -> TestClient:
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        return client

    return _as