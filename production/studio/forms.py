"""Grouped, local-space solids for the Yuanmingyuan scale model."""
import bpy
from math import cos,sin,pi,sqrt,tau
from mathutils import Vector
import numpy as np

MAT={}
def linear(c):
    return tuple(((int(c[i:i+2],16)/255.+.055)/1.055)**2.4 for i in range(0,6,2))+(1.,)

def material(k, name, hexcode, rough=.71, metal=0, var=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color=linear(hexcode)
    m.roughness=rough
    m.metallic=metal
    m.use_nodes=True
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if k=='water':
        bs.inputs['IOR'].default_value=1.56
        bs.inputs['Coat Weight'].default_value=.63
        bs.inputs['Coat Roughness'].default_value=.068
    if var:
        c1,c2,scale,bump=var
        def node(kind,x,y):
            ob=nt.nodes.new('ShaderNode'+kind)
            ob.location=x,y
            return ob
        def link(src,op,dst,ip):
            nt.links.new(src.outputs[op],dst.inputs[ip])
        tc=node('TexCoord',-1100,200)
        noise=node('TexNoise',-840,200)
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=4
        noise.inputs['Roughness'].default_value=.6
        link(tc,'Object',noise,'Vector')
        ramp=node('ValToRGB',-535,210)
        for ix,col in enumerate((c1,c2)):
            ramp.color_ramp.elements[ix].position=[.22,.78][ix]
            ramp.color_ramp.elements[ix].color=linear(col)
        link(noise,'Fac',ramp,'Fac')
        link(ramp,'Color',bs,'Base Color')
        if bump:
            fine=node('TexNoise',-840,-220)
            fine.inputs['Scale'].default_value=.93 if k=='water' else 4.1
            fine.inputs['Detail'].default_value=3.0
            fine.inputs['Roughness'].default_value=.48
            vec=node('VectorMath',-1100,-260)
            vec.operation='MULTIPLY'
            vec.inputs[1].default_value=(.52,2.25,1) if k=='water' else (1,1,1)
            link(tc,'Object',vec,0)
            link(vec,0,fine,'Vector')
            bp=node('Bump',-320,-155)
            bp.inputs['Strength'].default_value=.19 if k=='water' else .35
            bp.inputs['Distance'].default_value=bump
            link(fine,'Fac',bp,'Height')
            link(bp,'Normal',bs,'Normal')
    MAT[k]=m
    return m

def palette():
    rows=[
    ('gold','琉璃 · 琥珀黄','E79925',.33,.12),('ridge','琉璃 · 亮黄脊','FFCA58',.29,.14),
    ('teal','琉璃 · 孔雀青','237572',.32,.11),('jade','琉璃 · 翡翠脊','55A59A',.32,.12),
    ('slate','瓦 · 黛青','475563',.55,.05),('bronze','铜 · 鎏金','FCBF57',.28,.63),
    ('red','漆 · 朱砂','B63721',.43),('claret','漆 · 暗朱','75271F',.54),
    ('wood','木 · 栗色','74412B'),('cyan','彩画 · 石绿','278F82',.48),('blue','彩画 · 石青','154562',.46),
    ('ivory','汉白玉','F3E7CE',.48),('stone','花岗石','BDB8A8'),('wall','粉墙','F4DEBA'),
    ('ink','墨色','2F2623'),('glass','深色窗','233A43',.24,.14),('paper','窗纸','F6C886'),
    ('pool','泉池','55AAA7',.15,.1),('spray','水柱','D2F8F5',.22,.04),
    ('grass','草甸','859D59',.9,0,('526D42','B5BB68',.13,.12)),
    ('hedge','黄杨','487035'),('sand','黄土 · 园路','D4B681',.86,0,('BB9E6F','EAD29C',.75,.05)),('rose','胭脂','DF6781'),
    ('bark','树皮','543D2F'),('sandstone','湖岸 · 驳石','A99979',.91,0,('716953','C9BB95',.65,.12)),
    ('water','福海 · 松石水','33898D',.102,.33,('0F5159','43968A',.047,.072)),
    ('glint','微澜','8ABEB0',.2,.22),('rock1','湖石 · 太湖青','69716A',.92),('rock2','湖石 · 皴石','8C8D78',.89),
    ('rock3','湖石 · 月白','A9A892',.89),('rock4','湖石 · 水墨','505951',.9),('path','院面 · 灰金砖','B4A788',.88,0,('988E79','DBCBAB',1.5,.038)),
    ('plinth','底座 · 紫檀漆','422623',.38,.09),('brass','底座 · 包铜','C99447',.31,.65),
    ('base','展台 · 象牙','E1D6BC',.87),('brick','宫墙 · 宫红','B45138'),('leaf','荷叶','5E8F45'),('bud','菡萏','F6B5AE'),
    ('leaf2','浮萍','94AC59'),('bridge','桥 · 素石','DDCFB3',.86,0,('C0B393','F5EACE',1.5,.035))]
    for r in rows: material(*r)
    foliage={
        'pine':('油松','143E32 245A3B 497243'),'oak':('槐','2C5838 54803D 86A44E'),
        'maple':('枫','982F1C CA4821 EF732E'),'willow':('柳','4D7730 86AA45 B7C955'),
        'cypress':('柏','173F36 26604A 488063'),'apricot':('杏','BF6558 F59B84 FFD5BD'),
        'ginkgo':('银杏','C57F24 ECB532 F9D462')}
    for k,(title,colors) in foliage.items():
        for i,c in enumerate(colors.split()):material(k+str(i+1),title+' · '+'阴中阳'[i],c,.88)

def collection(name,parent=None):
    col=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col

def mesh_data(name,v,f,mats,indices=None,smooth=None):
    me=bpy.data.meshes.new(name)
    if len(v)==0: raise ValueError(name+' empty mesh')
    me.from_pydata(v,[],f)
    for key in mats:me.materials.append(MAT[key])
    if indices is not None:me.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    if smooth is not None:me.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype=np.bool_))
    me.update()
    return me

def put(col,me,name,loc=(0,0,0),ang=0.,sc=1.):
    o=bpy.data.objects.new(name,me)
    col.objects.link(o)
    o.location=loc
    o.rotation_euler[2]=ang
    o.scale=(sc,sc,sc) if isinstance(sc,(float,int)) else sc
    return o

class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.ids=[];self.ms={};self.sm=[]
    def mesh(self,verts,faces,mat,smooth=False):
        off=len(self.v)
        self.v.extend(verts)
        n=len(self.f)
        self.f.extend(tuple(off+i for i in face) for face in faces)
        cnt=len(self.f)-n
        self.ids.extend([self.ms.setdefault(mat,len(self.ms))]*cnt)
        self.sm.extend([smooth]*cnt)
    def data(self,name):
        return mesh_data(name,self.v,self.f,self.ms.keys(),self.ids,self.sm)
    def done(self,col,name,loc=(0,0,0),ang=0.,sc=1.):
        return put(col,self.data(name),name,loc,ang,sc)
    def box(self,center,size,mat,angle=0):
        x,y,z=center
        a,b,h=[q*.5 for q in size]
        co,si=cos(angle),sin(angle)
        pts=[(x+u*co-v*si,y+u*si+v*co,z+t) for t in (-h,h) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))]
        self.mesh(pts,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),mat)
    def beam(self,p1,p2,radius,mat,n=8,r2=None):
        u,v=Vector(p1),Vector(p2)
        w=v-u
        if w.length<1e-6:return
        w.normalize()
        a=w.orthogonal().normalized()
        b=w.cross(a)
        rings=[a*cos(tau*i/n)+b*sin(tau*i/n) for i in range(n)]
        pts=[tuple(p+vec*r) for p,r in [(u,radius),(v,radius if r2 is None else r2)] for vec in rings]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.mesh(pts,faces,mat)
    def line(self,points,radius,mat,n=6,closed=False):
        pts=[Vector(p) for p in points]; N=len(pts)
        if N<2:return
        v=[];f=[];a=None
        for j,p in enumerate(pts):
            t=(pts[(j+1)%N if closed else min(N-1,j+1)]-pts[(j-1)%N if closed else max(j-1,0)]).normalized()
            if t.length<.01: t=Vector((0,0,1))
            if a is None or abs(a.dot(t))>.997:a=t.orthogonal().normalized()
            b=t.cross(a).normalized();a=b.cross(t)
            v.extend(tuple(p+radius*(a*cos(tau*i/n)+b*sin(tau*i/n))) for i in range(n))
            if j or closed:
                k=(j-1)%N
                f.extend((k*n+i,k*n+(i+1)%n,j*n+(i+1)%n,j*n+i) for i in range(n))
        if not closed:f.extend((tuple(reversed(range(n))),tuple(range(n*N-n,n*N))))
        self.mesh(v,f,mat)
    def ball(self,center,radii,mat,seg=8,rings=4):
        x,y,z=center
        if isinstance(radii,(int,float)):radii=(radii,)*3
        a,b,h=radii
        v=[(x,y,z-h)]
        f=[]
        for j in range(1,rings):
            lat=pi*(j/rings-.5)
            v.extend((x+a*cos(lat)*cos(tau*i/seg),y+b*cos(lat)*sin(tau*i/seg),z+h*sin(lat)) for i in range(seg))
            if j==1:f.extend((0,1+(i+1)%seg,1+i) for i in range(seg))
            else:
                m=1+(j-2)*seg
                f.extend((m+i,m+(i+1)%seg,m+seg+(i+1)%seg,m+seg+i) for i in range(seg))
        m=len(v)-seg
        f.extend((m+i,m+(i+1)%seg,len(v)) for i in range(seg))
        v.append((x,y,z+h))
        self.mesh(v,f,mat)
