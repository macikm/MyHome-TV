import importlib.util, pathlib, unittest, threading, urllib.request, urllib.error, json
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('setup_pc',pathlib.Path(__file__).resolve().parents[1]/'tools'/'setup.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class SessionTests(unittest.TestCase):
    def test_pair_transfer_and_secret(self):
        s=m.Session();code=s.code
        s.pair({'code':code,'config':{'token':'DO NOT LEAK','apps':[]},'entities':[{'id':'light.a'}]},'192.168.1.2')
        self.assertNotIn('token',s.local()['config'])
        self.assertEqual(s.poll({'code':code},'192.168.1.2'),{'ok':True})
        with self.assertRaises(PermissionError):s.poll({'code':code},'192.168.1.3')
        s.queue({'token':'new','apps':[{'name':'one','id':'voyo.cz'}]})
        delivery=s.poll({'code':code},'192.168.1.2')
        self.assertEqual(delivery['config']['token'],'new')
        self.assertEqual(s.poll({'code':code},'192.168.1.2'),delivery)
        s.ack({'code':code,'receipt':delivery['receipt']},'192.168.1.2')
        self.assertIsNone(s.local()['config']);self.assertIsNone(s.pending)
        with self.assertRaises(PermissionError):s.poll({'code':code},'192.168.1.2')
    def test_expiry_and_rate_limit(self):
        clock=[0];s=m.Session(lambda:clock[0]);code=s.code
        for i in range(8):
            with self.assertRaises(PermissionError):s.pair({'code':'wrong'},'192.168.1.2')
        with self.assertRaises(PermissionError):s.pair({'code':code,'config':{}},'192.168.1.2')
        s.reset();clock[0]=700
        with self.assertRaises(PermissionError):s.pair({'code':s.code,'config':{}},'192.168.1.2')
    def test_private_host(self):
        for addr in ('8.8.8.8','127.0.0.1','192.168.evil.test','192.168.1.2/path'):
            with self.assertRaises(ValueError):m.private_ip(addr)
        self.assertEqual(m.private_ip('192.168.1.2'),'192.168.1.2')
    def test_inventory_filters_and_prioritizes_icons(self):
        apps=[{'id':'voyo.cz','title':'Oneplay'},{'id':'voyo.cz'},{'id':'bad','hidden':True},{'id':'youtube.leanback.v4','title':'YouTube'}]
        with patch.object(m,'ssap_inventory',return_value=apps),patch.object(m,'icon_data',return_value='data:image/png;base64,AAAA'):
            d=m.inventory('192.168.1.2')
        self.assertEqual([x['id'] for x in d['catalog']],['voyo.cz','youtube.leanback.v4'])
        self.assertEqual(len(d['icons']),2)
    def test_http_pair_and_csrf(self):
        s=m.Session();server=m.Server(('127.0.0.1',0),s);threading.Thread(target=server.serve_forever,daemon=True).start()
        url='http://127.0.0.1:'+str(server.server_port)
        def post(path,data,origin=None,ctype='application/json'):
            h={'Content-Type':ctype}
            if origin is not None:h['Origin']=origin
            return urllib.request.urlopen(urllib.request.Request(url+path,data=json.dumps(data).encode(),headers=h),timeout=3)
        try:
            self.assertEqual(urllib.request.urlopen(url+'/').status,200)
            with self.assertRaises(urllib.error.HTTPError) as e:post('/api/reset',{},'https://evil.test')
            self.assertEqual(e.exception.code,403)
            with post('/tv/pair',{'code':s.code,'config':{'apps':[]}},'file://','text/plain;charset=UTF-8') as r:self.assertEqual(r.headers['Access-Control-Allow-Origin'],'file://')
            with post('/tv/pair',{'code':s.code,'config':{'apps':[]}},'null') as r:self.assertEqual(r.headers['Access-Control-Allow-Origin'],'null')
            with post('/api/send',{'apps':[]},url) as r:self.assertEqual(r.status,200)
            with post('/tv/poll',{'code':s.code},'null') as r:delivery=json.load(r);self.assertEqual(delivery['config'],{'apps':[]})
            with post('/tv/ack',{'code':s.code,'receipt':delivery['receipt']},'null') as r:self.assertEqual(r.status,200)
        finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
