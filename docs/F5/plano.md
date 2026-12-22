# F5 · Portaria — plano

> Revisão de 21/12/2026: etapas, arquivos e critério de pronto descritos a partir dos commits `7d3e061` e `94fac07` (branch `feat/portaria`, PR #2) e da `main`.

| Etapa | Arquivos | Verificação | Pronto quando |
| --- | --- | --- | --- |
| 1. Painel agregado | `event_page()` (GET) em `app.py`, `templates/panel.html` | Contrato T2.1–T2.2 | Seis números batem com os ingressos dos dois canais |
| 2. Check-in | `checkin()`, flash na página | Contrato T1.1–T1.5 | As cinco mensagens, na ordem de R10 |
| 3. Cancelamento e bloqueios | `cancel()`, 409 em `event_page()` (POST), `templates/event.html` | Contrato T3.1–T3.5, T1.6, T2.3 | Estorno e cancelamento na mesma transação; sem edição nem republicação |
| 4. Resposta tardia | filtro `state='published'` em `gateway.settle` (F3) | Contrato T3.6 | Status preservado depois de 40 s |
| 5. Testes | `test_panel.py` | `node run.mjs gates` | `test_panel ... ok` |
| 6. Integração | PR #2 para a `main`, em paralelo com F4 (PR #1) | `node run.mjs gates` e `node fluxo.mjs` na `main` | Gates e fluxo passam após os dois merges |

Critério de pronto da feature: todos os itens do [contrato](contrato.md) aprovados por avaliador separado e `estado.json` atualizado. Como o painel e o cancelamento dependem das vendas pela API, a avaliação de F5 precisa de F4 presente (ver README, "Como o processo foi conduzido").
