"""Run in Blender background mode. No save, filesystem changes or add-ons."""
import bpy as b
from mathutils import Quaternion
from bpy_extras.object_utils import world_to_camera_view
from math import isclose
sc=b.context.scene
ob=b.data.objects
r=sc.render
a=ob['Rig.Vesper']
g=ob['Rig.Warden']
ctrl=ob['CTRL.Skill']
ghost=ob['Echo.091']
socket=ob['Socket.Blade']
w=b.data.materials['Wisp'].node_tree
gn=ghost.modifiers[0].node_group
def pos(n):return ob[n].matrix_world.translation.copy()
def bone(name,point='head'):
    return a.matrix_world @ getattr(a.pose.bones[name],point)
def sep():return (pos('Seam')-pos('Tip')).length
def value(nt):return nt.nodes['Dissolve'].inputs[1].default_value
def state():
    return tuple(round(x,6) for x in (*pos(a.name),*pos(g.name),*pos('Tip'),*pos('Seam'),
        ctrl['Dissolve'],value(w),value(gn),ctrl['Impact'],ghost.hide_render))
def check():
    assert (sc.frame_start,sc.frame_end,r.fps,r.fps_base)==(1,288,24,1)
    assert r.engine=='CYCLES' and sc.cycles.samples==24 and sc.view_settings.view_transform=='AgX'
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1280,720,100)
    assert (r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth)==('PNG','RGB','16')
    assert r.filepath.replace(chr(92),'/')=='//../04_render/SH02/Ash_'
    assert (sc.unit_settings.system,sc.unit_settings.scale_length)==('METRIC',1)
    assert sorted((m.frame,m.name,m.camera.name) for m in sc.timeline_markers if m.camera)==[
        (1+i*72,f'SH{i+1:02d}',f'CAM.{i+1:02d}') for i in range(4)]
    assert not list(b.utils.blend_paths(absolute=True,packed=False)) and not b.data.libraries
    assert not b.data.texts and not b.data.sounds and not b.data.cache_files
    assert not [i for i in b.data.images if i.source=='FILE' and not i.packed_file]
    assert not any(n.type=='SIMULATION_INPUT' for n in gn.nodes)
    print('ASH Blender',b.app.version_string,'external=0 libraries=0 scripts=0 cameras=4 1280x720 RGB16 24fps Cycles24 AgX')
    assert socket.parent==a and socket.parent_type=='BONE' and socket.parent_bone=='Hand'
    assert ob['Seam'].parent==g and ob['Seam'].parent_bone=='Chest' and ob['Socket.Hit'].parent==ob['Seam']
    assert all(ob[x].parent==socket for x in ['PR.Kestrel','Tip','Arc.Core and veil','Arc.Glint','Arc.Filings'])
    for name,rig in [('Vesper',a),('Warden',g)]:
        skin,sleeve=ob['Skin.'+name],ob['Sleeve.'+name]
        for o in [skin,sleeve]:
            assert any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)
            assert all(abs(sum(j.weight for j in v.groups)-1)<1e-5 for v in o.data.vertices)
            assert all(rig.pose.bones.get(v.name) for v in o.vertex_groups)
        mixed=sum(sum(1 for j in v.groups if j.weight>1e-5)>1 for v in sleeve.data.vertices)
        assert mixed>0
        print(f'ASH {name} bones={len(rig.data.bones)} skin={len(skin.data.vertices)} sleeve={len(sleeve.data.vertices)} blended={mixed}')
    assert not ghost.parent and ghost['frame_reference']==91
    assert set(('Charge','Shift','Impact','Slash','Dissolve')).issubset(ctrl.keys())
    assert {n.type for n in gn.nodes} >= {'DISTRIBUTE_POINTS_ON_FACES','INSTANCE_ON_POINTS','JOIN_GEOMETRY'}
    keys={}
    dmax=0.0
    gaps=[]
    contact=[]
    fixed=ghost.matrix_world.copy()
    for f in range(1,289):
        sc.frame_set(f)
        assert sc.camera.name==f'CAM.{1+(f-1)//72:02d}'
        dmax=max(dmax,(bone('Hand','tail')-pos('Socket.Blade')).length)
        assert (pos('Socket.Hit')-pos('Seam')).length<1e-6
        assert ghost.matrix_world==fixed
        assert abs(value(w)-ctrl['Dissolve'])<1e-5 and abs(value(gn)-ctrl['Dissolve'])<1e-5
        assert ghost.hide_render==(ctrl['Dissolve']>=1.28)
        if f in [91,92,111,112,132]:keys[f]=state()
        if f==91:
            origin=bone('Chest')
            assert abs(pos(a.name).x+2.4)<.001 and ghost.hide_render
            src=ob['Skin.Vesper'].evaluated_get(b.context.evaluated_depsgraph_get())
            err=max((src.matrix_world @ v.co-fixed @ ghost.data.vertices[v.index].co).length for v in src.data.vertices)
            assert err<1e-5,err
        if f==92:assert abs(pos(a.name).x-1)<.001 and not ghost.hide_render
        if 92<=f<=112:
            xy=[world_to_camera_view(sc,sc.camera,p) for p in (origin,bone('Chest'))]
            assert all(0<p.x<1 and 0<p.y<1 and p.z>0 for p in xy)
            gaps.append((xy[1].x-xy[0].x)*r.resolution_x)
        if f==111:assert ctrl['Impact']==0 and sep()>.005
        if f==112:
            dist=sep()
            assert dist<=.005 and ctrl['Impact']==1 and not ghost.hide_render
        if 112<=f<=145:contact.append(sep())
        if f==132:assert ghost.hide_render
    assert dmax<1e-5 and min(gaps)>0
    for f in [132,91,112,92,111]:
        sc.frame_set(f)
        assert keys[f]==state()
    print(f'ASH frames=288 camera_errors=0 socket_max_mm={1000*dmax:.6f} snapshot_max_mm={1000*err:.6f}')
    print(f'ASH F91_X={keys[91][0]:.3f} F92_X={keys[92][0]:.3f} fixed_echo=1 both_in_frame={len(gaps)} min_dx_px={min(gaps):.2f}')
    print(f'ASH F112_tip_seam_mm={1000*dist:.6f} F112-145_peak_mm={1000*max(contact):.5f} F132_hidden=1 random_seek=PASS')
    sc.frame_set(112)
    tip=pos('Tip')
    glint=pos('Arc.Glint')
    pb=a.pose.bones['Hand']
    pb.rotation_quaternion=pb.rotation_quaternion @ Quaternion((0,0,1),.23)
    b.context.view_layer.update()
    moved=(pos('Tip')-tip).length
    follow=(pos('Arc.Glint')-glint).length
    assert moved>.01 and follow>.01 and ghost.matrix_world==fixed
    sc.frame_set(111)
    sc.frame_set(112)
    assert keys[112]==state()
    curves=ctrl.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
    fc=next(c for c in curves if c.data_path=='["Dissolve"]')
    pt=next(k for k in fc.keyframe_points if k.co.x==132)
    pt.co.x+=8
    fc.update()
    for f in (111,112,132,140):
        sc.frame_set(f)
        if f<132:assert keys[f]==state()
        if f==132:assert not ghost.hide_render
        if f==140:assert ghost.hide_render
    print(f'ASH wrist_tip_delta_mm={moved*1000:.2f} glint_delta_mm={follow*1000:.2f} shift_end=132->140 impact=112 PASS')
    print('ASH PASS')
if __name__=='__main__':check()
