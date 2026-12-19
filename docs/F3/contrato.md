# Contrato de F3
Com Docker Compose v2 e Node LTS, use `node run.mjs up` e as contas do README ou execute `node run.mjs gates` em base isolada. Verifique cada item pela interface, HTTP ou teste automatizado correspondente. Registre comando e saída por item.

- T1 → F3.1 F1→F3 R09 Mostrar evento, status e código único só ao comprador em Meus ingressos.
- T2 → F3.2 F2→F3 R02 R03 R05 R06 R07 Reservar um ingresso pendente em publicado, impedir redução abaixo da ocupação e exibir Ingressos esgotados. Aumento permitido.
- T3 → F3.3 R08 Validar 16 dígitos, confirmar 0001, recusar 0002 e outros, liberar vagas nas recusas. Exercitar 0003 e 0004 lentos.
