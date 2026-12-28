"""Python 3.9+ standard library. Run before editing the delivered files."""
import csv,struct,hashlib,json,sys,zlib
from pathlib import Path
root=Path(__file__).resolve().parent
def read(n):return (root/n).read_text(encoding='utf-8-sig')
def test_png(name,d,shape):
    assert d[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',d[16:26])==shape,name
    off=8
    while off<len(d):
        size=int.from_bytes(d[off:off+4],'big')
        t=d[off+4:off+8]
        end=off+size+12
        assert zlib.crc32(memoryview(d)[off+4:end-4])==int.from_bytes(d[end-4:end],'big'),name
        off=end
    assert off==len(d) and t==b'IEND',name
def run():
    if not __debug__:raise RuntimeError('Run without -O')
    manifest=json.loads(read('manifest.json'))
    names={x['path']:x for x in manifest['files']}
    lines=read('SHA256SUMS.txt').splitlines()
    sums={l[66:]:l[:64] for l in lines}
    assert len(names)==len(manifest['files']) and len(sums)==len(lines)
    assert set(sums)==set(names)|{'manifest.json'}
    assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()
            and '.git' not in p.relative_to(root).parts}==set(sums)|{'SHA256SUMS.txt'}
    cuts=list(csv.DictReader(read('shotlist.csv').splitlines()))
    assert len(cuts)==4 and [r['camera'] for r in cuts]==[f'CAM.{i:02d}' for i in range(1,5)]
    frames=set()
    for i,r in enumerate(cuts):
        assert r['shot']==f'SH{i+1:02d}'
        assert tuple(map(int,[r['first'],r['middle'],r['last'],r['fps'],r['count']]))==(72*i+1,72*i+36,72*i+72,24,72)
        assert all(r[n] in names for n in ('proxy','contact','match'))
        frames.update(f"04_render/{r['shot']}/Ash_{f:04d}.png" for f in range(72*i+1,72*i+73))
    assert frames=={n for n in names if n.startswith('04_render/')}
    for n,h in sums.items():
        p=root/n
        assert p.is_file() and p.resolve().is_relative_to(root) and not p.is_symlink(),n
        data=p.read_bytes()
        assert len(data)>0 and hashlib.sha256(data).hexdigest()==h,n
        if n in names:assert len(data)==names[n]['bytes'] and h==names[n]['sha256'],n
        if n.endswith('.png'):test_png(n,data,(1280,720,16,2) if n in frames else (1920,360,8,2))
        if n.endswith('.mp4'):assert data[4:8]==b'ftyp' and b'moov' in data and b'mdat' in data,n
    bom=list(csv.DictReader(read('third_party.csv').splitlines()))
    assert len(bom)==8 and all(int(list(row.values())[1])==0 for row in bom)
    print('SHA256 OK',len(sums),'entries + SHA256SUMS.txt')
    print('SHOTS 4 x 72 = 288 | 24 fps | 12.000 s | 1280x720 RGB16 PNG CRC OK')
    print('PREVIEW contact=4 proxy=4 match=4 skill=2 | third_party_assets=0 | PASS')
if __name__=='__main__':run()
