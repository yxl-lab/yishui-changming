from land import *
from math import ceil
import palace, western, trees

cache={}
def module(col,name,key,maker,loc,angle=0,sc=1):
    if key not in cache:
        g=Geo();maker(g)
        cache[key]=g.data(name)
    return put(col,cache[key],name,loc,angle,sc)

def hall(col,name,x,y,w,d,roof='slate',t=1,style='hip',a=0,z=G,detail=1,op=False):
    reserve(x,y,w+4,d+4,a)
    params=(w,d,roof,t,op or style!='hip',style,detail)
    return module(col,name,('hall',)+params,lambda g:palace.hall(g,*params),(x,y,z),a)

def gate(col,name,x,y,w=10,roof='gold',a=0,z=G):
    reserve(x,y,w+1.5,4,a)
    return module(col,name,('gate',roof),lambda g:palace.gate(g,10,roof),(x,y,z),a,w/10)

def rail(g,p1,p2,z,mat='ivory',h=1.02,spacing=1.87):
    x0,y0=p1;x1,y1=p2
    L=hypot(x1-x0,y1-y0)
    if L<.01:return
    n=max(1,round(L/spacing))
    a=atan2(y1-y0,x1-x0)
    if not hasattr(g,"posts"):g.posts=set()
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;y=y0+(y1-y0)*i/n
        key=tuple(round(v,3) for v in (x,y,z))
        if key in g.posts:continue
        g.posts.add(key)
        g.box((x,y,z+.54*h),(.18*h,.18*h,1.08*h),mat,a)
        g.box((x,y,z+.13*h),(.285*h,.285*h,.255*h),mat,a)
        g.ball((x,y,z+1.13*h),(.148*h,.148*h,.155*h),mat,6,3)
    for k,b in [(.09,.17),(.36,.08),(.82,.115)]:
        g.box(((x0+x1)/2,(y0+y1)/2,z+k*h),(L,b*h,b*h),mat,a)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;y=y0+(y1-y0)*(i+.5)/n
        g.box((x,y,z+.46*h),(.115*h,.1*h,.68*h),mat,a)
def pad(col,name,x,y,w,d,z=G+.1,bal=False,mat='path',gap=0):
    g=Geo()
    bottom=-1.85
    g.box((0,0,(bottom+z)/2-.1),(w-.32,d-.32,z-bottom-.2),'stone')
    g.box((0,0,z-.134),(w,d,.267),mat)
    if bal:
        g.box((0,0,z-.45),(w-.08,d-.08,.13),'ivory')
        g.box((0,0,.15),(w+.1,d+.1,.32),'stone')
        a=w/2-.26;b=d/2-.26
        for s in [-1,1]:
            rail(g,(s*a,-b),(s*a,b),z)
            if gap:rail(g,(s*gap*.5,-b),(s*a,-b),z)
        if not gap:rail(g,(-a,-b),(a,-b),z)
        rail(g,(-a,b),(a,b),z)
    reserve(x,y,w+1,d+1)
    return g.done(col,name,(x,y,0))

def stair(g,x,y,z,w,bottom,n=7,a=0):
    for i in range(n):
        h=(z-bottom)*(n-i)/n-.018
        u=(i+.5)*.42-.018
        g.box((x+u*sin(a),y-u*cos(a),bottom+h*.5),(w,.43,h),'ivory',a)

def bridge(col,name,p,q,w=3.3,arches=1,rise=None):
    from bridges import stonebridge
    x,y=(p[0]+q[0])/2,(p[1]+q[1])/2
    l=hypot(q[0]-p[0],q[1]-p[1]);a=atan2(q[1]-p[1],q[0]-p[0])
    r=rise if rise is not None else min(l*.158,2.7)
    reserve(x,y,l+3,w+3,a)
    return module(col,name,('bridge',l,w,arches,r),lambda g:stonebridge(g,l,w,arches,r),(x,y,G+.09),a)

def part(p,q):
    x,y=p;u,v=q
    return ((x+u)/2,(y+v)/2,hypot(u-x,v-y),atan2(v-y,u-x))
def zig(col,name,points,w=2.5,z=G+.14,mat='red'):
    g=Geo()
    for idx,(p,q) in enumerate(zip(points,points[1:])):
        x,y,l,a=part(p,q)
        reserve(x,y,l+1.7,w+1.8,a)
        g.box((x,y,z-.22+idx*.009),(l+.94,w,.41),'wood',a)
        g.box((x,y,z-.46+idx*.009),(l+.94,w+.09,.17),'claret',a)
        for s in [-1,1]:
            xo=-s*(w/2-.12)*sin(a);yo=s*(w/2-.12)*cos(a)
            rail(g,(p[0]+xo,p[1]+yo),(q[0]+xo,q[1]+yo),z,mat,.95)
            for j in range(max(1,round(l/3.7))):
                t=j/max(1,round(l/3.7))
                g.beam((p[0]+(q[0]-p[0])*t+xo*.75,p[1]+(q[1]-p[1])*t+yo*.75,-1.3),(p[0]+(q[0]-p[0])*t+xo*.75,p[1]+(q[1]-p[1])*t+yo*.75,z-.23),.22,'stone')
            g.box((x+xo,y+yo,z+.785),(l+.1,.12,.087),'bronze',a)
    g.done(col,name)

def corridor(col,name,pts,z=G,roof='slate',w=2.5,wall=False):
    g=Geo()
    for p,q in zip(pts,pts[1:]):
        x,y,l,a=part(p,q)
        reserve(x,y,l+2,w+2,a)
        def box(u,v,b,sx,sy,sz,m):
            g.box((x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),b+z),(sx,sy,sz),m,a)
        if wall:
            box(0,0,1.14,l+.38,w*.58,2.35,'brick')
            box(0,0,.3,l+.4,w*.66,.65,'stone')
            box(0,0,2.27,l+.5,w*.84,.18,'ivory')
        else:
            box(0,0,.09,l+.48,w,.28,'stone')
            for j in range(round(l/2.35)+1):
                u=l*(j/max(1,round(l/2.35))-.5)
                for s in [-1,1]:
                    box(u,s*w*.395,1.48,.15,.15,2.54,'red')
                    box(u,s*w*.395,2.53,.38,.32,.26,'cyan')
                box(u,0,2.73,.18,w,.13,'red')
            for s in [-1,1]:
                box(0,s*w*.395,2.67,l+.41,.23,.22,'blue')
                box(0,s*w*.395,2.85,l+.41,.23,.10,'red')
        b=2.4 if wall else 2.94
        rise=.32 if wall else .79
        verts=[]
        for k in (-1,1):
            for j in range(-3,4):
                t=j/3;v=t*w*.64;u=(l+.68)*.5*k
                verts.append((x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+b+rise*(1-abs(t))**1.7))
        faces=[(j,j+7,j+8,j+1) for j in range(6)]
        g.mesh(verts,faces,roof)
        box(0,0,b+rise+.04,l+.87,.19,.23,roof)
        for s in [-1,1]:box(0,s*w*.64,b-.04,l+.82,.09,.15,roof)
    return g.done(col,name)

def path(col,name,pts,w=2.45):
    g=Geo()
    for p,q in zip(pts,pts[1:]):
        x,y,l,a=part(p,q);reserve(x,y,l+2,w+2,a)
        n=max(1,ceil(l/.74));v=[];f=[]
        for i in range(n+1):
            for j in range(5):
                u=(i/n-.5)*(l+.50);t=w*(j/4-.5)
                xx=x+u*cos(a)-t*sin(a);yy=y+u*sin(a)+t*cos(a)
                v.append((xx,yy,height(xx,yy)+.086))
                if i and j and v[-1][2]>.25:
                    k=i*5+j;f.append((k-6,k-1,k,k-5))
        g.mesh(v,f,'sand')
    if g.f:g.done(col,name)

def plant(col,x,y,k,scale=1.,seed=0,a=0,z=None):
    label=dict(oak='槐',pine='松',cypress='柏',ginkgo='银杏',apricot='山杏',willow='柳',maple='枫')[k]
    module(col,label,('tree',k,seed),lambda g:trees.tree(g,k,seed*139+73),(x,y,(height(x,y) if z is None else z)-.15),a,scale)

def boat(col,x,y,a,large=True):
    from craft import boat as makeboat
    return module(col,'御舟 · 画舫' if large else '乌篷舟',('boat',large),lambda g:makeboat(g,large),(x,y,.03),a)
