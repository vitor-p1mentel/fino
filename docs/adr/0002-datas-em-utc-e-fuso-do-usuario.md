# ADR 0002: Datas em UTC e fuso horário do usuário

- Status: aceito

## Contexto
"Gasto do mês" e "gasto de hoje" dependem de onde a pessoa está. Um gasto às 23h30 em um fuso pode já ser o dia seguinte em UTC.

## Decisão
Guardar `occurred_at` em UTC. Guardar o fuso do usuário (`timezone`). Calcular os limites de dia, mês e ano no fuso do usuário e converter para UTC antes de consultar o banco.

## Consequências
- Os limites de período são calculados no back-end, de forma única.
- Os períodos são intervalos "a partir de X, antes de Y" (sem a ambiguidade do último segundo do mês).