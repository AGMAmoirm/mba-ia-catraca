# Catraca

Gestão de eventos com bilheteria web, API para parceiros e controle de entrada. Projeto do desafio técnico 04.08 do MBA.

[Vitrine](docs/vitrine.png) · [Painel após o check-in](docs/painel.png)

As capturas do Edge mostram o ensaio em clone limpo. No primeiro evento, duas compras a R$ 100,00 e uma a R$ 150,00 somam R$ 350,00, mesmo após mudar o preço.

![Painel do organizador com três confirmações e um check-in](docs/painel.png)

## Como rodar
Pré-requisitos: Linux ou macOS com Docker (Compose v2), Git e Node LTS. Python e dependências rodam só no container.

| Ação | Comando |
| --- | --- |
| Subir (build, seed e gateway simulado) | `node run.mjs up` |
| Derrubar (containers e rede; o volume de dados persiste) | `node run.mjs down` |
| Gates (lint com ruff + testes unittest, em base temporária) | `node run.mjs gates` |
| Fluxo do avaliador, passos 1 a 16 (cerca de 2 min) | `node fluxo.mjs` |

Variáveis opcionais: `PORT` (padrão 8408), `PARTNER_API_KEY` (padrão `parceiro-local-08`) e `SUBNET`. Por padrão o Docker escolhe a sub-rede. Se a máquina não tiver faixa livre (`all predefined address pools have been fully subnetted`) ou houver conflito com VPN, defina `SUBNET` (no ambiente ou num `.env` local, não versionado): o `run.mjs` passa a incluir `compose.subnet.yaml`. Para que `docker compose` puro também use o override, acrescente ao `.env` `COMPOSE_PATH_SEPARATOR=:` e `COMPOSE_FILE=compose.yaml:compose.subnet.yaml`.

Dependências travadas em `requirements.txt` (execução, com transitivas) e `requirements-dev.txt` (ruff), imagem `python:3.12.16-slim`.
## Endereços
`$WEB` e `$API` são http://127.0.0.1:8408 (ou a `PORT` escolhida). A API de parceiros fica em `$API/api/partner/...`.
## Credenciais
Organizadores A e B usam a@example.com e b@example.com. Participante usa p@example.com. Senha de demonstração para todos `Catraca!08`. Chave `X-Api-Key`: `parceiro-local-08` (ou o valor de `PARTNER_API_KEY`). Use apenas dados fictícios.

## Demonstração
Na Gestão, crie um rascunho com início futuro (horário de Brasília), abra a página do evento e publique. Entre como participante em outro navegador e compre na vitrine. Recarregue Meus ingressos para ver a decisão. Use o código na gestão para liberar a entrada. A confirmação de cancelamento é irreversível.

Use 16 dígitos de teste. Os finais 0001 e 0003 aprovam, 0002 e 0004 recusam e qualquer outro final recusa. O atraso é sorteado dentro da faixa do brief: entre 30,5 e 39,5 segundos para 0003 e 0004, e entre 2 e 4,5 segundos para os demais.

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
[PRD e grafo](PRD.md) · [Estado](estado.json) · [Instruções dos agentes](AGENTS.md) · [Funções dos contratos](docs/contrato.sh)

Cada pasta reúne spec.md, plano.md, contrato.md e relatórios numerados (`avaliacao-NN.md`). Os contratos trazem, por item, o comando e o resultado esperado; rode-os com `. docs/contrato.sh` e a stack no ar.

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
- **Gateway.** A compra guarda preço em centavos, decisão simulada e instante de processamento, com atraso sorteado dentro da faixa do brief (`gateway.simulate`). O número do cartão é descartado. A cada 150 ms o segundo container liquida apenas pendências vencidas de eventos publicados. Uma reinicialização preserva a fila. O cancelamento altera evento e ingressos na mesma transação. Se a aprovação chegar primeiro, ocorre estorno. Se chegar depois, o ingresso já está cancelado e fica fora da atualização.
- **Avaliação.** Cada contrato foi entregue a um subagente do Codex iniciado sem o histórico do implementador e com projeto Compose próprio (`aval-f1` a `aval-f5`). Na wave 4 os worktrees partiram de `463e188`. A tag [avaliacao-f5](https://github.com/AGMAmoirm/mba-ia-catraca/tree/avaliacao-f5) preserva a integração de ensaio das duas branches usada para avaliar F5 (detalhes abaixo).
- **Lint no gate.** `ruff check .` com as regras de `ruff.toml` (Pyflakes, erros de sintaxe e de import do pycodestyle, flake8-bugbear) roda antes dos testes.

## Como o processo foi conduzido
Esta seção descreve o que o histórico do Git e os registros locais das sessões do Codex mostram. Nada aqui foi reconstruído de memória.

- **Uma sessão orquestradora implementou tudo.** A sessão principal do Codex (modelo da família GPT-6) escreveu PRD, specs, código e testes e fez os commits. A construção do Catraca nela vai de cerca de 20h14 a 20h27 de 19/12/2026 (horário de Brasília). Por isso o histórico cabe em uns 13 minutos: os horários dos commits são os reais, não houve reescrita.
- **Wave 4 em worktrees.** Às 20h18 a sessão criou `../catraca-api` (`feat/parceiros`) e `../catraca-portaria` (`feat/portaria`) a partir de `463e188`. Os commits das duas branches foram gravados pela mesma sessão, em chamadas simultâneas, por isso têm carimbos idênticos (20h18min48s e 20h20min43s). Os PRs #1 e #2 foram integrados às 20h23. O paralelismo foi de branches e worktrees conduzidos por um único agente, não por dois agentes implementadores.
- **Avaliadores separados.** Cada feature foi avaliada por um subagente novo do Codex, sem o histórico da sessão implementadora (`forked_from_id` ausente nos metadados), com o contrato e o commit como entrada:

  | Feature | Subagente | Início (BRT) | Fim (BRT) |
  | --- | --- | --- | --- |
  | F1 | `valida_acesso` | 20:16:35 | 20:18:06 |
  | F2 | `valida_agenda` | 20:17:36 | 20:18:45 |
  | F3 | `valida_vendas` | 20:18:22 | 20:20:21 |
  | F4 | `valida_api` | 20:20:49 | 20:22:35 |
  | F5 | `valida_portaria` | 20:20:54 | 20:23:23 |

  Os registros brutos ficam em `~/.codex/sessions/2026/12/19/` na máquina do autor e não foram versionados (contêm dados de conta e instruções de sistema).
- **Quando os relatórios entraram no Git.** O de F1 terminou enquanto F3 era escrita e foi commitado junto com F3 (`463e188`). Os de F2 a F5 foram commitados depois dos merges, em `96c4713`. Cada relatório aparece em um único commit e não foi alterado depois.
- **Sem ciclo de reprovação.** As cinco avaliações aprovaram todos os itens na primeira tentativa. Por isso só há `avaliacao-01.md` por feature; nenhuma reprovação foi omitida.
- **F5 avaliada no merge de ensaio.** O painel, o check-in e o cancelamento de F5 precisam de vendas pela API (F4), que não existe na branch `feat/portaria`. A F5 foi então avaliada em `67ff15f`, um merge local das duas branches preservado na tag `avaliacao-f5`. O conteúdo é idêntico ao merge da `main` (`git diff 67ff15f 716fe37` não mostra diferença). Uma reavaliação retroativa da F5 só na sua branch não foi feita: exigiria nova sessão isolada e não mudaria o veredito sobre o código que está na `main`.
- **Revisão de 21/12/2026.** Contratos, specs e planos foram detalhados (comando e resultado esperado por item, derivados do código) sem mudar os itens avaliados. O código recebeu ajustes pequenos: chave de parceiro por variável, JSON sem `Content-Type`, atraso sorteado do gateway, lint no gate, dependências travadas e sub-rede opcional. Os relatórios atestam os commits avaliados; o comportamento atual da `main` é coberto por `node run.mjs gates` e `node fluxo.mjs`.

## Reproduzir as evidências
Os gates usam uma base temporária. Para repetir os passos funcionais 1 a 16 com tempos reais, suba o ambiente e execute `node fluxo.mjs` com Node 22 ou superior. O roteiro leva cerca de dois minutos e cria contas, eventos e vendas de teste no volume ativo. Use um projeto Compose separado para evitar misturar a demonstração com esses dados.

```sh
export COMPOSE_PROJECT_NAME=catraca-avaliacao PORT=18418   # SUBNET só se o Docker não tiver faixa livre
node run.mjs up
node fluxo.mjs
node run.mjs gates
node run.mjs down
```
