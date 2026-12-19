import unittest
from app import app, connect, reserve
import test_app
from gateway import settle


class Panel(unittest.TestCase):
    event = test_app.Tests.event
    setUp = test_app.Tests.setUp

    def test_panel(self):
        id = self.event(n=5)
        db = connect()
        def buy(card,account=None):
            with app.test_request_context('/'):
                app.preprocess_request()
                return reserve(id,'p@example.com','400000000000'+card,account)[0]['code']
        def entry(code):
            return self.c.post(self.url+'/entrada',data=dict(code=code),follow_redirects=True).text
        a = buy('0001','p@example.com')
        self.c.post(self.url,data=self.data|dict(price=150,capacity=5))
        b = buy('0001')
        settle(db,10**10)
        c = buy('0003')
        self.assertIn('Ingresso não confirmado',entry(c))
        self.assertIn('Ingresso inválido para este evento',entry('x'))
        self.assertIn('Entrada liberada',entry(a))
        panel = entry(a)
        self.assertIn('Ingresso já utilizado',panel)
        for label,val in [('Receita','R$ 250,00'),('Check-ins',1),('Pendentes',1),('Vagas disponíveis',2),('Confirmados',2),('Estornados',0)]:
            self.assertIn(f'{label} <strong>{val}</strong>',panel)
        self.c.post(self.url+'/cancelar')
        settle(db,10**10)
        self.assertIn('Evento cancelado',entry(a))
        self.assertEqual(self.c.post(self.url,data=self.data).status_code,409)
        self.assertEqual(self.c.post(self.url,data=dict(action='publish')).status_code,409)
        self.assertEqual(dict(db.execute('SELECT code,status FROM tickets WHERE eventId=?',(id,))),
                         {a:'refunded',b:'refunded',c:'cancelled'})
        db.close()
