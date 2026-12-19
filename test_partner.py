import unittest
from concurrent.futures import ThreadPoolExecutor
from test_app import Tests, app

class Partner(unittest.TestCase):
    event = Tests.event
    setUp = Tests.setUp
    headers = {'X-Api-Key':'parceiro-local-08'}
    data_ok = dict(buyerEmail='p@example.com',cardNumber='4000000000000001')

    def test_burst(self):
        for _ in range(2):
            id = self.event(n=5)
            path = '/api/partner/events/'+id+'/purchases'
            def buy(i):
                return app.test_client().post(path,headers=self.headers,json=self.data_ok).status_code
            with ThreadPoolExecutor(max_workers=30) as pool:
                self.assertEqual(sorted(pool.map(buy, range(30))),[202]*5+[409]*25)
