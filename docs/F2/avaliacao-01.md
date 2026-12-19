# Avaliação independente de F2

19/12/2026 · Codex GPT-6 · Commit `369830a0f369897f6f244e8cbe4c3d840ad65df8`

**Aprovada nos dois itens.** Executei o contrato em worktree destacada, com Node v22.22.2 e Docker Compose v5.8.1. A versão instalada do Compose difere da v2 indicada no contrato. Usei o cliente de testes do Flask e bancos temporários separados.

## T1 · F2.1 · R04 e R13 — Aprovado

O comando comum abaixo consultou a lista privada e a URL do rascunho em sessões distintas. As colunas mostram perfil, HTTP da lista, presença de AgendaF2 na lista, GET de gestão do evento e POST de edição. B abriu a própria lista sem ver o evento de A. Apenas A conseguiu abrir e editar o evento.

```text
a 200 True 200 302
b 200 False 404 404
visitante 403 False 403 403
p 403 False 403 403
```

## T2 · F2.2 · R01 e R02 — Aprovado

O mesmo comando criou o rascunho e consultou a vitrine antes e depois da publicação. Nas linhas de validação, o primeiro código corresponde à criação e o segundo à edição.

```text
criar 302 vitrine False
startsAt '2020-01-01T12:00' 422 422
name '' 422 422
venue '' 422 422
capacity '0' 422 422
capacity '1.2' 422 422
price '0' 422 422
publicar 302 vitrine True
```

## Comandos de T1 e T2

Na raiz da cópia isolada, executei a suíte e a verificação complementar.

```powershell
$env:COMPOSE_PROJECT_NAME='aval-f2'
$env:PORT='18409'
$env:SUBNET='10.208.50.0/24'
node run.mjs gates
@'
from test_app import app, login
a = app.test_client()
login(a)
d = dict(name='AgendaF2',startsAt='2099-04-02T20:00',venue='Teatro',capacity=2,price='100,00')
r = a.post('/gestao',data=d)
u = r.location
print('criar',r.status_code,'vitrine',b'AgendaF2' in a.get('/').data)
for who in ['a','b','','p']:
    c = app.test_client()
    if who: login(c,who)
    l = c.get('/gestao')
    print(who or 'visitante',l.status_code,b'AgendaF2' in l.data,c.get(u).status_code,c.post(u,data=d).status_code)
for k,v in [('startsAt','2020-01-01T12:00'),('name',''),('venue',''),('capacity','0'),('capacity','1.2'),('price','0')]:
    print(k,repr(v),*[a.post(p,data=d|{k:v}).status_code for p in ['/gestao',u]])
print('publicar',a.post(u,data=dict(action='publish')).status_code,'vitrine',b'AgendaF2' in a.get('/').data)
'@ | docker compose run --rm -T --no-deps -e DB=/tmp/probe.db web python -
docker compose down -v --remove-orphans
```

A suíte também verificou as permissões após a publicação. A saída de `node run.mjs gates` e o encerramento confirmam o resultado e a remoção dos recursos.

```text
test_F1 (test_app.Tests.test_F1) ... ok
test_F2 (test_app.Tests.test_F2) ... ok

Ran 2 tests in 0.918s

OK
Volume aval-f2_data Removed
Network aval-f2_default Removed
```
