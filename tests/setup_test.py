import importlib.util, pathlib, unittest, threading, urllib.request, urllib.error, json
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('setup_pc',pathlib.Path(__file__).resolve().parents[1]/'tools'/'setup.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class SessionTests(unittest.TestCase):
    def test_pair_transfer_and_secret(self):
        s=m.Session();code=s.code
        s.pair({'code':code,'config':{'token':'DO NOT LEAK','apps':[]},'entities':[{'id':'light.a'}]},'192.168.1.2')
        self.assertNotIn('token',s.local()['config'])
        self.assertIsNone(s.poll({'code':code},'192.168.1.2')['config'])
        with self.assertRaises(PermissionError):s.poll({'code':code},'192.168.1.3')
        s.queue({'token':'new','apps':[{'name':'one','id':'voyo.cz'}]})
        delivery=s.poll({'code':code},'192.168.1.2')
        self.assertEqual(delivery['config']['token'],'new')
        self.assertEqual(s.poll({'code':code},'192.168.1.2'),delivery)
        s.ack({'code':code,'receipt':delivery['receipt']},'192.168.1.2')
        self.assertTrue(s.local()['paired']);self.assertIsNone(s.pending)
        s.queue({'apps':[]});d=s.poll({'code':code},'192.168.1.2')
        s.ack({'code':code,'receipt':d['receipt'],'config':{'token':'secret','apps':[]}},'192.168.1.2')
        self.assertNotIn('token',s.local()['config'])
        s.refresh();r=s.poll({'code':code},'192.168.1.2')['refresh']
        s.receive_entities({'code':code,'refresh':r,'entities':[{'id':'sensor.test','name':'Test'}]},'192.168.1.2')
        self.assertEqual(s.local()['entities'][0]['id'],'sensor.test')
        s.disconnect({'code':code},'192.168.1.2');self.assertFalse(s.local()['paired'])
    def test_reverse_handshake(self):
        s=m.Session();peer='192.168.1.2';nonce=s.start_reverse(peer)
        with self.assertRaises(PermissionError):s.offer({'nonce':nonce},'192.168.1.3')
        self.assertIsNone(s.offer({'nonce':nonce},peer)['pin'])
        self.assertNotIn('nonce',s.local()['reverse'])
        with self.assertRaises(PermissionError):s.pair({'code':s.code,'config':{}},peer)
        s.confirm('1111');self.assertEqual(s.offer({'nonce':nonce},peer)['pin'],'1111')
        s.reject({'nonce':nonce},peer);self.assertIsNone(s.offer({'nonce':nonce},peer)['pin'])
        s.confirm('2222');offer=s.offer({'nonce':nonce},peer)
        s.pair({'nonce':nonce,'code':offer['code'],'config':{'token':'secret'}},peer)
        self.assertTrue(s.local()['paired']);self.assertNotIn('token',s.local()['config'])
    def test_http_reverse_flow(self):
        # Loopback simulates the TV without requiring a private network interface.
        host='127.0.0.1'
        s=m.Session();server=m.Server(('0.0.0.0',0),s);threading.Thread(target=server.serve_forever,daemon=True).start()
        pc='http://127.0.0.1:'+str(server.server_port);tv='http://'+host+':'+str(server.server_port)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        origin='file://cz.macikm.myhometv-webos'
        def post(url,path,data,origin=None):
            h={'Content-Type':'application/json'}
            if origin:h['Origin']=origin
            with opener.open(urllib.request.Request(url+path,data=json.dumps(data).encode(),headers=h),timeout=3) as r:return json.load(r)
        try:
            with patch.object(m,'ssap_request') as launch,patch.object(m,'private_ip',return_value=host),patch.object(m,'lan_ip',return_value=host):
                post(pc,'/api/reverse',{'host':host})
                params=launch.call_args.args[1]['myhomePC']
            nonce=params['nonce']
            self.assertEqual(params['url'],tv)
            self.assertIsNone(post(tv,'/tv/offer',{'nonce':nonce},origin)['pin'])
            post(pc,'/api/confirm',{'pin':'1234'})
            offer=post(tv,'/tv/offer',{'nonce':nonce},origin)
            self.assertEqual(offer['pin'],'1234')
            code=offer['code']
            post(tv,'/tv/pair',{'nonce':nonce,'code':code,'config':{'token':'SECRET'}},origin)
            for name in ('one','two'):
                post(pc,'/api/send',{'weather':name})
                delivery=post(tv,'/tv/poll',{'code':code},origin)
                post(tv,'/tv/ack',{'code':code,'receipt':delivery['receipt'],'config':{'weather':name,'token':'SECRET'}},origin)
                self.assertEqual(s.local()['config'],{'weather':name})
            post(pc,'/api/refresh',{})
            rid=post(tv,'/tv/poll',{'code':code},origin)['refresh']
            post(tv,'/tv/entities',{'code':code,'refresh':rid,'entities':[{'id':'light.room','name':'Lustr'}]},origin)
            self.assertEqual(s.local()['entities'][0]['name'],'Lustr')
        finally:server.shutdown();server.server_close()
    def test_reverse_pin_limit(self):
        clock=[0];s=m.Session(lambda:clock[0]);peer='192.168.1.2';nonce=s.start_reverse(peer)
        self.assertEqual(len(s.code),48)
        s.offer({'nonce':nonce},peer)
        with self.assertRaises(ValueError):s.confirm('12345678')
        for _ in range(3):
            s.confirm('1234');s.reject({'nonce':nonce},peer)
        with self.assertRaises(PermissionError):s.confirm('1234')
        with self.assertRaises(PermissionError):s.offer({'nonce':nonce},peer)
        nonce=s.start_reverse(peer);clock[0]=301
        with self.assertRaises(PermissionError):s.offer({'nonce':nonce},peer)
    def test_idle_limit(self):
        clock=[0];s=m.Session(lambda:clock[0]);peer='192.168.1.2';code=s.code
        s.pair({'code':code,'config':{}},peer)
        clock[0]=1700;s.poll({'code':code},peer)
        clock[0]=1801
        with self.assertRaises(PermissionError):s.poll({'code':code},peer)
        self.assertFalse(s.local()['paired'])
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
            with post('/tv/pair',{'code':s.code,'config':{'apps':[]}},'file://cz.macikm.myhometv-webos','text/plain;charset=UTF-8') as r:self.assertEqual(r.headers['Access-Control-Allow-Origin'],'file://cz.macikm.myhometv-webos')
            with post('/tv/pair',{'code':s.code,'config':{'apps':[]}},'null') as r:self.assertEqual(r.headers['Access-Control-Allow-Origin'],'null')
            with self.assertRaises(urllib.error.HTTPError) as e:post('/tv/pair',{'code':s.code,'config':{}},'file://cz.macikm.myhometv-webos.evil')
            self.assertEqual(e.exception.code,403)
            with post('/api/send',{'apps':[]},url) as r:self.assertEqual(r.status,200)
            with post('/tv/poll',{'code':s.code},'null') as r:delivery=json.load(r);self.assertEqual(delivery['config'],{'apps':[]})
            with post('/tv/ack',{'code':s.code,'receipt':delivery['receipt']},'null') as r:self.assertEqual(r.status,200)
        finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
