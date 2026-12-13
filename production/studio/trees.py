"""圆明园草木。树高约六个模型单位，使用局部种子生成可复用的单株网格。"""

from math import cos, sin, tau, pi
from random import Random


def tree(g, kind, seed):
    rng = Random(seed)
    rand = rng.uniform
    choose = rng.choice
    base = rand(0, tau)
    # Spiral phyllotaxis keeps the foliage legible from both above and below.
    spiral = 2.399963229728653

    def offset(p, angle, distance, rise):
        return (p[0] + cos(angle) * distance,
                p[1] + sin(angle) * distance,
                p[2] + rise)

    def branch(p, q, r, s, n=5):
        # Slightly bury the small end in its next fork.
        length = sum((a-b)**2 for a, b in zip(p, q))**.5
        end = tuple(b + (b-a) * .44*s/length for a, b in zip(p, q))
        g.beam(p, end, r, 'bark', n, s)

    def stem(path):
        for (p, r), (q, s) in zip(path, path[1:]):
            branch(p, q, r, s, 8 if r > .14 else 6)
        return [p for p, _ in path]

    def tuft(p, a, x, y, z, tone, tilt=0., n=6):
        """Asymmetric, staggered shoulders with an oblique central axis."""
        ca, sa = cos(a), sin(a)

        def v(u, v, h):
            return (p[0] + x*u*ca - y*v*sa, p[1] + x*u*sa + y*v*ca,
                    p[2] + h*z + x*u*tilt)

        verts = []
        phase = rand(0, tau/n)
        for k in range(2):
            for i in range(n):
                az = phase + (i + k*.46 + rand(-.12, .12)) * tau/n
                rad = rand(.75, 1.12)
                verts.append(v(cos(az)*rad, sin(az)*rad,
                               k*.76 - .38 + rand(-.22, .22)))
        verts.extend([v(rand(-.18, .18), rand(-.17, .17), -.92),
                      v(rand(-.22, .22), rand(-.22, .22), rand(.83, 1.12))])
        faces = []
        for i in range(n):
            j = (i+1) % n
            faces.extend(((2*n, j, i), (i, j, i+n), (j, j+n, i+n),
                          (i+n, j+n, 2*n+1)))
        g.mesh(verts, faces, kind + str(tone))

    def sprig(p, a, r, h, tone):
        """Small terminal flower or leaf cluster."""
        da = rand(0, tau)
        verts = [offset(p, da+i*pi/2, r*rand(.77, 1.16), h*rand(-.24, .24))
                 for i in range(4)]
        verts.extend((offset(p, a, -.25*r, -.7*h), offset(p, a, .54*r, h)))
        faces = []
        for i in range(4):
            j = (i+1) % 4
            faces.extend(((4, j, i), (5, i, j)))
        g.mesh(verts, faces, kind + str(tone))

    origin = (0., 0., 0.)
    root_radius = .24 if kind in ('oak', 'willow', 'pine') else .18
    for i in range(5):
        a = base + i*tau/5 + rand(-.28, .28)
        branch((0., 0., .29), offset(origin, a, root_radius*rand(1.9, 2.7), .01),
               .61*root_radius, .015)

    if kind == 'pine':
        # The bent trunk and long welcoming arm carry horizontal fans of needles.
        a = base
        b = offset(origin, a, .36, 1.08)
        c = offset(b, a+.48, .62, .75)
        d = offset(c, a+2.77, .54, 1.05)
        e = offset(d, a+3.41, .79, .71)
        f = offset(e, a+4.22, .33, .95)
        h = offset(f, a+.47, .57, .85)
        stem([(origin, .25), (b, .18), (c, .159), (d, .127), (e, .102),
              (f, .072), (h, .028)])
        pads = ((c, .02, 1.63, .48), (c, -1.43, 1.74, .85),
                (d, 2.84, 1.73, .48), (d, 1.39, 1.72, .84),
                (e, -.54, 1.61, .66), (e, 4.49, 1.39, .88),
                (f, 2.88, 1.06, .61), (f, 1.23, 1.14, .66),
                (h, -.21, .34, .14))
        for i, (p, az, length, rise) in enumerate(pads):
            ang = a+az+rand(-.23, .23)
            size = rand(.83, 1.04) if i != 8 else 1.13
            elbow = offset(p, ang+rand(-.34, .34), length*.54, rise*.28)
            tip = offset(elbow, ang, length*.45, rise*.72)
            branch(p, elbow, .088 if i < 5 else .054, .042)
            branch(elbow, tip, .047, .015)
            tuft(tip, ang, .85*size, 1.04*size, .34*size, 1, .06)
            for k in range(4):
                az = ang+k*pi/2+rand(-.36, .36)
                q = offset(tip, az, size*rand(.4, .72), rand(.04, .22))
                branch(elbow, q, .031, .012)
                tuft(q, az, .61*size, .63*size, rand(.23, .37)*size,
                     choose((1, 2, 2, 2, 3)), .09, n=5)
                sprig(offset(q, az, .42*size, .03), az, .33, .21, choose((2, 3)))
        return

    if kind == 'willow':
        # Curved, folded leaf sprays start at the crown and taper below it.
        def curtain(p, a, width, reach, length, tone):
            vs, fs = [], []
            drift = rand(-.35, .35)
            bow = rand(.08, .35)
            for i in range(5):
                t = i/4
                q = offset(p, a, reach*(1-(1-t)**3) + bow*sin(pi*t),
                           .18*sin(pi*t) - length*t**1.37)
                q = offset(q, a+pi/2, drift*t**2, 0)
                w = width*(.61 + .47*sin(pi*t) - .59*t**2)
                vs.extend((offset(q, a+pi/2, w, 0),
                           offset(q, a, w*.52, .04*(1-t)),
                           offset(q, a-pi/2, w, 0)))
                if i:
                    j = 3*(i-1)
                    fs.extend(((j, j+1, j+4, j+3), (j+1, j+2, j+5, j+4)))
            g.mesh(vs, fs, 'willow'+str(tone))

        b = offset(origin, base, .19, .84)
        c = offset(b, base+.51, .41, 1.15)
        d = offset(c, base+2.57, .51, 1.22)
        h = offset(d, base+3.2, .24, 1.58)
        stem([(origin, .26), (b, .208), (c, .181), (d, .112), (h, .057)])
        for i in range(9):
            a = base + i*spiral + rand(-.24, .24)
            p = c if i < 4 else d
            radius = rand(1.55, 1.97) if i < 6 else rand(1.04, 1.32)
            q = offset((.19, 0., 4.04+.13*i), a, radius, rand(-.29, .27))
            elbow = offset(p, a+rand(-.34, .34), .80,
                           (q[2]-p[2])*.78)
            branch(p, elbow, .118 if i < 4 else .078, .059)
            branch(elbow, q, .064, .023)
            tuft(q, a, .91, .94, .68, choose((1, 1, 2)), -.26, n=5)
            tuft(offset(q, a, -.62, .33), a, .99, .94, .67, choose((2, 2, 3)), -.12, n=5)
            for side in (-1, 1):
                az = a + side*.96
                out = offset(q, az, .56, -.06)
                branch(elbow, out, .038, .015)
                tuft(out, az, .64, .61, .69, choose((1, 2, 2)), -.62, n=5)
            for k in range(9):
                az = a + (k-4)*.38+rand(-.1, .1)
                tip = offset(q, az, rand(.38, .72), rand(-.26, .26))
                length = rand(1.27, min(tip[2]-.36, 3.97))
                curtain(tip, az, rand(.052, .183), rand(.25, .76),
                        length, choose((1, 2, 2, 3, 3)))
        tuft(offset(h, base, 0, .46), base, 1.03, 1.32, .86, 3)
        return

    if kind == 'cypress':
        # Irregular tapered spires of ascending scale foliage.
        tip = offset(origin, base, .24, 5.83)
        branch(origin, (0., 0., 1.54), .18, .108, 7)
        branch((0., 0., 1.49), tip, .111, .018, 6)
        for i in range(8):
            t = i/8
            radius = (1.57 - .98*t)*rand(.91, 1.07)
            p = offset(origin, base, .24*t, 1.37 + i*.57)
            tuft(p, base, .62*radius, .62*radius, .78, 1)
            count = 7 if i < 5 else 5
            for k in range(count):
                a = base + i*spiral + tau*k/count + rand(-.21, .21)
                q = offset(p, a, radius*rand(.53, .73), rand(-.2, .21))
                if i < 3:
                    branch(offset(p, a, 0, -.15), q, .039, .012)
                tuft(q, a, radius*.47, radius*.35, rand(.47, .78),
                     choose((1, 2, 2, 2, 3)), rand(.31, .93), n=5)
        tuft(tip, base, .33, .33, .59, 2)
        return

    if kind not in ('oak', 'maple', 'apricot', 'ginkgo'):
        raise ValueError('Unknown tree species: '+str(kind))

    # Broadleaf scaffold. Short flowering spurs, broad maples, dense oaks
    # and upright ginkgos each use a different distribution of branch tips.
    blossom = kind == 'apricot'
    broad = kind == 'oak'
    upright = kind == 'ginkgo'
    b = offset(origin, base, .17, 1.10)
    c = offset(b, base+2.2, .31 if not upright else .15, 1.29)
    d = offset(c, base+4.5, .41 if not upright else .14, 1.21)
    h = offset(d, base+1.24, .32, 1.59)
    stem([(origin, root_radius), (b, .141), (c, .113), (d, .086), (h, .026)])
    count, spread, mass, satellites = {
        'oak':     (10, 1.56, 1.03, 3),
        'maple':   (10, 1.86, .89,  3),
        'apricot': (11, 2.01, .75,  2),
        'ginkgo':  (10, 1.19, .82,  3),
    }[kind]
    for i in range(count):
        u = i/(count-1)
        a = base + i*spiral + rand(-.32, .32)
        p = b if i < 3 else (c if u < .63 else d)
        width = spread * (1-u**(1.18 if upright else 2.7))**.6
        if broad:
            width += .31*sin(pi*u)
        z = 2.81 + 2.34*u + rand(-.23, .23)
        if blossom:
            z -= .47*sin(2*pi*u)
        if kind == 'maple':
            z -= .29*cos(pi*u/2)
        radius = mass * rand(.84, 1.06)
        q = offset((0., 0., z), a, width*rand(.83, 1.09), 0.)
        mid = offset(p, a+rand(-.55, .55), width*.53, (q[2]-p[2])*(.63 if blossom else .42))
        branch(p, mid, .089 if i < 4 else .061, .047)
        branch(mid, q, .049, .018)
        tuft(q, a, radius, 1.07*radius, radius*(1.06 if broad else .91),
             choose((1, 1, 2)) if u < .75 else 2)
        for j in range(satellites):
            ang = a + j*tau/satellites + rand(-.48, .48)
            extension = radius*rand(.56, .9) + (.23 if blossom else 0)
            end = offset(q, ang, extension, rand(-.16, .5))
            branch(mid, end, .032, .009)
            r = radius*rand(.55, .82)
            tall = 1.37 if upright else (.73 if kind == 'maple' else .96)
            tone = choose((1, 2, 2, 3) if u < .5 else (2, 2, 3, 3))
            tuft(end, ang, r, r*.95, r*tall, tone, .5 if upright else .08, n=5)
            if blossom:
                for k in range(2):
                    bud = offset(end, ang+rand(-1.9, 1.9), .84*r, rand(.04, .31))
                    sprig(bud, ang, rand(.13, .23), .21, choose((2, 3, 3)))
            else:
                tip = offset(end, ang, r*.71, r*rand(.08, .46))
                sprig(tip, ang, .53*r, .63*r*tall, choose((2, 3)))
    if blossom:
        tuft(h, base, .52, .53, .81, 3)
