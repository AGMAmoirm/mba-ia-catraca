# F2 · Agenda — spec

Critérios do PRD: **F2.1** (F1→F2, R04, R13) e **F2.2** (R01, R02). Provê o catálogo (vitrine e base da listagem da API) e a página de gestão por evento. Consome a sessão e o perfil de F1.

> Revisão de 21/12/2026: detalhamento derivado do código da `main`. As decisões são as mesmas da versão original.

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Identificador | `secrets.token_hex(12)` (string de 24 caracteres) | Não enumerável; IDs da API são strings |
| Dinheiro | Centavos inteiros (`priceCents`); o formulário aceita `100`, `100,00` ou `100.5`, validado por regex e convertido com `Decimal` | Sem erro de ponto flutuante na receita |
| Datas | `datetime-local` interpretado como horário de Brasília e gravado em ISO com `-03:00`; precisa ser maior que agora, na criação e na edição | R01; o brief deixa o fuso livre |
| Validação | `fields()`: nome e local não vazios, lotação inteira entre 1 e 2147483647, preço > 0; qualquer violação responde 422 | R01, também protegida por `CHECK` no schema |
| Dono | Toda consulta da gestão filtra `owner = usuário da sessão`; evento de outro dono responde 404 (não revela existência) | R13 |
| Estados | `draft` → `published` → `cancelled` (o cancelamento é de F5). Vitrine e API leem a view `agenda` com `state='published'` | R02 |
| Página de gestão | `/gestao/<id>` é a URL própria do evento (R04): edição, publicação e, depois, painel, check-in e cancelamento (F5) | Um endereço por evento |

## Modelo de dados

```sql
events(id TEXT PRIMARY KEY, owner TEXT REFERENCES users(email), name TEXT, startsAt TEXT, venue TEXT,
       capacity INTEGER CHECK(capacity>0), priceCents INTEGER CHECK(priceCents>0), state TEXT DEFAULT 'draft')
VIEW agenda: events.* + occupied (pendentes + confirmados) + availableSeats (0 se cancelado)
```

## Rotas

| Rota | Quem | Resposta |
| --- | --- | --- |
| `GET /` | todos | vitrine com os eventos publicados (`agenda`) |
| `GET /gestao` | org | lista só os eventos do próprio organizador; 403 para os outros perfis |
| `POST /gestao` | org | cria rascunho, 302 para `/gestao/<id>`; 422 com campo inválido ou data passada |
| `GET /gestao/<id>` | dono | página de gestão; 404 para outro organizador; 403 para participante e visitante |
| `POST /gestao/<id>` | dono | edita (mesmas validações e lotação ≥ ocupadas, R03) ou publica (`action=publish`); 409 se cancelado |

## Testes

`test_app.Tests.test_F2`: data passada, lotação decimal, preço zero e local vazio na criação e na edição (422), rascunho fora da vitrine, publicação, e lista/URL/edição bloqueadas para visitante, p e b.
