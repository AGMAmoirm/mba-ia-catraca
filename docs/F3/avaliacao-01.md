# Avaliação independente de F3 — tentativa 01

19/12/2026 · Codex GPT-6 · commit `463e1881b6c72cf439d253101dff90acddc77a4d`

**Veredito funcional — APROVADO** nos três itens de `docs/F3/contrato.md`. A máquina tinha Node v22.22.2 e Docker Compose v5.8.1. A compatibilidade específica com Compose v2 ficou sem verificação.

## T1 · F3.1 · Aprovado

No ensaio abaixo, `items(p)` consultou `GET /ingressos` após cada compra. O comprador viu cinco códigos distintos com evento e status, incluindo `('pendente', 'Festival F3', '6081159EF597')`. As consultas com sessões separadas retornaram `other (200, []) org 403 anon 403`. O segundo comprador viu a lista vazia. O organizador e o visitante não tiveram acesso. `Get-Content schema.sql | Select-String code` mostrou `code TEXT UNIQUE`.

## T2 · F3.2 · Aprovado

`buy('4'*16)` antes da publicação retornou `draft 404`. Após publicar, cinco POSTs válidos geraram cinco pendências. Na sexta tentativa, `full()` retornou `409 True`, confirmando a mensagem “Ingressos esgotados”. Os POSTs de edição com cinco vagas ocupadas retornaram `capacity 4 422`, `capacity 6 302` e `capacity 5 302`. O organizador conseguiu aumentar e depois ajustar a lotação ao total ocupado.

## T3 · F3.3 · Aprovado

`buy(bad)` retornou 422 para 15 e 17 dígitos e para 16 caracteres com uma letra. O ensaio mediu desde o início do POST até a primeira leitura do novo status em `items(p)`, consultando a cada 100 ms, com o gateway real.

| Final | Status | Tempo observado |
|---|---|---|
| 0001 | confirmado | 3,09 s |
| 0002 | recusado | 3,08 s |
| 1234 | recusado | 3,07 s |
| 0003 | confirmado | 32,13 s |
| 0004 | recusado | 32,12 s |

Os três primeiros ficaram entre 2 e 5 s e os dois últimos entre 30 e 40 s. Após as três recusas, três chamadas de `buy('4'*12+'0001')` produziram novas pendências. A próxima retornou `409 True`, demonstrando a liberação exata de três vagas.

## Comandos e saídas

Em worktree destacada no commit acima, com volume novo, executei em PowerShell os comandos abaixo. Para repetir o ensaio, use uma base vazia e Python com requests.

```powershell
$env:COMPOSE_PROJECT_NAME='aval-f3'
$env:PORT='18410'
$env:SUBNET='10.208.51.0/24'
node run.mjs up
# Container aval-f3-gateway-1 Healthy
# Container aval-f3-web-1 Healthy
@'
import requests as r,time,re
base='http://127.0.0.1:18410'
a,p,q=[r.Session() for i in range(3)]
for s,u in [(a,'a'),(p,'p'),(q,'segundo')]:
    s.post(base+('/conta' if s==q else '/entrar'),data=dict(email=u+'@example.com',password='Catraca!08',name=u))
data=dict(name='Festival F3',startsAt='2099-04-02T20:00',venue='Teatro',capacity=5,price='10')
url=a.post(base+'/gestao',data=data).url
print(url)
def buy(card):
    return p.post(base+'/comprar/'+url.split('/')[-1],data=dict(cardNumber=card))
def items(s):
    t=s.get(base+'/ingressos')
    return t.status_code,re.findall('<strong>(.*?)</strong>\\s*<h2>(.*?)</h2>.*?<code>(.*?)</code>',t.text)
def full():
    t=buy('4'*16)
    print(t.status_code,'Ingressos esgotados' in t.text)
print('draft',buy('4'*16).status_code)
a.post(url,data=dict(action='publish'))
for bad in ['4'*15,'4'*17,'4'*15+'a']:
    print('invalid',len(bad),buy(bad).status_code)
pending={}
for suffix in ['0003','0004','0001','0002','1234']:
    start=time.monotonic()
    t=buy('4'*12+suffix)
    row=items(p)[1][0]
    print(suffix,t.history[0].status_code,row)
    pending[row[2]]=suffix,start
print('other',items(q),'org',items(a)[0],'anon',items(r.Session())[0])
full()
for n in (4,6,5):
    print('capacity',n,a.post(url,data=data|dict(capacity=n),allow_redirects=False).status_code)
while pending and time.monotonic()-start<42:
    for status,name,code in items(p)[1]:
        if status!='pendente' and code in pending:
            suffix,begin=pending.pop(code)
            print(suffix,status,round(time.monotonic()-begin,2))
    time.sleep(.1)
for i in range(3):
    print('reuse',buy('4'*12+'0001').status_code,items(p)[1][0])
full()
'@ | python -
```

Saída do ensaio HTTP compartilhado por T1, T2 e T3

```text
http://127.0.0.1:18410/gestao/f89edf9a99619246b919464f
draft 404
invalid 15 422
invalid 17 422
invalid 16 422
0003 302 ('pendente', 'Festival F3', '6081159EF597')
0004 302 ('pendente', 'Festival F3', 'F9EA2FE20CDC')
0001 302 ('pendente', 'Festival F3', 'DC8E5960DDEF')
0002 302 ('pendente', 'Festival F3', '6AB414C97C96')
1234 302 ('pendente', 'Festival F3', 'BD4AEC9C9A3F')
other (200, []) org 403 anon 403
409 True
capacity 4 422
capacity 6 302
capacity 5 302
1234 recusado 3.07
0002 recusado 3.08
0001 confirmado 3.09
0004 recusado 32.12
0003 confirmado 32.13
reuse 200 ('pendente', 'Festival F3', 'CCC0AB9C45C2')
reuse 200 ('pendente', 'Festival F3', 'D9FD3CBA5EBA')
reuse 200 ('pendente', 'Festival F3', '31B73B043BB9')
409 True
```

Em paralelo com a espera dos pagamentos, executei os testes automatizados em banco separado. Encerrei os serviços após o ensaio.

```powershell
node run.mjs gates 2>&1 | Select-Object -Last 12
# test_F1 (test_app.Tests.test_F1) ... ok
# test_F2 (test_app.Tests.test_F2) ... ok
# test_F3 (test_app.Tests.test_F3) ... ok
# Ran 3 tests in 1.857s
# OK
node run.mjs down
# Container aval-f3-gateway-1 Removed
# Container aval-f3-web-1 Removed
# Network aval-f3_default Removed
docker compose ps -q
# sem saída
```
