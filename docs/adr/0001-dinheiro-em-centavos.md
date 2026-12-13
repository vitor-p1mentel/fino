# ADR 0001: Valores em dinheiro como inteiros em centavos

- Status: aceito

## Contexto
Números decimais binários (float) não representam valores como 0,10 com exatidão, e somas repetidas acumulam erros de centavos.

## Decisão
Guardar todo valor monetário como inteiro em centavos (`amount_cents`). R$ 148,90 vira 14890. A conversão para "R$ 148,90" acontece só na exibição.

## Consequências
- Somas e comparações são exatas.
- API e banco falam em centavos, e o front-end formata.
- Só existe uma moeda (BRL) nesta versão.