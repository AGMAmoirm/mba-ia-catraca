# Catraca · avaliação final independente

19/12/2026 · Codex GPT-6 · **Aprovada nos 18 passos do roteiro 04.08.01**

Avaliei a `main` de [AGMAmoirm/mba-ia-catraca](https://github.com/AGMAmoirm/mba-ia-catraca) em `96c4713d9f4e0722b5082f993ba4add86b287ca9`. Clone limpo com Node v22.22.2, Docker Compose v5.8.1 e serviços Linux. Usei PowerShell no host e testei a interface por HTTP, com formulários, cookies e leitura do HTML. Não verifiquei especificamente Compose v2 nem um host Linux ou macOS.

```powershell
$env:COMPOSE_PROJECT_NAME='catraca-final'
$env:PORT='18419'
$env:SUBNET='10.208.79.0/24'
node run.mjs up
node fluxo.mjs
node run.mjs gates
node run.mjs down
# Conferir porta e containers
node run.mjs up
# Entrar com A, B e participante
node run.mjs down
```

## Produto e API

| Passos | Evidência observada |
| --- | --- |
| 1–4 | Criação do volume, web e gateway saudáveis. E1 ausente na vitrine e na API até a publicação. Depois, duas vagas e 10000 centavos. Além da data passada fixa do script, enviei 18/12/2026 e recebi 422. |
| 5–7 | Nova participante viu o ingresso pendente e depois confirmado na leitura após 4 s. A reserva lenta via API retornou 202 e ocupou a última vaga. Nova compra recebeu 409 `sold_out` e a vitrine exibiu “Ingressos esgotados”. |
| 8–9 | Aos 45 s, T2 estava `declined` e havia uma vaga. T3 confirmou. A redução para uma vaga recebeu 422. Com lotação 3 e preço de R$ 150,00, T4 confirmou. Painel com 3 confirmados, R$ 350,00 e demais indicadores em zero. |
| 10–11 | C1 liberado uma vez, repetição recusada, C2 sem confirmação e códigos inexistente e de E2 inválidos para E1. Painel com 1 check-in. E1 ausente da lista de B. URL privada retornou 404 para B e 403 para participante e visitante. |
| 12–14 | E3 cancelado após confirmação de T6, ausente nos dois canais. Compra recebeu 404 `event_not_available` e edição 409. T5 ficou `cancelled` e T6 `refunded` logo após o cancelamento e na consulta adicional após 45 s. O aviso “Evento cancelado” substituiu a entrada. Painel com 1 estornado e demais indicadores em zero. |
| 15 | Em E4 e E5, cada lote simultâneo de 30 compras deu 5 respostas 202 e 25 respostas 409. Cada painel após 4 s mostrou 5 confirmados, zero vagas e R$ 50,00. |
| 16 | Nas três rotas, chave ausente ou incorreta gerou 401 `unauthorized`. Cartão 123 recebeu 422 `invalid_request` e ingresso inexistente 404 `ticket_not_found`. |

O processo `node fluxo.mjs` terminou com código 0. Conferi ainda os sete primeiros ingressos pela API com IDs lidos no SQLite em modo de leitura. O ingresso da vitrine `15c42d3329adffb1061b888f` retornou código `10F8E45D30F4`, evento `2c2fa03821904ff166c0a5e9`, status `confirmed` e `checkedIn=true`.

## 17 · Testes e reinício

Os gates terminaram com código 0, `Ran 6 tests in 2.265s` e `OK`. Passaram F1, F2, F3, painel, rajada e erros. Após cada um dos dois encerramentos, `docker ps -a --filter label=com.docker.compose.project=catraca-final` mostrou apenas o cabeçalho e `curl.exe http://127.0.0.1:18419` falhou com código 7. A segunda subida preservou o volume. Nas três contas, POST de login retornou 302 e a página protegida retornou 200 com “Sair” visível.

## 18 · Documentos e histórico

- O README reúne execução, endereços, credenciais, mapa, PRs e decisões. O AGENTS.md indica comandos, regras e artefatos. O PRD cobre R01–R13, escopo excluído, cinco features, quatro waves e sete dependências com critérios de integração. As cinco pastas contêm decisões técnicas, plano e contratos que mapeiam os 13 critérios.
- O estado indica todas concluídas e aponta para cinco relatórios existentes com data, commit, ferramenta, modelo, aprovações e evidências por item. Em `git log --name-only -- docs/F*/avaliacao-01.md`, F1 aparece apenas em `463e188` e F2–F5 apenas em `96c4713`. A tag `avaliacao-f5` aponta para `67ff15f`, sem diferença de conteúdo em relação a `716fe37`.
- Consultei `git ls-remote origin 'refs/pull/*/head'` e os pais dos merges na main. O [PR 1](https://github.com/AGMAmoirm/mba-ia-catraca/pull/1) integrou `0994369` a `c01b8f5` em `77ba347`. O [PR 2](https://github.com/AGMAmoirm/mba-ia-catraca/pull/2) integrou `7d3e061` a `94fac07` em `716fe37`. As duas branches partiram de `463e188`, com primeiros commits às 20h18min48s e últimos às 20h20min43s de Brasília. Os períodos se sobrepõem.
