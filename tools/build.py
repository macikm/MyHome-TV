#!/usr/bin/env python3
"""Build a reproducible webOS IPK with no external dependencies."""
from pathlib import Path
import gzip, io, json, tarfile, zipfile, hashlib, struct, zlib
ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
# Nonzero timestamp: older webOS tar rejects epoch-zero files.
MTIME = 1735689600
def png(size):
    # Original simple home/TV brand mark. Render RGBA without third party libraries.
    rows=[]
    for y in range(size):
        row=bytearray()
        for x in range(size):
            u,v=x/size,y/size
            rounded=(max(.13-u,0,u-.87)**2+max(.13-v,0,v-.87)**2)<.13**2
            roof=.22<u<.78 and abs(v-(.25+abs(u-.5)*.8))<.035
            walls=(.29<u<.36 or .64<u<.71) and .48<v<.76
            floor=.29<u<.71 and .69<v<.76
            door=.46<u<.54 and .56<v<.72
            rgba=(18,43,48,255) if roof or walls or floor or door else (102,227,196,255) if rounded else (0,0,0,0)
            row.extend(rgba)
        rows.append(b'\x00'+row)
    def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
def tar(files):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode='w',format=tarfile.USTAR_FORMAT) as t:
        dirs=set()
        for path,data in sorted(files.items()):
            for p in reversed(Path(path).parents):
                p=p.as_posix()
                if p=='.' or p in dirs:continue
                d=tarfile.TarInfo(p);d.type=tarfile.DIRTYPE;d.mode=0o755;d.mtime=MTIME;t.addfile(d);dirs.add(p)
            h=tarfile.TarInfo(path);h.size=len(data);h.mode=0o644;h.mtime=MTIME;t.addfile(h,io.BytesIO(data))
    return gzip.compress(out.getvalue(),mtime=MTIME)
def ar(parts):
    out=bytearray(b'!<arch>\n')
    for name,data in parts:
        # Exact member names, no trailing slash; accepted by webOS package verifier.
        out.extend(f'{name:<16}{MTIME:<12}{0:<6}{0:<6}{100644:<8}{len(data):<10}`\n'.encode('ascii'))
        out.extend(data)
        if len(data)%2:out.extend(b'\n')
    return bytes(out)
def build(out):
    (APP/'icon.png').write_bytes(png(80));(APP/'largeIcon.png').write_bytes(png(130))
    info=json.loads((APP/'appinfo.json').read_text());aid=info['id'];version=info['version']
    prefix=f'usr/palm/applications/{aid}'
    files={f'{prefix}/{p.name}':p.read_bytes() for p in APP.iterdir() if p.is_file()}
    files[f'usr/palm/packages/{aid}/packageinfo.json']=json.dumps({'id':aid,'version':version,'app':aid,'services':[]},indent=2).encode()
    control=f'Package: {aid}\nVersion: {version}\nArchitecture: all\nSection: misc\nPriority: optional\nMaintainer: MyHome TV\nDescription: MyHome TV launcher\nInstalled-Size: {sum(map(len,files.values()))//1024+1}\nwebOS-Package-Format-Version: 2\n'
    archive=ar([('debian-binary',b'2.0\n'),('control.tar.gz',tar({'control':control.encode()})),('data.tar.gz',tar(files))])
    out.mkdir(parents=True,exist_ok=True)
    file=out/f'{aid}_{version}_all.ipk';file.write_bytes(archive);print(file,hashlib.sha256(archive).hexdigest())
    return file
if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'dist')
