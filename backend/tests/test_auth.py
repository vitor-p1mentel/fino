from datetime import UTC, datetime, timedelta

from app.config import settings
from app.db import SessionLocal
from app.models import AuthSession
from app.security import hash_token

SENHA = "senha-de-teste-123"


def cadastrar(client, email="a@example.com", senha=SENHA):
    return client.post("/auth/register", json={"email": email, "password": senha})


def entrar(client, email="a@example.com", senha=SENHA):
    return client.post("/auth/login", json={"email": email, "password": senha})


def test_cadastro_nao_devolve_dados_sensiveis(client):
    resposta = cadastrar(client)
    assert resposta.status_code == 201
    assert set(resposta.json()) == {"id", "email", "display_name"}


def test_email_duplicado_ignora_maiusculas(client):
    assert cadastrar(client, "a@example.com").status_code == 201
    assert cadastrar(client, "A@Example.com").status_code == 409


def test_senha_curta_e_recusada(client):
    assert cadastrar(client, senha="curta").status_code == 422


def test_cadastro_fechado(client, monkeypatch):
    monkeypatch.setattr(settings, "registration_open", False)
    assert cadastrar(client).status_code == 403


def test_login_define_cookie_seguro(client):
    cadastrar(client)
    resposta = entrar(client)
    assert resposta.status_code == 200

    cookie = resposta.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert client.get("/auth/me").json()["email"] == "a@example.com"


def test_erro_de_login_nao_revela_se_o_email_existe(client):
    cadastrar(client)
    senha_errada = entrar(client, senha="outra-senha-qualquer")
    email_inexistente = entrar(client, email="x@example.com")

    assert senha_errada.status_code == email_inexistente.status_code == 401
    assert senha_errada.json() == email_inexistente.json()


def test_logout_revoga_a_sessao_no_servidor(client):
    cadastrar(client)
    token = entrar(client).cookies["fino_session"]

    assert client.post("/auth/logout").status_code == 204

    # Mesmo reapresentando o token antigo, o servidor o recusa
    resposta = client.get("/auth/me", headers={"Cookie": f"fino_session={token}"})
    assert resposta.status_code == 401


def test_sessao_expirada_e_recusada(client, make_user):
    user_id = make_user("a@example.com")
    with SessionLocal() as db:
        db.add(
            AuthSession(
                user_id=user_id,
                token_hash=hash_token("token-de-teste"),
                expires_at=datetime.now(UTC) - timedelta(minutes=1),
            )
        )
        db.commit()

    resposta = client.get(
        "/auth/me", headers={"Cookie": "fino_session=token-de-teste"}
    )
    assert resposta.status_code == 401


def test_lancamentos_exigem_login(client):
    assert client.get("/transactions").status_code == 401

    cadastrar(client)
    entrar(client)
    corpo = {
        "category": "food",
        "amount_cents": 1500,
        "description": "Almoço",
        "payment_method": "pix",
        "occurred_at": "2026-11-22T12:30:00-03:00",
    }
    assert client.post("/transactions", json=corpo).status_code == 201