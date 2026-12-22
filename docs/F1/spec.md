# F1 · Acesso — spec

Critérios do PRD: **F1.1** (R13) e **F1.2** (harness). Provê identidade (sessão com perfil `org` ou `buyer`) e o ambiente que as outras features usam. Não consome outra feature.

> Revisão de 21/12/2026: detalhamento derivado do código da `main` (`app.py`, `schema.sql`, `compose.yaml`, `run.mjs`). As decisões são as mesmas da versão original.

## Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| Stack | Flask 3 + Jinja, Gunicorn (2 processos, 8 threads), SQLite em volume Docker | HTML e JSON com a mesma lógica; nenhum serviço externo; só Node e Docker no host |
| Sessão | Cookie assinado do Flask (`SESSION_COOKIE_SAMESITE=Lax`); a chave secreta é gerada uma vez (`secrets.token_hex(32)`) e guardada na tabela `config`, para os dois processos e as reinicializações usarem a mesma | Sem dependência de Redis; a sessão sobrevive a `down`/`up` porque o volume é preservado |
| Senhas | `werkzeug.security.generate_password_hash` (scrypt) | Padrão da biblioteca, sem senha em claro |
| Perfis | Coluna `users.role` com `org` ou `buyer`. `/conta` sempre grava `buyer`, mesmo que o formulário envie `role=org` | R13: organizador só vem da seed |
| Autorização | `require(role)` responde 403 quando não há sessão ou o perfil é outro | Visitante e participante não entram na área de organizador |
| CSRF | POST fora de `/api/` com `Sec-Fetch-Site: cross-site` responde 403; cookie `SameSite=Lax` | Proteção mínima sem token em formulário |
| Seed | `seed()` roda no import do app: `CREATE TABLE IF NOT EXISTS` + `INSERT OR IGNORE` de a, b (org) e p (buyer), senha `Catraca!08` | Idempotente: subir de novo não duplica nem falha |
| Harness | `run.mjs up` (`compose up --build --wait`), `down` (`compose down --remove-orphans`, preserva o volume), `gates` (container descartável com `DB=/tmp/tests.db`: `ruff check .` e `python -m unittest -v`) | Um comando por ação, só Node e Docker no host |

## Modelo de dados

```sql
config(id INTEGER PRIMARY KEY, secret TEXT NOT NULL)
users(email TEXT PRIMARY KEY, name TEXT, password TEXT, role TEXT)   -- role: 'org' | 'buyer'
```

## Rotas

| Rota | Quem | Resposta |
| --- | --- | --- |
| `GET /entrar`, `GET /conta` | todos | formulário |
| `POST /entrar` | todos | 302 para `/gestao` (org) ou `/` (buyer); 401 com "Confira seu e-mail e sua senha" |
| `POST /conta` | todos | cria `buyer` e abre sessão (302); 422 com nome, senha ou e-mail inválido; 409 "E-mail já cadastrado" |
| `POST /sair` | todos | limpa a sessão, 302 para `/` |

## Testes

`test_app.Tests.test_F1`: login das três contas, 403 de p e do visitante na gestão, cadastro com `role=org` que continua 403, logout e novo login.
