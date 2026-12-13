"""西洋楼组景。取意《圆明园长春园图》铜版画第十、十四至十六幅。
将两处正立面转向同侧以便观赏，进深及间距作了压缩。所有坐标均为场景局部坐标。
"""
from math import pi, sin, cos, hypot


def western(g,section=None):
    box, beam, ball, line, mesh = g.box, g.beam, g.ball, g.line, g.mesh
    stone, white, gilt = 'stone', 'ivory', 'bronze'
    signs = (-1, 1)

    def slab(x, y, z, w, d, h, mat=white, a=0):
        box((x, y, z+h/2), (w, d, h), mat, a)

    def chain(n, close=False):
        return [(i, (i+1) % n, n + (i+1) % n, n+i)
                for i in range(n if close else n-1)]

    def sculpt(x, y, z, profile, mat=white, n=10):
        """旋制宝瓶、柱础、圆形喷水塔。剖面为半径和高度的序列。"""
        verts = [(x+r*cos(2*pi*i/n), y+r*sin(2*pi*i/n), z+h)
                 for r,h in profile for i in range(n)]
        faces = [tuple(reversed(range(n)))]
        quads = chain(n, True)
        for k in range(len(profile)-1):
            faces.extend(tuple(i+n*k for i in f) for f in quads)
        faces.append(tuple(range(len(verts)-n, len(verts))))
        mesh(verts, faces, mat)

    def crown(x, y, z, s=1):
        sculpt(x, y, z, [(r*s,h*s) for r,h in
            [(.38,0), (.38,.17), (.19,.23), (.36,.51), (.29,.68),
             (.15,.8), (.23,.93), (.22,1.08), (.035,1.36)]], gilt, 8)

    def post(x, y, z, h, r=.36):
        slab(x, y, z, 2.94*r, 2.94*r, .13*h)
        sculpt(x, y, z, [(r*a,h*b) for a,b in
               [(1.56,.115),(1.56,.15),(1.18,.17),(1.21,.195),(1,.21),
                (.87,.76),(1.08,.775),(.9,.795),(1.35,.88),(1.52,.89),(1.52,.91)]])
        slab(x, y, z+.904*h, 3.24*r, 3.24*r, .096*h)
        for k in [.18,.77,.88]:
            beam((x,y,z+k*h), (x,y,z+(k+.02)*h), r*(1.34 if k<.85 else 1.58), gilt, 10)
        for j in signs:
            ball((x+j*r, y-.86*r, z+.85*h), (r*.45,r*.39,r*.46), white, 7, 3)

    seen_posts=set()
    def rail(a, b, h=.83, w=.18):
        x,y,z = a
        u,v,t = b
        span = hypot(x-u,y-v)
        n = max(2,round(span/.58))
        for f,r,m in [(.1,w,stone),(.97,w,white)]:
            beam((x,y,z+f*h),(u,v,t+f*h),r,m,6)
        for j in range(n+1):
            p,q,s = x+(u-x)*j/n,y+(v-y)*j/n,z+(t-z)*j/n
            key=(round(p,1),round(q,1),round(s,1))
            if key in seen_posts:continue
            seen_posts.add(key)
            if not j or j==n or j%6==0:
                slab(p,q,s,w*2,w*2,h*1.14)
                slab(p,q,s+1.14*h,w*2.6,w*2.6,.09)
            else:
                sculpt(p,q,s,[(w*.74,0),(w*.7,h*.3),(w*.97,h*.45),
                              (w*.4,h*.72),(w*.72,h*.96)],white,6)

    def arch(x,y,z,w,h,m='glass',a=0.0,lite=False):
        """券窗、扇形楣窗与石制拱券。局部正面朝南。"""
        r=w*.5
        p,q=cos(a),sin(a)
        def v(u,t,o):
            return (x+p*u+q*o,y+q*u-p*o,z+t)
        def arc(rad,off):
            return [v(rad*cos(pi*i/12),h-r+rad*sin(pi*i/12),off) for i in range(13)]
        pts = [v(-r,0,.025),v(r,0,.025)] + arc(r,.025)
        mesh(pts,[tuple(range(len(pts)))],m)
        line([v(r,0,.08)]+arc(r,.08)+[v(-r,0,.08)],.061*w,white,6)
        box(v(0,0,.095),(1.17*w,.38,.19),white,a)
        box(v(0,h-r,.05),(w,.09,.08),gilt,a)
        box(v(0,(h-r)/2,.07),(.064,.08,h-r),gilt,a)
        if lite:
            return
        line(arc(1.19*r,.072),.043*w,stone,5)
        box(v(0,h+.034*w,.18),(.155*w,.34,.24*w),white,a)
        for f in [.34,.67]:
            box(v(0,(h-r)*f,.056),(w,.08,.052),'wall',a)
        for i in [3,6,9]:
            beam(v(0,h-r,.065),v(.97*r*cos(i*pi/12),h-r+.97*r*sin(i*pi/12),.065),
                 .034,gilt,5)

    def pediment(x,y,z,w,h,m='wall'):
        """弓形山花与嵌套线脚。"""
        def pts(k, d):
            return [(x-w*k*.5*cos(pi*i/20), y-d, z+h*k*sin(pi*i/20)**2) for i in range(21)]
        back,front=pts(1,-.39),pts(1,.1)
        n=len(front)
        sides=[tuple(reversed(f)) for f in chain(n,True)]
        mesh(back+front,sides+[tuple(range(n)),tuple(reversed(range(n,2*n)))],m)
        line(pts(1,.15),.16,white,8)
        line(pts(.84,.129),.071,gilt,6)
        slab(x,y,z-.15,w+.48,.85,.21)
        for k,c in [(.27,stone),(.19,gilt),(.13,'teal')]:
            ball((x,y-.18,z+.39*h),(k*h,.16+(1-k)*.18,k*h),c,12,5)
        for side in signs:
            u=x+side*w*.3
            line([(u+side*h*(.29-i*.011)*cos(i*.42),
                   y-.265,z+.28*h+h*(.29-i*.011)*sin(i*.42))
                  for i in range(22)],.09,white,5)
        crown(x,y,z+h,.83)

    def roof(x,y,z,w,d,h,m='teal',point=False,trunc=0):
        """庑殿屋面分片，瓦垄汇向脊端。trunc 为截顶后短边的剩余比例。"""
        a,b=w/2,d/2
        base=[(-a,-b),(a,-b),(a,b),(-a,b)]
        ridge=0 if point else max(0,a-b)
        peak=[(-ridge,0),(ridge,0),(ridge,0),(-ridge,0)]
        def pt(i,t,f):
            j=(i+1)%4
            f=f*(1-trunc)
            u,v=[(base[i][k]*(1-t)+base[j][k]*t)*(1-f)+
                 (peak[i][k]*(1-t)+peak[j][k]*t)*f for k in (0,1)]
            return (x+u,y+v,z+h*(f*.68+f*f*.32)/((1-trunc)*(1-.32*trunc)))
        slab(x,y,z-.19,w,d,.19,'blue')
        slab(x,y,z-.49,w-.83,d-.83,.34,'wall')
        for i in range(4):
            n=round((w if i%2==0 else d)/.36)
            cross=[[pt(i,t,f) for f in (0,.5,1)] for t in (0,1)]
            p,q=cross
            if p[2]==q[2]:
                mesh(p+q[:2],[(0,3,4,1),(1,4,2)],m)
            else:
                mesh(p+q,[(0,3,4,1),(1,4,5,2)],m)
                if trunc:
                    beam(p[2],q[2],.12,gilt,6)
            for j in range(1,n):
                line([pt(i,j/n,f) for f in (0,.5,1)],.053,m,5)
            line(p,.135,'ridge',7)
            beam(p[0],q[0],.088,'ridge',6)
            crown(p[0][0],p[0][1],z,.51)
        if not trunc:
            if ridge:
                beam((x-ridge,y,z+h),(x+ridge,y,z+h),.18,'ridge',8)
                for j in signs:
                    crown(x+j*ridge,y,z+h,.72)
            crown(x,y,z+h,.88)
        else:
            slab(x,y,z+h-.04,2*(ridge+(a-ridge)*trunc),d*trunc,.08,m)

    def facade(x,y,z,w,d,h,n,wing=False):
        """石砌的开间按独立房段排布。"""
        span=w/n
        front=y-d/2
        slab(x,y,z,w,d,h,'wall')
        for k,f,o,m in [(0,.047,.35,stone),(.06,.026,.2,white),(.875,.036,.37,white),
                        (.91,.043,.26,'teal'),(.95,.056,.56,white)]:
            slab(x,y,z+k*h,w+2*o,d+2*o,f*h,m)
        for i in range(n):
            u=x+(i+.5-n/2)*span
            arch(u,front,z+.107*h,.536*span,.673*h,'ink' if i+.5==n/2 else 'glass')
            arch(u,y+d/2,z+.12*h,.49*span,.62*h,'glass',pi,True)
            slab(u,front-.275,z+.918*h,span*.46,.092,.146,gilt)
        for side in signs:
            for j in signs:
                arch(x+side*w/2,y+j*d/4,z+.13*h,min(2,d*.25),.62*h,'glass',side*pi/2,True)
        for i in range(n+1):
            u=x+(i-n/2)*span
            post(u,front-.32,z,.9*h,min(span*.092,.43))
            slab(u,front-.36,z+.897*h,.79,.53,.21*h,white)
            if wing:
                crown(u,front-.36,z+1.1*h,.51)
            slab(u,y+d/2+.04,z+.04*h,.47,.3,.91*h)

    def jet(a,b,rise,r=.047):
        x,y,z=a
        u,v,h=b
        line([(x+(u-x)*t/12,y+(v-y)*t/12,z+(h-z)*t/12+rise*t*(12-t)/36)
              for t in range(13)],r,'spray',5)
        ball(b,(r*3.4,r*3.4,r*1.5),'spray',6,3)

    def basin(x,y,a,b,z=.54,scallop=0,n=64):
        def shape(k,h):
            return [(x+k*a*(1+scallop*cos(4*i*2*pi/n))*cos(i*2*pi/n),
                     y+k*b*(1+scallop*cos(4*i*2*pi/n))*sin(i*2*pi/n),h)
                    for i in range(n)]
        low,high=shape(1,.1),shape(1,z)
        mesh(low+high,chain(n,True),stone)
        mesh(high,[tuple(range(n))],'pool')
        line(shape(1,z+.075),.18,white,7,True)
        line(shape(1,.19),.215,stone,6,True)

    def parterre(x,y,w,d):
        slab(x,y,.119,w,d,.11,'grass')
        for j in signs:
            slab(x+j*(w/2-.21),y,.23,.42,d,.48,'hedge')
            slab(x,y+j*(d/2-.21),.23,w-.84,.42,.48,'hedge')
        r=min(w,d)*.325
        line([(x+r*cos(i*pi/2),y+r*sin(i*pi/2),.46) for i in range(4)],.21,'hedge',6,True)
        beam((x,y,.22),(x,y,1.12),.09,'wood',6)
        ball((x,y,1.39),(.73,.73,.89),'hedge',9,5)
        for k in range(8):
            a=(k+.5)*pi/4
            ball((x+w*.31*cos(a),y+d*.31*sin(a),.45),(.32,.32,.26),
                 'rose' if k%2 else 'ridge',6,3)

    # 双庭前铺设分带石地、对称修剪的绿篱和两处弧形水池。
    slab(0,0,0,95.6,39.6,.12,'sand')
    for x in [-23,22]:
        slab(x,-6,.12,28.5,14,.025,stone)
        slab(x,-6,.145,27.9,13.5,.032,'sand')
        for j in signs:
            slab(x+j*12,-6,.178,.19,13.49,.024,white)
            slab(x,-6+j*5.27,.18,27.88,.19,.025,white)
            for k in range(3):
                parterre(x+j*17.36,-15.9+k*7.52,5.02,5.92)
    for y in [-16,-9,-2,5,12]:
        parterre(-.46,y,3.9,5.64)

    if section:section(g,'西洋楼 · 前庭与花坛',0,0)
    # 海晏堂，十一开间，两翼方亭、中央贝壳水阶与十二座铜兽小喷泉。
    X=-23
    slab(X,10,.12,38,14,4.55,stone)
    slab(X,10,4.67,38.64,14.4,.36)
    for k in range(11):
        arch(X+(k-5)*3.42,3,.56,1.83,3.32,'glass',0,True)
    for j in signs:
        u=X+j*15.38
        facade(u,9.25,5.03,6.92,9.5,6.16,2,True)
        roof(u,9.25,11.46,7.74,10.48,3.72,point=True)
        rail((X+j*18.75,3.13,5.03),(X+j*18.75,16.83,5.03))
        rail((X+j*14.44,3.15,5.03),(X+j*18.75,3.15,5.03))
        rail((X+j*3.82,3.15,5.03),(X+j*12.15,3.15,5.03))
    facade(X,10,5.03,23.84,8,5.9,7)
    roof(X,10,11.26,24.86,8.92,2.67)
    pediment(X,5.23,11.29,10.75,2.48)
    for j in signs:
        rail((X+j*5.62,5.18,11.17),(X+j*11.57,5.18,11.17))
    slab(X,2.23,.12,7.64,3.74,4.6,'wall')
    slab(X,2.23,4.72,8,3.82,.324)
    rail((X-3.86,.53,5.03),(X+3.86,.53,5.03))
    # 两弧形楼梯在平台两侧回转。
    for j in signs:
        def stair(t,v):
            return X+j*(3.81+(8.82+v)*sin(pi*t/2)),2.78-(4.61+v)*cos(pi*t/2),5.03-4.88*t
        for k in range(28):
            t=k/28
            l,r=stair(t,-1.1),stair(t,1.1)
            u,v=stair((k+1)/28,-1.1),stair((k+1)/28,1.1)
            top=[l,r,(v[0],v[1],r[2]),(u[0],u[1],l[2])]
            if j<0: top.reverse()
            mesh([(p,q,.12) for p,q,s in top]+top,chain(4,True)+[(4,5,6,7)],
                 stone if k%2 else 'ivory')
        for v in [-1.08,1.08]:
            line([(p,q,s+.86) for p,q,s in (stair(k/28,v) for k in range(29))],.134,white,7)
            for k in range(29):
                p,q,s=stair(k/28,v)
                beam((p,q,s-.08),(p,q,s+.91),.098,white,6)
        slab(X+j*3.18,-1.19,.12,1.31,3.52,4.928)
        rail((X+j*2.59,-2.82,5.03),(X+j*2.59,.49,5.03))
        rail((X+j*2.59,-2.82,5.03),(X+j*3.83,-2.82,5.03))
    basin(X,-7.23,9.86,5.36)
    for k in range(7):
        width=2.83-k*.23
        y=-3.18+k*.625
        slab(X,y,.18,width*2,1.04,.92+.48*k)
        slab(X,y,1.1+.48*k,width*2,.99,.075,'pool')
        slab(X,y-.487,.6+.48*k,width*2-.29,.112,.575,'spray')
    for k in range(-5,6):
        a=k*.213
        beam((X,.12,3.72),(X+sin(a)*2,.06,3.72+1.21*cos(a)),.094,white,7,.204)
    for j in signs:
        for k in range(6):
            a=(k-2.5)*.359
            p,q=X+j*9.71*cos(a),-7.23+5.33*sin(a)
            slab(p,q,.18,1.07,1.06,1.15)
            slab(p,q,1.32,1.23,1.19,.16,stone)
            sculpt(p,q,1.48,[(.4,0),(.34,.31),(.41,.57),(.22,.78)],gilt,8)
            ball((p-j*.07,q,2.46),(.33,.276,.31),gilt,8,4)
            ball((p-j*.32,q,2.42),(.19,.14,.13),gilt,7,3)
            for side in signs:
                beam((p,q+side*.18,2.57),(p+j*.13,q+side*.24,2.77+.09*(k%3)),
                     .12,gilt,5,.035)
            jet((p-j*.46,q,2.4),(X+j*(1.08+abs(k-2.5)*.28),-7.32+2.4*sin(a),.57),1.19,.044)

    if section:section(g,'海晏堂 · 十二兽首喷泉',-23,0)
    # 远瀛观，倒凹式高台和三重琉璃檐。
    X=22
    slab(X,11.54,.12,37,14.92,3.57,stone)
    slab(X,11.54,3.69,37.51,15.36,.32)
    facade(X,13.71,4.01,16.4,8.8,6.54,5)
    roof(X,13.71,10.98,17.32,9.94,1.18,'teal',trunc=.62)
    slab(X,13.71,12.16,13.33,6.13,.64,'blue')
    roof(X,13.71,12.8,14.73,7.21,1.02,'gold',trunc=.62)
    slab(X,13.71,13.82,11.82,4.42,.54,'blue')
    roof(X,13.71,14.36,12.74,5.32,1.96)
    pediment(X,8.43,10.88,8.6,1.92)
    for j in signs:
        u=X+j*12.99
        facade(u,11.78,4.01,9.53,11.37,5.5,3,True)
        roof(u,11.78,9.95,10.54,12.58,3.31,point=True)
        rail((X+j*7.41,4.21,4.01),(X+j*11.96,4.21,4.01))
        rail((X+j*15.52,4.21,4.01),(X+j*18.36,4.21,4.01))
        rail((X+j*18.36,4.21,4.01),(X+j*18.36,18.75,4.01))
        for k in range(18):
            slab(X+j*13.75,-2.63+k*.372,.12,3.52,.382,3.89*(k+1)/18)
        for side in signs:
            p=X+j*13.75+side*1.65
            rail((p,-2.74,.29),(p,3.94,4.01))
    for i in range(9):
        slab(X,3.79+i*.56,4.01,11.8,.556,.07,'wall')

    if section:section(g,'远瀛观 · 三重檐',22,11)
    # 大水法，弧顶石龛、七层水帘、两座喷泉塔与十犬逐鹿。
    slab(X,2.43,.12,15.16,3.5,4.07,'wall')
    slab(X,2.43,4.19,15.53,3.64,.23,white)
    slab(X,1.69,4.41,7.09,2.04,1.59,'wall')
    pediment(X,.15,6.02,7.4,1.91)
    arch(X,.65,1.06,4.38,4.89,'stone')
    for k in range(-7,8):
        a=k*pi/14
        end=(X+1.94*sin(a),.36,3.85+1.86*cos(a))
        beam((X,.1,3.64),end,.093,white,7,.18)
    for j in signs:
        for dx in (2.75,3.61):
            post(X+j*dx,.18,.22,5.85,.365)
            crown(X+j*dx,.18,6.11,.97)
        arch(X+j*5.6,.68,.71,2.12,3.08,'glass')
        post(X+j*7.32,.16,.21,4.37,.38)
        crown(X+j*7.32,.16,4.58,1.06)
        line([(X+j*(3.7+t/4),.36,4.52+1.52*(1-t/14)**3) for t in range(15)],.204,white,7)
        jet((X+j*5.6,.48,2.48),(X+j*4.64,-3.92,.57),.94,.085)
    for k in range(7):
        w=4.6-.34*k
        y=-3.12+.453*k
        slab(X,y,.23,w,.81,.74+.428*k)
        slab(X,y,.97+.428*k,w,.74,.074,'pool')
        slab(X,y-.39,.6+.428*k,w-.23,.11,.445,'spray')
    for k in range(-1,2):
        ball((X+k*.88,.09,3.98),(.366,.346,.405),gilt,9,5)
        jet((X+k*.88,-.23,3.93),(X+k*.74,-1.13,3.12),.28,.09)
    basin(X,-6.01,8.16,4.86,scallop=.084)
    sculpt(X,-6.02,.5,[(1.52,0),(1.24,.32),(.93,.49),(.95,.67)],stone,12)
    ball((X,-6,2.12),(.91,.31,.42),gilt,10,6)
    for j in signs:
        for i in signs:
            beam((X+.55*i,-6+j*.185,2.12),(X+.63*i,-6+j*.225,1.16),.121,gilt,7,.083)
        for k in range(5):
            a=-1.03+k*.485
            q=1+.084*cos(4*a)
            x,y=X+j*7.81*cos(a)*q,-6.01+4.66*sin(a)*q
            sculpt(x,y,.47,[(.52,0),(.51,.37),(.42,.46)],white,7)
            ball((x,y,1.22),(.46,.26,.35),gilt,8,4)
            ball((x-.32*j,y,1.58),(.23,.21,.22),gilt,7,3)
            jet((x-.47*j,y,1.61),(X+j*.91,-6.02+sin(a),.6),1.47,.045)
        line([(X-.97,-6+.15*j,3.13),(X-.86,-6+.36*j,3.62),
              (X-.58,-6+.48*j,3.89),(X-.22,-6+.63*j,4.02)],.061,gilt,6)
        for k in range(2):
            beam((X-.86+.24*k,-6+j*(.36+.12*k),3.62+.24*k),
                 (X-.91+.22*k,-6+j*(.41+.15*k),3.99+.18*k),.055,gilt,6,.016)
    beam((X-.59,-6,2.21),(X-.93,-6,2.99),.29,gilt,9,.2)
    ball((X-1.06,-6,3.06),(.374,.23,.23),gilt,9,4)
    jet((X-1.35,-6,3.02),(X-3.45,-6,.55),1.63,.055)

    for j in signs:
        p,q=X+j*12.3,-7.1
        basin(p,q,2.53,2.53,n=32)
        for k in range(4):
            z=.52+k*1.49
            r=1.43-.25*k
            sculpt(p,q,z,[(r*.7,0),(r*.65,.17),(r*.32,.53),(r*.47,1.04),
                          (r,1.3),(r,1.46),(r*.95,1.51)],white,8)
            beam((p,q,z+1.31),(p,q,z+1.41),r*1.02,gilt,8)
            for t in range(8):
                a=pi*t/4
                u,v=cos(a),sin(a)
                jet((p+r*u,q+r*v,z+1.42),(p+(r+.62)*u,q+(r+.62)*v,z-.02),.41,.048)
        crown(p,q,6.5)
        for k in range(4):
            a=pi*k/2
            jet((p,q,7.74),(p+.71*cos(a),q+.71*sin(a),6.54),.79,.042)

    if section:section(g,'大水法 · 十犬逐鹿',22,-6)
    # 观水法，向北的五扇围屏与御座。
    for k in range(3):
        slab(X,-15.41,.12+.17*k,13.12-.55*k,5.87-.53*k,.17,stone if k%2 else white)
    for k in range(-2,3):
        a=.27*k
        p,q=X+7.21*sin(a),-9.37-7.21*cos(a)
        h=2.78-.36*abs(k)
        slab(p,q,.63,1.96,.45,h,'wall',a)
        for side in signs:
            slab(p-.19*side*sin(a),q+.19*side*cos(a),.99,1.52,.103,h-.72,stone,a)
            ball((p-.25*side*sin(a),q+.25*side*cos(a),.63+h/2),(.41,.12,.59),white,8,4)
        slab(p,q,.63+h,2.05,.68,.16,white,a)
        crown(p,q,.79+h,.48)
    slab(X,-15.48,.63,1.98,1.07,.63,gilt)
    slab(X,-15.99,1.26,1.98,.17,.78,gilt)
    for j in signs:
        slab(X+j*.93,-15.42,1.26,.14,1.01,.28,gilt)
        p=X+j*6.41
        slab(p,-15.84,.13,1.05,1.05,.82)
        beam((p,-15.84,.95),(p,-15.84,3.47),.65,white,4,.21)
        crown(p,-15.84,3.47,.48)
        parterre(X+j*10.64,-16.08,5.6,5.64)
        parterre(-23+j*12.54,-16.08,4.79,5.64)
    if section:section(g,'观水法 · 石屏与御座',22,-15)
