"""Blender 5.0 background render. Supply -- FIRST LAST NEW_DIR [OPTIX] after -P."""
import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
assert len(args) in (3,4),'Use -- FIRST LAST NEW_DIR [OPTIX]'
start,end=int(args[0]),int(args[1])
assert 1<=start<=end<=288
root=Path(args[2]).resolve()
sc=bpy.context.scene
assert sc.name=='AshStep' and sc.render.engine=='CYCLES' and sc.cycles.samples==24
if len(args)==4:
    assert args[3]=='OPTIX'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    devices=[d for d in prefs.devices if d.type=='OPTIX']
    assert devices,'Use CPU mode without OPTIX'
    for d in prefs.devices:d.use=(d==devices[0])
    sc.cycles.device='GPU'
    sc.cycles.denoiser='OPTIX'
else:
    sc.cycles.device='CPU'
    sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.use_persistent_data=False
for f in range(start,end+1):
    seq=(f-1)//72+1
    sc.frame_set(f)
    assert sc.camera.name==f'CAM.{seq:02d}'
    target=root/f'SH{seq:02d}'/f'Ash_{f:04d}.png'
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise FileExistsError(target)
    sc.render.filepath=str(target)
    bpy.ops.render.render(write_still=True)
    print('RENDER',f,sc.camera.name,target.name,target.stat().st_size)
