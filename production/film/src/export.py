"""Export evaluated film cameras and indexed, reusable model parts from Blender."""
import os,sys,struct,bpy
from pathlib import Path
import numpy as np
if 'root' not in globals():
    root=Path(__file__).resolve().parent.parent;os.chdir(root);sys.path.insert(0,str(root/'src'))
from story import *
(root/'work').mkdir(exist_ok=True)
sc=bpy.context.scene;sc.frame_set(1)
def attr(seq,key,n,dt):
    v=np.empty(len(seq)*n,dt);seq.foreach_get(key,v)
    return v.reshape(-1,n) if n>1 else v
def family(m):
    n=m.name
    if n.startswith('西山'):return 14
    if '松石水' in n:return 1
    if n.startswith('泉池'):return 2
    if n.startswith('水柱'):return 3
    if n in ['窗纸','深色窗']:return 4
    if '琉璃' in n or '瓦 ·' in n:return 5
    if n in ['漆 · 朱砂','漆 · 暗朱','木 · 栗色','宫墙 · 宫红']:return 6
    if n.startswith('铜'):return 7
    if n[:1] in '柳松槐柏枫杏' or n.startswith(('油松','银杏')):return 8
    if n=='草甸':return 9
    if n in ['荷叶','浮萍','菡萏']:return 10
    if n=='微澜':return 11
    if n.startswith('湖石') or n in ['花岗石','汉白玉','粉墙','桥 · 素石','院面 · 灰金砖','湖岸 · 驳石','黄土 · 园路']:return 12
    return 0
cache={};nv=0
batches=[]
with open('work/park.geo','wb') as file:
    for o in sc.objects:
        if o.type!='MESH' or (o.hide_render and not o.get('era')):continue
        d=o.data;tri=d.loop_triangles
        if len(tri)==0:continue
        if d.name not in cache:
            p=attr(d.vertices,'co',3,'f');ind=attr(tri,'vertices',3,'i');pol=attr(tri,'polygon_index',1,'i')
            mat=attr(d.polygons,'material_index',1,'i')[pol]
            s=attr(d.polygons,'use_smooth',1,'?')[pol]
            nm=attr(d.polygons,'normal',3,'f')[pol]
            palette=np.array([[*(np.power(np.clip(np.array(m.diffuse_color[:3]),.0001,1.),1/2.2)*255+.5).astype(int),family(m)] for m in d.materials],np.uint8)
            a=np.empty((len(tri),3,8),np.float32)
            a[:,:,:3]=p[ind];a[:,:,3:6]=nm[:,None,:]
            if s.any():a[s,:,3:6]=attr(d.vertices,'normal',3,'f')[ind[s]]
            a[:,:,6]=palette[mat].copy().view('f').reshape(-1,1)
            a[:,:,7]=np.array([m.roughness for m in d.materials])[mat,None]
            groups=[0,len(tri)]
            if len(tri)>18000 and np.max(np.ptp(p,0))>55:
                xy=np.floor(a[:,:,:2].mean(axis=1)/32).astype('i')
                idx=xy[:,0]*256+xy[:,1];order=np.argsort(idx)
                a=a[order];groups=[0]+list(np.flatnonzero(np.diff(idx[order]))+1)+[len(tri)]
            cache[d.name]=[]
            for f,l in zip(groups,groups[1:]):
                chunk=a[f:l,:,:3].reshape(-1,3)
                cache[d.name].append((nv+f*3,(l-f)*3,chunk.min(0),chunk.max(0)))
            nv+=len(tri)*3
            a.tofile(file)
        m=np.array(o.matrix_world,dtype='f')
        if o.get('era')==2:m[:3,3]=o.location
        motion=o.get('motion',0)
        if motion:m[:3,3]=0;m[:3,:3]=np.array(__import__('mathutils').Matrix.Rotation(o.rotation_euler.z,3,'Z'))
        flag=0
        if o.name.startswith('水 ·'):flag=1
        if o.name.startswith('西山'):flag=2
        if o.name.startswith('御舟') or o.name.startswith('乌篷'):flag=3
        for start,count,lo,hi in cache[d.name]:
            mid=m[:3,:3]@((lo+hi)/2)+m[:3,3]; ext=np.abs(m[:3,:3])@((hi-lo)/2)
            batches.append(struct.pack('<4I24f',start,count,o.get('era',0),motion,*mid,flag,*ext,.0,*m.T.ravel()))
open('work/park.batch','wb').write(b''.join(batches))
print('Geometries',nv//3,len(batches),flush=True)
exec((root/'src/track.py').read_text())
