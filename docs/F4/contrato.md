# Contrato de F4 · Parceiros

> Revisão de 21/12/2026. Os itens T1 a T3 e o escopo são os mesmos avaliados em [avaliacao-01.md](avaliacao-01.md) (commit `c01b8f5`). Esta revisão só explicita, para cada item, o comando e o resultado esperado. Os comandos foram conferidos contra a stack local em 21/12/2026.

## Pré-requisitos

- `node run.mjs up` e, no mesmo terminal, `. docs/contrato.sh` (`API=$WEB`, `KEY=parceiro-local-08` ou o valor de `PARTNER_API_KEY`); `entrar a`.
- Rascunho de lotação 5 e R$ 100,00: `U=$(criar a "Parceiro $$" 5 100); E=${U##*/}`.

## Itens

### T1 · F4.1 · F2→F4 · R02 · R05 — listagem só de publicados, com o formato fixo

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T1.1 | `evento $E \| grep -c .` | `0`: rascunho fora da listagem |
| T1.2 | `st a -d action=publish "$U"` e `evento $E` | `302` e `{"availableSeats":5,"id":"<E>","name":"Parceiro …","priceCents":10000,"startsAt":"AAAA-MM-DDT20:00:00-03:00"}`: exatamente os cinco campos, `startsAt` com fuso |
| T1.3 | Depois de T2.1 e T2.3: `evento $E \| campo availableSeats` | `3`: as reservas dos dois canais descontam vagas (R05) |

### T2 · F4.2 · F3→F4 · R06 · R07 · R09 — compra 202, consulta de qualquer canal e rajadas

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T2.1 | `R=$(comprar $E 4000000000000001 t1@example.com); echo "$R"; T=$(echo "$R" \| campo ticketId)` | `{"code":"…","status":"pending","ticketId":"…"} 202` |
| T2.2 | `ingresso $T` | `{"checkedIn":false,"code":"…","eventId":"<E>","status":"pending","ticketId":"<T>"} 200` (segundos depois, `confirmed`) |
| T2.3 | `conta web4; st web4 -d cardNumber=4000000000000001 $WEB/comprar/$E` | `302`: compra pela vitrine no mesmo evento |
| T2.4 | `docker compose exec -T web python -c "import sqlite3;print(sqlite3.connect('file:/data/catraca.db?mode=ro',uri=True).execute('SELECT id FROM tickets WHERE account IS NOT NULL ORDER BY rowid DESC LIMIT 1').fetchone()[0])"` e `ingresso <id impresso>` | `200` com o formato de T2.2: a API consulta ingressos da vitrine (a tela só mostra o código, por isso o id vem do banco em modo leitura) |
| T2.5 | Duas vezes, cada uma num evento novo: `U2=$(criar a "Rajada $$ $RANDOM" 5 10); E2=${U2##*/}; st a -d action=publish "$U2"` e a rajada abaixo | `5 202` e `25 409` nas duas rodadas (R07) |
| T2.6 | `node run.mjs gates` | `test_burst (test_partner.Partner.test_burst) ... ok` (duas rajadas de 30 em eventos de 5 vagas) |

```sh
seq 30 | xargs -P 30 -I{} curl -s -o /dev/null -w "%{http_code}\n" \
  -X POST "$API/api/partner/events/$E2/purchases" \
  -H "X-Api-Key: $KEY" -H "Content-Type: application/json" \
  -d '{"buyerEmail":"carga{}@example.com","cardNumber":"4000000000000001"}' | sort | uniq -c
```

### T3 · F4.3 — autenticação e ordem dos erros

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T3.1 | Sem cabeçalho: `http "$API/api/partner/events"`, `http -X POST "$API/api/partner/events/$E/purchases"` e `http "$API/api/partner/tickets/$T"` | `{"error":"unauthorized"} 401` nas três |
| T3.2 | As mesmas três com `-H 'X-Api-Key: errada'` | `{"error":"unauthorized"} 401` nas três |
| T3.3 | `comprar $E 123` e `comprar $E 4000000000000001 nao-e-email` | `{"error":"invalid_request"} 422` nas duas |
| T3.4 | `comprar inexistente 123` | `{"error":"invalid_request"} 422`: o corpo é verificado antes do evento |
| T3.5 | `comprar inexistente 4000000000000001` e, com `D=$(criar a "Rasc $$" 1 10)`, `comprar ${D##*/} 4000000000000001` | `{"error":"event_not_available"} 404` nas duas (o caso do evento cancelado está em [F5](../F5/contrato.md), T3.4) |
| T3.6 | `comprar $E2 4000000000000001` (evento da última rajada) | `{"error":"sold_out"} 409` |
| T3.7 | `ingresso inexistente` | `{"error":"ticket_not_found"} 404` |
| T3.8 | Sem `Content-Type`: `http -H "X-Api-Key: $KEY" -d '{"buyerEmail":"x@example.com","cardNumber":"4000000000000001"}' "$API/api/partner/events/$E/purchases"` | `202` com `pending`: o corpo é lido como JSON mesmo sem o cabeçalho |
| T3.9 | `node run.mjs gates` | `test_errors … ok` e `test_json_without_content_type … ok` |

## Mapeamento

| Critério do PRD | Itens |
| --- | --- |
| F4.1 · cross-feature F2→F4 (a publicação de F2 decide a listagem), R02, R05 | T1.1–T1.3 |
| F4.2 · cross-feature F3→F4 (a API usa a mesma reserva atômica de F3 e consulta ingressos da vitrine), R06, R07, R09 | T2.1–T2.6 |
| F4.3 (contrato fixo: 401, 422, 404, 409 e ordem dos erros) | T3.1–T3.9 |
