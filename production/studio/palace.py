"""Timber halls and open pavilions. Distances within the builder use the depth
of the plinth as a unit. Local -Y looks out over the main approach.
"""
from math import atan2, cos, sin, pi, hypot


def hall(g, w=18, d=10, roof='gold', tiers=1, open_sides=False,
         style='hip', detail=1):
    """Build one architectural unit at ground level using the supplied mesh sink."""
    width = w / d
    hexagonal = style == 'hex'
    pointed = style in ('hex', 'point')
    pavilion = pointed or open_sides
    trim = {'gold':'ridge', 'teal':'jade', 'slate':'slate'}.get(roof, roof)
    edge = {'gold':'bronze', 'teal':'jade', 'slate':'ink'}.get(roof, trim)
    double = tiers >= 2
    rich = bool(detail)
    radius = .019 if pavilion else .016

    def scale(p):
        return tuple(x*d for x in p)

    def box(p, sz, m, angle=0):
        g.box(scale(p), scale(sz), m, angle=angle)

    def pole(a, b, r, m, n=8, r2=None):
        g.beam(scale(a), scale(b), d*r, m, n=n,
               r2=None if r2 is None else d*r2)

    def orb(p, r, m, n=8, k=4):
        g.ball(scale(p), scale(r), m, seg=n, rings=k)

    def pipe(pts, r, m, n=6):
        g.line([scale(x) for x in pts], r*d, m, n=n)

    def mesh(pts, polys, m):
        g.mesh([scale(x) for x in pts], polys, m)

    def ring(delta):
        x, y = max(.09,width*.5 + delta), max(.09,.5 + delta)
        if hexagonal:
            return [(cos(k*pi/3)*x, sin(k*pi/3)*y) for k in range(-2,4)]
        return [(-x,-y), (x,-y), (x,y), (-x,y)]

    def edges(points):
        for i, a in enumerate(points):
            yield i, a, points[(i+1)%len(points)]

    def slab(delta, bottom, top, m):
        r = ring(delta)
        if not hexagonal:
            box((0,0,(bottom+top)/2), (2*r[1][0],2*r[2][1],top-bottom),m)
            return
        faces = [(5,4,3,2,1,0),(6,7,8,9,10,11)]
        faces += [(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
        mesh([(x,y,z) for z in (bottom,top) for x,y in r], faces, m)

    def side(a,b):
        dx,dy = b[0]-a[0], b[1]-a[1]
        length = hypot(dx,dy)
        ax,ay = dx/length,dy/length
        def at(x,out,z):
            return (a[0]+x*ax+out*ay,a[1]+x*ay-out*ax,z)
        return length, atan2(dy,dx), at

    def bays(i):
        if hexagonal:
            return 1
        if open_sides:
            return 1 if i%2 or width < 1.35 else 3
        span = width if not i%2 else 1.
        return min(11, max(3, 1+2*int((span-.16)/.59)))

    # Recessed stone dado, a thin drip course, and white marble upper pavement.
    slab(-.001,-.012,.016,'stone')
    slab(-.014, .016,.058,'stone')
    if rich:
        slab(-.007,.050,.060,'ivory')
    slab(.000,.060,.078,'ivory')
    slab(-.031,.078,.081,'stone')
    half_stair = min(.16, width*.178) if not hexagonal else min(.139,.138*width)
    stair_depth = .119
    for i,a,b in edges(ring(0)):
        if i not in (0, 3 if hexagonal else 2):
            continue
        span,angle,at = side(a,b)
        steps = 6 if rich else 4
        for j in range(steps):
            depth = stair_depth*(steps-j)/steps
            top = .078*(j+1)/steps
            box(at(span/2,depth/2-.002,top/2-.003),
                (2*half_stair,depth,top+.006),'ivory',angle)
        for sign in (-1,1):
            x = span/2+sign*(half_stair+.0085)
            pole(at(x,-.005,.087),at(x,stair_depth,.012),
                 .013,'stone',n=6)
        if not open_sides and width > 1.38:
            # Central sloping ceremonial pavement.
            a1,a2 = span/2-.031,span/2+.031
            vs = [at(a1,stair_depth,.014),at(a2,stair_depth,.014),
                  at(a2,-.003,.081),at(a1,-.003,.081)]
            mesh(vs,[(0,1,2,3)],'stone')

    # Split the balustrade at each flight of steps.
    if rich or open_sides:
        railmat = 'red' if open_sides else 'ivory'
        railcap = 'claret' if open_sides else 'ivory'
        for i,a,b in edges(ring(-.023)):
            span,angle,at = side(a,b)
            entrance = i in (0, 3 if hexagonal else 2)
            intervals = [(0,span)]
            if entrance:
                k = half_stair+.018
                intervals = [(0,span*.5-k),(span*.5+k,span)]
            for start,end in intervals:
                length = end-start
                if length < .055:
                    continue
                count = max(1,round(length/(.206 if rich else .31)))
                mid = (start+end)*.5
                for z,dy,dz,m in ((.088,.021,.013,railmat),(.157,.015,.013,railcap)):
                    box(at(mid,0,z),(length,dy,dz),m,angle)
                if rich:
                    box(at(mid,0,.123),(length,.009,.009),railmat,angle)
                for j in range(count+1):
                    x = start + j*length/count
                    if j != count or end != span:
                        box(at(x,0,.127),(.023,.023,.092),railmat,angle)
                        if rich:
                            box(at(x,0,.176),(.027,.027,.012),railcap,angle)
                            if not open_sides:
                                pole(at(x,0,.182),at(x,0,.198),.011,'ivory',n=5,r2=.003)
                    if rich and j < count:
                        for frac in (.25,.5,.75):
                            box(at(x+frac*length/count,0,.122),
                                (.007,.008,.060),railmat,angle)

    # Long faces carry ventilated lattice panels, timber doors and solid sills.
    if not open_sides:
        slab(-.164,.080,.380,'claret')
        for i,a,b in edges(ring(-.164)):
            length,angle,at = side(a,b)
            count = bays(i)
            step = length/count
            for j in range(count):
                mid = (j+.5)*step
                main_door = (i in (0, 3 if hexagonal else 2) and j==count//2)
                sill = .155 if main_door else .175
                head = .318
                field = step*.88
                box(at(mid,.003,(sill+head)/2),(field,.013,head-sill),
                    'glass' if main_door or j%2 else 'paper',angle)
                box(at(mid,.004,(sill+.087)/2),(field,.012,sill-.087),
                    'red' if main_door else 'claret',angle)
                for z,t,m in ((sill,.012,'red'),(head,.014,'red'),(.335,.009,'cyan')):
                    box(at(mid,.013,z),(step,.012,t),m,angle)
                if rich:
                    for z in (.101,sill-.014):
                        box(at(mid,.011,z),(field,.009,.004),'wood',angle)
                    for k in range(1,5):
                        z = sill+(head-sill)*k/5
                        box(at(mid,.012,z),(field,.008,.0045),
                            'wood' if k not in (1,4) else 'claret',angle)
                parts = 8 if rich else 4
                for k in range(parts+1):
                    x = mid+(k/parts-.5)*field
                    if rich and k%2:
                        box(at(x,.012,(sill+head)/2),
                            (.0045,.009,head-sill),'wood',angle)
                    else:
                        box(at(x,.015,.205),
                            (.010,.012,.243),'red',angle)
                if main_door and rich:
                    for sign in (-1,1):
                        orb(at(mid+sign*.018,.025,.157),(.008,)*3,'bronze',6,3)

    def lantern(x,y,top):
        pole((x,y,top-.036),(x,y,top),.0032,'bronze',5)
        pole((x,y,top-.046),(x,y,top-.034),.017,'bronze',8)
        orb((x,y,top-.073),(.028,.028,.037),'red',8,5)
        pole((x,y,top-.111),(x,y,top-.100),.016,'bronze',8)
        pole((x,y,top-.141),(x,y,top-.111),.003,'ridge',5,.005)

    # Painted lintels sit above the columns. A three-stage timber bracket at
    # each bay cantilevers out under the swept eaves.
    supports = ring(-.081)
    for i,a,b in edges(supports):
        length,angle,at = side(a,b)
        count = bays(i)
        for z,thickness,height,m in ((.350,.034,.019,'claret'),
                                      (.369,.038,.022,'blue'),
                                      (.384,.043,.008,'bronze'),
                                      (.401,.045,.026,'cyan')):
            box(at(length/2,0,z),(length+.026,thickness,height),m,angle)
        for j in range(count):
            u = j*length/count
            x,y,_ = at(u,0,0)
            pole((x,y,.080),(x,y,.103),radius*1.48,'ivory',8,radius*1.32)
            pole((x,y,.100),(x,y,.358),radius,'red',
                 10 if rich else 7,radius*.88)
            if rich:
                pole((x,y,.101),(x,y,.111),radius*1.13,'ink',8)
                pole((x,y,.332),(x,y,.348),radius*1.11,'bronze',8)
                box(at(u+length/count/2,.021,.368),
                    (length/count*.57,.006,.008),'cyan',angle)
                box(at(u+length/count/2,.026,.368),
                    (.022,.006,.012),'bronze',angle)
            # Ends of transverse beams and dougong blocks.
            box(at(u,.011,.373),(.063,.079,.023),'red',angle)
            box(at(u,.027,.396),(.090,.097,.022),'cyan',angle)
            if j==0:
                ex,ey=ring(.084)[i]
                rise=(.077 if pointed else .066)*(.75 if double else 1)
                pole((x,y,.403),(ex*.983,ey*.983,.423+rise),
                     .021,'claret',6,.013)
                pole((x,y,.402),(x,y,.416+rise*.73),
                     .020,'cyan',6,.022)
            if rich:
                box(at(u,.029,.386),(.072,.109,.007),'bronze',angle)
                for sign in (-1,1):
                    box(at(u+.036*sign,.041,.410),
                        (.023,.096,.017),'blue',angle)
                if j==0:
                    box(at(u-.014,.018,.411),(.080,.079,.019),'red',angle)
        if rich and i in (0, 3 if hexagonal else 2):
            for sign in (-1,1):
                offset=length*.5+sign*min(length*.32,
                           .24 if open_sides else length/count*.64)
                box(at(offset,.027,.361),(.016,.065,.012),'claret',angle)
                x,y,z = at(offset,.044,.357)
                lantern(x,y,z)

    if double:
        # A visible clerestory and painted lintel separate the two roofs.
        slab(-.191,.533,.645,'claret')
        for delta,bottom,top,m in ((-.180,.574,.586,'bronze'),
                                     (-.182,.586,.634,'blue'),
                                     (-.169,.634,.648,'cyan'),
                                     (-.163,.648,.655,'bronze'),
                                     (-.155,.655,.677,'red')):
            slab(delta,bottom,top,m)
        for i,a,b in edges(ring(-.179)):
            length,angle,at = side(a,b)
            count=max(1,bays(i))
            for j in range(count):
                box(at(j*length/count,.004,.620),(.031,.034,.082),'red',angle)
                box(at((j+.5)*length/count,.005,.608),
                    (.62*length/count,.017,.016),'cyan',angle)
                if rich:
                    box(at(j*length/count,.011,.643),(.066,.057,.019),
                        'bronze',angle)
                    box(at((j+.5)*length/count,.015,.608),
                        (.019,.005,.019),'bronze',angle)

    def cover(base, delta, rise, skirt=False):
        outline = ring(delta)
        half_ridge = max(.155*width, width*.5+delta-.42)
        z_top = base+rise
        if skirt:
            target = ring(-.218)
        elif pointed:
            target = [(0,0)]*len(outline)
        else:
            target = [(-half_ridge,0),(half_ridge,0),
                      (half_ridge,0),(-half_ridge,0)]
        # Varying pitch across each facet and a separate boundary function
        # preserve matching hips. Tile rolls are modeled in the roof surface.
        ns = (4 if skirt else 7) if rich else (3 if skirt else 5)
        curl = (.077 if pointed else .066) * (.75 if skirt else 1)
        pitch = .36 if pointed else .48
        for i,a,b in edges(outline):
            c,e = target[i],target[(i+1)%len(target)]
            apex = c==e

            def surf(u, v, bump=0):
                q=abs(2*u-1)
                sweep=q**4.5*(1-v)**2.25
                flare=.014*sweep
                x = (a[0]+(b[0]-a[0])*u)*(1-v)*(1+flare)
                y = (a[1]+(b[1]-a[1])*u)*(1-v)*(1+flare)
                x += (c[0]+(e[0]-c[0])*u)*v
                y += (c[1]+(e[1]-c[1])*u)*v
                z = base+rise*(pitch*v+(1-pitch)*v*v)+curl*sweep
                if not (pointed or skirt):
                    z += .012*v**4*(1 if apex else q**4)
                return (x,y,z+bump)

            length = hypot(b[0]-a[0],b[1]-a[1])
            density = (16 if double else 20) if pavilion else 25
            rows = max(7,round(length*density)) if rich else 9
            profile = [(0,0),(.34,0),(.55,.0075),(.76,0)] if rich else [(0,0)]
            columns = [((j+u)/rows,h) for j in range(rows) for u,h in profile] + [(1,0)]
            count = len(columns)
            verts,faces = [],[]
            for j in range(ns+1):
                v = j/ns
                if apex and j==ns:
                    verts.append(surf(0,1))
                    break
                fade = (1-v) if apex else (1-.43*v)
                verts.extend(surf(u,v,h*fade) for u,h in columns)
            for j in range(ns):
                for k in range(count-1):
                    t=j*count+k
                    faces.append((t,t+1,count*ns) if (apex and j==ns-1)
                                 else (t,t+1,t+1+count,t+count))
            mesh(verts,faces,roof)

            # A narrow yellow/blue fascia on the visible edge. The dark
            # underside forms a continuous soffit, including the corners.
            edgepts = [surf(u,0,h) for u,h in columns]
            flat = [surf(u,0,-.012) for u,h in columns]
            n = len(columns)
            mesh(edgepts+flat,[(k+n,k+n+1,k+1,k) for k in range(n-1)],trim)
            rim = [surf(k/rows,0,-.012) for k in range(rows+1)]
            for level,m in ((-.018,edge),(-.032,'claret'),(-.039,'cyan')):
                if not rich and level != -.032:
                    continue
                lower=[surf(k/rows,0,level) for k in range(rows+1)]
                n=len(rim)
                mesh(rim+lower,[(k+n,k+n+1,k+1,k) for k in range(n-1)],m)
                rim=lower
            mesh(rim+[(0,0,base-.048)],
                 [(k+1,k,len(rim)) for k in range(rows)],'claret')

            # Rolled corner ribs, ceramic beasts and the projecting eave tips.
            backbone=[surf(0,j/ns,.0085) for j in range(ns+1)]
            pipe(backbone,.014 if not pavilion else .012,trim,7 if rich else 5)
            x,y,z=backbone[0]
            extra=.023/hypot(x,y)
            tip=(x*(1+extra),y*(1+extra),z+.029)
            pole((x,y,z-.010),tip,.015,trim,7,.004)
            if rich:
                for t in ((.13,.215,.30) if not pavilion and not skirt else (.19,)):
                    px,py,pz=surf(0,t,.017)
                    orb((px,py,pz+.007),(.010,.010,.011),trim,6,3)
                    pole((px,py,pz+.014),(px+x*extra*.26,py+y*extra*.26,pz+.030),
                         .007,edge,5,.003)
                if open_sides or (double and not skirt):
                    pole((x,y,z-.047),(x,y,z-.078),.0028,'bronze',5)
                    pole((x,y,z-.077),(x,y,z-.095),.006,'bronze',6,.016)
                    orb((x,y,z-.100),(.004,.004,.007),'bronze',5,3)

        if skirt:
            return
        if pointed:
            # A gilt lotus seat and stacked gourd-shaped finial.
            for a,b,r,s,m in ((-.037,.006,.060,.061,trim),
                              (.006,.036,.069,.043,'bronze'),
                              (.036,.048,.042,.051,edge),
                              (.048,.069,.052,.018,'bronze'),
                              (.105,.157,.018,.002,'bronze')):
                pole((0,0,z_top+a),(0,0,z_top+b),r,m,12 if rich else 8,s)
            orb((0,0,z_top+.090),(.029,.029,.036),'bronze',10 if rich else 6,5)
        else:
            # The ridge follows a shallow catenary, rising into paired chiwen.
            n = 14 if rich else 8
            pts=[]
            for j in range(n+1):
                u = 2*j/n-1
                pts.append((half_ridge*u,0,z_top+.019+.012*u**4))
            pipe(pts,.024,trim,8)
            if rich:
                pipe([(x,y,z+.022) for x,y,z in pts],.006,edge,6)
            for sign in (-1,1):
                def chi(x,z):
                    return (sign*(half_ridge+x),0,z_top+z)
                pole(chi(-.011,.012),chi(.008,.064),.034,trim,8,.022)
                pipe([chi(-.005,.037),chi(.021,.058),
                      chi(.027,.081),chi(.018,.093),chi(.003,.098)],
                     .010,trim,6)
                if rich:
                    pole(chi(-.014,.027),chi(-.040,.065),.016,trim,7,.003)
                    orb(chi(.001,.076),(.014,.017,.012),edge,6,4)
                    for y in (-.024,.024):
                        orb((sign*(half_ridge-.008),y,z_top+.044),
                            (.006,.006,.006),'bronze',6,3)

    if double:
        cover(.455,.084,.123,True)
        cover(.704,-.032,.380 if pointed else .247)
    else:
        cover(.455,.084,.402 if pointed else .268)


def gate(g, w=10, roof='gold'):
    """Three spans and four posts. The wing roofs step down on either side."""
    trim={'gold':'ridge', 'teal':'jade', 'slate':'slate'}.get(roof,roof)

    def xyz(x,y,z):
        return (x*w,y*w,z*w)

    def box(x,y,z,a,b,h,m):
        g.box(xyz(x,y,z),xyz(a,b,h),m)

    def stem(x,z0,z1,r,m,r2=None):
        g.beam(xyz(x,0,z0),xyz(x,0,z1),w*r,m,
               n=10,r2=None if r2 is None else w*r2)

    def canopy(x,z,wide,depth,rise):
        # A swept hip roof, complete with roll tiles and corner ridges.
        a,b=wide/2,depth/2
        r=a-b*.91
        corners=[(-a,-b),(a,-b),(a,b),(-a,b)]
        crown=[(-r,0),(r,0),(r,0),(-r,0)]
        for i in range(4):
            k=(i+1)%4
            def at(u,v,h=0):
                q=abs(2*u-1)
                sweep=(1-v)**2*q**4
                px,py=(corners[i][j]*(1-u)+corners[k][j]*u for j in (0,1))
                rx=crown[i][0]*(1-u)+crown[k][0]*u
                return xyz(x+px*(1-v)*(1+.009*sweep)+rx*v,
                           py*(1-v)*(1+.009*sweep),
                           z+rise*(.41*v+.59*v*v)+.019*sweep+h)
            n=(16 if wide>.4 else 12) if i%2==0 else 6
            profile=[(j/(2*n),.003*(j%2)) for j in range(n*2+1)]
            cols=2*n+1
            vs=[]
            for j in range(5):
                if i%2 and j==4:
                    vs.append(at(.5,1))
                else:
                    vs.extend(at(u,j/4,h*(1-j/4)) for u,h in profile)
            faces=[]
            for j in range(4):
                for t in range(cols-1):
                    p=j*cols+t
                    if i%2 and j==3:
                        faces.append((p,p+1,4*cols))
                    else:
                        faces.append((p,p+1,p+1+cols,p+cols))
            g.mesh(vs,faces,roof)
            band=vs[:cols]
            for off,m in ((-.006,trim),(-.014,'claret')):
                lower=[at(u,0,off) for u,h in profile]
                g.mesh(band+lower,[(j+cols,j+cols+1,j+1,j) for j in range(cols-1)],m)
                band=lower
            g.mesh(band+[xyz(x,0,z-.018)],[(j+1,j,cols) for j in range(cols-1)],'blue')
            g.line([at(0,j/4,.003) for j in range(5)],.005*w,trim,n=6)
            g.beam(at(0,0),at(0,0,.015),w*.006,trim,n=6,r2=.001*w)
        g.beam(xyz(x-r,0,z+rise+.005),xyz(x+r,0,z+rise+.005),
               w*.009,trim,n=8)
        for s in (-1,1):
            g.line([xyz(x+s*(r+u),0,z+rise+v)
                    for u,v in ((-.012,.006),(.003,.014),(.006,.026),(-.004,.030))],
                   .005*w,trim,n=6)

    for x in (-.434,-.152,.152,.434):
        high=abs(x)<.25
        top=.584 if high else .452
        box(x,0,.009,.071,.160,.024,'stone')
        box(x,0,.028,.064,.149,.014,'ivory')
        box(x,0,.071,.048,.069,.076,'stone')
        for s in (-1,1):
            box(x,s*.049,.043,.042,.038,.019,'ivory')
            g.beam(xyz(x,s*.061,.048),xyz(x,s*.031,.097),
                   w*.019,'ivory',n=8,r2=.014*w)
        stem(x,.098,.110,.036,'ivory',.033)
        stem(x,.110,top,.019,'red',.016)
        for q in (.111,.127,top-.101,top-.035):
            stem(x,q,q+.009,.021,'bronze')
        for h,dx,dy,m in ((.048,.053,.070,'claret'),
                            (.035,.077,.091,'cyan'),
                            (.021,.061,.113,'red'),
                            (.012,.091,.119,'bronze')):
            box(x,0,top-h,dx,dy,.012,m)

    for x in (0,-.293,.293):
        high=x==0
        length=.304 if high else .282
        z=.589 if high else .453
        sill=.374 if high else .306
        middle=(z+sill)/2
        for h,t,b,m in ((sill,.019,.057,'red'),(sill+.013,.007,.061,'bronze'),
                        (sill+.030,.024,.045,'cyan'),
                        (z-.066,.013,.060,'bronze'),(z-.048,.024,.054,'blue'),
                        (z-.028,.016,.065,'cyan'),(z-.017,.008,.069,'red')):
            box(x,0,h,length+.036,b,t,m)
        # Gold-edged inset cartouche and a row of carved wood panels.
        rows=7 if high else 5
        for j in range(rows+1):
            box(x+length*(j/rows-.5),0,middle-.015,
                .012,.034,z-sill-.076,'claret')
        for s in (-1,1):
            bx=x+s*length*.5
            g.beam(xyz(bx,0,sill-.082),xyz(bx-s*.076,0,sill-.004),
                   .011*w,'claret',n=6,r2=.016*w)
            g.beam(xyz(bx,0,sill-.049),xyz(bx-s*.052,0,sill-.001),
                   .007*w,'bronze',n=6,r2=.009*w)
            for j in range(3):
                box(bx-s*(.018+.014*j),0,sill-.014-.013*j,
                    .031,.027,.021,'cyan' if j!=1 else 'blue')
        panel_height=.082 if high else .043
        panel_width=.226 if high else .102
        box(x,0,middle-.013,panel_width,.044,panel_height,'bronze')
        box(x,0,middle-.013,panel_width-.010,.050,panel_height-.010,'blue')
        for s in (-1,1):
            for j in (() if high and s==-1 else (-1,0,1)):
                px=x+j*panel_width*.266
                g.beam(xyz(px,s*.024,middle-.013),xyz(px,s*.027,middle-.013),
                       w*(.013 if high else .008),'bronze',n=8)
        for j in (-1,0,1):
            px=x+j*length*.242
            box(px,0,z-.022,.041,.093,.016,'red')
            box(px,0,z-.014,.057,.105,.010,'cyan')
        canopy(x,z,.430 if high else .350,.180 if high else .149,.075 if high else .063)
