# F4 · Parceiros — plano

> Revisão de 21/12/2026: etapas, arquivos e critério de pronto descritos a partir dos commits `0994369` e `c01b8f5` (branch `feat/parceiros`, PR #1) e da `main`.

| Etapa | Arquivos | Verificação | Pronto quando |
| --- | --- | --- | --- |
| 1. Blueprint e autenticação | `app.py` (`partner`, `authorize`) | Contrato T3.1–T3.2 | 401 nas três rotas, sem e com chave errada |
| 2. Listagem | `catalog()` | Contrato T1.1–T1.3 | Só publicados, cinco campos, vagas conforme R05 |
| 3. Compra e consulta | `external_sale()`, `lookup()` | Contrato T2.1–T2.4, T3.3–T3.8 | 202, ordem 422 → 404 → 409, consulta de ingresso da vitrine |
| 4. Rajadas | `test_partner.py` (`test_burst`), rajada com `xargs -P 30` | Contrato T2.5–T2.6 | 5×202 e 25×409 em duas rodadas, eventos novos |
| 5. Integração | PR #1 para a `main`, em paralelo com F5 (PR #2) | `node run.mjs gates` e `node fluxo.mjs` na `main` | Gates e fluxo passam após os dois merges |

Critério de pronto da feature: todos os itens do [contrato](contrato.md) aprovados por avaliador separado e `estado.json` atualizado.
