"""Height field and vector plan. +Y north, sea level 0, terraces 1.42."""
from forms import *
from math import hypot, atan2, exp
from random import Random

E,N,G=232,148,1.42
step=.8
nx,ny=int(2*E/step)+1,int(2*N/step)+1
X,Y=np.meshgrid(np.linspace(-E,E,nx),np.linspace(-N,N,ny))
def sat(x):return np.clip(x,0,1)
def soft(x):
    v=sat(x)
    return v*v*(3-2*v)
def rect(x,y,w,d,r=0):
    dx,dy=np.abs(X-x)-w/2+r,np.abs(Y-y)-d/2+r
    return np.maximum(dx,dy)-r if not r else np.hypot(np.maximum(dx,0.),np.maximum(dy,0.))+np.minimum(np.maximum(dx,dy),0.)-r

# Hydraulic plan. Distort only the natural shorelines, keep masonry wharfs straight.
p=X+2.2*np.sin(.18*Y+.02*X)+1.4*np.cos(.36*Y-.18*X)+.67*np.sin(Y*.91+X*.35)
q=Y+2.1*np.cos(.12*X-.06*Y)+1.35*np.sin(.31*X+.34*Y)+.58*np.cos(Y*.66-X*.52)
def oval(x,y,rx,ry,k=2,warp=1):
    u=(X+warp*(p-X)-x)/rx;v=(Y+warp*(q-Y)-y)/ry
    return ((np.abs(u)**k+np.abs(v)**k)**(1./k)-1)*min(rx,ry)
def canal(pts,w,wr=1):
    x,y=X+wr*(p-X),Y+wr*(q-Y)
    a=999.
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        dx=x1-x0;dy=y1-y0
        t=sat(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy))
        a=np.minimum(a,(x-x0-t*dx)**2+(y-y0-t*dy)**2)
    return np.sqrt(a)-w/2

lo,hi=np.minimum,np.maximum
# D > 0 is land, D < 0 is lake bed.
D=oval(1,8,85,73,2.5)
def lake(a):
    global D
    D=lo(D,a)
def fill(a):
    global D
    D=hi(D,-a)
lake(oval(35,65,42,17,3,.8))
lake(oval(-37,60,27,22))
lake(oval(65,-26,26,26))
lake(canal([(-57,46),(-76,63),(-68,88),(-40,95),(-33,112),(-3,117),(27,112),(67,122),(88,102),(82,56),(97,33),(93,-30),(70,-64),(31,-57)],8))
# Pengdao's three islets
for a in [(-3,9,21,15,2.8,.5),(-40,10,10,8,2.3,.48),(33,6,8.3,7.4,2.1,.38)]:
    fill(oval(*a))
fill(rect(39,96,77,36,7))
# Front and rear lakes with nine islets
lake(oval(-147,4,43,34,2.45,.68))
lake(oval(-147,-82,50,10.6,2.55,.7))
lake(oval(-196,2,14,19))
lake(canal([(-185,-84),(-204,-65),(-199,-49),(-216,-18),(-214,30),(-193,54),(-161,67),(-119,65),(-81,49),(-79,16),(-81,-29),(-91,-66),(-106,-83)],6.7,.85))
for pts in [[(-173,-17),(-175,-46),(-181,-76)],[(-186,-5),(-216,-16)],[(-176,25),(-201,48)],[(-160,32),(-170,65)],[(-133,33),(-118,68)],[(-113,22),(-84,41)],[(-106,-6),(-75,-11)],[(-126,-14),(-119,-49),(-109,-80)]]:
    lake(canal(pts,5,.48))
fill(rect(-147,-49,46,41,4))
# Mountain streams and the northern garden
lake(canal([(-210,25),(-196,78),(-211,103),(-186,124),(-140,116),(-128,92),(-110,91),(-89,119),(-66,113),(-55,91),(-52,74)],8.4,.92))
lake(oval(-131,92,28,15))
lake(oval(-62,118,26,10.7))
lake(oval(-200,93,14,15))
fill(oval(-139,91,10.5,7.8,2,.45))
# Changchun Yuan
lake(oval(161,28,52,44,2.4,1))
lake(oval(130,34,19,29))
lake(canal([(91,118),(103,78),(135,77),(164,64),(200,76),(217,54),(211,24),(221,-9),(200,-36),(190,-65),(166,-71),(133,-68),(111,-49),(121,-13),(140,13)],8))
lake(oval(205,-14,14,15))
fill(oval(198,12,9,6,2,.4))
# Qichun Yuan and the lotus fields
lake(canal([(-79,-30),(-65,-56),(-78,-86),(-63,-117),(-39,-132),(-10,-113),(7,-91),(32,-74),(70,-64),(91,-39),(126,-24)],8.5,.8))
lake(oval(-44,-93,31,22,2.8))
lake(oval(90,-103,47,25,2.3))
lake(oval(156,-102,43,26,2.3))
lake(canal([(97,-53),(112,-73),(120,-97),(166,-112),(196,-121),(217,-111),(207,-82),(185,-62)],7))
fill(oval(148,-103,19,12,2.5,.58))
fill(oval(89,-101,10,8,2,.4))
fill(oval(66,-117,12,8,2,.44))
fill(oval(-54,-90,10,8,2,.4))
# Building plots must be flat. Preserve the promontories and banks.
plots=[(-147,-118,84,43),(-147,-50,41,39),(-147,49,25,20),(-182,34,20,16),(-99,17,14,20),(-103,-44,21,21),(-194,-44,20,21),(-113,47,23,15),(-172,95,21,22),(-97,85,19,17),(-14,94,22,16),(-23,-83,13,12),(-7,-81,16,15),(158,-42,56,32),(162,109,101,44),(39,95,76,35),(32,-108,31,32),(203,-63,20,17),(-94,-104,21,17),(3,-123,21,17),(76,-103,1,1)]
hills=np.zeros_like(D)
for x,y,a,b,h in [(-213,117,23,15,11),(-151,132,29,12,8),(-102,126,27,17,13),(-48,134,20,12,9),(-35,90,10,11,5),(2,126,21,9,8),(71,126,17,13,10),(102,92,16,12,5),(101,49,9,20,7),(106,-18,11,14,5),(204,63,12,8,4),(207,-41,12,9,5),(221,-89,9,17,5),(-211,-95,10,20,6),(-175,-77,9,10,3),(-66,71,15,12,6),(-98,-12,12,12,4),(-63,-58,13,10,5),(-27,-115,12,12,5),(9,-76,9,9,3),(59,-79,11,13,4),(101,-135,16,9,4),(-139,91,9,7,2.3)]:
    hills+=h*np.exp(-(((p-x)/a)**2+((q-y)/b)**2))
hills+=.7+.39*np.sin(X*.13+Y*.08)+.4*np.cos(Y*.21-X*.05)+.33*np.cos(X*.29+Y*.19)
for x,y,w,d in plots:
    dist=rect(x,y,w,d,min(w,d,6)*.22)
    fill(dist-2.2)
    hills*=soft((dist-.8)/5)
for x,y,w,d in [(-3,9,33,21),(-40,10,12,8),(33,6,8,8),(-54,-90,10,8),(89,-101,11,10),(148,-103,25,12),(-139,91,12,9),(198,12,9,7),(66,-117,9,7)]:
    dist=rect(x,y,w,d,1.1)
    hills*=soft((dist-.4)/4)
    fill(dist-1.6)
border=lo(E-np.abs(X),N-np.abs(Y))
D=hi(D,10-border)
H=-1.6+(1.6+G)*soft((D+2.9)/4.65)+hi(0,hills)*soft((D-2)/6)*soft((border-4)/10)
H+=.23*np.sin(X*3+Y*.8)*np.cos(Y*1.74-X*.16)*soft((2-abs(D))/1.6)
occupied=np.zeros_like(X,dtype=bool)

def sample(arr,x,y):
    a=min(nx-1.001,max(0.,(x+E)/step));b=min(ny-1.001,max(0.,(y+N)/step))
    i,j=int(a),int(b)
    return float((1-b+j)*((1-a+i)*arr[j,i]+(a-i)*arr[j,i+1])+(b-j)*((1-a+i)*arr[j+1,i]+(a-i)*arr[j+1,i+1]))
def height(x,y):return sample(H,x,y)
def reserve(x,y,w,d,a=0):
    r=hypot(w,d)*.5+1
    i=slice(max(0,int((y+N-r)/step)),min(ny,int((y+N+r)/step)+2))
    j=slice(max(0,int((x+E-r)/step)),min(nx,int((x+E+r)/step)+2))
    u=X[i,j]-x;v=Y[i,j]-y
    occupied[i,j]|=(abs(u*cos(a)+v*sin(a))<w*.5)&(abs(v*cos(a)-u*sin(a))<d*.5)
def terrain(col):
    v=np.stack((X,Y,H),axis=-1).reshape(-1,3)
    m=np.arange(nx*ny,dtype=np.int32).reshape(ny,nx)[:-1,:-1]
    f=np.stack((m,m+1,m+1+nx,m+nx),axis=-1).reshape(-1,4)
    mask=(D[:-1,:-1]+D[:-1,1:]+D[1:,:-1]+D[1:,1:])*.25
    me=mesh_data('山水地形 · 河道与岛屿',v.tolist(),f.tolist(),['grass','sandstone','rock1'],np.where(mask.ravel()<1.1,1,np.where(H[:-1,:-1].ravel()>10.4,2,0)),np.ones(len(f),dtype=bool))
    put(col,me,'山水地形 · 河道与岛屿')
    g=Geo()
    g.box((0,0,-.24),(E*2-2,N*2-2,.48),'water')
    g.done(col,'水 · 福海、前后湖、长春园与绮春园')
    g=Geo()
    # The exposed soil section is hollow underneath the lakes.
    for side in [-1,1]:
        g.box((side*(E-.55),0,-.6),(1.1,2*N,4.),'sandstone')
        g.box((0,side*(N-.55),-.6),(2*E-2.2,1.1,4.),'sandstone')
    g.done(col,'台面 · 驳岸剖面')
    g=Geo()
    for z,w,h,m in [(-2.35,1.2,.52,'brass'),(-3.12,1.9,1.02,'plinth'),(-3.85,2.15,.42,'brass'),(-5.25,1.55,2.38,'plinth'),(-6.54,1.75,.2,'brass'),(-7.2,2.45,1.12,'plinth'),(-8.,3.,.48,'brass'),(-9.25,2.65,2.1,'plinth')]:
        g.box((0,0,z),(E*2+w*2,N*2+w*2,h),m)
    o=g.done(col,'紫檀嵌铜 · 承盘')
    b=o.modifiers.new('圆角','BEVEL');b.width=.095;b.segments=3
    g=Geo();g.box((0,0,-10.8),(8000,8000,1),'base')
    ob=g.done(col,'展厅 · 暖白背景');ob.hide_set(True)
