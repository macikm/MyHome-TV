#!/usr/bin/env python3
"""Local MyHome TV setup. Browser UI is loopback-only; TV transfer is short-lived."""
import argparse, base64, hmac, ipaddress, json, secrets, socket, ssl, threading, time, urllib.request, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LIMIT=3_000_000
KEYS={'apps','extras','inputs','cards','cameras','calendars','haUrl','weather','outside','tvEntity','dimMinutes','catalog','icons','token','clearToken'}
def private_ip(value):
    ip=ipaddress.IPv4Address(str(value))
    if not any(ip in ipaddress.IPv4Network(n) for n in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','169.254.0.0/16')):
        raise ValueError('Použij lokální IPv4 adresu televize.')
    return str(ip)
def lan_ip():
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1',9));return s.getsockname()[0]
    except OSError:return '127.0.0.1'
def ssap_inventory(host):
    host=private_ip(host)
    try: from websockets.sync.client import connect
    except ImportError: raise RuntimeError('Nainstaluj knihovnu: python -m pip install "websockets>=12"')
    # Only the specified local TV, whose self-signed certificate is not trusted by public CAs.
    # No key is reused or persisted, and no TV control permissions are requested.
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);ctx.check_hostname=False;ctx.verify_mode=ssl.CERT_NONE
    import inspect
    options={'ssl':ctx,'open_timeout':5,'close_timeout':2,'max_size':2_000_000}
    if 'proxy' in inspect.signature(connect).parameters:options['proxy']=None
    with connect('wss://'+host+':3001',**options) as ws:
        ws.send(json.dumps({'type':'register','id':'register','payload':{'pairingType':'PROMPT','forcePairing':False,'manifest':{'manifestVersion':1,'appVersion':'1.1','permissions':['READ_INSTALLED_APPS','READ_APP_STATUS','READ_RUNNING_APPS','READ_INPUT_DEVICE_LIST']}}}))
        deadline=time.monotonic()+45
        while True:
            msg=json.loads(ws.recv(timeout=max(.1,deadline-time.monotonic())))
            if msg.get('type')=='registered':break
            if msg.get('type')=='error' or time.monotonic()>deadline:raise RuntimeError('TV párování odmítla nebo vypršelo.')
        ws.send(json.dumps({'type':'request','id':'apps','uri':'ssap://com.webos.applicationManager/listLaunchPoints','payload':{}}))
        deadline=time.monotonic()+10
        while True:
            msg=json.loads(ws.recv(timeout=max(.1,deadline-time.monotonic())))
            if msg.get('id')=='apps':break
            if time.monotonic()>deadline:raise RuntimeError('TV neodpověděla.')
        payload=msg.get('payload',{})
        apps=payload.get('launchPoints')
        if not isinstance(apps,list):
            ws.send(json.dumps({'type':'request','id':'installed','uri':'ssap://com.webos.applicationManager/listApps','payload':{}}))
            deadline=time.monotonic()+10
            while True:
                msg=json.loads(ws.recv(timeout=max(.1,deadline-time.monotonic())))
                if msg.get('id')=='installed':break
                if time.monotonic()>deadline:raise RuntimeError('TV neodpověděla.')
            apps=msg.get('payload',{}).get('apps')
        if not isinstance(apps,list):raise RuntimeError('TV seznam aplikací nepovolila.')
    return apps
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def icon_data(host,app):
    import re
    host=private_ip(host)
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    for k in ('largeIcon','icon','mediumLargeIcon','extraLargeIcon'):
        val=app.get(k)
        if not isinstance(val,str):continue
        parsed=urllib.parse.urlsplit(val)
        if parsed.scheme and (parsed.scheme not in ('http','https') or parsed.hostname!=host or parsed.port not in (None,3000,3001,80,443)):continue
        path=parsed.path
        if not re.fullmatch(r'/resources/[a-fA-F0-9]{16,128}/[A-Za-z0-9][A-Za-z0-9_.-]*',path):continue
        try:
            with opener.open('http://'+host+':3000'+path,timeout=2) as r:b=r.read(120001)
            if len(b)>119000:continue
            mime='png' if b.startswith(b'\x89PNG\r\n\x1a\n') else 'jpeg' if b.startswith(b'\xff\xd8') else 'webp' if b[:4]==b'RIFF' and b[8:12]==b'WEBP' else ''
            if mime:return 'data:image/'+mime+';base64,'+base64.b64encode(b).decode()
        except (OSError,ValueError):continue
    return ''
def inventory(host):
    import re
    host=private_ip(host);apps=ssap_inventory(host);catalog=[];icons={};seen=set();total=0
    for a in apps[:200]:
        if not isinstance(a,dict):continue
        aid=a.get('id')
        if not isinstance(aid,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,199}',aid) or aid in seen or aid=='cz.macikm.myhometv' or a.get('hidden') or a.get('visible') is False:continue
        seen.add(aid);catalog.append({'id':aid,'name':str(a.get('title') or aid)[:100]})
    # Prioritize the requested streaming apps. Keep icon transfer/storage bounded.
    preferred={'voyo.cz','youtube.leanback.v4','com.skyshowtime.tv','com.disney.disneyplus-prod','ivysilani.tvapp.cz','com.mytuya.dashboard','cz.macikm.atariwebos'}
    eligible=[a for a in apps if isinstance(a,dict) and a.get('id') in seen]
    eligible.sort(key=lambda a:a['id'] not in preferred)
    for a in eligible[:35]:
        try:d=icon_data(host,a)
        except (ValueError,OSError):d=''
        if d and total+len(d)<=1_800_000:icons[a['id']]=d;total+=len(d)
    return {'catalog':catalog,'icons':icons}
class Session:
    def __init__(self,now=time.monotonic):
        self.now=now;self.lock=threading.RLock();self.reset()
    def reset(self):
        with self.lock:
            self.code=f'{secrets.randbelow(100_000_000):08d}';self.expires=self.now()+600;self.peer=None;self.config=None;self.entities=[];self.pending=None;self.receipt=None;self.sent=False;self.failures=0
    def verify(self,code,peer):
        if self.now()>self.expires or self.failures>=8 or self.sent:raise PermissionError('Relace skončila.')
        if not isinstance(code,str) or not hmac.compare_digest(code,self.code):
            self.failures+=1;raise PermissionError('Nesprávný kód.')
        if self.peer and self.peer!=peer:raise PermissionError('Relace patří jiné TV.')
    def pair(self,body,peer):
        with self.lock:
            self.verify(body.get('code'),peer)
            if self.peer:return {'ok':True} # identical peer/code retry after a lost response
            cfg=body.get('config')
            if not isinstance(cfg,dict):raise ValueError('Neplatná konfigurace.')
            self.config={k:v for k,v in cfg.items() if k in KEYS and k not in ('token','clearToken')}
            self.entities=body.get('entities',[])[:2500] if isinstance(body.get('entities'),list) else []
            self.peer=peer;return {'ok':True}
    def poll(self,body,peer):
        with self.lock:
            self.verify(body.get('code'),peer)
            if not self.peer:raise PermissionError('TV není spárovaná.')
            if self.pending is None:return {'ok':True}
            return {'ok':True,'config':self.pending,'receipt':self.receipt}
    def ack(self,body,peer):
        with self.lock:
            self.verify(body.get('code'),peer)
            if not self.peer or not self.receipt or body.get('receipt')!=self.receipt:raise PermissionError('Neplatné potvrzení.')
            self.pending=None;self.receipt=None;self.config=None;self.entities=[];self.sent=True
            return {'ok':True}
    def local(self):
        with self.lock:
            if self.now()>self.expires and not self.sent:self.config=None;self.entities=[];self.pending=None
            return {'code':self.code,'seconds':max(0,int(self.expires-self.now())),'paired':bool(self.peer),'sent':self.sent,'queued':self.pending is not None,'tv':self.peer,'config':self.config,'entities':self.entities}
    def queue(self,data):
        with self.lock:
            if not self.peer or self.now()>self.expires or self.sent or self.pending is not None:raise PermissionError('TV není spárovaná nebo relace skončila.')
            if not isinstance(data,dict):raise ValueError('Neplatná konfigurace.')
            self.pending={k:v for k,v in data.items() if k in KEYS};self.receipt=secrets.token_hex(16);return {'ok':True}
class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,addr,session):super().__init__(addr,Handler);self.session=session
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass # no token, pairing code, or configuration in logs
    def local(self):
        host=self.headers.get('Host','').lower()
        origin=self.headers.get('Origin')
        port=self.server.server_port
        return self.client_address[0]=='127.0.0.1' and host in ('localhost:'+str(port),'127.0.0.1:'+str(port)) and origin in (None,'http://'+host)
    def tv(self):
        return self.headers.get('Origin') in (None,'null','file://') and self.path in ('/tv/pair','/tv/poll','/tv/ack')
    def send_data(self,status,data,mime='application/json',cors=False):
        if mime=='application/json':data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime+'; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        if cors:self.send_header('Access-Control-Allow-Origin',self.headers.get('Origin') or 'null');self.send_header('Access-Control-Allow-Methods','POST, OPTIONS');self.send_header('Access-Control-Allow-Headers','Content-Type');self.send_header('Access-Control-Allow-Private-Network','true')
        else:self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers();self.wfile.write(data)
        if self.path in ('/tv/pair','/tv/poll','/tv/ack') and (self.path!='/tv/poll' or status!=200):
            print('TV '+self.command+' '+self.path+' '+str(status)+' origin='+repr(self.headers.get('Origin'))[:80],flush=True)
    def do_OPTIONS(self):
        if self.tv():self.send_data(200,{},cors=True)
        else:self.send_data(403,{'error':'Zakázáno'})
    def do_GET(self):
        if not self.local():self.send_data(403,{'error':'Pouze prohlížeč na PC'});return
        if self.path=='/api/session':self.send_data(200,dict(self.server.session.local(),address='http://'+lan_ip()+':'+str(self.server.server_port)));return
        assets={'/':('setup.html','text/html'),'/setup.js':('setup.js','application/javascript'),'/setup.css':('setup.css','text/css')}
        if self.path in assets:
            name,mime=assets[self.path];self.send_data(200,(ROOT/name).read_bytes(),mime);return
        self.send_data(404,{'error':'Nenalezeno'})
    def do_POST(self):
        tv=self.tv()
        if not tv and not self.local():self.send_data(403,{'error':'Zakázáno'});return
        try:
            ctype=self.headers.get('Content-Type','').split(';')[0].strip().lower()
            if ctype!='application/json' and not (tv and ctype=='text/plain'):raise ValueError('Očekávám JSON.')
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=LIMIT:raise ValueError('Příliš velká data.')
            self.connection.settimeout(15);body=json.loads(self.rfile.read(n))
            if not isinstance(body,dict):raise ValueError('Očekávám objekt.')
            s=self.server.session
            if self.path=='/tv/pair' and tv:r=s.pair(body,self.client_address[0])
            elif self.path=='/tv/poll' and tv:r=s.poll(body,self.client_address[0])
            elif self.path=='/tv/ack' and tv:r=s.ack(body,self.client_address[0])
            elif self.path=='/api/reset' and not tv:s.reset();r={'ok':True}
            elif self.path=='/api/send' and not tv:r=s.queue(body)
            elif self.path=='/api/scan' and not tv:r=inventory(body.get('host',''))
            else:self.send_data(404,{'error':'Nenalezeno'},cors=tv);return
            self.send_data(200,r,cors=tv)
        except PermissionError as e:self.send_data(403,{'error':str(e)},cors=tv)
        except (ValueError,RuntimeError,OSError,TimeoutError) as e:self.send_data(400,{'error':str(e)[:250]},cors=tv)
        except Exception:self.send_data(500,{'error':'Operace selhala. Ověř dostupnost TV a potvrzení párování.'},cors=tv)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    server=Server(('0.0.0.0',args.port),Session())
    url='http://127.0.0.1:'+str(server.server_port)
    print('MyHome TV konfigurátor: '+url,flush=True);print('Adresa pro TV: http://'+lan_ip()+':'+str(server.server_port),flush=True);print('Ukončení Ctrl+C. Používej pouze na důvěryhodné lokální síti.',flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
