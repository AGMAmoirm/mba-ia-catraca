# F5 · Portaria — spec

Critérios do PRD: **F5.1** (F2→F5, R04, R10, R13), **F5.2** (F3→F5, R03, R05, R12) e **F5.3** (R11). Provê painel, check-in e cancelamento na página de gestão. Consome a gestão exclusiva (F2) e os ingressos dos dois canais (F3 e F4).

> Revisão de 21/12/2026: detalhamento derivado do código da `main`. As decisões são as mesmas da versão original.

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Check-in (R10) | `POST /gestao/<id>/entrada`, só para o dono, em `BEGIN IMMEDIATE`. A primeira condição verdadeira define a mensagem: código inexistente ou de outro evento (a busca filtra `eventId`) → `Ingresso inválido para este evento`; evento cancelado → `Evento cancelado`; status ≠ `confirmed` → `Ingresso não confirmado`; `checkedIn=1` → `Ingresso já utilizado`; senão grava `checkedIn=1` → `Entrada liberada`. A mensagem volta por `flash` na página de gestão | Ordem exata do brief; a transação impede dois check-ins simultâneos do mesmo código |
| Evento cancelado | A página troca o campo de check-in pela mensagem `Evento cancelado` | Permitido por R10 |
| Cancelamento (R11) | `POST /gestao/<id>/cancelar`, só para evento `published` (senão 409), numa única transação: `events.state='cancelled'` e `UPDATE tickets SET status = CASE pending → cancelled, confirmed → refunded` | Estorno imediato, bem dentro dos 10 s; tudo ou nada |
| Resposta tardia | O liquidante de F3 só altera ingressos `pending` de eventos `published`; depois do cancelamento não há pendente nem evento publicado | Nenhuma resposta tardia muda o status |
| Irreversível | Edição e publicação de evento cancelado respondem 409; a página esconde o formulário; a view `agenda` zera `availableSeats` e vitrine/API filtram `published` | R11 |
| Painel (R12) | Uma consulta agregada por evento: confirmados (com check-in incluso), pendentes, check-ins (`confirmed AND checkedIn`), receita `sum(paid)` dos confirmados, estornados; vagas pela view `agenda` | Números saem do estado dos ingressos; receita usa o preço pago (R03) e ignora estornos |
| Acesso (R13) | Tudo passa por `owned(id)`: outro organizador 404, participante e visitante 403 | Página de gestão exclusiva |

## Rotas

| Rota | Quem | Resposta |
| --- | --- | --- |
| `GET /gestao/<id>` | dono | painel, check-in e cancelamento (publicado) ou aviso "Evento cancelado" |
| `POST /gestao/<id>/entrada` | dono | 302 para a página, com a mensagem de R10 |
| `POST /gestao/<id>/cancelar` | dono | 302; 409 se não estiver publicado |
| `POST /gestao/<id>` (F2) | dono | 409 se cancelado |

## Testes

`test_panel.Panel.test_panel`: vitrine a R$ 100,00 e API a R$ 150,00 após mudança de preço; as cinco mensagens de R10; painel com receita R$ 250,00, 1 check-in, 1 pendente, 2 vagas, 2 confirmados, 0 estornados; cancelamento com `refunded`/`cancelled` mesmo depois de `settle`; 409 na edição e na republicação.
