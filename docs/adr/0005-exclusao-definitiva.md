# ADR 0005: Exclusão definitiva de lançamentos

- Status: aceito

## Contexto
Exclusão lógica (marcar como excluído) obriga toda consulta a lembrar de filtrar os excluídos, o que é fonte comum de erros. A LGPD também dá ao titular o direito de pedir a eliminação dos seus dados.

## Decisão
Excluir lançamentos de verdade (`DELETE`). O histórico de ações importantes será tratado depois, em um log de auditoria separado, que não guarda descrições nem valores.

## Consequências
- Consultas mais simples e menos risco de vazar dado "apagado".
- Não há como desfazer uma exclusão (o front-end deve pedir confirmação).