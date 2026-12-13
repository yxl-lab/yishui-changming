"""Sample the retimed animation without triggering a full depsgraph update at each frame."""
from mathutils import Quaternion
def curves(o):
    a=o.animation_data
    return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
def channel(o,name):
    cs=sorted([f for f in curves(o) if f.data_path==name],key=lambda f:f.array_index)
    return lambda fr: np.array([k.evaluate(fr+1) for k in cs])
paths=[]
for marker in sorted(sc.timeline_markers,key=lambda m:m.frame):
    ob=marker.camera
    paths.append((channel(ob,'location'),channel(ob,'rotation_quaternion'),channel(ob.data,'lens')))
b1,b2=[channel(b,'location') for b in sorted([o for o in sc.objects if o.get('motion')],key=lambda o:o['motion'])]
with open('work/park.cam','wb') as file:
    for fr in range(2880):
        i,eye,cen,lens,sun,field,dof,focus,am,pm,night,lum=camera(fr/24)
        location,quaternion,lenses=paths[i]
        ma=Quaternion(quaternion(fr)).normalized().to_matrix()
        flat=[*location(fr),*lenses(fr),*ma.col[0],focus,*ma.col[1],dof,*-ma.col[2],fr/24,*sun,i,*field,am,pm,night,lum,*b1(fr),0,*b2(fr),0]
        assert len(flat)==36
        np.array(flat,'f').tofile(file)
print('Exported complete timeline',flush=True)
