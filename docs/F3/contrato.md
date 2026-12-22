# Contrato de F3 · Bilheteria

> Revisão de 21/12/2026. Os itens T1 a T3 e o escopo são os mesmos avaliados em [avaliacao-01.md](avaliacao-01.md) (commit `463e188`). Esta revisão só explicita, para cada item, o comando e o resultado esperado. Os comandos foram conferidos contra a stack local em 21/12/2026. O gateway sorteia o atraso dentro da faixa do brief (rápido entre 2,0 e 4,5 s; lento entre 30,5 e 39,5 s), por isso as esperas abaixo têm folga.

## Pré-requisitos

- `node run.mjs up` e, no mesmo terminal, `. docs/contrato.sh`; `entrar a`.
- Participantes novos: `conta comprador; conta outro`.
- Evento publicado de lotação 2: `N="Bilheteria $$"; U=$(criar a "$N" 2 10); E=${U##*/}; st a -d action=publish "$U"`.
- Rascunho: `D=$(criar a "Rascunho $$" 1 10); D=${D##*/}`.

## Itens

### T1 · F3.1 · F1→F3 · R09 — "Meus ingressos" mostra evento, status e código só ao comprador

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T1.1 | `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -b "$JAR/comprador" -d cardNumber=4000000000000001 $WEB/comprar/$E` | `302 …/ingressos`: a compra responde sem esperar o gateway (R06) |
| T1.2 | `pg comprador $WEB/ingressos \| grep -A2 '<strong>'` | Um card com `<strong>pendente</strong>`, `<h2>` com o nome do evento e `Código <code>XXXXXXXXXXXX</code>` |
| T1.3 | `sleep 5; pg comprador $WEB/ingressos \| grep -o '<strong>[^<]*</strong>'` | `<strong>confirmado</strong>` (final 0001, até 5 s) |
| T1.4 | `pg outro $WEB/ingressos \| grep -c '<code>'`, `st a $WEB/ingressos`, `st anon $WEB/ingressos` | `0`, `403`, `403`: cada participante só vê os próprios ingressos |
| T1.5 | `grep -n 'code TEXT UNIQUE' schema.sql` | Linha do schema com `code TEXT UNIQUE` (código único garantido pelo banco) |

### T2 · F3.2 · F2→F3 · R02 · R03 · R05 · R06 · R07 — reserva em publicado, esgotamento e lotação

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T2.1 | `st comprador -d cardNumber=4000000000000001 $WEB/comprar/$D` | `404`: rascunho não vende (R02) |
| T2.2 | `comprar $E 4000000000000003` (segunda vaga, pagamento lento) e `evento $E \| campo availableSeats` | `{"code":"…","status":"pending","ticketId":"…"} 202` e `0`: pendente ocupa vaga (R05, R06) |
| T2.3 | `st comprador -d cardNumber=4000000000000001 $WEB/comprar/$E` | `409` |
| T2.4 | `curl -s -b "$JAR/comprador" -d cardNumber=4000000000000001 $WEB/comprar/$E \| grep -o 'role="alert">[^<]*'` e `pg comprador $WEB/ \| grep -c 'Ingressos esgotados'` | `role="alert">Ingressos esgotados` e pelo menos `1` (a vitrine troca o botão pela mensagem, R07) |
| T2.5 | `editar a "$U" "$N" 1 10` | `422`: lotação menor que as 2 vagas ocupadas (R03) |
| T2.6 | `editar a "$U" "$N" 3 10` e `evento $E \| campo availableSeats` | `302` e `1`: aumento aceito |
| T2.7 | `node run.mjs gates` | `test_F3 (test_app.Tests.test_F3) ... ok` e `test_burst (test_partner.Partner.test_burst) ... ok` (30 reservas simultâneas, 5 vagas) |

### T3 · F3.3 · R08 — cartão de 16 dígitos e decisões do gateway simulado

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T3.1 | `st comprador -d cardNumber=123 $WEB/comprar/$E` e `st comprador -d cardNumber=400000000000001 $WEB/comprar/$E` | `422` e `422`: nenhum ingresso criado |
| T3.2 | `st comprador -d cardNumber=4000000000000002 $WEB/comprar/$E`, `sleep 6` e `pg comprador $WEB/ingressos \| grep -o '<strong>[^<]*</strong>' \| head -1` | `302` e `<strong>recusado</strong>`; `evento $E \| campo availableSeats` volta a crescer (vaga liberada) |
| T3.3 | `editar a "$U" "$N" 5 10`; `T3=$(comprar $E 4000000000000003 \| campo ticketId)`; `T4=$(comprar $E 4000000000000004 \| campo ticketId)`; `echo $T3 $T4` | `302` e dois ids (as duas compras responderam `202` com `pending`) |
| T3.4 | `sleep 20; ingresso $T3 \| campo status; ingresso $T4 \| campo status` | `pending` e `pending` (lentos não respondem antes de 30 s) |
| T3.5 | `sleep 21; ingresso $T3 \| campo status; ingresso $T4 \| campo status` | `confirmed` e `declined` (respondem entre 30 e 40 s); a vaga do 0004 é liberada |
| T3.6 | `node run.mjs gates` | `test_delays_within_brief (test_partner.Gateway.test_delays_within_brief) ... ok` (finais 0001, 0002, 0003, 0004 e outros, decisão e faixa de atraso) |

## Mapeamento

| Critério do PRD | Itens |
| --- | --- |
| F3.1 · cross-feature F1→F3 (a sessão do participante de F1 define "Meus ingressos"), R09 | T1.1–T1.5 |
| F3.2 · cross-feature F2→F3 (só evento publicado de F2 vende; lotação editada em F2 respeita a ocupação de F3), R02, R03, R05, R06, R07 | T2.1–T2.7 |
| F3.3 · R08 (aprovação confirma, recusa libera vaga; cartão de 16 dígitos; finais lentos) | T3.1–T3.6 |
