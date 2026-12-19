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
