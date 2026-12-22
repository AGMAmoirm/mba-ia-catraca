# F3 · Bilheteria — plano

> Revisão de 21/12/2026: etapas, arquivos e critério de pronto descritos a partir do commit `463e188` e da `main`.

| Etapa | Arquivos | Verificação | Pronto quando |
| --- | --- | --- | --- |
| 1. Tabela `tickets`, índice e coluna `occupied` na view | `schema.sql` | Subir com volume existente | `availableSeats` desconta pendentes e confirmados |
| 2. Reserva atômica | `reserve()` e `transaction()` em `app.py` | `test_burst`; contrato de F4 T2.5 | 5×202 e 25×409 em duas rodadas |
| 3. Compra pela vitrine e "Meus ingressos" | `purchase()`, `tickets()`; `templates/buy.html`, `templates/tickets.html` | Contrato T1.1–T1.4, T2.1–T2.4 | Pendente aparece na hora; esgotado mostra "Ingressos esgotados" |
| 4. Gateway simulado e liquidante | `gateway.py` (`simulate`, `settle`), serviço `gateway` no `compose.yaml` | Contrato T3.1–T3.5; `test_delays_within_brief` | Rápidos em até 5 s, lentos entre 30 e 40 s; recusa libera vaga |
| 5. Lotação mínima na edição | `fields(occupied)` em `app.py` | Contrato T2.5–T2.6 | 422 abaixo da ocupação; aumento aceito |
| 6. Testes | `test_app.py` (`test_F3`), `test_partner.py` | `node run.mjs gates` | Todos `ok` |

Critério de pronto da feature: todos os itens do [contrato](contrato.md) aprovados por avaliador separado e `estado.json` atualizado. Esta feature é a base da wave 4: as worktrees de F4 e F5 partiram do commit dela.
