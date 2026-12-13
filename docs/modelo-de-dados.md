# Modelo de dados do fino.

## Diagrama

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : registra
    CATEGORIES ||--o{ TRANSACTIONS : classifica

    USERS {
        uuid id PK
        string email UK
        string password_hash
        string display_name
        string timezone
        bigint monthly_limit_cents
        timestamptz created_at
    }
    CATEGORIES {
        int id PK
        string slug UK
        string name
        string kind
    }
    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        int category_id FK
        string kind
        bigint amount_cents
        string description
        string payment_method
        timestamptz occurred_at
        timestamptz created_at
        timestamptz updated_at
    }
```

## Dicionário

### users
| Coluna | Regra |
|---|---|
| id | UUID, gerado pelo sistema |
| email | obrigatório, único, guardado em minúsculas |
| password_hash | obrigatório, nunca a senha em texto puro |
| display_name | opcional |
| timezone | obrigatório, padrão `America/Sao_Paulo` |
| monthly_limit_cents | opcional; limite mensal em centavos, maior que 0 |
| created_at | obrigatório |

### categories (lista fixa, igual para todos)
| slug | name | kind |
|---|---|---|
| food | Alimentação | expense |
| home | Moradia | expense |
| transport | Transporte | expense |
| health | Saúde | expense |
| other | Outros | expense |
| salary | Salário | income |
| extra_income | Renda extra | income |
| other_income | Outras entradas | income |

### transactions
| Coluna | Regra |
|---|---|
| id | UUID |
| user_id | obrigatório, referência a users, apaga junto com o usuário |
| category_id | obrigatório, referência a categories |
| kind | `expense` ou `income`; deve coincidir com o kind da categoria |
| amount_cents | inteiro maior que 0 (o sinal vem do `kind`) |
| description | texto de 1 a 120 caracteres |
| payment_method | `pix`, `cash`, `debit`, `credit`; obrigatório para despesa, opcional para entrada |
| occurred_at | momento do gasto ou ganho, em UTC |
| created_at, updated_at | controle interno |

Índice: `(user_id, occurred_at)`, porque quase toda consulta filtra por usuário e período.

## Segurança do modelo
- Todo dado financeiro pertence a um `user_id`, e toda consulta filtra por ele (proteção contra BOLA/IDOR).
- O `user_id` vem sempre da sessão autenticada, nunca do que o cliente envia.
- Dados mínimos (LGPD): sem CPF, telefone ou endereço.
- O campo `description` é texto livre e pode conter dado pessoal. Ele nunca vai para logs.
- Ao excluir a conta, todos os lançamentos do usuário são apagados (`ON DELETE CASCADE`).