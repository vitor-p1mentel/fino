# ADR 0003: Identificadores UUID

- Status: aceito

## Contexto
IDs sequenciais (1, 2, 3...) deixam fácil adivinhar o ID de outros registros e revelam a quantidade de dados.

## Decisão
Usar UUID nas tabelas de dados do usuário (users, transactions).

## Consequências
- Dificulta tentativas de enumeração.
- Não substitui a autorização: toda consulta continua filtrando por `user_id`.
- IDs maiores e menos legíveis em depuração.