from pathlib import Path
import sys,os,struct,math
import bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
os.chdir(root);sys.path[:0]=[str(root/'src'),str(root.parent/'studio')]
from story import *
(root/'blender').mkdir(exist_ok=True)
from forms import Geo,MAT,collection
sc=bpy.context.scene
sc.frame_set(2);sc.name='一水长明 · 圆明园'
sc.timeline_markers.clear()
sc.frame_start=1;sc.frame_end=2880;sc.render.fps=24;sc.render.fps_base=1.0
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
sc.render.filepath='//../work/film_'
for o in list(bpy.data.objects):
    if o.name.startswith('西山 ·'):
        o.animation_data_clear();o.hide_render=False;o.hide_set(False)
    if o.name.startswith(('台面 ·','展厅 ·','紫檀嵌铜','水上碎金')):o.hide_render=True;o.hide_set(True)
    if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
def key_hide(o,first,second):
    o.hide_render=first;o.keyframe_insert(data_path='hide_render',frame=1)
    o.hide_render=second;o.keyframe_insert(data_path='hide_render',frame=2353)
    o.hide_viewport=first;o.keyframe_insert(data_path='hide_viewport',frame=1)
    o.hide_viewport=second;o.keyframe_insert(data_path='hide_viewport',frame=2353)
def mt(n):return bpy.data.materials[n]
for k,n in zip(['ivory','stone','bridge','rock1','rock2','rock3','rock4','sand','path','grass','ink','wood','bark','hedge','wall','claret','bronze'],['汉白玉','花岗石','桥 · 素石','湖石 · 太湖青','湖石 · 皴石','湖石 · 月白','湖石 · 水墨','黄土 · 园路','院面 · 灰金砖','草甸','墨色','木 · 栗色','树皮','黄杨','粉墙','漆 · 暗朱','铜 · 鎏金']):
    MAT[k]=mt(n)
film=collection('〇　《一水长明》摄影与遗址')
if (root/'src/ruin.py').exists():
    from ruin import ruins
    g=Geo();ruins(g)
    ob=g.done(film,'大水法与远瀛观 · 遗址意象',(162,109,1.465));ob['era']=2
    key_hide(ob,True,False)
old=next(c for c in bpy.data.collections if c.name.startswith('乙'))
print('Historic objects',len(old.all_objects),flush=True)
for o in list(old.all_objects):
    if o.type=='MESH' and not (o.name.split('.')[0] in ['松','柏','槐','山杏','枫','银杏','柳']):
        o['era']=1;key_hide(o,False,True)
# Open a navigable lane through the lotus leaves for the skiff.
import bmesh
lily=next(o for o in sc.objects if o.name.startswith('芙蕖'))
bm=bmesh.new();bm.from_mesh(lily.data)
remove=[v for v in bm.verts if v.co.y < -81 and abs(v.co.x-113.5-(v.co.y+102.5)*.087)<3.45]
bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(lily.data);bm.free()
# Trim the three crowns directly above the two camera paths on the film copy.
trims=0
for o in sc.objects:
    if o.type=='MESH' and any((o.location-Vector(p)).length<.002 for p in [(36.8,9.5,1.27),(-11.725518,-65.53187,1.309625),(-6.4389753,-65.74736,1.293534)]):
        print('Clearance',o.name,tuple(o.location),flush=True)
        o.scale*=.48 if o.location.x>0 else .61
        trims+=1
assert trims==3,trims
boats=[]
for o in sc.objects:
    if o.name.startswith('乌篷舟') and o.location.x>100 and o.location.y<-100:boats.append((1,o,boat1,math.pi*.5-.087))
    if o.name.startswith('御舟') and abs(o.location.x+17)<1:boats.append((2,o,boat2,.2993))
print('Moving',[(i,o.name) for i,o,f,a in boats],flush=True)
assert len(boats)==2
for j,o,fun,a in boats:
    o['motion']=j;o.rotation_euler.z=a
    for fr in list(range(0,2880,5))+[2879]:
        o.location=fun(fr/24)
        o.rotation_euler.x=.016*math.sin(fr/12+j)
        o.rotation_euler.y=.008*math.cos(fr/18+j)
        o.keyframe_insert('location',frame=fr+1);o.keyframe_insert('rotation_euler',frame=fr+1)
cams=[]
for j,v in enumerate(shots):
    name=f'{j+1:02} · {v[1]}'
    d=bpy.data.cameras.new(name);d.clip_start=.048;d.clip_end=1600;d.sensor_width=36;d.passepartout_alpha=1
    c=bpy.data.objects.new(name,d);film.objects.link(c);c.rotation_mode='QUATERNION';c.hide_set(True)
    cams.append(c);mark=sc.timeline_markers.new(name,frame=int(v[0]*24)+1);mark.camera=c
    end=int((shots[j+1][0] if j+1<len(shots) else 120)*24)
    for fr in sorted(set(list(range(int(v[0]*24),end,4))+[end-1])):
        _,eye,cen,lens,sun,field,dof,focus,*_=camera(fr/24)
        c.location=eye;c.rotation_quaternion=Vector(cen-eye).to_track_quat('-Z','Y');d.lens=lens
        c.keyframe_insert('location',frame=fr+1);c.keyframe_insert('rotation_quaternion',frame=fr+1)
        d.keyframe_insert('lens',frame=fr+1);d.dof.focus_distance=focus;d.dof.keyframe_insert('focus_distance',frame=fr+1)
sunobj=next(o for o in sc.objects if o.type=='LIGHT')
bg=sc.world.node_tree.nodes.get('Background')
for i,v in enumerate(shots):
    for t in [v[0],(shots[i+1][0] if i+1<len(shots) else 120)-1/24]:
        _,_,_,_,su,_,_,_,am,pm,night,lum=camera(t)
        fr=round(24*t)+1;sunobj.rotation_euler=(-Vector(su)).to_track_quat('-Z','Y').to_euler();sunobj.keyframe_insert('rotation_euler',frame=fr)
        sunobj.data.energy=3.6-3.5*night;sunobj.data.keyframe_insert('energy',frame=fr)
        bg.inputs['Strength'].default_value=.65-.56*night;bg.inputs['Strength'].keyframe_insert('default_value',frame=fr)
for nd in mt('福海 · 松石水').node_tree.nodes:
    if nd.type=='TEX_NOISE' and nd.inputs['Scale'].default_value>.6:
        nd.noise_dimensions='4D'
        for fr in (1,2880):
            nd.inputs['W'].default_value=fr*.008;nd.inputs['W'].keyframe_insert('default_value',frame=fr)
for tx in list(bpy.data.texts):bpy.data.texts.remove(tx)
tx=bpy.data.texts.new('一水长明 · 导演手记');tx.write('清代园林意象与遗址的艺术再现。\n第1—2880帧，24帧每秒。按时间轴标记切换机位。\n正片由本工程的网格、机位和舟船动画经 Metal 逐帧渲染。倒影、波浪、灯火、喷泉、天气与景深为电影着色效果，原生视图有差异。\n'+''.join('%02d:%02d   %s\n'%(s[0]//60,s[0]%60,s[1]) for s in shots))
sc['片名']='一水长明';sc['说明']='圆明园历史意象短片。清代盛景和今时遗迹均为美术推演。'
sc.frame_set(1273);sc.camera=cams[8]
print('Temporal sets',sum(o.get('era',0)==1 for o in sc.objects),sum(o.get('era',0)==2 for o in sc.objects),flush=True)
for ar in bpy.data.screens['Layout'].areas:
    if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/一水长明.blend'),compress=True)
exec((root/'src/export.py').read_text())
