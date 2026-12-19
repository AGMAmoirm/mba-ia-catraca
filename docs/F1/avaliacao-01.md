# Avaliação independente da F1 · 01

19/12/2026 · Codex · GPT-6
Commit `39a53857d5646119511fe5a00c3c3abb2e4d3a6e` em worktree destacado.

Os dois itens passaram no ambiente disponível. `node --version` retornou `v22.22.2` e `docker compose version` retornou `Docker Compose version v5.8.1`. A compatibilidade específica com a versão 2 citada no contrato ficou sem verificação.

```powershell
$env:COMPOSE_PROJECT_NAME='aval-f1'
$env:PORT='18408'
$env:SUBNET='10.208.49.0/24'
```

## T1 · F1.1 R13 · Aprovado

Na segunda subida, testei por HTTP com o volume criado nesta avaliação. A e B acessaram a gestão. P e a conta recém-criada receberam 403. O servidor ignorou o campo extra `role=org` no cadastro e manteve a restrição após novo login. Em todas as sessões, o botão Sair desapareceu depois da saída.

```powershell
@'
const url='http://127.0.0.1:18408'
for(const id of ['a','b','p','novo','novo']){
  let cookie=''
  async function req(path,data){
    const r=await fetch(url+path,{method:data?'POST':'GET',body:data,headers:{cookie},redirect:'manual'})
    if(r.headers.has('set-cookie'))cookie=r.headers.get('set-cookie').split(';')[0]
    return path==='/'?(await r.text()).includes('>Sair<'):r.status
  }
  const path=id==='novo'&&!global.registered?'/conta':'/entrar'
  if(path==='/conta')global.registered=true
  const form=new URLSearchParams({name:'Teste',email:id+'@example.com',password:'Catraca!08',role:'org'})
  console.log(id,path,await req(path,form),await req('/'),await req('/gestao'),await req('/sair','x'),await req('/'),await req('/gestao'))
}
'@ | node --input-type=module
```

Cada linha mostra a conta, a rota, o status do POST, a presença de Sair na página inicial e o status de /gestao. As três últimas colunas mostram o status do POST /sair e a repetição das duas consultas.

```text
a /entrar 302 true 200 302 false 403
b /entrar 302 true 200 302 false 403
p /entrar 302 true 403 302 false 403
novo /conta 302 true 403 302 false 403
novo /entrar 302 true 403 302 false 403
```

## T2 · F1.2 · Aprovado no ambiente testado

Trechos da saída do ciclo e da repetição dos testes com código de saída explícito. A primeira execução filtrada imprimiu OK, mas o PowerShell terminou com código 1. Repeti sem filtro para conferir o retorno direto do processo.

```text
> node run.mjs up
Volume aval-f1_data Created
Container aval-f1-web-1 Healthy
> node run.mjs down
Container aval-f1-web-1 Removed
Network aval-f1_default Removed
> node run.mjs up 2>&1 | Select-String 'Healthy'
Container aval-f1-web-1 Healthy
> node run.mjs gates 2>&1 | Select-String 'test_F1|Ran |^OK|FAILED'
test_F1 (test_app.Tests.test_F1) ... ok
Ran 1 test in 0.679s
OK
> node run.mjs gates; Write-Output "gates=$LASTEXITCODE"
test_F1 (test_app.Tests.test_F1) ... ok
Ran 1 test in 0.610s
OK
gates=0
> node run.mjs down; Write-Output "down=$LASTEXITCODE"
Container aval-f1-web-1 Removed
Network aval-f1_default Removed
down=0
> docker compose ps -a
NAME      IMAGE     COMMAND   SERVICE   CREATED   STATUS    PORTS
```
