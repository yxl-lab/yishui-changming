"""Distant, fully modelled ridge lines behind the table for the eye-level cameras."""
from garden import *
import os
from pathlib import Path

def scenery(parent):
    C=collection('远景 ｜ 分景镜头用西山衬景',parent)
    # Different ridge contours and increasing aerial perspective for each range.
    rng=Random(53)
    for j,(rad,zbase,col) in enumerate([(0,13,'648879'),(63,35,'829F94'),(144,61,'A2BBB9'),(242,95,'C8DADA')]):
        key='range'+str(j)
        m=material(key,'西山 · 第%d重'%(j+1),col,.94)
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=linear(col)
        p.inputs['Emission Strength'].default_value=.5+j*.18
        g=Geo()
        v=[];f=[]
        n=480
        for i in range(n):
            x=-1080+2160*i/(n-1)
            r=x+73*j
            y=180+rad+6*sin(r*.035)+10*cos(r*.073)
            z=zbase+(5+j*2)*sin(.041*r+1.6*j)+(4+4*j)*cos(.083*r)+(1.7+j)*sin(.14*r+13*j)+rng.uniform(-2.1,2.1)+cos(.302*r)*1.9
            for k,(dx,dy,frac) in enumerate([(0,-25,-.13),(-2,-19,.33),(3,-13,.62),(-2,-6,.85),(0,0,1),(0,17,.5),(0,32,-.13)]):
                zz=z*frac+rng.uniform(-1.4,1.4)
                v.append((x+dx+sin(x*.08+k)*2,y+dy,zz if frac>0 else -7))
                if k and i:
                    q=len(v)-1
                    f.extend([(q-8,q-1,q),(q-8,q,q-7)])
        g.mesh(v,f,key,True)
        ob=g.done(C,'西山 · %02d'%(j+1))
        ob.visible_shadow=False
        ob.hide_set(True)
        for t,hide in [(1,True),(2,False),(8,True),(9,False)]:
            ob.hide_render=hide;ob.keyframe_insert(data_path='hide_render',frame=t)
    return C

def nameplates():
    # Convert the local typeface to shallow solid lettering; the saved file needs no fonts.
    face=Path(os.environ.get('YMY_SIGN_FONT','/System/Library/Fonts/STHeiti Medium.ttc')).expanduser()
    font=bpy.data.fonts.load(str(face)) if face.is_file() else None
    if font is None:
        print('Skipping nameplate text. Set YMY_SIGN_FONT to a local Chinese typeface.')
    def label(parent,title,x,y,z,w):
        if font is None:return
        art=bpy.data.curves.new('金字 · '+title,'FONT')
        art.body=title[::-1];art.font=font;art.size=1
        art.align_x='CENTER';art.align_y='CENTER'
        art.extrude=.033;art.resolution_u=3
        art.materials.append(MAT['ridge'])
        ob=put(parent.users_collection[0],art,'御匾 · '+title)
        ob.parent=parent
        ob.rotation_euler=(pi/2,0,0)
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(art)
        if not me.vertices:return
        x0=min(v.co.x for v in me.vertices);x1=max(v.co.x for v in me.vertices)
        y0=min(v.co.y for v in me.vertices);y1=max(v.co.y for v in me.vertices)
        sc=w/max(.1,x1-x0)
        for v in me.vertices:
            v.co.x-=(x0+x1)*.5
            v.co.y-=(y0+y1)*.5
        ob=put(parent.users_collection[0],me,'御匾 · '+title,(x,y,z),0,sc)
        ob.parent=parent;ob.rotation_euler=(pi/2,0,0)
    names=[('仙山牌楼','蓬島瑤臺'),('海岳开襟 · 四面牌楼','海岳開襟'),('绮春园牌坊','綺春園'),('宫门外牌坊','圓明園'),('山门','方壺勝境')]
    for key,title in names:
        for ob in list(bpy.data.objects):
            if ob.name.split('.')[0]==key:
                label(ob,title,0,-.282,4.685,1.84)
    for name,title,d in [('中 · 重檐金顶大亭','方壺勝境',14.7),('正大光明殿','正大光明',12.3),('大宫门','圓明園',7.7),('九洲清晏殿','九洲清晏',8.2),('含经堂','含經堂',10),('蓬岛瑶台 · 正殿','蓬島瑤臺',10),('海岳开襟 · 主阁','海岳開襟',14.4),('鉴碧亭','鑑碧亭',9.2)]:
        root=bpy.data.objects.get(name)
        if root is None:continue
        g=Geo()
        g.box((0,-.449*d,.326*d),(.258*d,.026*d,.092*d),'bronze')
        g.box((0,-.455*d,.326*d),(.248*d,.025*d,.082*d),'blue')
        ob=g.done(root.users_collection[0],'匾框 · '+title)
        ob.parent=root
        label(root,title,0,-.469*d,.326*d,.214*d)
    if font is not None:bpy.data.fonts.remove(font)
