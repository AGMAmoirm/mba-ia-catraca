# F1 · Acesso — plano

> Revisão de 21/12/2026: etapas, arquivos e critério de pronto descritos a partir do commit `39a5385` e da `main`.

| Etapa | Arquivos | Verificação | Pronto quando |
| --- | --- | --- | --- |
| 1. Ambiente: imagem Python, compose com `web` e volume `data`, healthcheck HTTP | `Dockerfile`, `compose.yaml`, `.dockerignore`, `requirements*.txt` | `node run.mjs up` termina com `web-1 Healthy` | A porta 8408 responde 200 em `/` |
| 2. Comandos do harness | `run.mjs` | `up`, `down`, `gates` com código de saída 0 | `down` não deixa container do projeto; `up` de novo funciona |
| 3. Schema e seed idempotente | `schema.sql`, `seed()` em `app.py` | Subir duas vezes; `entrar a` continua 302 | Sem erro de chave duplicada na segunda subida |
| 4. Cadastro, login, logout e `require` | `app.py`, `templates/login.html`, `templates/base.html` | Contrato T1.1–T1.4 | 403 para participante e visitante na gestão; `role=org` ignorado |
| 5. Teste automatizado | `test_app.py` (`test_F1`) | `node run.mjs gates` | `test_F1 ... ok` |
| 6. Instruções dos agentes | `AGENTS.md` | Leitura | Comandos, regras e mapa dos artefatos presentes |

Critério de pronto da feature: todos os itens do [contrato](contrato.md) aprovados por avaliador separado (relatório em `docs/F1/avaliacao-NN.md`) e `estado.json` atualizado.
