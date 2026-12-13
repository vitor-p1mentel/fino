# ADR 0004: Categorias fixas e globais

- Status: aceito

## Contexto
O design mostra um conjunto pequeno de categorias, com cores definidas para cada uma. Permitir categorias personalizadas exige regras de cor, nomes duplicados e limpeza de dados.

## Decisão
Nesta versão as categorias são uma lista fixa, igual para todos os usuários, com tipo (`expense` ou `income`). A forma de pagamento é um texto restrito a valores permitidos.

## Consequências
- Cadastro e gráficos mais simples, com cores previsíveis.
- Categorias personalizadas ficam para uma versão futura (exigirão `user_id` em categories).