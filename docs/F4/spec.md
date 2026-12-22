# F4 · Parceiros — spec

Critérios do PRD: **F4.1** (F2→F4, R02, R05), **F4.2** (F3→F4, R06, R07, R09) e **F4.3** (contrato fixo). Provê a API externa. Consome a listagem de publicados (F2) e a reserva e os ingressos (F3).

> Revisão de 21/12/2026: detalhamento derivado do código da `main`. Mudanças em relação à versão original: a chave vem de `PARTNER_API_KEY` (padrão `parceiro-local-08`) e o corpo da compra é lido como JSON mesmo sem `Content-Type`.

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Organização | Blueprint `partner` com prefixo `/api/partner` | Isola o contrato fixo da interface HTML |
| Autenticação | `before_request` do blueprint compara `X-Api-Key` com `PARTNER_API_KEY` usando `secrets.compare_digest`; ausente ou diferente → 401 `{"error":"unauthorized"}` antes de qualquer validação | Brief: a chave é verificada primeiro, nas três rotas |
| Reuso | A compra chama o mesmo `reserve()` de F3, com `account=NULL` | Lotação, painel, check-in e cancelamento tratam os dois canais igual |
| Ordem dos erros | 422 `invalid_request` (corpo não é objeto, e-mail inválido ou cartão sem 16 dígitos) → 404 `event_not_available` (inexistente, rascunho ou cancelado) → 409 `sold_out` | Ordem fixada pelo brief; o 422 é decidido antes de abrir a transação |
| Corpo | `request.get_json(force=True, silent=True)` | Corpo JSON sem `Content-Type` não vira 422 por engano; corpo que não é JSON continua 422 |
| Formato | `GET /events`: `id`, `name`, `startsAt` (ISO com `-03:00`), `priceCents`, `availableSeats` (view `agenda`). `GET /tickets/{id}`: `ticketId`, `code`, `eventId`, `status`, `checkedIn` (booleano) | Contrato fixo do brief |
| Chave padrão | `parceiro-local-08`, documentada no README; o compose repassa `PARTNER_API_KEY` se definida | Modo padrão sem configuração; troca sem mudar código |

## Rotas

| Rota | Sucesso | Erros |
| --- | --- | --- |
| `GET /api/partner/events` | 200, lista de publicados e não cancelados | 401 |
| `POST /api/partner/events/{id}/purchases` | 202 `{"ticketId","code","status":"pending"}` | 401, 422, 404, 409 |
| `GET /api/partner/tickets/{id}` | 200, ingresso de qualquer canal | 401, 404 `ticket_not_found` |

## Testes

`test_partner.Partner`: `test_burst` (duas rajadas de 30 em 5 vagas), `test_errors` (401 nas três rotas sem chave e com chave errada; 422 para `None`, lista, objeto vazio, cartão `123` e e-mail inválido; 404 de evento e de ingresso) e `test_json_without_content_type`.
