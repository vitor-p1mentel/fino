# Telas e consultas

Regra geral: toda consulta filtra por `user_id` (vindo da sessão). Os limites de período são calculados no fuso do usuário e convertidos para UTC (ADR 0002). Todos os valores trafegam em centavos (ADR 0001).

## Visão geral
| Elemento da tela | O que a API calcula |
|---|---|
| Gasto do mês | Soma de `amount_cents` das despesas do usuário no mês atual |
| Variação vs. mês anterior | (mês atual − mês anterior) ÷ mês anterior; sem mês anterior, não mostrar variação |
| Gasto de hoje | Soma das despesas do dia + quantidade de lançamentos do dia |
| Gasto no ano | Soma das despesas de 1º de janeiro até hoje |
| Gráfico mês a mês | Soma das despesas agrupadas por mês do ano escolhido (meses sem gasto = 0) |
| Limite mensal | Limite do usuário, gasto do mês, valor disponível (limite − gasto) e percentual usado |
| No ritmo da semana | Soma das despesas por dia nos últimos 7 dias |
| Para onde vai | Soma por categoria no mês, com o percentual de cada uma |
| Últimas despesas | As 3 despesas mais recentes, ordenadas por `occurred_at` decrescente |

## Despesas
| Elemento da tela | O que a API calcula |
|---|---|
| Cartões de resumo | Mesmos cálculos do mês e do dia, mais a categoria de maior soma |
| Lista | Despesas do mês escolhido, paginadas, da mais recente para a mais antiga |
| Busca | Filtro por trecho da descrição |
| Filtros | Todas / hoje / esta semana, e por categoria |
| Salvar despesa | Valida e grava (descrição, valor, categoria, data/hora, forma de pagamento) |

## Recomendações
| Elemento da tela | O que a API calcula |
|---|---|
| Entradas do mês | Soma dos lançamentos `income` do mês |
| Despesas do mês | Soma dos lançamentos `expense` do mês |
| Saldo para planejar | Entradas − despesas, e os percentuais sobre as entradas |
| Onde você mais gasta | Soma por categoria, em ordem decrescente |
| Plano de economia | Regras simples sobre as categorias de maior gasto (sem IA na primeira versão) |

## Pontos de atenção
- Divisão por zero: percentuais com base zero não devem ser exibidos.
- Percentuais arredondados podem somar 99% ou 101%; definir uma regra de arredondamento.
- Lista paginada: limitar o tamanho máximo da página para evitar consultas gigantes.