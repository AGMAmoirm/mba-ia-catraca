"""Gateway de pagamento simulado (modo padrão do produto, sem chave real).

`simulate` decide o resultado e o atraso pelo final do cartão, conforme o brief:
0001 aprova e 0002 recusa em 2-5 s; 0003 aprova e 0004 recusa em 30-40 s;
qualquer outro final recusa em 2-5 s. O atraso é sorteado dentro da faixa,
com folga para o ciclo de 150 ms do liquidante: rápido em [2,0; 4,5] s e
lento em [30,5; 39,5] s. Testes passam um `random.Random(seed)` para ter
sorteio determinístico, e a liquidação é testada chamando `settle` com um
instante no futuro, sem esperar o relógio.
"""
import random
import time

FAST = (2.0, 4.5)
SLOW = (30.5, 39.5)


def simulate(card, rng=random):
    suffix = card[-4:]
    low, high = SLOW if suffix in ('0003', '0004') else FAST
    decision = 'confirmed' if suffix in ('0001', '0003') else 'declined'
    return rng.uniform(low, high), decision


def settle(db, now):
    db.execute("""UPDATE tickets SET status=decision
                  WHERE status='pending' AND due<=? AND eventId IN
                  (SELECT id FROM events WHERE state='published')""", (now,))


if __name__ == '__main__':
    from app import connect
    db = connect()
    while True:
        settle(db, time.time())
        time.sleep(.15)
