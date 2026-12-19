import time


def settle(db, now):
    db.execute("""UPDATE tickets SET status=decision
                  WHERE status='pending' AND due<=? AND eventId IN
                  (SELECT id FROM events WHERE state='published')""", (now,))


if __name__ == '__main__':
    from app import connect
    db = connect()
    while True:
        settle(db,time.time())
        time.sleep(.15)
