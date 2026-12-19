import unittest
from app import app, seed


def login(c, who='a'):
    return c.post('/entrar', data=dict(email=who+'@example.com', password='Catraca!08'))


class Tests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.c = app.test_client()

    def test_F1(self):
        seed()
        for name in 'abp':
            self.assertEqual(login(self.c,name).status_code,302)
            self.assertEqual(self.c.get('/gestao').status_code,403 if name=='p' else 200)
            self.c.post('/sair')
            self.assertEqual(self.c.get('/gestao').status_code,403)
        data = dict(name='Teste',email='novo@example.com',password='demo',role='org')
        self.assertEqual(self.c.post('/conta',data=data).status_code,302)
        self.assertEqual(self.c.get('/gestao').status_code,403)
        self.c.post('/sair')
        self.assertEqual(self.c.post('/entrar',data=data).status_code,302)

    def event(self, publish=True, n=2):
        login(self.c)
        self.data = dict(name='Festival',startsAt='2099-04-02T20:00',venue='Teatro',capacity=n,price='100,00')
        self.url = self.c.post('/gestao',data=self.data).location
        if publish:
            self.c.post(self.url,data={'action':'publish'})
        return self.url.split('/')[-1]

    def test_F2(self):
        self.event(False)
        for change in [dict(startsAt='2020-04-02T20:00'),dict(capacity='1.2'),dict(price=0),dict(venue='')]:
            for path in ['/gestao',self.url]:
                self.assertEqual(self.c.post(path,data=self.data|change).status_code,422)
        self.assertNotIn(b'Festival',self.c.get('/').data)
        self.c.post(self.url,data=dict(action='publish'))
        self.assertIn(b'Festival',self.c.get('/').data)
        other = app.test_client()
        for who in ['', 'p','b']:
            if who:
                login(other,who)
            self.assertNotIn(b'Festival',other.get('/gestao').data)
            self.assertIn(other.get(self.url).status_code,[403,404])
            self.assertIn(other.post(self.url,data=self.data).status_code,[403,404])
