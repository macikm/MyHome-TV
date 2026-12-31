import sys, pathlib, tarfile, io, json, hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from build import build
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    p=build(pathlib.Path(d)); blob=p.read_bytes()
    assert build(pathlib.Path(d)).read_bytes()==blob
    assert blob[:8]==b'!<arch>\n'
    i=8; parts={}
    while i<len(blob):
        h=blob[i:i+60];assert h[58:]==b'`\n';name=h[:16].decode().strip();size=int(h[48:58]);i+=60;parts[name]=blob[i:i+size];i+=size+size%2
    assert list(parts)==['debian-binary','control.tar.gz','data.tar.gz']
    assert parts['debian-binary']==b'2.0\n'
    aid='cz.macikm.myhometv'
    with tarfile.open(fileobj=io.BytesIO(parts['control.tar.gz'])) as t:
        c=t.extractfile('control').read().decode();assert 'Architecture: all' in c and 'webOS-Package-Format-Version: 2' in c and aid in c
    with tarfile.open(fileobj=io.BytesIO(parts['data.tar.gz'])) as t:
        app='usr/palm/applications/'+aid+'/'
        a=json.load(t.extractfile(app+'appinfo.json'));pinfo=json.load(t.extractfile('usr/palm/packages/'+aid+'/packageinfo.json'))
        assert a['id']==pinfo['app']==pinfo['id'] and a['version']==pinfo['version']
        assert all(m.mtime>0 and not m.name.startswith('/') and '..' not in m.name.split('/') for m in t)
        for f in ['index.html','app.js','style.css','core.js','icon.png','largeIcon.png']:assert t.getmember(app+f).isfile()
    print('IPK structure, descriptors and reproducible build OK:',hashlib.sha256(blob).hexdigest())
