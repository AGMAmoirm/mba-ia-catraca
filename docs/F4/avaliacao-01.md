# F4 · Avaliação independente 01

**Aprovada** em 19/12/2026 por Codex, modelo GPT-6. Worktree `catraca-api`, commit `c01b8f556a946147f75443a84c83eae8ce205f44` confirmado com `git rev-parse HEAD`. O comando `git status --short` não produziu saída antes ou depois dos testes.

## Ambiente isolado

```powershell
$env:COMPOSE_PROJECT_NAME='aval-f4';$env:PORT='18411';$env:SUBNET='10.208.56.0/24';
node -v
docker compose version
node run.mjs up
node run.mjs gates
```

Saída selecionada dos comandos

```text
v22.22.2
Docker Compose version v5.8.1
Container aval-f4-web-1 Healthy
Container aval-f4-gateway-1 Healthy
test_F1 (test_app.Tests.test_F1) ... ok
test_F2 (test_app.Tests.test_F2) ... ok
test_F3 (test_app.Tests.test_F3) ... ok
test_burst (test_partner.Partner.test_burst) ... ok
test_errors (test_partner.Partner.test_errors) ... ok
Ran 5 tests in 2.154s
OK
```

## T1 · F4.1 · Aprovado

Após criar um rascunho e publicar Palco, `GET /api/partner/events` retornou apenas Palco, com os cinco campos e o deslocamento UTC.

```text
draft d409981777b37f9660144bb3
200 [{'availableSeats': 5, 'id': 'ab3b2b16d1ca15717112522b', 'name': 'Palco', 'priceCents': 10000, 'startsAt': '2099-04-02T20:00:00-03:00'}]
```

## T2 · F4.2 · Aprovado

Executei `POST /api/partner/events/{id}/purchases` e `POST /comprar/{id}`, seguidos de `GET /api/partner/tickets/{ticketId}` para cada canal. Obtive o ID da vitrine por leitura do SQLite porque a tela exibe apenas o código. As duas reservas reduziram a disponibilidade de 5 para 3. Em dois eventos novos de cinco vagas, cada lote de 30 POSTs concorrentes retornou cinco aceitações e 25 recusas por lotação. O catálogo confirmou saldo zero nos dois eventos.

```text
202 {'code': '60F35229961C', 'status': 'pending', 'ticketId': '8d8079afb6b90ad09fad4c9d'}
200 {'checkedIn': False, 'code': '60F35229961C', 'eventId': 'ab3b2b16d1ca15717112522b', 'status': 'pending', 'ticketId': '8d8079afb6b90ad09fad4c9d'}
web 302 /ingressos
200 {'checkedIn': False, 'code': '3F2FE74FBB81', 'eventId': 'ab3b2b16d1ca15717112522b', 'status': 'pending', 'ticketId': 'fafef14ca18c224e55c1e55a'}
1 Counter({(409, 'sold_out'): 25, (202, None): 5})
2 Counter({(409, 'sold_out'): 25, (202, None): 5})
200 [{'availableSeats': 3, 'id': 'ab3b2b16d1ca15717112522b', 'name': 'Palco', 'priceCents': 10000, 'startsAt': '2099-04-02T20:00:00-03:00'}, {'availableSeats': 0, 'id': '59cd5baecf089975c0190fb9', 'name': 'Rajada 1', 'priceCents': 10000, 'startsAt': '2099-04-02T20:00:00-03:00'}, {'availableSeats': 0, 'id': '26214d3b4be1faa1c4fc6fe3', 'name': 'Rajada 2', 'priceCents': 10000, 'startsAt': '2099-04-02T20:00:00-03:00'}]
```

## T3 · F4.3 · Aprovado

Em cada rota sob `/api/partner/`, enviei a primeira requisição sem chave e a segunda com chave errada. Com chave válida, enviei ao evento inexistente primeiro um objeto vazio e depois um pedido válido. Testei ainda a compra no rascunho, a consulta ao ingresso inexistente e a compra no evento esgotado.

```text
GET events
401 {'error': 'unauthorized'}
401 {'error': 'unauthorized'}
POST events/x/purchases
401 {'error': 'unauthorized'}
401 {'error': 'unauthorized'}
GET tickets/x
401 {'error': 'unauthorized'}
401 {'error': 'unauthorized'}
422 {'error': 'invalid_request'}
404 {'error': 'event_not_available'}
404 {'error': 'event_not_available'}
404 {'error': 'ticket_not_found'}
409 {'error': 'sold_out'}
```

## Comando HTTP completo de T1 a T3

Executei em PowerShell com Python e requests, na mesma pasta e com as variáveis acima. As saídas correspondem à primeira execução em base vazia. O cliente imprime os objetos JSON na representação do Python.

```powershell
@'
import requests as r, subprocess, collections, concurrent.futures as cf
base='http://127.0.0.1:18411'
api=base+'/api/partner/'
h={'X-Api-Key':'parceiro-local-08'}
d=dict(buyerEmail='p@example.com',cardNumber='4'+'0'*14+'1')
def login(user):
    s=r.Session()
    s.post(base+'/entrar',data=dict(email=user+'@example.com',password='Catraca!08'))
    return s
a=login('a')
def event(name,publish=True):
    url=a.post(base+'/gestao',data=dict(name=name,startsAt='2099-04-02T20:00',venue='Teatro',capacity=5,price='100,00')).url
    if publish: a.post(url,data=dict(action='publish'))
    return url.split('/')[-1]
def show(resp):
    print(resp.status_code,resp.json())
draft=event('Rascunho',False)
print('draft',draft)
e=event('Palco')
show(r.get(api+'events',headers=h))
def buy(i,data=d):
    return r.post(api+'events/'+i+'/purchases',headers=h,json=data)
t=buy(e)
show(t)
show(r.get(api+'tickets/'+t.json()['ticketId'],headers=h))
p=login('p')
w=p.post(base+'/comprar/'+e,data=dict(cardNumber=d['cardNumber']),allow_redirects=False)
print('web',w.status_code,w.headers.get('Location'))
sql="SELECT id FROM tickets WHERE account IS NOT NULL ORDER BY rowid DESC LIMIT 1"
i=subprocess.check_output(['docker','compose','exec','-T','web','python','-c',"import sqlite3;print(sqlite3.connect('file:/data/catraca.db?mode=ro',uri=True).execute('"+sql+"').fetchone()[0])"],text=True).strip()
show(r.get(api+'tickets/'+i,headers=h))
for n in [1,2]:
    k=event('Rajada '+str(n))
    with cf.ThreadPoolExecutor(30) as pool:
        replies=list(pool.map(buy,[k]*30))
    print(n,collections.Counter((x.status_code,x.json().get('error')) for x in replies))
show(r.get(api+'events',headers=h))
for method,path in [('GET','events'),('POST','events/x/purchases'),('GET','tickets/x')]:
    print(method,path)
    for headers in [{},{'X-Api-Key':'wrong'}]: show(r.request(method,api+path,headers=headers))
show(buy('x',{}))
show(buy('x'))
show(buy(draft))
show(r.get(api+'tickets/x',headers=h))
show(buy(k))
'@ | python -
```

## Encerramento

`node run.mjs down` preservou o volume de dados. A verificação com `docker compose ps -q` não retornou IDs.

```text
Container aval-f4-gateway-1 Removed
Container aval-f4-web-1 Removed
Network aval-f4_default Removed
```
