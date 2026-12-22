# F3 · Bilheteria — spec

Critérios do PRD: **F3.1** (F1→F3, R09), **F3.2** (F2→F3, R02, R03, R05, R06, R07) e **F3.3** (R08). Provê a reserva atômica (`reserve`) e a liquidação assíncrona do gateway simulado. Consome a sessão de participante (F1) e os eventos publicados (F2).

> Revisão de 21/12/2026: detalhamento derivado do código da `main`. Mudança em relação à versão original: o atraso do gateway passou de valores fixos (3 s e 32 s) para um sorteio dentro da faixa do brief.

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Lotação sob concorrência (R07) | `reserve()` abre `BEGIN IMMEDIATE` **antes** de ler `availableSeats` na view `agenda`, e insere o ingresso na mesma transação. No SQLite, `IMMEDIATE` toma o bloqueio de escrita do banco inteiro: a próxima reserva só lê a ocupação depois do commit da anterior. Espera máxima pelo bloqueio: 15 s (`timeout` da conexão) | Conferir e gravar sem bloqueio deixa duas reservas lerem a mesma vaga. Custo: escritas serializadas, inclusive de eventos distintos, aceitável no volume do MVP |
| Ocupação (R05) | Vagas ocupadas = ingressos `pending` + `confirmed`, calculadas na view (não há contador separado) | Uma única fonte de verdade; recusa e cancelamento liberam a vaga só mudando o status |
| Compra assíncrona (R06) | A reserva grava `status='pending'`, `decision` (resultado do gateway) e `due` (instante da resposta) e responde na hora: 302 para `/ingressos` na vitrine, 202 na API (F4) | A compra não espera o gateway |
| Gateway simulado | `gateway.simulate(card)` decide pelo final do cartão: 0001 e 0003 aprovam, os demais recusam; atraso sorteado em [2,0; 4,5] s, ou [30,5; 39,5] s para 0003 e 0004. O número do cartão não é gravado | Cumpre as faixas do brief com folga para o ciclo do liquidante |
| Liquidação (R08) | Container `gateway` roda `gateway.py`: a cada 150 ms, `UPDATE tickets SET status=decision WHERE status='pending' AND due<=agora AND evento publicado` | Processo separado; a fila sobrevive a reinicializações (está no banco). O filtro por evento publicado impede que uma resposta tardia mude ingresso de evento cancelado (R11, F5) |
| Preço histórico (R03) | `paid` recebe o `priceCents` vigente no momento da reserva | O painel (F5) soma `paid`, não o preço atual |
| Código (R09) | `secrets.token_hex(6).upper()` (12 caracteres), coluna `code TEXT UNIQUE` | Único garantido pelo banco |
| Cartão | Exatamente 16 dígitos (`[0-9]{16}`); fora disso, 422 antes de abrir a transação | Brief |

## Máquina de estados do ingresso

```text
pending ──(gateway aprova, evento publicado)──> confirmed ──(evento cancelado, F5)──> refunded
pending ──(gateway recusa, evento publicado)──> declined
pending ──(evento cancelado, F5)──────────────> cancelled
```

`checkedIn` é um campo à parte (F5), não um status.

## Modelo de dados

```sql
tickets(id TEXT PRIMARY KEY, eventId TEXT REFERENCES events(id), buyer TEXT,
        account TEXT REFERENCES users(email),           -- NULL nas compras pela API
        code TEXT UNIQUE, status TEXT DEFAULT 'pending', paid INTEGER,
        checkedIn INTEGER DEFAULT 0, due REAL, decision TEXT)
INDEX sales ON tickets(eventId, status)
```

## Rotas e erros

| Rota | Quem | Resposta |
| --- | --- | --- |
| `POST /comprar/<id>` | buyer | 302 para `/ingressos`; 422 "Use 16 dígitos."; 404 "Evento indisponível" (rascunho, cancelado ou inexistente); 409 "Ingressos esgotados" |
| `GET /ingressos` | buyer | "Meus ingressos": rótulo do status, nome do evento, valor pago e código, só da própria conta |
| `POST /gestao/<id>` (F2) | dono | lotação menor que `occupied` responde 422 "Lotação menor que as vagas ocupadas." |

`reserve(id, email, card, account)` devolve `(ticket, None)` ou `(None, erro)`, com erro em `invalid_request`, `event_not_available` ou `sold_out`. A vitrine e a API (F4) traduzem o mesmo erro.

## Testes

- `test_app.Tests.test_F3`: cartão inválido, pendente, esgotado, recusa que libera a vaga, confirmação, aumento e redução de lotação.
- `test_partner.Partner.test_burst`: duas rajadas de 30 reservas simultâneas em eventos de 5 vagas resultam em `[202]*5 + [409]*25`.
- `test_partner.Gateway.test_delays_within_brief`: decisão e faixa de atraso para cada final, com `random.Random(8)`.
- A liquidação é testada chamando `settle(db, 10**10)`, sem esperar o relógio.
