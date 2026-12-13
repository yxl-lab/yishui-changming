"""福海舟楫。船头朝局部 +X，原点在静水面。"""

from math import cos, pi, sin


def boat(g, large=True):
    """Build a painted pleasure barge or a small covered skiff."""
    half = 5. if large else 2.5
    size = 1. if large else .55
    breadth = 1.34 if large else .75

    def sheet(rows, material, rev=False, smooth=False):
        n = len(rows[0])
        faces = []
        for i in range(len(rows)-1):
            for j in range(n-1):
                a = i*n+j
                face = (a, a+1, a+n+1, a+n)
                faces.append(face[::-1] if rev else face)
        g.mesh([p for row in rows for p in row], faces, material, smooth)

    def side(x):
        t = x/half
        return breadth*(1-.043*t**2-.104*t**4-(.78 if x > 0 else .60)*t**6)

    def deck(x):
        return size*(.41+(.57 if x > 0 else .36)*(x/half)**6)

    def post(x, y, bottom, top, r, m, n=6, r2=None):
        g.beam((x, y, bottom), (x, y, top), r, m, n, r2)

    def lantern(x, y, top, s):
        post(x, y, top-.12*s, top, .011*s, 'bronze', 4)
        post(x, y, top-.37*s, top-.105*s, .068*s, 'bronze')
        g.ball((x, y, top-.235*s), (.114*s, .114*s, .137*s), 'red', 8, 4)
        post(x, y, top-.49*s, top-.36*s, .028*s, 'ridge', 5, .012*s)

    # Flared sides, raised ends, a dark keel and gilded strakes.
    xs = [half*i/14 for i in range(-14, 15)]
    bands = [(-.82, .56, 'ink'), (-.33, .91, 'claret'), (-.232, .959, 'bronze'),
             (-.182, .979, 'teal'), (-.085, 1., 'ridge'), (-.055, 1.013, 'red'),
             (0., 1.013, None)]
    if not large:
        bands = [(-.83, .46, 'ink'), (-.32, .914, 'wood'),
                 (-.12, 1., 'ink'), (0., 1.012, None)]

    def hull(x, s, band):
        h, w, _ = band
        t = (h+.82)/.82
        return (x*(.954+.046*t), s*side(x)*w, deck(x)*t + size*(-.41)*(1-t))

    for s in (-1, 1):
        for a, b in zip(bands, bands[1:]):
            sheet([[hull(x, s, row) for x in xs] for row in (a,b)],
                  a[2], s > 0, True)
        x = s*half
        sheet([[hull(x, j, band) for j in (-1,1)] for band in bands],
              'claret' if large else 'wood', s < 0)
        g.line([hull(x, s, bands[-1]) for x in xs],
               .034*size, 'bronze' if large else 'wood', 5)
    for j, m in [(0,'ink'), (-1,'wood')]:
        sheet([[hull(x, s, bands[j]) for x in xs] for s in (-1,1)], m, j == 0)
    for x in xs[1:-1]:
        g.box((x, 0, deck(x)+.003), (.009*size, 1.92*side(x), .006), 'ink')

    # Small disconnected leaves of foam on both sides of the bow and wake.
    for s in (-1,1):
        for i, (start, end, gap, width) in enumerate([
                (.950, .22, .0, .048), (.80, .40, .21, .026),
                (.25, -.68, .07, .031), (-.33, -1.26, .18, .042),
                (-.86, -1.10, -.13, .026)]):
            points = [[], []]
            for j in range(13):
                t = j/12
                u = start+(end-start)*t
                y = side(max(0., u)*half)*.94 + (gap+.39*t+.096*sin(pi*t))*size
                for k in (0,1):
                    points[k].append((u*half, s*(y + k*size*width*(.02+sin(pi*t))),
                                      .016 + i*.0005))
            sheet(points,'glint', s > 0)

    if not large:
        # Woven barrel canopy stitched onto curved bamboo hoops.
        for x in (-1.73, .86, 1.43):
            g.box((x, 0, .286), (.29, 1.81*side(x), .068), 'wood')
            for s in (-1, 1):
                g.box((x, s*.47, .254), (.21, .08, .067), 'ink')

        def arch(x, a, r=1.):
            return (x, r*.662*cos(a), .245+r*1.075*sin(a))

        arcs = [pi*i/16 for i in range(17)]
        for i in range(3):
            l = -1.48 + i*.708
            xs2 = [l+.708*j/5 for j in range(6)]
            sheet([[arch(x, a, 1+.018*sin(pi*j/5)) for a in arcs]
                   for j,x in enumerate(xs2)], ('slate','glass','slate')[i], False, True)
            for k in (1, 2, 3, 4):
                g.line([arch(xs2[k], a, 1+.018*sin(pi*k/5)) for a in arcs],
                       .009, 'ink', 4)
        for i in range(4):
            x = -1.48+i*.708
            g.line([arch(x,a) for a in arcs], .029, 'wood', 6)
            for s in (-1,1):
                g.line([arch(x+s*.032,a) for a in arcs], .008, 'paper', 4)
        for a in (0., pi*.16, pi*.5, pi*.84, pi):
            g.line([arch(-1.49,a,.975),arch(.66,a,.975)], .021, 'wood')
        lantern(.64, -.423, 1.04, .78)
        # Sculling oar with a flattened, tapered blade and a pivot pin.
        post(-1.98, .484, .297, .51, .034, 'bronze')
        g.beam((-1.46, .138, .698), (-2.86, 1.095, .108), .027, 'wood', 7, .044)
        blade = [(-2.76,1.011,.174), (-2.86,1.021,.135), (-3.39,1.334,-.04),
                 (-3.233,1.504,-.04), (-2.807,1.136,.137)]
        sheet([blade, [(x,y,z-.032) for x,y,z in blade]],'wood')
        g.mesh(blade, [(4,3,2,1,0)], 'wood')
        g.mesh([(x,y,z-.032) for x,y,z in blade],[(0,1,2,3,4)],'wood')
        post(1.42, -.18, .32,.52, .106,'wood', 10, .146)
        post(1.42, -.18, .519,.546,.153,'paper', 10)
        post(1.42, -.18, .546,.55,.111,'ink', 10)
        return

    # Open forward bay, lattice-sided aft saloon and polychrome beams.
    g.box((-.08,0,.464), (5.42, 2.15, .113),'claret')
    g.box((-.08,0,.534), (5.44, 2.16, .035),'bronze')
    g.box((-.08,0,.567), (5.39, 2.12, .054),'wood')
    columns = [-2.64,-1.36,-.08,1.2,2.48]
    for s in (-1,1):
        y = s*.91
        for x in columns:
            post(x, y, .58,.692,.094,'stone', 8,.087)
            post(x, y, .69,1.816,.065,'red',8,.057)
            for z in (.724,1.659):
                post(x,y,z-.018,z+.018,.073,'bronze')
            g.box((x,y,1.747),(.224,.215,.088),'cyan')
            g.box((x,y,1.803),(.31,.30,.054),'bronze')
            g.box((x,y,1.858),(.38,.416,.07),'blue')
        for z, length, width, height, mat in (
                (1.871, 5.46,.133,.115,'blue'),(1.939,5.52,.173,.049,'bronze'),
                (1.993,5.63,.19,.076,'cyan')):
            g.box((-.08,y,z),(length,width,height),mat)
        # Divided lights with a gilded diamond in each central pane.
        for c in (-2.,-.72):
            g.box((c,y,.77),(1.19,.065,.35),'claret')
            g.box((c,y,1.376),(1.19,.038,.866),'paper')
            for j in range(7):
                x = c+(j-3)*.185
                g.box((x,y,1.381),(.023,.076,.858),'red')
            for z in (.953,1.089,1.64,1.789):
                g.box((c,y,z),(1.19,.081,.038),'claret')
            for j in (-1,1):
                x = c+j*.279
                g.line([(x-.238,y*1.048,1.367),(x,y*1.048,1.583),
                        (x+.238,y*1.048,1.367),(x,y*1.048,1.151)],
                       .016,'bronze',4,True)
        for x in (-2.33, .51, 2.35):
            lantern(x,s*1.131,2.009,1.01)
        g.box((1.19,s*.70,.739),(2.35,.349,.287),'claret')
        g.box((1.19,s*.70,.894),(2.38,.362,.055),'red')
    for x in columns:
        g.box((x,0,1.915),(.137,2.319,.139),'blue')
    for x in (-2.64,-.08):
        for s in (-1,1):
            g.box((x,s*.63,1.202),(.075,.483,1.207),'red')
            g.box((x,s*.63,1.373),(.094,.40,.754),'paper')
            for a in (-.09,.09):
                g.box((x,s*.63+a,1.373),(.114,.02,.754),'claret')
            for z in (1.132,1.61):
                g.box((x,s*.63,z),(.115,.412,.03),'claret')

    # Swept hip roof. The outer corners rise while the central ridge holds level.
    def roof(a, t, s, end=False):
        x = (3.014-1.21*t)
        y = 1.258*(1-t)
        z = 2.037+.647*t**1.85+.358*abs(a)**7*(1-t)**2
        return (-.08+s*x, y*a,z) if end else (-.08+a*x, s*y,z)

    for s in (-1,1):
        for end in (False, True):
            n = 8 if end else 22
            angles = [-1+2*i/n for i in range(n+1)]
            rows = [[roof(a, t/5, s, end) for a in angles] for t in range(6)]
            rev = (s > 0) != end
            if end:
                sheet(rows[:-1], 'gold',rev,True)
                apex = roof(0,1,s,True)
                faces = [(j,j+1,n+1) for j in range(n)]
                g.mesh(rows[-2]+[apex],[face[::-1] if rev else face for face in faces],'gold')
            else:
                sheet(rows,'gold',rev,True)
            for j in range(1,n):
                g.line([row[j] for row in rows], .017,'ridge',4)
            g.line([(x,y,z-.060) for x,y,z in rows[0]],.062,'teal',5)
            g.line(rows[0],.041,'bronze',5)
            if not end:
                for a in (-1.,1.):
                    corner = [roof(a,t/5,s) for t in range(6)]
                    g.line(corner,.057,'ridge',6)
                    x,y,z = corner[0]
                    g.line([(x+a*.108,y+s*.081,z+.127),corner[0],corner[1]],
                           .042,'bronze',6)
        x = -.08+s*1.803
        g.line([(x-s*.137,0,2.69),(x,0,2.733),(x+s*.111,0,2.847),
                (x+s*.089,0,2.911)],.069,'bronze',7)
    g.beam((-1.89,0,2.701),(1.73,0,2.701),.079,'ridge',8)

    # Railing posts follow the sheer, with open diamond balusters.
    for s in (-1,1):
        xx = [i*.46 for i in range(-9,10)]
        def rail(x, h):
            return (x, s*(side(x)-.052), deck(x)+h)
        for h, radius, m in ((.328,.033,'red'),(.364,.014,'bronze'),(.074,.024,'claret')):
            g.line([rail(x,h) for x in xx],radius,m,5)
        for j,x in enumerate(xx):
            g.beam(rail(x,.0), rail(x,.395),.038,'red',5)
            g.beam(rail(x,.382), rail(x,.438),.048,'bronze',5,.02)
            if j:
                g.line([rail(x-.23,.328),rail(x-.015,.206),rail(x-.23,.074),
                        rail(x-.445,.206)], .014,'bronze',4,True)
        for sign in (-1,1):
            x = sign*half
            g.line([rail(x*.82,.319),rail(x*.91,.176),rail(x*.981,.074),
                    (x,s*side(x),deck(x)+.107),
                    (x+.133*sign,s*side(x)*.82,deck(x)+.387),
                    (x+.032*sign,s*side(x)*.66,deck(x)+.459)],.047,'bronze',6)

    # Gilded finial and a waving yellow silk standard.
    x = 4.39
    post(x, 0, deck(x), 3.03, .042, 'red', 7, .023)
    post(x, 0, 2.904, 3.095, .053, 'bronze', 6, .014)
    def silk(t,h):
        return (x-1.073*t, .112*sin(2.36*pi*t)*t+.035*t*h,
                2.91-.087*sin(pi*t)-h*(.598-.338*t**3))
    for lo,hi,m in ((0,.074,'red'),(.074,.93,'ridge'),(.93,1,'red')):
        sheet([[silk(i/10,h) for i in range(11)] for h in (lo,hi)],m,False,True)
    for h in (0,1):
        g.line([silk(1,h), (3.12,.028,2.861-.332*h),
                (2.936,-.083,2.881-.369*h)],.019,'red',4)
