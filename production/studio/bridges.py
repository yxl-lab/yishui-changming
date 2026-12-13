"""石拱园桥。桥面两端在本地 x 轴上，水位低于桥头 1.42。"""
from math import ceil, pi, sin, cos


def stonebridge(g, L=20, w=3.5, arches=1, rise=2.7):
    """单孔玉带桥或连拱石桥，跨径向中心递增。w 含左右两栏。"""
    if arches < 1 or int(arches) != arches or min(L,w) <= 0 or rise < 0:
        raise ValueError("桥长、桥宽与孔数必须为正，起拱高度不能为负")
    n=int(arches)
    scale=min(1.23, w/3.5)
    spring=-1.53
    base=-2.10
    course=.185*scale
    side=w/2-.09*scale

    def deck(x):
        t=2*x/L
        return rise*(1-t*t)*(1-(.075 if n==1 else .36)*t*t)

    def beam(x0,x1,y,width,z0,z1,height,mat):
        # 平行于桥轴的斜石梁，端面竖直。
        r=width/2
        p=[(x,y+dy,z+dz) for x,z in ((x0,z0),(x1,z1))
           for dy,dz in ((-r,0),(r,0),(r,height),(-r,height))]
        g.mesh(p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

    def plate(xz,y0,y1,mat):
        # xz 上逆时针的石片向后挤出。
        m=len(xz)
        p=[(x,y,z) for y in (y0,y1) for x,z in xz]
        f=[tuple(range(m)),tuple(reversed(range(m,2*m)))]
        f.extend((i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m))
        g.mesh(p,f,mat)

    weights=[1+.32*sin(pi*(i+.5)/n)**2 for i in range(n)]
    ends=[-L/2]
    for v in weights:
        ends.append(ends[-1]+L*v/sum(weights))
    ends[-1]=L/2
    # 勾出连贯的拱腹。拱脚略入水，拱顶按桥背曲线留足石料厚度。
    profile=[(ends[0],spring)]
    for k in range(n):
        left,right=ends[k:k+2]
        cx=(left+right)/2
        half=(right-left)/2
        radius=half*(.785 if n==1 else .765)
        trim=min(.38*scale,half*.135)
        blocks=2*max(4,min(15,round(1.55*radius)))+1
        height=min((deck(cx-(radius+trim)*cos(i*pi/48))-course-.075*scale-spring)
                   /sin(i*pi/48)-trim for i in range(1,48))
        height=min(height,1.43*radius)
        def curve(theta,delta):
            return cx-(radius+delta)*cos(theta), spring+(height+delta)*sin(theta)
        profile.extend(curve(i*pi/blocks,0) for i in range(blocks+1))
        profile.append((right,spring))

        # 在桥两侧嵌入各自独立的楔形券石，拱顶锁石略高。
        for i in range(blocks):
            a=(i+.023)*pi/blocks
            b=(i+.977)*pi/blocks
            key=i==blocks//2
            thick=trim*(1.11 if key else 1)
            xz=(curve(a,0),curve(b,0),curve(b,thick),curve(a,thick))
            depth=(.117 if key else .071)*scale
            for j in (-1,1):
                y=j*side
                plate(xz,min(y,y+j*depth),max(y,y+j*depth),'ivory' if key or i%4 else 'bridge')

        for a,b in ((left,cx-radius),(cx+radius,right)):
            g.box(((a+b)/2,0,(base+spring)/2),(b-a,2*side,spring-base),'stone')

    # 以连续四边形连接拱腹、桥腰与桥面垫层。
    verts=[]
    faces=[(3,2,1,0)]
    for i,(x,z) in enumerate(profile):
        top=deck(x)-course*.68
        verts.extend(((x,-side,z),(x,side,z),(x,side,top),(x,-side,top)))
        if i:
            a=4*(i-1)
            for j in range(4):
                b=a+(j+1)%4
                faces.append((a+j,b,b+4,a+j+4))
    faces.append(tuple(range(len(verts)-4,len(verts))))
    g.mesh(verts,faces,'bridge')

    # 水中的分水墩，墩帽微微高过水线。
    for i,x in enumerate(ends[1:-1],1):
        r=min(.76*scale,.081*(ends[i+1]-ends[i-1]))
        for j in (-1,1):
            y=j*(side-.045)
            g.beam((x,y,base),(x,y,-1.06),r,'stone',8,.8*r)
            g.beam((x,y,-1.09),(x,y,-.95),.9*r,'bridge',8,.8*r)

    bays=2*max(2,min(18,ceil(L/(3.38*scale))))
    step=L/bays
    # 分块桥面与窄边石。接缝下有连续底层。
    paving=max(32,2*bays)
    for k in range(paving):
        x=-L/2+L*k/paving
        b=x+L/paving
        gap=min(.008*scale,.015*L/paving)
        beam(x,b,0,w,deck(x)-course,deck(b)-course,.85*course,'stone')
        beam(x+gap,b-gap,0,w,deck(x)-course*.18,deck(b)-course*.18,.18*course,
             'bridge' if k%5 else 'ivory')

    def screen(x0,x1,y,z0,z1):
        """两道石枋间镂空八角锦窗。"""
        p=[]
        for dy in [-.056*scale,.056*scale]:
            for inset in (False,True):
                for i in range(8):
                    a=i*pi/4
                    u,v=cos(a),sin(a)
                    if inset:
                        u*=.59
                        v*=.76
                    else:
                        f=max(abs(u),abs(v))
                        u,v=u/f,v/f
                    t=.5+.5*u
                    p.append((x0+t*(x1-x0), y+dy,
                              z0+t*(z1-z0)+scale*(.535+.265*v)))
        f=[]
        for i in range(8):
            j=(i+1)%8
            f.extend(((i,j,8+j,8+i),(16+i,24+i,24+j,16+j),
                      (i,16+i,16+j,j),(8+i,8+j,24+j,24+i)))
        g.mesh(p,f,'bridge')

    for j in (-1,1):
        y=j*(w/2-.184*scale)
        for i in range(bays+1):
            x=-L/2+step*i
            off=min(.185*scale,.22*step)
            u=x+(off if i==0 else -off if i==bays else 0)
            z=deck(u)
            # 望柱和覆莲形柱头。
            for h,b,d,mat in [(-.065,.266,1.14,'ivory'),(-.045,.35,.272,'bridge'),
                              (1.025,.354,.125,'ivory')]:
                g.box((u,y,z+(h+d/2)*scale),(b*scale,b*scale,d*scale),mat)
            g.beam((u,y,z+1.15*scale),(u,y,z+1.245*scale),.091*scale,'bridge',8,.148*scale)
            g.beam((u,y,z+1.245*scale),(u,y,z+1.38*scale),.148*scale,'ivory',8,.036*scale)
            if i==bays:
                break
            v=x+step-(off if i==bays-1 else 0)
            t=deck(v)
            beam(u,v,y,.25*scale,z+.035*scale,t+.035*scale,.235*scale,'bridge')
            beam(u,v,y,.196*scale,z+.793*scale,t+.793*scale,.15*scale,'ivory')
            screen(u,v,y,z,t)
