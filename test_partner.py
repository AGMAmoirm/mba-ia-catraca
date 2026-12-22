import random
import unittest
from concurrent.futures import ThreadPoolExecutor
import test_app
from app import PARTNER_API_KEY, app
from gateway import FAST, SLOW, simulate

class Partner(unittest.TestCase):
    event = test_app.Tests.event
    setUp = test_app.Tests.setUp
    headers = {'X-Api-Key':PARTNER_API_KEY}
    data_ok = dict(buyerEmail='p@example.com',cardNumber='4000000000000001')

    def test_burst(self):
        for _ in range(2):
            id = self.event(n=5)
            path = '/api/partner/events/'+id+'/purchases'
            def buy(i, path=path):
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

    def test_json_without_content_type(self):
        id = self.event(n=1)
        r = self.c.post('/api/partner/events/'+id+'/purchases',headers=self.headers,
                        data='{"buyerEmail":"p@example.com","cardNumber":"4000000000000001"}')
        self.assertEqual((r.status_code,r.json['status']),(202,'pending'))
        r = self.c.post('/api/partner/events/'+id+'/purchases',headers=self.headers,data='nao-e-json')
        self.assertEqual((r.status_code,r.json),(422,dict(error='invalid_request')))


class Gateway(unittest.TestCase):
    def test_delays_within_brief(self):
        rng = random.Random(8)
        for _ in range(200):
            for suffix,decision,(low,high) in [('0001','confirmed',FAST),('0002','declined',FAST),
                                               ('0003','confirmed',SLOW),('0004','declined',SLOW),
                                               ('1234','declined',FAST)]:
                delay, got = simulate('400000000000'+suffix, rng)
                self.assertEqual(got, decision)
                self.assertTrue(low <= delay <= high, (suffix, delay))
        self.assertTrue(2 <= FAST[0] and FAST[1] < 5 and 30 < SLOW[0] and SLOW[1] < 40)
