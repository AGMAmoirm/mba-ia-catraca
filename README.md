# Catraca

Gestão de eventos com bilheteria web, API para parceiros e controle de entrada. Projeto do desafio técnico 04.08 do MBA.

[Relatório final](docs/avaliacao-final.md) · [Vitrine](docs/vitrine.png) · [Painel após o check-in](docs/painel.png)

As capturas do Edge mostram o ensaio em clone limpo. No primeiro evento, duas compras a R$ 100,00 e uma a R$ 150,00 somam R$ 350,00, mesmo após mudar o preço.

![Painel do organizador com três confirmações e um check-in](docs/painel.png)

## Como rodar
Com Node LTS e Docker Compose v2 na raiz, execute `node run.mjs up`. Teste com `node run.mjs gates` e encerre com `node run.mjs down`. O volume local persiste entre execuções.
## Endereços
WEB e API usam http://127.0.0.1:8408 por padrão. PORT e SUBNET são opcionais.
## Credenciais
Organizadores A e B usam a@example.com e b@example.com. Participante usa p@example.com. Senha de demonstração para todos `Catraca!08`. Chave X-Api-Key `parceiro-local-08`. Use apenas dados fictícios.

## Demonstração
Na Gestão, crie um rascunho com início futuro (horário de Brasília), abra a página do evento e publique. Entre como participante em outro navegador e compre na vitrine. Recarregue Meus ingressos para ver a decisão. Use o código na gestão para liberar a entrada. A confirmação de cancelamento é irreversível.

Use 16 dígitos de teste. Os finais 0001 e 0003 aprovam, 0002 e 0004 recusam. Os finais 0003 e 0004 levam cerca de 32 segundos. Os demais levam cerca de três e qualquer final desconhecido recusa.

```sh
WEB=http://127.0.0.1:8408
API=$WEB
KEY=parceiro-local-08
curl -s -H "X-Api-Key: $KEY" "$API/api/partner/events"
# Substitua EVENTO e INGRESSO pelos IDs retornados.
curl -s -H "X-Api-Key: $KEY" -H 'Content-Type: application/json' \
  -d '{"buyerEmail":"teste@example.com","cardNumber":"4000000000000001"}' \
  "$API/api/partner/events/EVENTO/purchases"
curl -s -H "X-Api-Key: $KEY" "$API/api/partner/tickets/INGRESSO"
```

## Mapa dos artefatos
[PRD e grafo](PRD.md) · [Estado](estado.json) · [Instruções dos agentes](AGENTS.md)

Cada pasta reúne spec.md, plano.md, contrato.md e relatórios numerados.

| Wave | Feature | Integração |
| --- | --- | --- |
| 1 | [F1 · Acesso](docs/F1) | Ambiente e identidade |
| 2 | [F2 · Agenda](docs/F2) | Catálogo e gestão |
| 3 | [F3 · Bilheteria](docs/F3) | Compra e liquidação |
| 4 | [F4 · Parceiros](docs/F4) | [PR 1](https://github.com/AGMAmoirm/mba-ia-catraca/pull/1) |
| 4 | [F5 · Portaria](docs/F5) | [PR 2](https://github.com/AGMAmoirm/mba-ia-catraca/pull/2) |

## Decisões
- Flask e Jinja permitem servir HTML e JSON com a mesma lógica de reserva. Gunicorn usa dois processos. O SQLite fica em volume Docker compartilhado com o simulador. O ambiente local dispensa serviços externos e o Node orquestra os comandos.
- **Concorrência em R07.** A [documentação de transações do SQLite](https://www.sqlite.org/lang_transaction.html) descreve a exclusividade da escrita e o início imediato da transação. A reserva obtém o bloqueio com `BEGIN IMMEDIATE` antes de consultar o evento e suas vagas. Até o commit, nenhuma outra compra, edição de lotação ou liquidação pode alterar a contagem. A próxima transação relê a ocupação já atualizada. Com zero vagas ela recusa a compra. O custo é serializar escritas inclusive de eventos distintos. A espera pelo bloqueio é limitada a 15 segundos.
- **Gateway.** A compra guarda preço em centavos, decisão simulada e instante de processamento. O número do cartão é descartado. A cada 150 ms o segundo container liquida apenas pendências vencidas de eventos publicados. Uma reinicialização preserva a fila. O cancelamento altera evento e ingressos na mesma transação. Se a aprovação chegar primeiro, ocorre estorno. Se chegar depois, o ingresso já está cancelado e fica fora da atualização.
- **Avaliação.** Cada contrato foi entregue a um agente Codex com contexto vazio e ambiente Docker separado. Na wave 4 os worktrees partiram de `463e188`. A tag [avaliacao-f5](https://github.com/AGMAmoirm/mba-ia-catraca/tree/avaliacao-f5) preserva a integração de ensaio das duas branches para verificar vendas dos dois canais.

## Reproduzir as evidências
Os gates usam uma base temporária. Para repetir os passos funcionais 1 a 16 com tempos reais, suba o ambiente e execute `node fluxo.mjs` com Node 22 ou superior. O roteiro leva cerca de dois minutos e cria contas, eventos e vendas de teste no volume ativo. Use um projeto Compose separado para evitar misturar a demonstração com esses dados.

```sh
export COMPOSE_PROJECT_NAME=catraca-avaliacao PORT=18418 SUBNET=10.208.78.0/24
node run.mjs up
node fluxo.mjs
node run.mjs gates
node run.mjs down
```
