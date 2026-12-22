# Contrato de F2 · Agenda

> Revisão de 21/12/2026. Os itens T1 e T2 e o escopo são os mesmos avaliados em [avaliacao-01.md](avaliacao-01.md) (commit `369830a`). Esta revisão só explicita, para cada item, o comando e o resultado esperado. Os comandos foram conferidos contra a stack local em 21/12/2026.

## Pré-requisitos

- `node run.mjs up` e, no mesmo terminal, `. docs/contrato.sh`.
- Sessões da seed: `entrar a; entrar b; entrar p`.
- Rascunho de referência, criado por A: `N="Agenda $$"; URL=$(criar a "$N" 2 100); ID=${URL##*/}`. `URL` é a página de gestão (`$WEB/gestao/<id>`, R04).

## Itens

### T1 · F2.1 · F1→F2 · R04 · R13 — só o dono acessa a lista privada e a URL de gestão

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T1.1 | `pg a $WEB/gestao \| grep -c "$N"` e `pg b $WEB/gestao \| grep -c "$N"` | `1` para A e `0` para B |
| T1.2 | `for u in a b p anon; do echo "$u $(st $u "$URL")"; done` | `a 200`, `b 404`, `p 403`, `anon 403` |
| T1.3 | `for u in b p anon; do pg $u "$URL" \| grep -c "$N"; done` | `0` nas três: nenhum dado do evento aparece |
| T1.4 | `editar b "$URL" Invasao 2 100` | `404`: B não edita evento de A |
| T1.5 | `node run.mjs gates` | `test_F2 (test_app.Tests.test_F2) ... ok` |

### T2 · F2.2 · R01 · R02 — rascunho válido, data futura, publicação e vitrine

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T2.1 | `st a -d name=X -d startsAt=2020-01-01T20:00 -d venue=T -d capacity=2 -d price=100 $WEB/gestao` | `422` (data no passado na criação) |
| T2.2 | `st a -d "name=$N" -d startsAt=2020-01-01T20:00 -d venue=Teatro -d capacity=2 -d price=100 "$URL"` | `422` (data no passado na edição) |
| T2.3 | `st a -d name=X -d startsAt=$DATA -d venue=T -d capacity=0 -d price=100 $WEB/gestao`, repetido com `capacity=1.5`, com `price=0` e com `name=` | `422` nos quatro |
| T2.4 | `editar a "$URL" "$N" 0 100` e `editar a "$URL" "$N" 2 0` | `422` e `422` |
| T2.5 | `pg anon $WEB/ \| grep -c "$N"` e `evento $ID \| grep -c .` | `0` e `0`: rascunho fora da vitrine e da API |
| T2.6 | `st a -d action=publish "$URL"` | `302` |
| T2.7 | `pg anon $WEB/ \| grep -c "$N"` e `evento $ID` | `1` e `{"availableSeats":2,"id":"<ID>","name":"<N>","priceCents":10000,"startsAt":"<DATA>:00-03:00"}` |

## Mapeamento

| Critério do PRD | Itens |
| --- | --- |
| F2.1 · cross-feature F1→F2 (sessões de F1 decidem o acesso à gestão), R04, R13 | T1.1–T1.5 |
| F2.2 · R01 (campos, data futura ao criar e editar), R02 (rascunho fora, publicado dentro) | T2.1–T2.7 |
