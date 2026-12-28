"""Loss-limited distribution copy plus lightweight review reels, made from RGB16 masters."""
from pathlib import Path
import argparse, tempfile, shutil, subprocess, os, csv
ROOT=Path(__file__).resolve().parents[1]
def cuts():
    with (ROOT/'shotlist.csv').open(encoding='utf-8-sig',newline='') as src:
        rows=list(csv.DictReader(src))
    for i,r in enumerate(rows):
        assert r['shot']==f'SH{i+1:02d}' and (int(r['first']),int(r['last']))==(1+72*i,72+72*i)
    assert len(rows)==4
    return rows
def make(exe,dest,render):
    def ff(*args):
        subprocess.run([exe,'-nostdin','-hide_banner','-loglevel','error','-xerror','-n',*map(str,args)],check=True)
    def encode(src,start,count,res,crf,dst):
        ff('-framerate',24,'-start_number',start,'-i',src,'-frames:v',count,'-an','-map_metadata',-1,
           '-vf','scale='+res+':flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
           '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264',
           '-pix_fmt','yuv420p','-threads',8,'-preset','medium','-crf',crf,'-g',72,
           '-force_key_frames','0,3,6,9','-movflags','+faststart+write_colr',dst)
    rows=cuts()
    dst=dest/'07_output'/'AshStep.mp4'
    dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='AshStep_') as td:
        for r in rows:
            for f in range(int(r['first']),int(r['last'])+1):
                p=render/r['shot']/f'Ash_{f:04d}.png'
                q=Path(td)/p.name
                try:os.link(p,q)
                except OSError:shutil.copyfile(p,q)
        encode(Path(td)/'Ash_%04d.png',1,288,'1280:720',15,dst)
    print('MASTER 1280x720 24fps 288 frames')
    for r in rows:
        src=render/r['shot']/'Ash_%04d.png'
        pr=dest/'08_preview'/r['shot']
        pr.mkdir(parents=True,exist_ok=True)
        encode(src,int(r['first']),72,'640:360',26,pr/'proxy.mp4')
        ff('-framerate',24,'-start_number',r['first'],'-i',src,'-vf',
           "select='eq(n,0)+eq(n,35)+eq(n,71)',scale=640:360:flags=lanczos,format=rgb24,tile=3x1",
           '-frames:v',1,'-map_metadata',-1,'-update',1,pr/'contact.png')
        print(r['shot'],'640x360 24fps 72 frames + contact')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ffmpeg',default='ffmpeg')
    p.add_argument('--out',type=Path,default=ROOT.parent/'AshStep-rebuild')
    p.add_argument('--render',type=Path,default=ROOT/'04_render')
    a=p.parse_args()
    make(a.ffmpeg,a.out.resolve(),a.render.resolve())
