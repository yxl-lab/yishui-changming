from garden import *

def grounds(col):
    c=collection('园路与宫墙',col)
    for i,pts in enumerate([
        [(-183,-137),(-198,-131),(-201,-107),(-199,-87),(-183,-62),(-194,-44),(-183,-24),(-200,-17)],
        [(-147,-144),(-149,-131)],[(-110,-118),(-93,-114),(-85,-106),(-83,-87),(-104,-51),(-103,-43),(-92,-16),(-99,15),(-99,34),(-114,47),(-142,48),(-182,40),(-196,22)],
        [(-109,-124),(-91,-136),(-44,-120),(-15,-133),(5,-121),(32,-115),(35,-135)],
        [(-70,-34),(-64,-48),(-46,-63),(-30,-69),(-8,-80),(4,-89),(19,-96),(31,-104)],
        [(-201,66),(-178,78),(-172,96),(-169,112),(-151,116),(-141,120),(-123,126),(-93,124),(-68,105),(-38,110),(-13,94),(7,91)],
        [(-173,89),(-141,72),(-101,82),(-82,84),(-55,88),(-37,87),(-14,94)],
        [(5,108),(25,114),(61,112),(79,105),(101,103),(117,102)],
        [(88,2),(90,26),(99,43),(108,72),(134,80),(157,81),(180,83),(203,79),(218,74)],
        [(96,66),(90,45),(82,20),(82,8)],[(97,53),(96,24),(104,-5),(108,-28),(108,-47),(134,-43)],
        [(208,89),(216,71),(215,34),(221,6),(219,-37),(203,-63),(188,-76),(190,-95)],
        [(115,-53),(95,-61),(71,-74),(55,-81),(33,-94)],[(113,-60),(132,-63),(151,-60),(158,-57)],
        [(198,-60),(179,-58)],[(45,-113),(58,-117),(75,-118)],
        [(43,-135),(64,-132),(81,-133),(116,-136),(146,-133),(178,-129),(199,-130),(217,-105)],
        [(-82,-56),(-80,-74),(-82,-90),(-56,-116)]]):
        path(c,'御园小径 %02d'%(i+1),pts,2.3 if i not in [1,8] else 3.7)
    corridor(c,'北宫墙',[(-226,-125),(-226,123),(-213,142),(212,142),(226,128),(226,-126)],G,'slate',1.3,True)
    for a,b in [(-222,-185),(-109,23),(51,222)]:
        corridor(c,'南宫墙',[(a,-142),(b,-142)],G,'slate',1.3,True)
    for a,b in [(-224,-193),(-104,19),(56,224)]:
        path(c,'南巡小径',[(a,-138),(b,-138)],2.)
    path(c,'北巡小径',[(-222,100),(-218,128),(-209,138),(-151,138),(-61,138),(3,138),(80,138),(159,138),(206,138),(220,122)],2.)
    for x in [-218,-67,97,219]:
        y=131 if x>0 else 130
        z=height(x,y)
        if z>1:
            hall(c,'山顶小亭',x,y,5.2,5.2,'slate',1,'point',a=.4,z=z-.15,detail=0)

def crag(g,x,y,z,r,h,rng,mat):
    n=rng.choice((5,6,7))
    v=[];f=[]
    skew=rng.uniform(-.5,.5)
    a=rng.uniform(-pi,pi)
    for j,(scale,b) in enumerate(((1,-.25),(.91,.51),(.67,.91),(.37,1.04))):
        for i in range(n):
            t=a+tau*i/n+rng.uniform(-.15,.15)
            k=scale*r*rng.uniform(.71,1.23)
            v.append((x+k*cos(t)+r*skew*b,y+k*sin(t)*.84,z+h*(b+rng.uniform(-.12,.12))))
            if j:
                m=(j-1)*n
                f.append((m+i,m+(i+1)%n,m+(i+1)%n+n,m+i+n))
    f.append(tuple(range(3*n,4*n)))
    g.mesh(v,f,mat)

def decorate(col):
    c=collection('湖石 · 峰峦与岛岸',col)
    rng=Random(1082)
    g=Geo()
    ix=np.argwhere((np.abs(D+.32)<.44)&(~occupied))
    for y,x in ix:
        a,b=float(X[y,x]),float(Y[y,x])
        if abs(a+3)<3.6 and -11.2<b<-6:continue
        central=hypot(a+3,b-8)<47
        t=rng.random()
        if not central and t>.41+.15*cos(a*.27+b*.38):continue
        r=rng.uniform(.48,1.34) if not central else rng.uniform(.69,1.5)
        crag(g,a,b,-.17,r,r*rng.uniform(.58,1.41),rng,rng.choice(['rock1','rock2','rock3','rock4']))
    for ax,ay,h in [(-18,2,3),(12,17,3.5),(37,4,2.5),(-45,9,3.7),(-12,19,4.6),(-34,12,1.7),(-62,63,7.5),(-70,31,5.5),(-36,-62,5),(71,-31,4.5),(85,38,7.6),(-48,77,4.2),(0,76,5.3),(78,72,4.2),(101,38,6.6),(205,-24,5),(212,-50,5.5),(-162,29,4),(-120,-12,3.8),(65,-102,3),(158,-97,4)]:
        for j in range(17):
            x=ax+rng.gauss(0,2);y=ay+rng.gauss(0,1.55)
            if sample(occupied,x,y)>.3:continue
            r=rng.uniform(.41,1.68)
            v=h*exp(-.1*((x-ax)**2+(y-ay)**2))
            z=height(x,y)
            if z<-.85:continue
            crag(g,x,y,max(-.44,z-.39),r,max(r,v),rng,rng.choice(['rock1','rock2','rock3','rock4']))
    if g.f:g.done(c,'叠石与驳岸')
    c=collection('水草 · 荷塘',col)
    g=Geo()
    for x,y in [(-63,-80),(-50,-101),(-42,-78),(-29,-85),(-28,-103),(-23,-88),(-22,-95),(-56,5),(-17,-9),(15,-2.3),(34,-3),(45,5),(-46,1),(-20,27),(-22,64),(-148,32),(-120,-19),(-190,-27),(58,-101),(106,-84),(115,-96),(154,-115),(178,-113),(129,53),(193,36),(193,13)]:
        for j in range(115):
            a,b=rng.gauss(x,3.6),rng.gauss(y,2.2)
            if sample(D,a,b)>-.7 or sample(occupied,a,b)>.45:continue
            r=rng.uniform(.16,.61)
            z=.026+rng.random()*.068
            verts=[(a,b,z)]+[(a+r*cos(t*.74+j),b+r*sin(t*.74+j),z+.043*sin(t*1.55)) for t in range(9)]
            g.mesh(verts,[(0,i+1,i+2) for i in range(8)],rng.choice(['leaf','leaf2','hedge']))
            if rng.random()<.13:
                g.beam((a,b,0),(a,b,.46),.022,'leaf',5)
                for k in range(5):
                    g.ball((a+.12*cos(k*1.26),b+.12*sin(k*1.26),.46),(.113,.113,.167),'bud' if k%2 else 'rose',5,3)
                g.ball((a,b,.565),(.11,.11,.06),'ridge',5,2)
    g.done(c,'芙蕖 · 浮叶与菡萏')
    g=Geo()
    for j in range(1100):
        x,y=rng.uniform(-211,211),rng.uniform(-130,130)
        if sample(D,x,y)>-3:continue
        for i in range(rng.randint(1,4)):
            a=x+rng.uniform(-1.4,1.4);b=y+rng.uniform(-.53,.53)
            l=rng.uniform(.29,1.17);w=rng.uniform(.012,.046)
            g.mesh([(a-l,b,.022),(a,b-w,.02),(a+l,b+.023,.022),(a+.21,b+w,.022)],[(0,1,2,3)],'glint')
    g.done(c,'水上碎金')

def treeset(col):
    rng=Random(7428)
    C=[collection(n,col) for n in ['西苑 · 林木','福海 · 林木','长春与绮春 · 林木']]
    zones={}
    def trytree(x,y,kind=None,scale=None):
        if abs(x)>E-3 or abs(y)>N-3:return
        d=sample(D,x,y)
        if d<1.02 or sample(occupied,x,y)>.13:return
        if (x-161)**2+(y-28)**2<23**2:return
        z=height(x,y)
        if scale is None:scale=rng.uniform(.65,1.38)
        if abs(x)>E-9 or abs(y)>N-9:scale*=.85
        if d<2.3:scale*=.87
        cell=(int((x+E)//5),int((y+N)//5))
        for i in [-1,0,1]:
            for j in [-1,0,1]:
                for a,b,r in zones.get((cell[0]+i,cell[1]+j),()):
                    if (a-x)**2+(b-y)**2<(1.74*(scale+r))**2:return
        if kind is None:
            if d<3.1:
                kind=rng.choice(['willow']*6+['maple','oak','pine','ginkgo'])
            elif z>4.5:
                kind=rng.choice(['pine']*4+['oak','maple','ginkgo','cypress']*2)
            elif -211<x<-158 and -70<y<-21:
                kind=rng.choice(['apricot']*6+['oak','pine','willow'])
            else:
                tint=sin(.095*x+.17*y)+sin(.171*x-.073*y)+.36*cos(y*.21)
                kind=rng.choice(['pine']*4+['oak']*6+['cypress']*3+['maple','ginkgo','willow']+(['maple']*6 if tint>1.1 else ['ginkgo']*5 if tint<-1.1 else []))
        zones.setdefault(cell,[]).append((x,y,scale))
        plant(C[int(x>-77)+int(x>90)],x,y,kind,scale,rng.randrange(4),rng.uniform(-pi,pi),z)
    for i in range(3):
        for j in range(-216,221,5):
            trytree(j+rng.random()*1.6,145.25-i*4+rng.uniform(-1,1))
    # Small groves, open lawns and a denser circuit along the lake edges.
    for i in range(930):
        a,b=rng.uniform(-228,228),rng.uniform(-143,143)
        for j in range(rng.randint(3,11)):
            trytree(rng.gauss(a,5.1),rng.gauss(b,4.7))
    for i in range(5500):
        x,y=rng.uniform(-230,230),rng.uniform(-144,144)
        if sample(D,x,y)<3.6 or height(x,y)>3.4:trytree(x,y)
    for i in range(1100):
        trytree(rng.uniform(-230,230),rng.uniform(-144,144))
    print('Trees:',sum(len(z) for z in zones.values()),flush=True)
