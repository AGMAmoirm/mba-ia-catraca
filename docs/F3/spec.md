# F3 · Bilheteria
BEGIN IMMEDIATE antes de ler ocupação. Guardar valor e vencimento da decisão simulada no ingresso. Worker só liquida pendentes.

- F3.1 F1→F3 R09 Mostrar evento, status e código único só ao comprador em Meus ingressos.
- F3.2 F2→F3 R02 R03 R05 R06 R07 Reservar um ingresso pendente em publicado, impedir redução abaixo da ocupação e exibir Ingressos esgotados. Aumento permitido.
- F3.3 R08 Validar 16 dígitos, confirmar 0001, recusar 0002 e outros, liberar vagas nas recusas. Exercitar 0003 e 0004 lentos.
