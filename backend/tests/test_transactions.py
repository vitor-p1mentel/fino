import uuid

import pytest

from app.config import settings


def payload(**overrides):
    base = {
        "category": "food",
        "amount_cents": 14890,
        "description": "Supermercado",
        "payment_method": "pix",
        "occurred_at": "2026-11-22T14:32:00-03:00",
    }
    return {**base, **overrides}


def test_cria_e_lista_lancamento(as_user, make_user):
    user = make_user("a@example.com")

    resposta = as_user(user).post("/transactions", json=payload())
    assert resposta.status_code == 201
    criado = resposta.json()
    assert criado["kind"] == "expense"
    assert criado["amount_cents"] == 14890

    lista = as_user(user).get("/transactions").json()
    assert lista["total"] == 1
    assert lista["items"][0]["id"] == criado["id"]


@pytest.mark.parametrize("valor", [0, -5, "100", 10.5])
def test_valor_invalido_e_recusado(as_user, make_user, valor):
    user = make_user("a@example.com")
    resposta = as_user(user).post("/transactions", json=payload(amount_cents=valor))
    assert resposta.status_code == 422


def test_campo_extra_user_id_e_recusado(as_user, make_user):
    user = make_user("a@example.com")
    corpo = payload(user_id=str(uuid.uuid4()))
    assert as_user(user).post("/transactions", json=corpo).status_code == 422


def test_data_sem_fuso_e_recusada(as_user, make_user):
    user = make_user("a@example.com")
    corpo = payload(occurred_at="2026-11-22T14:32:00")
    assert as_user(user).post("/transactions", json=corpo).status_code == 422


def test_categoria_invalida_e_recusada(as_user, make_user):
    user = make_user("a@example.com")
    corpo = payload(category="inexistente")
    assert as_user(user).post("/transactions", json=corpo).status_code == 422


def test_despesa_exige_forma_de_pagamento(as_user, make_user):
    user = make_user("a@example.com")
    corpo = payload(payment_method=None)
    assert as_user(user).post("/transactions", json=corpo).status_code == 422


def test_entrada_nao_exige_forma_de_pagamento(as_user, make_user):
    user = make_user("a@example.com")
    corpo = payload(category="salary", payment_method=None)
    resposta = as_user(user).post("/transactions", json=corpo)
    assert resposta.status_code == 201
    assert resposta.json()["kind"] == "income"


def test_limite_maximo_da_paginacao(as_user, make_user):
    user = make_user("a@example.com")
    assert as_user(user).get("/transactions?limit=1000").status_code == 422


def test_atualiza_e_apaga_lancamento(as_user, make_user):
    user = make_user("a@example.com")
    criado = as_user(user).post("/transactions", json=payload()).json()
    url = f"/transactions/{criado['id']}"

    atualizado = as_user(user).put(url, json=payload(description="Feira", amount_cents=5000))
    assert atualizado.status_code == 200
    assert atualizado.json()["description"] == "Feira"

    assert as_user(user).delete(url).status_code == 204
    assert as_user(user).get(url).status_code == 404


def test_usuario_nao_acessa_lancamento_de_outro(as_user, make_user):
    dona = make_user("a@example.com")
    intruso = make_user("b@example.com")
    criado = as_user(dona).post("/transactions", json=payload()).json()
    url = f"/transactions/{criado['id']}"

    assert as_user(intruso).get(url).status_code == 404
    assert as_user(intruso).put(url, json=payload(description="X")).status_code == 404
    assert as_user(intruso).delete(url).status_code == 404
    assert as_user(intruso).get("/transactions").json()["total"] == 0

    # O lançamento da dona continua intacto
    assert as_user(dona).get(url).status_code == 200


def test_sem_usuario_configurado_a_api_recusa(client, monkeypatch):
    monkeypatch.setattr(settings, "dev_user_id", None)
    assert client.get("/transactions").status_code == 401