import unittest
from concurrent.futures import ThreadPoolExecutor
import test_app
from app import app

class Partner(unittest.TestCase):
    event = test_app.Tests.event
    setUp = test_app.Tests.setUp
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

    def test_errors(self):
        base = '/api/partner/'
        for path,method in [('events','get'),('events/x/purchases','post'),('tickets/x','get')]:
            for headers in [{},{'X-Api-Key':'wrong'}]:
                r = getattr(self.c,method)(base+path,headers=headers)
                self.assertEqual((r.status_code,r.json),(401,dict(error='unauthorized')))
        for data in [None, [], {}, self.data_ok|dict(cardNumber='123'), self.data_ok|dict(buyerEmail='x')]:
            r = self.c.post(base+'events/x/purchases',json=data,headers=self.headers)
            self.assertEqual((r.status_code,r.json),(422,dict(error='invalid_request')))
        r = self.c.post(base+'events/x/purchases',json=self.data_ok,headers=self.headers)
        self.assertEqual((r.status_code,r.json),(404,dict(error='event_not_available')))
        r = self.c.get(base+'tickets/x',headers=self.headers)
        self.assertEqual((r.status_code,r.json),(404,dict(error='ticket_not_found')))
