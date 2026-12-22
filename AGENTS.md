# Catraca
Use Docker Compose v2 e Node LTS. Na raiz execute `node run.mjs up`, `node run.mjs gates` (ruff + unittest) e `node run.mjs down`. O fluxo integrado do avaliador roda com `node fluxo.mjs` contra a stack no ar.

## Regras
- Preserve o contrato HTTP da API de parceiros (rotas, campos, status e ordem dos erros).
- Nunca grave cartões. Serialize as escritas de capacidade (`BEGIN IMMEDIATE` antes de ler as vagas).
- Restrinja a gestão ao dono do evento (404 para outro organizador, 403 para participante e visitante).
- Não use chave real de pagamento: o gateway é simulado (`gateway.py`). A chave de parceiro vem de `PARTNER_API_KEY` (padrão `parceiro-local-08`).
- Teste cada etapa em Linux no Docker; nada além de Node e Docker no host.
- Cada avaliação cabe a outro agente com contexto vazio. Crie um relatório novo por tentativa (`avaliacao-02.md`, ...), sem modificar os anteriores, e atualize `estado.json`.

## Mapa dos artefatos
- `PRD.md`: features, provê e consome, grafo, waves, critérios e fora de escopo.
- `docs/F*/`: `spec.md`, `plano.md`, `contrato.md` (comando e resultado esperado por item) e `avaliacao-NN.md`.
- `docs/contrato.sh`: funções usadas pelos contratos (`. docs/contrato.sh`).
- `estado.json`: status e relatório mais recente de cada feature.
- Consulte `PRD.md` e `estado.json` antes de iniciar uma wave. Na wave 4, trabalhe em branches e worktrees separadas.
