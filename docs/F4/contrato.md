# Contrato de F4
Com Docker Compose v2 e Node LTS, use `node run.mjs up` e as contas do README ou execute `node run.mjs gates` em base isolada. Verifique cada item pela interface, HTTP ou teste automatizado correspondente. Registre comando e saída por item.

- T1 → F4.1 F2→F4 R02 R05 Listar somente publicados com id, name, startsAt com zona, priceCents e availableSeats.
- T2 → F4.2 F3→F4 R06 R07 R09 Criar com 202 e consultar qualquer canal com checkedIn. Duas rajadas de 30 para 5 vagas dão 5×202 e 25×409 cada.
- T3 → F4.3 Validar 401 unauthorized nas três rotas sem chave e com chave errada, 422 invalid_request antes de 404 event_not_available, 404 ticket_not_found e 409 sold_out.
