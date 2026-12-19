# Catraca · venda e controle de ingressos

O participante reserva uma vaga pela vitrine. O parceiro usa a mesma disponibilidade. O organizador controla a entrada e acompanha receitas sem misturar eventos de outros produtores.

## Grafo e waves
A seta vai do provedor ao consumidor. Cada destino consome a capacidade indicada em sua seção.

1. F1
2. F1 → F2
3. F1 + F2 → F3
4. F2 + F3 → F4 e F2 + F3 → F5 em paralelo. Integrar por dois PRs e repetir o fluxo dos dois canais na main.

## F1 · Acesso
Provê identidade e ambiente. Consome apenas Docker.

- F1.1 R13 Entrar com as três contas, sair e registrar participante com nome, e-mail e senha. O cadastro nunca concede organização.
- F1.2 Subir, derrubar, subir e rodar gates sem falha.

## F2 · Agenda
Provê catálogo e gestão por evento. Consome sessões F1.

- F2.1 F1→F2 R04 R13 Só o dono acessa lista privada e URL de gestão. Testar B, visitante e participante.
- F2.2 R01 R02 Criar rascunho com nome, início futuro, local, lotação inteira positiva e preço positivo. Rejeitar passado na criação e edição. Publicar e conferir vitrine.

## F3 · Bilheteria
Provê reservas e liquidação. Consome identidade F1 e catálogo F2.

- F3.1 F1→F3 R09 Mostrar evento, status e código único só ao comprador em Meus ingressos.
- F3.2 F2→F3 R02 R03 R05 R06 R07 Reservar um ingresso pendente em publicado, impedir redução abaixo da ocupação e exibir Ingressos esgotados. Aumento permitido.
- F3.3 R08 Validar 16 dígitos, confirmar 0001, recusar 0002 e outros, liberar vagas nas recusas. Exercitar 0003 e 0004 lentos.

## F4 · Parceiros
Provê API externa. Consome catálogo F2 e reservas F3.

- F4.1 F2→F4 R02 R05 Listar somente publicados com id, name, startsAt com zona, priceCents e availableSeats.
- F4.2 F3→F4 R06 R07 R09 Criar com 202 e consultar qualquer canal com checkedIn. Duas rajadas de 30 para 5 vagas dão 5×202 e 25×409 cada.
- F4.3 Validar 401 unauthorized nas três rotas sem chave e com chave errada, 422 invalid_request antes de 404 event_not_available, 404 ticket_not_found e 409 sold_out.

## F5 · Portaria
Provê painel, check-in e estornos. Consome gestão F2 e ingressos F3.

- F5.1 F2→F5 R04 R10 R13 Na gestão exclusiva validar código inexistente ou de outro evento, cancelado, não confirmado, repetido e sucesso na ordem do brief e com as mensagens exatas.
- F5.2 F3→F5 R03 R05 R12 Somar ambos os canais pelos preços históricos e conferir confirmados, pendentes, check-ins confirmados, vagas, receita e estornados.
- F5.3 R11 Cancelar publicado, bloquear edição, venda e republicação. Estornar confirmados e cancelar pendentes em até 10 s, sem reversão após a resposta tardia.

## Fora de escopo
Deploy, pagamentos reais, notificações, cadastro público de organizador, app móvel, assentos numerados, carrinho, transferências e cancelamento pelo comprador.
