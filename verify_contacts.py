"""AshStep 1.1. Evaluate skinned triangles after animation, one integer frame at a time.
Blender 5.0.0, background mode. Read only. No add-ons or assets required.
Tests this topology. A change of mesh order or design requires updating the group map.
"""
import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree
sc=b.context.scene
obs=b.data.objects
class Part:
    def __init__(self,ids,tri):
        self.ids=ids;self.tri=tri;self.faces=tri.tolist()
    def pose(self,vs):
        self.v=vs[self.ids];self.lo=self.v.min(axis=0);self.hi=self.v.max(axis=0);self._b=None
    @property
    def bvh(self):
        if self._b is None:self._b=BVHTree.FromPolygons(self.v.tolist(),self.faces,all_triangles=True)
        return self._b
templates={}
allgroups={}
def groups(key,ev):
    m=ev.data
    m.calc_loop_triangles()
    tri=np.empty(3*len(m.loop_triangles),np.int32)
    m.loop_triangles.foreach_get('vertices',tri)
    tri=tri.reshape(-1,3)
    if key in ['V','W']:
        labels=np.array([ev.vertex_groups[v.groups[0].group].name for v in m.vertices])
        if key=='V':
            head=np.where(labels=='Head')[0]
            # Crown, lip bands, ribs, cap and ring of the Vesper hat.
            hat=head[-1040:]
            assert len(hat)==1040
            labels[hat]='Hat'
        assert (labels[tri]==labels[tri[:,0],None]).all()
    elif key=='D':
        # Three five-sided, extruded blade panels after handle, pommel and guard.
        blade=np.array([v.index>=len(m.vertices)-30 for v in m.vertices])
        assert (blade[tri]==blade[tri[:,0],None]).all()
        ts=np.where(blade[tri[:,0]],'Blade','Hilt')
        assert min(m.vertices[i].co.x for i in np.where(blade)[0])>.0999
        assert len(np.unique(tri[ts=='Blade']))==30
    else:labels=np.repeat('mesh',len(m.vertices))
    if key!='D':ts=labels[tri[:,0]]
    d={}
    for lab in np.unique(ts):
        sub=tri[ts==lab]
        ids,local=np.unique(sub.flatten(),return_inverse=True)
        name=key+'.'+lab
        d[name]=Part(ids,local.reshape(-1,3))
    allgroups.update(d)
    return d
def pose(f):
    sc.frame_set(f);dg=b.context.evaluated_depsgraph_get()
    for key,name in [('V','Skin.Vesper'),('W','Skin.Warden'),('D','PR.Kestrel'),('P','PR.Lance'),('VS','Sleeve.Vesper'),('WS','Sleeve.Warden')]:
        ev=obs[name].evaluated_get(dg)
        if key not in templates:templates[key]=groups(key,ev)
        mat=np.array(ev.matrix_world)
        xyz=np.empty(3*len(ev.data.vertices),np.float32)
        ev.data.vertices.foreach_get('co',xyz)
        vs=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
        for n,p in templates[key].items():p.pose(vs)
def pair(x,y):
    return tuple(sorted((x,y)))
# Named attachments only. Adjacent rigid joint shells and cloth seams are designed to meet.
attached=set()
def joint(prefix,parent,children):
    for child in children.split():attached.add(pair(prefix+'.'+parent,prefix+'.'+child))
for p in ('V','W'):
    joint(p,'Chest','Head Hips UpperL UpperR')
    for arm in ('L','R'):
        joint(p,'Hips','Thigh'+arm)
        joint(p,'Thigh'+arm,'Shin'+arm)
        joint(p,'Shin'+arm,'Boot'+arm)
        joint(p,'Upper'+arm,'Fore'+arm)
        joint(p,'Fore'+arm,'Hand'+arm if p=='W' or arm=='L' else 'Hand')
    attached.add(pair(p+'S.mesh',p+'.ForeR'))
    attached.add(pair(p+'S.mesh',p+'.HandR' if p=='W' else p+'.Hand'))
joint('V','Chest','Cloak1 Silk0.0 Silk1.0 Belt')
joint('V','Belt','Hips')
joint('V','Head','Hat')
joint('V','Cloak1','Cloak2')
joint('V','Cloak2','Cloak3')
for strip in ('Silk0.','Silk1.'):
    joint('V',strip+'0',strip+'1')
    joint('V',strip+'1',strip+'2')
grips={pair('V.Hand','D.Hilt'),pair('W.HandL','P.mesh'),pair('D.Blade','D.Hilt')}
target=pair('D.Blade','W.Chest')
def verify():
    assert sc.name=='AshStep' and (sc.frame_start,sc.frame_end)==(1,288)
    hit=[]
    errors=[]
    floor=1e6
    peak_e=peak_h=peak_t=0.0
    previous={}
    for f in range(1,289):
        pose(f)
        items=list(allgroups.items())
        assert len(items)==46,len(items)
        lo=np.array([p.lo for k,p in items])
        hi=np.array([p.hi for k,p in items])
        floor=min(floor,float(lo[:,2].min()))
        assert lo[:,2].min()>=-1e-5,('Below stage',f)
        boxes=np.all(lo[:,None,:]<=hi[None,:,:],axis=2)
        present=set()
        for j,k in np.argwhere(np.triu(boxes & boxes.T,1)):
            n,x=items[j]
            m,y=items[k]
            key=pair(n,m)
            if key in attached:continue
            if x.bvh.overlap(y.bvh):
                present.add(key)
                if key==target:hit.append(f)
                elif key not in grips:errors.append((f,key))
        assert grips<=present,('Missing grip or joint',f,grips-present)
        rig=obs['Rig.Vesper']
        points=[rig.matrix_world @ rig.pose.bones['Fore'+side].head for side in 'LR']
        points.extend([obs['Socket.Blade'].matrix_world.translation.copy(),obs['Tip'].matrix_world.translation.copy()])
        if f not in (1,92):
            d=[(a-z).length for a,z in zip(previous,points)]
            peak_e=max(peak_e,d[0],d[1])
            peak_h=max(peak_h,d[2])
            peak_t=max(peak_t,d[3])
        previous=points
    print(f'CONTACT frames=288 groups={len(items)} unexpected_pairs_by_frame={len(errors)} floor_min_mm={1000*floor:.3f}')
    assert not errors,errors[:20]
    assert hit==list(range(112,146)),hit
    assert peak_e<.145 and peak_h<.145 and peak_t<.19,(peak_e,peak_h,peak_t)
    print('CONTACT blade_armour=112-145 grip_frames=288')
    print(f'MOTION max_step_mm elbow={1000*peak_e:.1f} blade_socket={1000*peak_h:.1f} tip={1000*peak_t:.1f} exempt=91->92')
    print('CONTACT PASS')
if __name__=='__main__':verify()
