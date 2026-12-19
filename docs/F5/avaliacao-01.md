# F5 — Avaliação independente 01

**Aprovada em 19/12/2026** por agente independente no Codex, modelo GPT-6.

- Commit avaliado em `catraca-integracao` — `67ff15fbe5830b2b14ba54ee7279c3a155deb3ab`
- Primeiro pai — `c01b8f556a946147f75443a84c83eae8ce205f44`
- Segundo pai — `94fac07c49647ddfcb25fd0ce2a384636cd1137b`

Usei Node v22.22.2, Docker Compose v5.8.1 e um cliente Python Requests contra HTTP real em `http://127.0.0.1:18412`. As saídas HTTP abaixo mostram os campos relevantes após redirecionamentos.

```powershell
$env:COMPOSE_PROJECT_NAME='aval-f5'
$env:PORT='18412'
$env:SUBNET='10.208.57.0/24'
node run.mjs up
# Container aval-f5-gateway-1 Healthy
# Container aval-f5-web-1 Healthy
node run.mjs gates
# test_panel (test_panel.Panel.test_panel) ... ok
# Ran 6 tests in 2.021s
# OK
```

O organizador A publicou E = `edcda39eafa6600c67ddb5bc` e F = `b5c3366f795c29fa44deeec4`. Em E, com cinco vagas, P comprou pela vitrine por R$ 100,00. A alterou o preço para R$ 150,00. O parceiro comprou dois ingressos pelo novo preço, com finais 0001 e 0003. Aguardei quatro segundos.

## T1 · F5.1 · R04, R10, R13 — Aprovado

```text
GET /gestao (B) → E ausente
GET /gestao/E (B, P, visitante) → 404, 403, 403
POST /gestao/E/entrada code=4C700F6C60DF (B, P) → 404, 403
POST /gestao/F/entrada code=4C700F6C60DF (A) → Ingresso inválido para este evento
POST /gestao/E/entrada code=XYZ (A) → Ingresso inválido para este evento
POST /gestao/E/entrada code=AECB8C136554 (A) → Ingresso não confirmado
POST /gestao/E/entrada code=4C700F6C60DF (A) → Entrada liberada
POST /gestao/E/entrada code=4C700F6C60DF (A) → Ingresso já utilizado
POST /gestao/E/entrada code=625BCFF55B1C (A) → Entrada liberada
GET /gestao/E (A, após cancelar) → Evento cancelado
'Evento cancelado' in html, 'name="code"' in html → True False
```

Após cancelar, o aviso substituiu o campo conforme permitido por R10. POST direto com código usado ou inexistente voltou à mesma página de evento cancelado.

## T2 · F5.2 · R03, R05, R12 — Aprovado

Extraí os seis valores do painel em ordem de exibição com `re.findall('<strong>(.*?)</strong>', a.get(u).text)`, sendo `u` a URL de gestão de E.

```text
GET /gestao/E → Confirmados | Pendentes | Check-ins | Vagas disponíveis | Receita | Estornados
Antes de cancelar → ['2', '1', '2', '2', 'R$ 250,00', '0']
Após cancelar     → ['0', '0', '0', '0', 'R$ 0,00', '2']
Após 34,046 s     → ['0', '0', '0', '0', 'R$ 0,00', '2']
```

Os dois confirmados somaram R$ 100,00 + R$ 150,00. O pendente ocupou uma vaga e ficou fora da receita. Os dois check-ins saíram da contagem com os estornos.

## T3 · F5.3 · R11 — Aprovado

Medi desde o início do POST de cancelamento com `time.monotonic()`. Consultei a vitrine autenticada e os dois ingressos da API com a chave do README.

```text
POST /gestao/E/cancelar
GET /ingressos → ['estornado']
GET /api/partner/tickets/7842948f747887990d762bfb → refunded
GET /api/partner/tickets/f97d37ac761a78e29f2fe7dd → cancelled
Leituras em 0,016 s → ['estornado'] ['refunded', 'cancelled']
Leituras em 34,046 s → ['estornado'] ['refunded', 'cancelled']
GET / e GET /api/partner/events → E ausente nos dois
POST /gestao/E (edição) → 409
POST /gestao/E action=publish → 409
POST /comprar/E → 404
POST /api/partner/events/E/purchases → 404 {"error":"event_not_available"}
```

O estado persistiu além dos 32 segundos previstos pelo simulador para o final 0003. Uma última consulta à API também retornou `['refunded', 'cancelled']`. Encerrei com `node run.mjs down` e `docker compose ps -q` retornou vazio.
