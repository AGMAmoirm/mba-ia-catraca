# Contrato de F1 · Acesso

> Revisão de 21/12/2026. Os itens T1 e T2 e o escopo são os mesmos avaliados em [avaliacao-01.md](avaliacao-01.md) (commit `39a5385`). Esta revisão só explicita, para cada item, o comando e o resultado esperado. Os comandos foram conferidos contra a stack local em 21/12/2026.

## Pré-requisitos

- Linux ou macOS com Docker Compose v2, Git, Node LTS e `curl`. Nada além disso no host.
- Na raiz do repositório: `node run.mjs up` (sobe web e gateway com a seed) e, no mesmo terminal, `. docs/contrato.sh` (funções `entrar`, `conta`, `st`, `pg`; padrão `WEB=http://127.0.0.1:8408`).
- Contas da seed: `a@example.com` e `b@example.com` (organizadores) e `p@example.com` (participante), senha `Catraca!08`.

## Itens

### T1 · F1.1 · R13 — entrar, sair, cadastrar participante sem conceder organização

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T1.1 | `for u in a b p; do echo "$u $(entrar $u)"; done` | `a 302 …/gestao`, `b 302 …/gestao`, `p 302 …/` |
| T1.2 | `for u in a b p anon; do echo "$u $(st $u $WEB/gestao)"; done` | `a 200`, `b 200`, `p 403`, `anon 403` |
| T1.3 | `conta novo -d role=org` e depois `st novo $WEB/gestao` | `302` no cadastro (sessão aberta) e `403` na gestão: o campo `role` é ignorado |
| T1.4 | `st a -X POST $WEB/sair` e depois `st a $WEB/gestao` | `302` e depois `403` (sessão encerrada) |
| T1.5 | `node run.mjs gates` | `test_F1 (test_app.Tests.test_F1) ... ok` |

### T2 · F1.2 — subir, derrubar, subir de novo e rodar os gates

| # | Comando | Resultado esperado |
| --- | --- | --- |
| T2.1 | `node run.mjs down` | Código de saída 0; containers e rede removidos (o volume de dados é preservado) |
| T2.2 | `docker ps -q --filter label=com.docker.compose.project=mba-04-08-catraca` e `curl -s -o /dev/null -w '%{http_code}' $WEB/` | Nenhuma linha no `docker ps`; `curl` imprime `000` (porta fechada) |
| T2.3 | `node run.mjs up` e depois `entrar a` | `Container mba-04-08-catraca-web-1 Healthy` e `302 …/gestao`: a seed roda de novo sem erro |
| T2.4 | `node run.mjs gates; echo "gates=$?"` | `All checks passed!` (ruff), todos os testes `ok`, `OK` e `gates=0` |

## Mapeamento

| Critério do PRD | Itens |
| --- | --- |
| F1.1 (R13: participante e visitante fora da área de organizador; cadastro só cria participante) | T1.1–T1.5 |
| F1.2 (harness: subir, derrubar, subir, gates) | T2.1–T2.4 |

F1 não consome outra feature. Os critérios cross-feature que dependem das sessões de F1 (F1→F2 e F1→F3) estão nos contratos de [F2](../F2/contrato.md) e [F3](../F3/contrato.md).
