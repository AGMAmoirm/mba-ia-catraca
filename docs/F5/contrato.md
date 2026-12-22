# Contrato de F5 · Portaria

> Revisão de 21/12/2026. Os itens T1 a T3 e o escopo são os mesmos avaliados em [avaliacao-01.md](avaliacao-01.md) (commit de ensaio `67ff15f`, com o mesmo conteúdo do merge `716fe37`). Esta revisão só explicita, para cada item, o comando e o resultado esperado. Os comandos foram conferidos contra a stack local em 21/12/2026.

## Pré-requisitos

- `node run.mjs up` e, no mesmo terminal, `. docs/contrato.sh`; `entrar a; entrar b; entrar p`.
- F5 consome F4: as vendas pela API entram no painel, no check-in e no cancelamento. Por isso o contrato roda com F4 integrada (na `main`).
- Cenário, nesta ordem:

```sh
N="Portaria $$"; U=$(criar a "$N" 5 100); E=${U##*/}; st a -d action=publish "$U"
conta c5; st c5 -d cardNumber=4000000000000001 $WEB/comprar/$E          # vitrine, R$ 100,00
C1=$(pg c5 $WEB/ingressos | sed -n 's/.*<code>\([^<]*\)<.*/\1/p' | head -1)
editar a "$U" "$N" 5 150                                                 # novo preço: R$ 150,00
R2=$(comprar $E 4000000000000001); T2=$(echo "$R2" | campo ticketId)    # API, aprova rápido
R3=$(comprar $E 4000000000000003); T3=$(echo "$R3" | campo ticketId); C3=$(echo "$R3" | campo code)  # API, lento
UB=$(criar b "Outro $$" 1 20); st b -d action=publish "$UB"; CB=$(comprar ${UB##*/} 4000000000000001 | campo code)
sleep 6
```

## Itens

### T1 · F5.1 · F2→F5 · R04 · R10 · R13 — check-in na gestão exclusiva, mensagens e ordem

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T1.1 | `checkin a "$U" $C1` | `Entrada liberada` |
| T1.2 | `checkin a "$U" $C1` | `Ingresso já utilizado` |
| T1.3 | `checkin a "$U" $C3` | `Ingresso não confirmado` (pendente, vendido pela API) |
| T1.4 | `checkin a "$U" ZZZZZZZZ` e `checkin a "$U" $CB` | `Ingresso inválido para este evento` nas duas (inexistente e de outro evento) |
| T1.5 | `st b "$U"`, `st b -d code=$C1 "$U/entrada"`, `st p "$U"`, `st p -d code=$C1 "$U/entrada"`, `st anon "$U"`, `pg b "$U" \| grep -c "$N"` | `404`, `404`, `403`, `403`, `403`, `0` (R13) |
| T1.6 | Depois de T3.1: `pg a "$U" \| grep -c 'Evento cancelado'` e `pg a "$U" \| grep -c 'name="code"'` | `1` e `0`: a mensagem substitui o campo, como R10 permite |
| T1.7 | `node run.mjs gates` | `test_panel (test_panel.Panel.test_panel) ... ok` (ordem de R10, inclusive `Evento cancelado`) |

### T2 · F5.2 · F3→F5 · R03 · R05 · R12 — painel com os dois canais e preço histórico

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T2.1 | `painel a "$U"` (antes do check-in) | `Confirmados=2 Pendentes=1 Check-ins=0 Vagas disponíveis=2 Receita=R$ 250,00 Estornados=0` (R$ 100,00 da vitrine + R$ 150,00 da API) |
| T2.2 | `painel a "$U"` (depois de T1.1–T1.4) | `Confirmados=2 Pendentes=1 Check-ins=1 Vagas disponíveis=2 Receita=R$ 250,00 Estornados=0` |
| T2.3 | `painel a "$U"` (depois de T3.1) | `Confirmados=0 Pendentes=0 Check-ins=0 Vagas disponíveis=0 Receita=R$ 0,00 Estornados=2`: estorno não conta como receita |

### T3 · F5.3 · R11 — cancelamento irreversível e resposta tardia do gateway

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T3.1 | Antes de 30 s da compra de `$T3`: `st b -X POST "$U/cancelar"` e `st a -X POST "$U/cancelar"` | `404` (B não cancela) e `302` |
| T3.2 | Logo em seguida: `ingresso $T2 \| campo status`, `ingresso $T3 \| campo status`, `pg c5 $WEB/ingressos \| grep -o '<strong>[^<]*' \| head -1` | `refunded`, `cancelled`, `<strong>estornado` (bem antes de 10 s) |
| T3.3 | `pg anon $WEB/ \| grep -c "$N"` e `evento $E \| grep -c .` | `0` e `0`: fora da vitrine e da API |
| T3.4 | `comprar $E 4000000000000001` | `{"error":"event_not_available"} 404` |
| T3.5 | `editar a "$U" "$N" 5 150`, `st a -d action=publish "$U"`, `st a -X POST "$U/cancelar"` e `pg a "$U" \| grep -c 'Salvar alterações'` | `409`, `409`, `409` e `0`: não edita, não republica e não mostra formulário de edição |
| T3.6 | `sleep 36; ingresso $T2 \| campo status; ingresso $T3 \| campo status` (mais de 40 s após a compra de `$T3`) | `refunded` e `cancelled`: a resposta tardia do gateway não muda o status |

## Mapeamento

| Critério do PRD | Itens |
| --- | --- |
| F5.1 · cross-feature F2→F5 (a gestão exclusiva de F2 hospeda o check-in), R04, R10, R13 | T1.1–T1.7 |
| F5.2 · cross-feature F3→F5 (ingressos e preços pagos de F3, dos dois canais, alimentam o painel), R03, R05, R12 | T2.1–T2.3 |
| F5.3 · R11 (estorno dos confirmados e cancelamento dos pendentes em até 10 s, sem reversão) | T3.1–T3.6 |
| Integração F4→F5 (vendas da API contam no painel, no check-in e no cancelamento) | T2.1, T1.3, T3.2 |
