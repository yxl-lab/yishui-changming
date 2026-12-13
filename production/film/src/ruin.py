"""大水法与远瀛观遗址，摄影用意象建模。与盛景层共用局部坐标与比例。

参考资料
https://www.beijing.gov.cn/renwen/sy/whkb/202007/t20200723_1956970.html
https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231506.html
https://www.dpm.org.cn/learing_detail/379500.html

石块断面、残高和雕花为美术推演，未使用实测点云。
"""
from math import sin, cos, pi, tau, hypot, atan2
from random import Random


def ruins(g):
    rnd = Random(186010)
    U, pick = rnd.uniform, rnd.choice
    white, pale, ash = 'ivory', 'bridge', 'stone'
    chalks = (ash,pale,pale,white,'rock3')
    rubble = (pale,pale,ash,ash,ash,'rock2','rock3')
    signs = (-1,1)
    X = 22.
    mesh, line, ball = g.mesh, g.line, g.ball

    def courses(rings, m, split=False):
        n = len(rings[0])
        v = [p for l in rings for p in l]
        f = [tuple(reversed(range(n)))]
        for k in range(0,len(v)-n,n):
            for j in range(n):
                a,b = k+j, k+(j+1)%n
                f.append((a,b,b+n,a+n))
        k = len(v)-n
        if split:
            center = tuple(sum(p[i] for p in rings[-1])/n for i in range(3))
            v.append(center)
            f += [(k+i,k+(i+1)%n,len(v)-1) for i in range(n)]
        else:
            f.append(tuple(range(k,k+n)))
        mesh(v,f,m)

    def block(x,y,z,w,d,h,m=ash,angle=0,erosion=.06,slope=0):
        # Chipped corners and worn edges, identical seed for every frame.
        a,b=w*.5,d*.5
        p,q=cos(angle),sin(angle)
        beat=min(w,d)
        wx,wy=U(-1.,1.)*slope,U(-1.,1.)*slope
        dr=min(.055,.18*h,.085*beat)
        offsets=[U(.25,1.55)*erosion*beat for _ in range(8)]
        def layer(inset,t):
            ring=[]
            for i,(sx,sy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
                for u in (0,1):
                    k=2*i+u
                    chip=offsets[k]
                    shrink=inset*dr
                    dx=sx*(a-shrink-(0 if (i+u)%2==0 else chip))
                    dy=sy*(b-shrink-(chip if (i+u)%2==0 else 0))
                    zz=z+(h+(dx/a*wx+dy/b*wy)*h*.28)*t
                    ring.append((x+p*dx-q*dy,y+q*dx+p*dy,zz))
            return ring
        if w<.60 and d<.56:
            courses([layer(0,0),layer(.55,1)],m)
        else:
            courses([layer(0,0),layer(0,1-dr/h),layer(1,1)],m)

    def lathe(x,y,z,profile,m=pale,n=24):
        rings=[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+h) for i in range(n)] for r,h in profile]
        courses(rings,m)

    def leaf(x,y,z,dx,dz,b,m=white):
        # Carved acanthus leaf in shallow relief facing south.
        length=hypot(dx,dz)
        ax,az=-dz/length,dx/length
        v=[]
        for t,w in ((0,.07),(.22,.71),(.51,1),(.78,.72),(1,.046)):
            for s in (-1,0,1):
                off=(s*w+.16*sin(pi*t))*b
                v.append((x+t*dx+ax*off,y-b*(.15+.78*w*(1-abs(s))),z+t*dz+az*off))
        faces=[]
        for i in range(0,12,3):
            for j in (i,i+1):
                faces.append((j,j+3,j+4,j+1))
        mesh(v,faces,m)

    def volute(x,y,z,r,s=1,phase=0,m=pale):
        pts=[]
        for i in range(21):
            a = phase+2.64*pi*i/20
            d = r*(1-.94*i/20)
            pts.append((x+s*d*cos(a),y-.035*r*sin(a),z+d*sin(a)))
        line(pts,r*.126,m,n=6)
        ball((x,y-.025*r,z),(.20*r,.15*r,.19*r),m,8,4)

    def shell(x,y,z,r):
        # Grooved scallop motif, repeated on fallen carved stones.
        for i in range(-6,7):
            a=i*pi/15
            u,v=sin(a),cos(a)
            h=r*(1-.065*abs(i)/6)
            g.beam((x+.060*u*r,y,z), (x+u*h,y-.071*r,z+v*h),
                   .036*r,white if i%2 else pale,n=7,r2=.115*r)
        ball((x,y-.015*r,z),(.26*r,.17*r,.16*r),pale,10,4)

    def shaft(x,y,z,r,h,broken=True,fluted=False):
        n=48 if fluted else 24
        phase=U(0,tau)
        def loop(t):
            points=[]
            for i in range(n):
                a=tau*i/n
                rough=U(-.018,.014)
                rad=r*(1-.085*t+rough-(.068 if fluted and i%3==1 else 0))
                h0=z+h*t
                if t==1 and broken:
                    h0+=min(h*.35,r)*(.46*sin(a+phase)+U(-.22,.22))
                    rad*=U(.84,1.02)
                points.append((x+rad*cos(a),y+rad*sin(a),h0))
            return points
        courses([loop(t) for t in (0,.47,.81,1)],pick((ash,pale,pale)),True)

    def pedestal(x,y,z,r):
        block(x,y,z,3.52*r,3.52*r,.47*r,ash)
        lathe(x,y,z+.44*r,[(a*r,b*r) for a,b in
          ((1.65,0),(1.67,.21),(1.47,.36),(1.24,.39),(1.33,.54),
           (1.24,.62),(1.11,.65),(1.03,.79),(1.02,.88))])
        return z+1.3*r

    def fragment(x,y,z,r):
        length=U(.85,2.1)*r
        depth=U(.5,1.24)*r
        height=U(.28,.92)*r
        angle=U(-pi,pi)
        block(x,y,z-.05,length,depth,height,pick(rubble),angle,.19,.78)

    def scatter(x,y,rx,ry,count,base=.11,size=1.):
        for i in range(count):
            angle=U(0,tau)
            d=U(.18,1)
            u,v=x+rx*d*cos(angle),y+ry*d*sin(angle)
            z=height(u,v) if base is None else base
            fragment(u,v,z,size*(.21+U(0,1)**1.75))

    # Dry stone court and the buried western footprint of Haiyantang.
    g.box((0,0,.015),(95.5,39.5,.17),'path')
    for k in range(3):
        block(-23,11+k,.095+.21*k,35-k*2.5,14-k*2,.225,ash,erosion=.013)
    for x in (-39,-29,-21,-11):
        scatter(x,7.2,4,2.5,24,.73,1.23)
        scatter(x,.35,4,3.8,18,.1,1.15)
    for k in range(12):
        x=-41+k*3.2
        p=pedestal(x,5.75,.71,.42)
        if k in (0,3,4,7,8,10):
            shaft(x,5.75,p,.42,U(.55,2.85))

    # A low eroded terrace. Only its centre still carries the taller piers.
    levels=[(.18,0),(.94,.14),(1.87,.36),(2.55,.64),(2.94,.80),(3.24,1)]
    n=68
    rows=[]
    for z,t in levels:
        ring=[]
        for j in range(n):
            a=j*tau/n
            u,v=cos(a),sin(a)
            u=(1 if u>=0 else -1)*abs(u)**.54
            v=(1 if v>=0 else -1)*abs(v)**.62
            x=X+(17.79-4.38*t)*u+U(-.36,.31)
            y=10.94+(7.65-2.18*t)*v+U(-.38,.36)
            if v<0:
                y-=1.45*(1-abs(u))*(1-.45*t)
            h=z+U(-.16,.09)*(1-.84*t)
            if not t:
                h=.061
            ring.append((x,y,h))
        rows.append(ring)
    terrain=[]
    for k in range(len(rows)-1):
        v=rows[k]+rows[k+1]
        for j in range(n):
            q=(j+1)%n
            m=pick(('rock2','path','path','rock3')) if k<2 else pick(('grass','grass','path'))
            quad=[v[j],v[q],v[q+n],v[j+n]]
            if abs(v[j][0]-X)<6.8:
                m='grass'
            mesh(quad,[(0,1,2),(0,2,3)],m)
            terrain.extend((quad[:3],(quad[0],quad[2],quad[3])))
    for j in range(n):
        tri=[(X,10.94,3.24),rows[-1][j],rows[-1][(j+1)%n]]
        mesh(tri,[(0,1,2)],'grass')
        terrain.append(tri)

    def height(u,v):
        # Seat loose fragments on the same triangles used by the embankment.
        h=.10
        if abs(u-X)<11.66 and 8.33<v<13.27:
            h=3.48
        for (x,y,z),(a,b,c),(e,f,k) in terrain:
            den=(b-f)*(x-e)+(e-a)*(y-f)
            if abs(den)<1e-8:
                continue
            s=((b-f)*(u-e)+(e-a)*(v-f))/den
            t=((f-y)*(u-e)+(x-e)*(v-f))/den
            if s>=0 and t>=0 and s+t<=1:
                h=max(h,s*z+t*c+(1-s-t)*k)
        return h

    # Broken secondary flights and fragmented sides of the retaining wall.
    for s in signs:
        x=X+s*13.75
        for k in range(15):
            z=.11+.18*k
            width=U(2.63,3.44)
            block(x+U(-.10,.10),-2.56+.49*k,.094,
                  width,.53,z+.18-.094,pick((ash,pale)),U(-.02,.02),.10,.065)
            if k%3==0:
                block(x+1.63*s,-2.55+.49*k,z-.04,.48,1.25,U(.39,.77),ash,U(-.07,.07),.09,.22)
        for col in range(6):
            a=X+s*(5.4+col*1.19)
            for j in range(pick((1,2,3,3,4))):
                block(a,3.09+.19*col+.12*j,.092+.46*j,
                      1.18,1.44,.47,pick(rubble),U(-.04,.04),.08,.08)
        scatter(X+s*10.65,1.74,2.55,2.04,32,.10,1.14)
        scatter(X+s*16.34,-1.25,1.77,3.34,21,.10,1.31)
        for k in range(26):
            a=X+s*U(4.,12.)
            q=U(.10,.97)
            y=2.50+q*2.66
            fragment(a,y,height(a,y),U(.35,1.12))

    # Surviving pilasters of Yuanyingguan. Grape swags run down the two
    # central faces. The outsides retain different portions of their shafts.
    def grapes(x,y,z,h):
        turns=4
        pts=[(x+.134*sin(2*pi*t/turns), y, z+h*(1-t/16)) for t in range(17)]
        line(pts,.032,pale,n=6)
        for i in range(turns):
            side=(-1)**i
            a=x+side*.115
            b=z+h*(.932-i/turns)
            for j in range(4):
                for k in range(4-j):
                    p=a+(k-(3-j)*.5)*.085
                    ball((p,y-.024-.016*(k%2),b-j*.088),(.061,.064,.064),
                         white if j%2 else pale,6,3)
            for j in signs:
                leaf(a,y,b+.06,j*.224,.192,.098,white)
                leaf(a,y,b+.06,j*.244,-.071,.062,pale)
            volute(x-side*.19,y,b-.26,.14,side,.15)

    def pier(x,y,z,h,mode):
        r=.52 if mode==2 else .425
        w=2*r
        block(x,y,z,3.55*r,3.4*r,.31,ash,erosion=.055)
        block(x,y,z+.30,3.17*r,3.04*r,.24,pale)
        block(x,y,z+.535,2.62*r,2.58*r,.43,pale)
        block(x,y,z+.96,2.94*r,2.89*r,.13,white)
        base=z+1.08
        if not mode:
            shaft(x,y,base,r,h-1.08,True,True)
            return
        top=z+h-.84
        for k in range(3):
            high=(top-base)/3
            block(x,y,base+k*high,w,.89*w,high,pick((ash,pale,pale)),erosion=.055)
        # Deep paired fillets and an inset stone panel.
        for j in signs:
            g.beam((x+.396*j*w,y-.45*w,base),(x+.396*j*w,y-.45*w,top),
                   .048,white,n=8)
        block(x,y-.438*w,base+.08,.61*w,.052,top-base-.16,ash)
        if mode==2:
            grapes(x,y-.488*w,base+.46,top-base-.77)
        else:
            for k in range(4):
                zz=base+.21+k*(top-base-.20)/4
                volute(x,y-.47*w,zz+.21,.172,(-1)**k,.62)
                leaf(x,y-.47*w,zz+.35,.14,.29,.076)
        for off,dx,h0,m in ((0,1.12,.116,white),(.111,1.04,.20,pale),(.31,1.22,.255,ash),
                            (.56,1.44,.093,white),(.65,1.61,.183,pale)):
            block(x,y,top+off,w*dx,w*dx*.88,h0,m,erosion=.045)
        for j in signs:
            volute(x+.473*j*w,y-.57*w,top+.43,.239*w,j,1.81)
            leaf(x+.18*j*w,y-.56*w,top+.07,.182*j,.378,.12)
        shell(x,y-.58*w,top+.13,.29)

    for k in range(13):
        x=X-10.8+1.8*k
        block(x,10.8,3.174,1.78,4.98,.31,pick((ash,ash,pale)),U(-.01,.01),.043)
    for u,y,h,mode in ((-9.92,8.8,2.94,0),(-8.19,9.36,4.98,1),
                       (-5.0,9.10,1.94,0),(-1.72,9.12,6.37,2),
                       (1.70,9.08,6.42,2),(4.95,9.16,4.45,0),
                       (8.18,9.15,5.29,1),(9.99,9.24,1.88,0)):
        pier(X+u,y,3.48,h,mode)
    for s in signs:
        block(X+s*4.67,10.35,3.44,3.35,.86,1.21,ash,erosion=.135,slope=.57)
        for k in range(3):
            block(X+s*(4.3+.95*k),10.30,4.54,.97,.77,U(.79,2.5),
                  pick(chalks),erosion=.15,slope=.51)
        scatter(X+s*6.2,7.14,5.15,1.62,37,None,1.16)
        scatter(X+s*5.4,13.12,6.6,2.11,22,None,1.24)

    # The empty round-headed opening is a three-dimensional vault. Radial
    # joints, multiple archivolts and the broken outer moulding cast shadows.
    spring=3.68
    def arc(a,b,r0,r1,y0,y1,m,segments=3):
        def p(t,r,y):
            return X+r*sin(t),y,spring+r*cos(t)
        v=[]
        for k in range(segments+1):
            t=a+(b-a)*k/segments
            v.extend([p(t,r0,y0),p(t,r1,y0),p(t,r1,y1),p(t,r0,y1)])
        faces=[(0,1,2,3)]
        for i in range(0,len(v)-4,4):
            for j in range(4):
                u=i+j
                w=i+(j+1)%4
                faces.append((u,u+4,w+4,w))
        end=len(v)-1
        faces.append((end,end-1,end-2,end-3))
        mesh(v,faces,m)

    for i in range(17):
        a,b=-pi/2+pi*i/17,-pi/2+pi*(i+1)/17
        arc(a+.001,b-.001,1.987,2.655+U(-.047,.057),U(-.336,-.302),.88,
            pick((pale,pale,ash,white)),4)
        arc(a+.002,b-.002,1.925,2.043,-.412,-.286,pale)
        arc(a+.002,b-.002,2.091,2.158,-.427,-.284,white)
        if i not in (2,3,13):
            arc(a+.001,b-.001,2.586,2.724,-.422,-.268,pale)
        if i not in (1,4,12,16):
            arc(a+.005,b-.005,2.47,2.515,-.402,-.295,white)
        if i in (7,8,9):
            arc(a+.003,b-.003,2.654,2.84+U(-.046,.038),-.31,.78,pale)
        if i not in (2,12,13):
            centre=(a+b)/2
            x,z=X+2.32*sin(centre),spring+2.32*cos(centre)
            for j in range(6):
                u=j*pi/3+centre
                leaf(x,-.337,z,.141*sin(u),.141*cos(u),.055)
            ball((x,-.386,z),(.053,.06,.056),pale,7,4)

    # Weathered imposts and paired scrolls on each shoulder.
    for s in signs:
        x=X+s*2.72
        block(x,.38,.081,2.46,2.81,.356,ash)
        block(x,.35,.42,2.26,2.54,.163,pale)
        block(x,.33,.58,2.04,2.20,.704,pale)
        block(x,.23,1.28,2.13,2.21,.167,white)
        block(x,.26,1.44,1.91,1.91,.142,ash)
        for k in range(3):
            block(x,.28,1.575+k*.576,1.485,1.286,.579,pale,erosion=.051)
        for off,w,d,h,m in ((3.299,1.68,1.46,.127,white),
                            (3.424,1.84,1.54,.093,ash),(3.518,1.99,1.64,.172,pale)):
            block(x,.224,off,w,d,h,m)
        for j in signs:
            xx=x+j*.608
            lathe(xx,-.345,1.568,[(.149,0),(.174,.075),(.122,.139),
                  (.119,1.52),(.151,1.565),(.161,1.735)],pale,12)
        block(x,-.371,1.615,.779,.064,1.614,ash)
        for j in signs:
            volute(x+j*.198,-.459,1.89,.18,j,.5)
            leaf(x,-.431,1.969,j*.37,.781,.103)
            leaf(x,-.474,2.197,j*.356,.303,.091,pale)
            leaf(x,-.455,2.429,j*.191,.626,.092)
        shell(x,-.452,2.738,.374)
        shell(x,-.772,.684,.509)
        block(x+.019*s,.20,3.68,1.51,1.16,.68,pale,erosion=.126,slope=.19)
        block(x-.157*s,.223,4.25,1.22,1.12,.508,pale,erosion=.139,slope=.22)
        block(x-.487*s,.227,4.717,.834,.975,.39,pick(chalks),erosion=.177,slope=.31)
        volute(x+.181*s,-.428,4.052,.464,s,.72,white)
        volute(x-.105*s,-.397,4.555,.269,-s,1.22)
        leaf(x+.519*s,-.377,4.215,-.847*s,.658,.124,white)
        leaf(x+.402*s,-.382,4.163,-.294*s,.603,.117,pale)
        leaf(x+.397*s,-.405,3.867,-.538*s,-.098,.094)
        # Short independent stumps on either side of the arch.
        xx=X+s*3.985
        base=pedestal(xx,.088,.113,.405)
        shaft(xx,.088,base,.407,2.14 if s<0 else 1.52,True,True)
        for k in range(2):
            block(X+s*(4.91+1.73*k),.88,.09,1.66,2.10,U(.64,1.44),ash,.048*s,.095,.43)
        scatter(X+s*5.14,.06,1.86,1.81,20,.12,1.25)
        # Scatter the pieces of a dislocated cornice along the old edge.
        block(X+s*4.64,-1.12,.113,2.06,1.23,.716,pale,.083*s,.07,.11)
        block(X+s*4.64,-1.12,.777,2.19,1.32,.163,ash,.083*s,.081,.14)
        for j in range(3):
            volute(X+s*(3.99+j*.67),-1.823+.056*j,.49,.292,s,1.77)

    # The keystone has lost its uppermost rim. Only the lower lobes survive.
    for s in signs:
        volute(X+s*.424,-.463,6.291,.271,s,.917)
        leaf(X+s*.135,-.43,6.372,s*.814,-.152,.13)
    block(X,.058,5.944,.541,1.17,.672,pale,erosion=.145,slope=.27)
    shell(X,-.534,6.011,.575)
    for i in range(6):
        block(X,.158+.371*i,.098,3.66,.393,U(.194,.391),
              pick(rubble),U(-.019,.019),.081,.24)
    # A low, fractured rim follows the old chrysanthemum fountain plan.
    def rim(x,y,ra,rb,scallop,n):
        def at(a):
            scale=1+scallop*cos(4*a)
            return x+ra*scale*cos(a),y+rb*scale*sin(a)
        for j in range(n):
            p,q=at(tau*j/n)
            a,b=at(tau*(j+1)/n)
            w=hypot(a-p,b-q)
            tilt=atan2(b-q,a-p)
            xx,yy=(p+a)/2,(q+b)/2
            block(xx,yy,.080,w+.014,.602,.242,ash,tilt,.048)
            if j%17 not in (2,3) and j%13!=0:
                block(xx,yy,.318,w*.989,.491,.236,pick(chalks),tilt,.081,.21)
                if j%7!=4:
                    block(xx,yy,.544,w*.998,.562,.097,pale,tilt,.039,.11)
        for i in range(n//5):
            u=tau*(i+.24)/(n//5)
            xx,yy=at(u)
            if abs(xx-X)<2.5 and yy>-3.9:
                continue
            block(xx,yy,.117,.852,.844,.565,pick(chalks),u,.103,.14)
            block(xx,yy,.65,.926,.937,.163,pale,u,.066)

    rim(X,-6.01,8.16,4.86,.084,52)
    lathe(X,-6.02,.105,[(1.53,0),(1.52,.155),(1.323,.216),
                         (1.293,.346),(1.13,.455),(.915,.464)],ash,28)
    for j in range(6):
        a=tau*j/6
        block(X+.757*cos(a),-6.02+.757*sin(a),.56,.44,.782,U(.106,.306),
              pick(rubble),a,.16,.38)
    for s in signs:
        x=X+s*12.3
        rim(x,-7.10,2.53,2.53,0,22)
        lathe(x,-7.10,.12,[(1.27,0),(1.27,.372),(1.10,.421),(.96,.583),
              (1.18,.641),(1.21,.709),(1.16,.78),(.93,.81)],pale,24)
        shaft(x,-7.1,.926,.723,.817 if s==1 else .419,True)
        scatter(x,-7.11,2.48,2.34,18,.1,.825)
        scatter(X+s*7.86,-3.95,3.28,2.84,26,.12,.909)
        scatter(X+s*7.2,-11.23,4.84,1.27,29,.11,.967)
        scatter(X+s*13.8,-12.8,4.,2.28,19,.11,1.53)
        scatter(X+s*2.32,-1.86,1.45,1.34,11,.11,.75)
        scatter(X+s*4.94,-7.321,2.0,1.871,14,.10,.451)
        # Fallen drums were once part of the upright arcade.
        for k in range(3):
            xx,yy=X+s*(6.07+U(0,2.84)),-1.74-4.70*k
            r=U(.268,.526)
            a=U(-1.12,1.12)
            length=U(1.32,2.72)
            def at(t):
                return xx+t*cos(a), yy+t*sin(a), .101+r+t*.043
            g.beam(at(0),at(length),r,pale,18,r*.938)
            g.beam(at(.06),at(.21),r*1.165,ash,18)
            g.beam(at(.23),at(.29),r*1.067,white,18)
    # Foreground stones, with individual rosettes still discernible.
    for dx,y,w in ((-3.08,-10.03,3.11),(4.76,-9.17,2.02),(-7.82,-7.82,2.46)):
        x=X+dx
        block(x,y,.111,w,1.03,.735,pale,erosion=.128,slope=.064)
        block(x,y,.828,w+.031,1.056,.183,ash,erosion=.043,slope=.177)
        for i in range(4):
            u=x+w*((i+.5)/4-.5)
            for j in range(7):
                a=tau*j/7
                leaf(u,y-.53,.466,.206*cos(a),.206*sin(a),.069)
            ball((u,y-.579,.466),(.061,.047,.062),pale,7,3)
    for k in range(113):
        x=X+U(-15,15)
        y=U(-13.,.1)
        fragment(x,y,.126,U(.091,.339))

    # Spill of small fragments into the dry basin. On the slope behind the
    # arch, tufted edges break up the silhouette of the surviving earthwork.
    for k in range(46):
        x,y=X+U(-3.57,3.57),U(2.04,5.56)
        fragment(x,y,height(x,y),U(.12,.72))
    for k in range(305):
        x,y=X+U(-5.86,5.86),U(2.28,5.15)
        z=height(x,y)-.034
        if z<.18:
            continue
        for j in range(4):
            dx,dy=U(-.17,.17),U(-.11,.11)
            a=x+U(-.09,.09)
            mesh([(a-.022,y,z),(a+.022,y,z),(a+dx,y+dy,z+U(.121,.263))],
                 [(0,1,2)],'grass')
    for k in range(328):
        x,y=X+U(-11.5,11.5),U(-11.76,.16)
        rad=U(.021,.118)
        low=[(x+rad*cos(tau*i/5),y+rad*.63*sin(tau*i/5),.091) for i in range(5)]
        v=low+[(x+U(-.5,.5)*rad,y+.05*rad,.11+rad*U(.37,.92))]
        mesh(v,[(j,(j+1)%5,5) for j in range(5)],pick(rubble))
