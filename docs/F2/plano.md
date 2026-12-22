# F2 · Agenda — plano

> Revisão de 21/12/2026: etapas, arquivos e critério de pronto descritos a partir do commit `369830a` e da `main`.

| Etapa | Arquivos | Verificação | Pronto quando |
| --- | --- | --- | --- |
| 1. Tabela `events`, view `agenda` e índice | `schema.sql` | Subir com volume existente (DDL idempotente) | View devolve `availableSeats` |
| 2. Validação do formulário | `fields()` em `app.py`, `templates/form.html` | Contrato T2.1–T2.4 | 422 em cada campo inválido, na criação e na edição |
| 3. Criação, edição e publicação com filtro por dono | `create()`, `event_page()`, `owned()`; `templates/manage.html`, `templates/event.html` | Contrato T1.1–T1.4, T2.6 | B recebe 404; p e visitante 403 |
| 4. Vitrine | `home()`, `published()`, `templates/home.html` | Contrato T2.5 e T2.7 | Rascunho fora; publicado dentro |
| 5. Teste automatizado | `test_app.py` (`test_F2`) | `node run.mjs gates` | `test_F2 ... ok` |

Critério de pronto da feature: todos os itens do [contrato](contrato.md) aprovados por avaliador separado e `estado.json` atualizado.
