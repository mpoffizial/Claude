# Straßenmöbel Teil 3: Kiosk, Marktstand, Container, Müll, Palette, Rettungsturm, Leitplanke, Pfosten, Strommast, Baumscheibe, Korbanlage, Aufsteller
from stoff import *
from moebel1 import fuss, klappe, glatt, richtig2
def fass(b, c, r, h, m, n=9, g=None, deckel=None): # Dose, Flasche, Becher
    b.saule([(r * .92, 0), (r, r * .12), (r, h - r * .15), (r * .9, h), (0, h)], n, m, c, g)
def flasche(b, c, h=.24, r=.032, g=None): b.saule([(r * .9, 0), (r, .01), (r, h * .58), (r * .42, h * .78), (r * .36, h * .94)], 9, Mo.flasche, c, g); b.saule([(r * .44, h * .93), (r * .44, h), (0, h)], 8, Mo.dose, c, g)
def kiosk(b): # Kiosk 3,4 x 2,4 m: Sockel, kassettierte Wände, offene Theke nach +z, Regale, Walmdach mit Falzen
    L = b.L; W, D = 1.68, 1.18; HO = 2.62; la, l2 = Mo.lack, Mo.lack2
    b.q((0, .055, 0), (W + .03, .055, D + .03), .01, Mo.basalt); b.q((0, .115, -.02), (W - .06, .006, D - .06), .001, Mo.holz, (X, .4))
    for x in (-W, W): # Eckpfosten
        for z in (-D, D): b.q((x, 1.36, z), (.058, 1.25, .058), .012, la); L < 2 and [b.q((x, y, z), (.07, .022, .07), .006, la) for y in (.2, 1.13, 2.52)]
    def feld(M, c, hx, hy, k): # Wandtafel mit Kassetten
        c = np.asarray(c, float); b.q(M @ c, (hx, hy, .022), .003, la, M=M)
        if L < 2:
            for sg in (-1, 1): q = M @ (c + [0, 0, sg * .024]); b.q(q + M @ np.array([0, hy - .04, 0]), (hx, .04, .009), .004, la, M=M); b.q(q - M @ np.array([0, hy - .04, 0]), (hx, .04, .009), .004, la, M=M); [b.q(q + M @ np.array([-hx + 2 * hx * i / k, 0, 0]), (.035, hy, .008), .004, la, M=M) for i in range(k + 1)]
    E = np.eye(3); feld(E, (0, .62, D - .02), W - .06, .48, 5); feld(dy(np.pi), (0, 1.36, D), W - .06, 1.22, 4)
    for sg in (-1, 1):
        M = dy(sg * np.pi / 2); feld(M, (0, .62, W), D - .06, .48, 3); b.q((sg * W, 1.72, 0), (.006, .56, D - .08), 0, Mo.glas); b.q((sg * W, 2.42, 0), (.022, .16, D - .06), .004, la)
        for z in (-.42, .42): b.q((sg * W, 1.7, z), (.02, .58, .018), .004, la)
        b.q((sg * W, 1.125, 0), (.05, .022, D - .06), .005, la); b.q((sg * W, 2.27, 0), (.028, .02, D - .06), .004, la)
        for i in range([9, 4, 0][L]): b.q((sg * (W - .1), 1.4 if i % 2 else 1.78, -.85 + i * [.21, .45][L]), (.004, .12, .085), .001, Mo.papier, ((b.R.integers(0, 4) + .5) / 4, .5)); 
        for y in (1.26, 1.64): L < 2 and b.q((sg * (W - .1), y, 0), (.045, .006, D - .12), .002, Mo.edel)
    b.q((0, 2.42, D), (W - .06, .16, .024), .004, la); b.q((0, 2.225, D + .02), (W - .05, .045, .055), .01, Mo.alu) # Rollladenkasten
    b.q((0, 1.115, D + .1), (W + .02, .02, .3), .008, Mo.stein); b.q((0, 1.085, D + .1), (W - .02, .012, .26), .003, Mo.edel); [b.zug(spline([(x, 1.07, D + .34), (x, .98, D + .2), (x, .8, D + .02)], 4 if L == 0 else 1), recht(.012, .006), la, hoch=(1, 0, 0)) for x in (-1.3, -.45, .45, 1.3) if L < 2]
    b.q((0, HO + .02, 0), (W + .13, .035, D + .13), .012, la); b.q((0, HO + .085, 0), (W + .22, .04, D + .3), .014, l2); b.q((0, HO - .02, 0), (W - .03, .012, D - .03), .002, Mo.weiss)
    # Dach: Walm mit Stehfalzen
    y0, y1 = HO + .125, HO + .62; ex, ez = W + .26, D + .34; F = np.array([[-ex, y0, -ez], [ex, y0, -ez], [ex, y0, ez], [-ex, y0, ez], [-ex + ez * .92, y1, 0], [ex - ez * .92, y1, 0]]); T = [[3, 2, 5], [3, 5, 4], [1, 0, 4], [1, 4, 5], [0, 3, 4], [2, 1, 5]]; q = glatt(F, T, Mo.zink, 15); b.dazu(q, (.0, .4)); b.stab(F[4], F[5], .03, Mo.zink, 8); [b.stab(F[i], F[j], .02, Mo.zink, 6) for i, j in ((3, 4), (2, 5), (0, 4), (1, 5))]; [b.saule([(.03, 0), (.045, .03), (.02, .06), (.032, .1), (.012, .16), (0, .2)], 10, l2, F[i] + [0, .02, 0]) for i in (4, 5)]
    if L < 2:
        for sg in (-1, 1):
            for x in np.arange(-ex + .25, ex, [.42, .84][L]):
                k = np.clip((ez * .92 + abs(x) - ex) / (ez * .92), 0, 1); a = np.array([x, y0, sg * ez]); c = np.array([x, y0 + (y1 - y0) * (1 - k), sg * ez * k]); np.linalg.norm(a - c) > .08 and b.flach(a, c, .008, .016, Mo.zink, .003)
            for z in np.arange(-ez + .3, ez - .1, .42): k = abs(z) / ez; a = np.array([sg * ex, y0, z]); c = np.array([sg * (ex - ez * .92 * (1 - k)), y0 + (y1 - y0) * (1 - k), z]); b.flach(a, c, .008, .016, Mo.zink, .003)
    b.zug(np.array([(-ex, y0 - .015, ez + .03), (ex, y0 - .015, ez + .03)]), recht(.045, .035, .012, 2) if L == 0 else recht(.045, .035), Mo.zink)
    # Schild
    b.q((0, HO + .42, D + .2), (1.36, .2, .05), .02, l2); b.tafel((0, HO + .42, D + .2515), 1.32, .33 * .55, .02, Mo.schild, (.0, .04, 1, .96)); [b.stab((x, HO + .1, D + .16), (x, HO + .6, D + .16), .016, Mo.zink, 7) for x in (-1.0, 1.0)]
    for x in (-.9, 0, .9): L < 2 and (b.rohr(spline([(x, HO + .62, D + .14), (x, HO + .8, D + .2), (x, HO + .82, D + .42), (x, HO + .74, D + .5)], 4), .009, l2, 7, hoch=(1, 0, 0)), b.dr([(.07, 0), (.05, .035), (.018, .06), (0, .065)], 12, l2, 'y', (x, HO + .7, D + .5)), b.dr([(0, 0), (.055, .004)][::-1], 10, Mo.led, 'y', (x, HO + .702, D + .5), g=(.5, .5)))
    # Markise
    n = 14; x0 = W + .02; S = []
    for i in range(n):
        xa, xb = -x0 + 2 * x0 * i / n, -x0 + 2 * x0 * (i + 1) / n; k = [4, 2, 1][L]; Z = []
        for t in np.linspace(0, 1, k + 1): Z.append((2.52 - .4 * t - .03 * np.sin(np.pi * t), D + .08 + 1.12 * t))
        Z += [(2.12 - .07, D + 1.2), (2.12 - .16, D + 1.195)]; Z = np.array(Z); m1 = len(Z); V = np.vstack([np.column_stack([np.full(m1, xa), Z]), np.column_stack([np.full(m1, xb), Z])])
        if L < 2: V = np.vstack([V, [[(xa + xb) / 2, 2.12 - .185, D + 1.195]]])
        T = [[j, j + 1, m1 + j + 1] for j in range(m1 - 1)] + [[j, m1 + j + 1, m1 + j] for j in range(m1 - 1)] + ([[m1 - 1, 2 * m1, 2 * m1 - 1]] if L < 2 else [])
        for sg in (1, -1): q = glatt(V - [0, .004 if sg < 0 else 0, .004 if sg < 0 else 0], T, Mo.stoff, 40); a, c, d = (q.V[q.T[:, e]] for e in range(3)); k_ = np.cross(c - a, d - a)[:, 1].sum(); q = q if (k_ > 0) == (sg > 0) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (i % 2, .5 if sg > 0 else 0))
    b.stab((-x0, 2.12, D + 1.2), (x0, 2.12, D + 1.2), .017, Mo.edel, 9); [b.stab((sg * (x0 - .05), 1.78, D + .06), (sg * (x0 - .05), 2.12, D + 1.19), .011, Mo.edel, 7) for sg in (-1, 1)]; b.stab((-x0, 2.53, D + .075), (x0, 2.53, D + .075), .03, Mo.edel, 9)
    # Innen: Rückwandregal, Kühlschrank, Kasse, Kaffeemaschine, Licht
    b.q((0, 2.565, .2), (1.2, .02, .06), .006, Mo.weiss); b.q((0, 2.543, .2), (1.17, .005, .045), .002, Mo.led, (.5, .5)); b.q((-1.25, 1.02, -.88), (.34, .9, .25), .01, Mo.dose, (0, .92)); b.q((-1.25, 1.05, -.622), (.3, .8, .004), .002, Mo.glas); b.bild((-1.25, 1.85, -.624), .28, .06, Mo.led, (.2, .2, .4, .4))
    k = [1, 2, 9][L]
    for j in range(4):
        for i in range(0, 7, k): fass(b, (-1.47 + i * .072, .35 + j * .36, -.68), .03, .155, Mo.dose, 8, (0, b.z())) if L < 2 else None
    b.q((.35, .56, -.92), (1.2, .44, .2), .008, l2); b.q((.35, 1.01, -.9), (1.23, .014, .23), .004, Mo.holz)
    for y in (1.36, 1.72, 2.06): b.q((.35, y, -1.02), (1.2, .011, .12), .003, Mo.holz)
    if L < 2:
        for x in np.arange(-.75, 1.5, [.082, .17][L]):
            for y in (1.372, 1.732, 2.072):
                w = b.z(); q = b.z()
                if q < .35: flasche(b, (x, y, -1.0 + .03 * w), .23 + .06 * w, .032, (0, b.z()))
                elif q < .62: fass(b, (x, y, -1.0), .034, .1 + .06 * w, Mo.dose, 8, (0, b.z()))
                elif q < .92: b.q((x, y + .055 + .04 * w, -1.0), (.034, .055 + .04 * w, .05), .003, Mo.karton, (0, b.z()))
        b.q((.95, 1.2, -.86), (.2, .17, .17), .015, Mo.edel); b.q((.95, 1.13, -.69), (.16, .035, .03), .008, Mo.schwarz); [b.saule([(.026, 0), (.036, .09), (.036, .095), (0, .095)], 9, Mo.weiss, (.72 + i * .07, 1.375 + .0, -.8)) for i in range(0)]; b.stab((.88, 1.12, -.68), (.88, 1.12, -.58), .012, Mo.schwarz, 8)
        b.q((1.1, 1.19, .93), (.14, .045, .12), .012, Mo.schwarz); b.q((1.1, 1.31, .9), (.13, .085, .008), .005, Mo.schwarz, M=dx(-.25)); b.bild((1.1, 1.311, .8905), .115, .07, Mo.schirm, M=dx(-.25) @ dy(np.pi))
        # Auslage auf der Theke und Zeitungen davor
        for i in range(6): b.q((-1.38 + i * .2, 1.165, D + .22), (.085, .028, .105), .003, Mo.karton, (0, b.z())); [fass(b, (-1.43 + i * .2 + (j % 3) * .05, 1.185, D + .17 + (j // 3) * .06), .019, .035 + .02 * b.z(), Mo.obst if i % 2 else Mo.dose, 7, (0, (i * .17 + .1) % 1)) for j in range(6 if L == 0 else 0)]
        b.saule([(.09, 0), (.095, .01), (.095, .02), (.02, .03), (.015, .3), (.0, .31)], 14, Mo.edel, (.35, 1.135, D + .18)); [b.saule([(.016, 0), (.02, .012), (0, .03)], 7, Mo.obst, (.35 + np.sin(w) * .07 * (1 - k_ * .25), 1.2 + k_ * .09, D + .18 + np.cos(w) * .07 * (1 - k_ * .25)), (0, b.z())) for k_ in range(3) for w in np.arange(6) / 6 * 6.28 + k_] if L == 0 else None
        for i in range(8): x = -1.42 + i * .405; b.q((x, .73, D + .075), (.16, .185, .006), .002, Mo.edel, M=dx(-.22)); b.bild((x, .75, D + .094), .125, .165, Mo.papier, (i % 4 / 4, 0, (i % 4 + 1) / 4, 1), M=dx(-.22)); L == 0 and b.stab((x - .16, .575, D + .06), (x + .16, .575, D + .06), .006, Mo.edel, 6)
        b.q((-.55, 1.93, D + .055), (.32, .2, .012), .005, Mo.holz); b.bild((-.55, 1.93, D + .068), .3, .18, Mo.kreide)
    b.q((W + .3, .47, -.2), (.24, .45, .5), .03, Mo.weiss); b.q((W + .3, .935, -.2), (.22, .015, .48), .006, Mo.glas); b.bild((W + .5405, .5, -.2), .46, .3, Mo.eis, M=dy(np.pi / 2)); L < 2 and [b.q((W + .3 + a * .18, .025, -.2 + c * .4), (.02, .025, .03), .006, Mo.gummi) for a in (-1, 1) for c in (-1, 1)] # Eistruhe
def stand(b): # Marktstand: Rohrgestell, Plane, Tisch mit Schütten
    L = b.L
    for x in (-1.7, 1.7):
        for z, h in ((1.05, 2.3), (-1.05, 2.56)): b.stab((x, .0, z), (x, h, z), .019, Mo.zink, 9); b.saule([(.045, 0), (.045, .006), (.022, .012)], 9, Mo.zink, (x, 0, z))
        b.stab((x, 2.3, 1.05), (x, 2.56, -1.05), .017, Mo.zink, 8); b.stab((x, 1.25, -1.05), (x, 1.12, 1.05), .012, Mo.zink, 7)
    for z, h in ((1.05, 2.3), (-1.05, 2.56), (0, 2.43)): b.stab((-1.9, h, z), (1.9, h, z), .017, Mo.zink, 8)
    n = 12; x0 = 1.95
    for i in range(n):
        xa, xb = -x0 + 2 * x0 * i / n, -x0 + 2 * x0 * (i + 1) / n; k = [6, 2, 1][L]; Z = [(2.63 - .335 * t - .025 * np.sin(2 * np.pi * t) ** 2 + .0, -1.35 + 2.7 * t) for t in np.linspace(0, 1, k + 1)]; Z = [(2.63 - .04, -1.36), *Z, (2.295 - .1, 1.36), (2.295 - .2, 1.355)]; Z = np.array(Z); m1 = len(Z); V = np.vstack([np.column_stack([np.full(m1, xa), Z]), np.column_stack([np.full(m1, xb), Z])])
        if L < 2: V = np.vstack([V, [[(xa + xb) / 2, 2.065, 1.355]]])
        T = [[j, j + 1, m1 + j + 1] for j in range(m1 - 1)] + [[j, m1 + j + 1, m1 + j] for j in range(m1 - 1)] + ([[m1 - 1, 2 * m1, 2 * m1 - 1]] if L < 2 else [])
        for sg in (1, -1): q = glatt(V - [0, .004 if sg < 0 else 0, .004 if sg < 0 else 0], T, Mo.stoff, 40); a, c, d = (q.V[q.T[:, e]] for e in range(3)); k_ = np.cross(c - a, d - a)[:, 1].sum(); q = q if (k_ > 0) == (sg > 0) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (i % 2, .5 if sg > 0 else 0))
    # Tisch und Behang
    for i in range([7, 4, 1][L]): k = [7, 4, 1][L]; b.latte((0, .765, -.2 + (i + .5) * 1.15 / k), (1.6, .015, .565 / k - .004), .003)
    for x in (-1.45, 0, 1.45): [b.flach((x, .0, z), (x, .75, z), .02, .02, Mo.holz, .003, (0, 0, 1), (Y, .5)) for z in (-.12, .85)]
    S = []; k = [40, 16, 1][L]
    for x in np.linspace(-1.6, 1.6, k + 1): S.append([(x, .75, .955), (x, .4, .965 + .012 * np.sin(x * 23)), (x, .08, .97 + .022 * np.sin(x * 23 + .4))])
    S = np.array(S); m1 = len(S); T = np.vstack([[[j * 3 + r, j * 3 + 3 + r, j * 3 + 4 + r], [j * 3 + r, j * 3 + 4 + r, j * 3 + 1 + r]] for j in range(m1 - 1) for r in range(2)]).reshape(-1, 3); q = glatt(S.reshape(-1, 3), T, Mo.stoff, 60); k_ = q.N[:, 2].mean(); q = q if k_ > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (0, .5))
    # Kisten schräg auf dem Tisch, gefüllt
    M = dx(.2); art = [.02, .13, .27, .42, .55, .68, .8, .93]; f = int(b.R.integers(0, 8))
    for i in range(6):
        for j in range(2):
            o = np.array([-1.33 + i * .532, .84 + (1 - j) * .1, .16 + j * .5]); b.lage(o, M); a = art[(f + i * 3 + j * 5) % 8]
            for sg in (-1, 1): b.latte((0, .035, sg * .205), (.24, .035, .006), .002, Mo.holz); L < 2 and b.latte((sg * .238, .05, 0), (.006, .05, .2), .002, Mo.holz); L == 0 and b.latte((0, .098, sg * .205), (.24, .018, .006), .002, Mo.holz)
            b.q((0, .02 if L < 2 else .07, 0), (.232, .012 if L < 2 else .03, .2), 0, Mo.obst if L == 2 else Mo.holz, (0, a) if L == 2 else (X, .3))
            if L < 2:
                r = [.043, .036, .05, .03, .045, .04, .055, .035][int(a * 8)]; nx = int(.44 / (2 * r * .98)); nz = int(.38 / (2 * r * .94)); lang = [1, 1, 1, 1.9, 1, 1.5, 1, 1][int(a * 8)]
                for u in range(nx):
                    for v in range(nz):
                        if L == 1 and (u + v) % 2: continue
                        c = (-.215 + (u + .5 + .25 * (v % 2)) * .43 / nx * .94, .075 + b.R.normal(0, .008) + r * .4, -.18 + (v + .5) * .36 / nz); w = b.R.uniform(0, 6.28, 3); q = kugel((0, 0, 0), r * b.R.uniform(.92, 1.1) * (1.3 if L == 1 else 1), Mo.obst, [9, 5][L], [6, 3][L], (1, .9, lang)); q.G[:] = (b.z(), a); b.dazu(q.bewegt(dy(w[0]) @ dx(w[1] * .12), c))
            b.lage(); L < 2 and (b.q(o + [.0, .13, .2], (.055, .04, .002), .001, Mo.weiss), b.bild(o + [0, .13, .2026], .05, .035, Mo.kreide, (.55, .1, .95, .4)))
    b.q((-1.2, .13, -.6), (.3, .13, .2), .006, Mo.karton, (0, .3)); b.q((-.55, .13, -.62), (.3, .13, .2), .006, Mo.kunst); b.q((-1.18, .39, -.6), (.3, .12, .2), .006, Mo.kunst2); b.q((1.0, .16, -.55), (.28, .16, .22), .006, Mo.karton, (0, .7))
    if L < 2: b.q((1.42, .82, -.05), (.11, .035, .13), .01, Mo.edel); b.q((1.42, .92, -.08), (.1, .055, .02), .006, Mo.schwarz, M=dx(-.2)); b.bild((1.42, .925, -.101), .08, .04, Mo.schirm, M=dx(.2) @ dy(np.pi)); b.rohr(np.array([(0, 2.43, .2), (0, 2.2, .2)]), .004, Mo.schwarz, 5); b.dr([(.03, .1), (.04, .07), (.13, 0), (.125, -.004), (.02, .06)], 14, Mo.lack2, 'y', (0, 2.1, .2))
    b.kugel((0, 2.105, .2), .04, Mo.led, 10, 7, g=(.5, .5))
def container(b): # Seecontainer 12,1 x 2,59 x 2,44 m: Trapezwände, Eckbeschläge, Türen mit Stangen (bei +x)
    L = b.L; X0, H, Z0 = 6.05, 2.59, 1.22; la = Mo.lack
    for sg in (-1, 1): b.q((0, .08, sg * (Z0 - .04)), (X0 - .08, .08, .04), .006, la); b.q((0, H - .06, sg * (Z0 - .03)), (X0 - .08, .055, .03), .006, la)
    for x in (-1, 1):
        for z in (-1, 1): b.q((x * (X0 - .06), H / 2, z * (Z0 - .06)), (.06, H / 2 - .1, .06), .012, la); [(b.q((x * (X0 - .089), y, z * (Z0 - .081)), (.089, .059, .081), .01, la), L == 0 and (b.q((x * (X0 - .089), y, z * (Z0 + .0005)), (.04, .026, .001), .0008, Mo.schwarz), b.q((x * (X0 + .0005), y, z * (Z0 - .081)), (.001, .026, .036), .0008, Mo.schwarz))) for y in (.06, H - .06)]
        b.q((x * (X0 - .05), .09, 0), (.05, .085, Z0 - .15), .008, la); b.q((x * (X0 - .05), H - .07, 0), (.05, .06, Z0 - .15), .008, la)
    def welle(a, c, n, tief, hoch, y0, y1, m): # Trapezblech von a nach c (x,z), Rippen senkrecht
        a, c = np.array(a, float), np.array(c, float); l = np.linalg.norm(c - a); d = (c - a) / l; nn = np.array([d[1], -d[0]]); P = [a]
        for i in range(n): u0 = l * i / n; w = l / n; P += [a + d * (u0 + w * .1), a + d * (u0 + w * .35) - nn * tief, a + d * (u0 + w * .65) - nn * tief, a + d * (u0 + w * .9)]
        P.append(c); P = np.array(P); return P
    for sg in (-1, 1):
        if L < 2: # drei Bänder, das mittlere trägt den Schriftzug (Lage im Shader aus dem Ort)
            P = welle((-sg * (X0 - .11), sg * (Z0 - .02)), (sg * (X0 - .11), sg * (Z0 - .02)), 42, .036, 0, 0, 0, la); k = len(P); V = np.vstack([np.column_stack([P[:, 0], np.full(k, y), P[:, 1]]) for y in (.15, 1.05, 2.05, H - .11)]); T = np.array([t for r in range(3) for j in range(k - 1) for t in ([r * k + j, r * k + j + 1, r * k + k + j + 1], [r * k + j, r * k + k + j + 1, r * k + k + j])])
            m_ = np.array([Mo.aufschrift if r == 1 and abs((P[j, 0] + P[j + 1, 0]) / 2 + sg * 3.6) < 2.06 else la for r in range(3) for j in range(k - 1) for _ in (0, 1)]); q = glatt(V, T, m_, 10); q = q if (q.N[:, 2] * sg).mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (0, .4); b.dazu(q)
        else: b.q((0, H / 2, sg * (Z0 - .045)), (X0 - .1, H / 2 - .1, .01), 0, Mo.well)
    if L < 2:
        n = 42; xs = []; [xs.extend([(-X0 + .12 + (2 * X0 - .24) * (i + t) / n, y) for t, y in ((.1, 0), (.35, -.02), (.65, -.02), (.9, 0))]) for i in range(n)]; P = np.array(xs); k = len(P); V = np.vstack([np.column_stack([P[:, 0], P[:, 1] + H - .03, np.full(k, s * (Z0 - .06))]) for s in (-1, 1)]); T = np.vstack([[j, j + 1, k + j + 1] for j in range(k - 1)] + [[j, k + j + 1, k + j] for j in range(k - 1)]); b.dazu(richtig2(glatt(V, T, la, 10)), (0, .4))
        P = welle((-X0 + .02, -Z0 + .13), (-X0 + .02, Z0 - .13), 9, .04, 0, 0, 0, la); k = len(P); V = np.vstack([np.column_stack([P[:, 0], np.full(k, .17), P[:, 1]]), np.column_stack([P[:, 0], np.full(k, H - .13), P[:, 1]])]); T = np.vstack([[j, j + 1, k + j + 1] for j in range(k - 1)] + [[j, k + j + 1, k + j] for j in range(k - 1)]); q = glatt(V, T, la, 10); q = q if q.N[:, 0].mean() < 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (0, .5))
    else: b.q((0, H - .03, 0), (X0 - .1, .01, Z0 - .05), 0, Mo.well); b.q((-X0 + .04, H / 2, 0), (.01, H / 2 - .12, Z0 - .1), 0, Mo.well)
    x = X0 - .02 # Türen
    for sg in (-1, 1):
        b.q((x - .03, H / 2, sg * (Z0 - .12) / 2), (.022, H / 2 - .15, (Z0 - .12) / 2 - .006), .006, la)
        if L < 2: [b.q((x - .004, .17 + (i + .5) * .56, sg * (Z0 - .12) / 2), (.008, .2, (Z0 - .12) / 2 - .06), .007, la) for i in range(4)]; [b.stab((x + .028, .07, sg * z), (x + .028, H - .07, sg * z), .0165, Mo.zink, 8) for z in (.2, .82)]; [b.q((x + .02, y, sg * z), (.014, .035, .045), .005, Mo.zink) for z in (.2, .82) for y in (.12, .75, 1.75, H - .12)]; [b.stab((x + .042, 1.02 + .1 * (z > .5), sg * z), (x + .046, 1.02 + .1 * (z > .5), sg * (z - .17 if z > .5 else z + .36)), .011, Mo.zink, 7) for z in (.2, .82)]; [b.q((x + .0, y, sg * (Z0 - .125)), (.02, .06, .02), .005, Mo.zink) for y in (.35, 1.0, 1.65, 2.25)]
    b.tafel((x + .0065, 2.2, -.5), .32, .13, .01, Mo.tafel, (.0, .3, 1, .7), M=dy(np.pi / 2)) if L < 2 else None
    for sg in (-1, 1): L == 2 and b.bild((-sg * 3.6, 1.55, sg * (Z0 + .001)), 2.0, .5, Mo.aufschrift, (0, 1, 0, 1), M=np.eye(3) if sg > 0 else dy(np.pi)) # Reedereischriftzug
def muell(b): # Umleerbehälter 1100 l
    L = b.L; r = lambda bx, bz, y, z=0, q=.07: (lambda p: np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1] + z]))(rundweg([[-bx, -bz], [bx, -bz], [bx, bz], [-bx, bz]], q, [5, 2, 1][L]))
    b.loft([r(.52, .36, .2), r(.55, .39, .22), r(.6, .44, .75), r(.635, .48, 1.08), r(.665, .51, 1.09), r(.665, .51, 1.135), r(.63, .475, 1.14)], Mo.lack, w=30); b.loft([r(.66, .5, 1.145, -.0, .05), r(.67, .515, 1.15, 0, .05), r(.66, .5, 1.21, -.0, .08), r(.5, .36, 1.285, -.05, .12), r(.3, .2, 1.3, -.06, .1)], Mo.lack2, w=45)
    if L < 2: [b.q((x, .68, .435), (.018, .34, .025), .008, Mo.lack, M=dx(.12)) for x in (-.4, -.13, .13, .4)]; [b.stab((s * .69, 1.02, -.3), (s * .69, 1.02, .3), .015, Mo.lack, 8) for s in (-1, 1)]; [b.q((s * .665, 1.02, z), (.03, .02, .02), .004, Mo.lack) for s in (-1, 1) for z in (-.3, .3)]; b.rohr(bogen([(-.45, 1.15, .53), (-.45, 1.19, .56), (.45, 1.19, .56), (.45, 1.15, .53)], 3, .03), .013, Mo.lack2, 8); b.bild((0, .905, .4705), .105, .105, Mo.tafel, (0, 0, 1, 1), M=dx(.12))
    for x in (-.45, .45):
        for z in (-.3, .3): b.dr([(0, -.022), (.085, -.022), (.1, -.012), (.1, .012), (.085, .022), (0, .022)], 16, Mo.gummi, 'x', (x, .1, z)); b.q((x, .19, z), (.03, .025, .04), .006, Mo.zink); [b.q((x + s * .029, .13, z), (.004, .07, .025), .002, Mo.zink) for s in (-1, 1)]
def palette(b, y=0.0, k=0): # Holzpalette 1,2 x 0,8 m
    L = b.L
    for x in (-.545, 0, .545):
        for z in (-.335, 0, .335): b.latte((x, y + .061, z), (.05, .039, .045), .003) if L < 2 else None
    for z in (-.335, 0, .335): b.latte((0, y + .011, z), (.6, .011, .05), .003)
    if L == 2: b.latte((0, y + .06, 0), (.58, .038, .36), 0)
    for x in (-.545, 0, .545): b.latte((x, y + .111, 0), (.06, .011, .4), .002) if L < 2 else None
    for i, w in enumerate((.072, .05, .072, .05, .072)): b.latte((b.R.normal(0, .003), y + .133, -.4 + .072 + [0, .1835, .328, .4725, .656][i]), (.6, .011, w), .003)
    if L == 0: [b.dr([(.004, 0), (.003, .0015), (0, .002)], 6, Mo.zink, 'y', (x + a * .02, y + .144, z)) for x in (-.545, 0, .545) for z in (-.33, 0, .33) for a in (-1, 1)]
def paletten(b): [palette(b, i * .1445) for i in range(4)]
def turm(b): # Rettungsturm: Holzgestell, Kabine, Rampe, Geländer, Dach
    L = b.L; P = 1.55
    for sx in (-1, 1):
        for sz in (-1, 1): b.zug(np.array([(sx * 1.12, -.3, sz * 1.12), (sx * .98, P + .04, sz * .98)]), recht(.055, .055, .008, 1) if L == 0 else recht(.055, .055), Mo.holz, (Y, b.z()), hoch=(0, 0, 1))
        b.zug(np.array([(sx * 1.1, .15, -1.08), (sx * 1.0, 1.3, 1.0)]), recht(.018, .05), Mo.holz, (Y, .3), hoch=(1, 0, 0)); b.zug(np.array([(sx * 1.0, 1.3, -1.0), (sx * 1.1, .15, 1.08)]), recht(.018, .05), Mo.holz, (Y, .6), hoch=(1, 0, 0))
    b.zug(np.array([(-1.1, .15, -1.1), (1.0, 1.3, -1.0)]), recht(.018, .05), Mo.holz, (Y, .8), hoch=(0, 0, 1)); [b.latte((0, P + .02, z), (1.32, .07, .03), .005) for z in (-1.02, 0, 1.02)]; n = [20, 10, 1][L]; [b.latte((0, P + .105, -1.35 + (i + .5) * 2.7 / n), (1.35, .016, 1.35 / n - .004), .003) for i in range(n)]
    y = P + .12; W, D = .92, .78; zc = -.4 # Kabine
    for sx in (-1, 1):
        for sz in (-1, 1): b.latte((sx * W, y + 1.05, zc + sz * D), (.045, 1.05, .045), .005, Mo.holzlack)
    n = [14, 7, 1][L]
    for i in range(n):
        h = y + .02 + (i + .5) * 2.0 / n; hh = 1.0 / n - (.003 if n > 1 else 0); b.latte((0, h, zc - D), (W, hh, .012), .003, Mo.lack); tief = D if not (.95 < h - y < 1.65) else 0
        for sx in (-1, 1): b.q((sx * W, h, zc), (.012, hh, D), .003, Mo.lack, (0, b.z())) if tief else [b.q((sx * W, h, zc + s * (D - .13)), (.012, hh, .13), .003, Mo.lack, (0, b.z())) for s in (-1, 1)]
        if h - y < .92: [b.latte((s * (W - .19), h, zc + D), (.19, hh, .012), .003, Mo.lack) for s in (-1, 1)]
    for sx in (-1, 1): b.q((sx * W, y + 1.3, zc), (.004, .34, D - .26), 0, Mo.glas); b.latte((sx * (W + .01), y + .95, zc), (.03, .02, D - .2), .004, Mo.holzlack)
    b.latte((0, y + 2.02, zc + D), (W, .08, .02), .004, Mo.holzlack); b.latte((0, y + .45, zc - .1), (W - .06, .025, .24), .006) # Bank innen
    F = np.array([[-1.35, y + 2.12, -1.55], [1.35, y + 2.12, -1.55], [1.35, y + 2.12, .85], [-1.35, y + 2.12, .85], [-1.35, y + 2.62, -.35], [1.35, y + 2.62, -.35]])
    for a, c, d, e in ((3, 2, 5, 4), (1, 0, 4, 5)):
        q = glatt(np.vstack([F[[a, c, d, e]]]), [[0, 1, 2], [0, 2, 3]], Mo.lack2); q = q if q.N[:, 1].mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (0, .5)); u = Netz(q.V - [0, .03, 0], -q.N, q.T[:, ::-1], np.full(len(q.T), Mo.holzlack), q.G, q.b); b.dazu(u, (X, .4))
        if L < 2: [b.flach(F[a] + (F[c] - F[a]) * t + [0, .008, 0], F[e] + (F[d] - F[e]) * t + [0, .008, 0], .012, .014, Mo.lack2, .003) for t in np.linspace(.02, .98, [9, 5][L])]
    for sx in (-1, 1): q = glatt(np.array([F[0] * [sx, 1, 1] * [-1, 1, 1], F[3] * [sx, 1, 1] * [-1, 1, 1], F[4] * [sx, 1, 1] * [-1, 1, 1]]) * [.99, 1, 1], [[0, 1, 2]], Mo.lack); q = q if (q.N[:, 0].mean() > 0) == (sx > 0) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (0, .3)); b.flach((sx * 1.35, y + 2.1, -1.57), (sx * 1.35, y + 2.63, -.35), .012, .05, Mo.weiss); b.flach((sx * 1.35, y + 2.1, .87), (sx * 1.35, y + 2.63, -.35), .012, .05, Mo.weiss)
    for a, c in (((-1.3, -1.3), (-1.3, 1.3)), ((1.3, -1.3), (1.3, 1.3)), ((-1.3, -1.3), (1.3, -1.3)), ((-1.3, 1.3), (-.5, 1.3)), ((.5, 1.3), (1.3, 1.3))): # Geländer
        a, c = np.array(a), np.array(c); l = np.linalg.norm(c - a); k = max(int(round(l / .9)), 1); [b.latte((*(a + (c - a) * i / k)[:1], y + .46, (a + (c - a) * i / k)[1]), (.03, .46, .03), .004, Mo.holzlack) for i in range(k + 1)]; m = (a + c) / 2; q = c - a; h = (abs(q[0]) / 2 + .03, .02, .045) if abs(q[0]) > .1 else (.045, .02, abs(q[1]) / 2 + .03); b.latte((m[0], y + .94, m[1]), h, .005, Mo.holzlack); [b.latte((m[0], y + hh, m[1]), (h[0], .035, .012) if h[0] > h[2] else (.012, .035, h[2]), .003, Mo.holzlack) for hh in (.35, .64)]
    a, c = np.array([0, P + .08, 1.38]), np.array([0, -.05, 3.9]); n = [22, 11, 1][L] # Rampe
    w = np.arctan2(a[1] - c[1], c[2] - a[2])
    for i in range(n): p = a + (c - a) * (i + .5) / n; b.latte(p, (.48, .014, np.linalg.norm(c - a) / n / 2 - .004), .003, M=dx(w))
    for sx in (-1, 1): b.zug(np.array([a + [sx * .42, -.06, 0], c + [sx * .42, -.06, 0]]), recht(.022, .05), Mo.holz, (Z, .5)); b.zug(np.array([a + [sx * .5, .85, -.05], c + [sx * .5, .85, -.3]]), recht(.03, .022), Mo.holzlack, (Z, .5)); [b.latte(a + (c - a) * t + [sx * .5, .4, -.1], (.025, .45, .025), .004, Mo.holzlack) for t in (.05, .5, .93)]
    b.lage((W + .02 + .02, y + 1.0, zc + .5), dy(np.pi / 2)); torus(b, (.0, .45, .06), .27, .045, Mo.weiss, 'z', 30, 9) if False else None; b.lage(); b.lage((-.0, y + 1.0, zc - D - .03), dy(np.pi)); torus(b, (.45, .35, .05), .27, .045, Mo.lack2, 'z', 30, 9); b.lage()
    b.saule([(.022, 0), (.018, 1.5), (0, 1.52)], 9, Mo.weiss, (1.2, y + 2.2, -1.3))
def leitplanke(b): # Schutzplanke 6 m entlang z (z = -3..3), Pfosten bei z = -3; Straße liegt auf der Seite -x
    L = b.L; p = np.array([(.0, -.155), (.03, -.145), (.034, -.11), (-.03, -.055), (-.034, -.035), (.03, -.012), (.03, .012), (-.034, .035), (-.03, .055), (.034, .11), (.03, .145), (.0, .155)]) if L < 2 else np.array([(.0, -.155), (.034, -.12), (-.034, -.045), (.03, 0), (-.034, .045), (.034, .12), (0, .155)]); P2 = np.vstack([p, p[::-1] + [.006, 0]]) if L == 0 else np.vstack([p, p[::-1] + [.004, 0]]); b.zug(np.array([(-.05, .62, -3.03), (-.05, .62, 3.03)]), P2 * [1, 1], Mo.zink, hart=.75)
    b.zug(np.array([(.03, -.3, -3), (.03, .72, -3)]), np.array([(-.05, -.03), (.05, -.03), (.05, -.02), (-.04, -.02), (-.04, .02), (.05, .02), (.05, .03), (-.05, .03)]) if L < 2 else recht(.05, .03), Mo.zink, hoch=(0, 0, 1)); b.q((-.01, .62, -3), (.03, .1, .045), .004, Mo.zink) if L < 2 else None; [b.schraube((-.088 + .0, .62 + y, -3 + z), (-1, 0, 0), .011, 'kopf') for y in (-.0,) for z in (-.08, .08)]; b.q((-.075, .62, -2.7), (.004, .03, .045), .002, Mo.reflex, (.5, .5))
def leitpfosten(b):
    n = [6, 3, 1][b.L]; P = rundweg([[-.058, -.05], [.058, -.05], [.058, .0], [.02, .055], [-.02, .055], [-.058, .0]], .018, n); f = lambda y, k=1.0: np.column_stack([P[:, 0] * k, np.full(len(P), y), P[:, 1] * k])
    b.loft([f(0), f(.62)], Mo.weiss, kappen=False); b.loft([f(.62), f(.82)], Mo.schwarz, kappen=False); b.loft([f(.82), f(.9), f(.93, .9) - [0, 0, .0], f(.97, .5) - [0, 0, .02]], Mo.weiss, w=50); b.q((0, .72, .055), (.02, .075, .004), .002, Mo.reflex, (.5, .5)); b.q((0, .72, -.0505), (.022, .075, .003), .002, Mo.reflex, (.9, .5))
    for q in b.t[:3]:
        a, c, d = (q.V[q.T[:, e]] for e in range(3)); ce = np.array([0, .5, 0])
        if (np.cross(c - a, d - a) * ((a - ce) * [1, 0, 1])).sum() < 0: q.T = q.T[:, ::-1]; q.N = -q.N
def strommast(b): # Holzmast mit Traverse, Streben, Isolatoren
    L = b.L; n = 14; k = [8, 4, 2][L]; S = []; w = np.arange(max(int(n * [1, .6, .45][L]), 5)) / max(int(n * [1, .6, .45][L]), 5) * 2 * np.pi
    for t in np.linspace(0, 1, k): r = .155 - .05 * t; S.append(np.stack([np.cos(w) * r * (1 + .03 * np.sin(3 * w + t * 5)) + .02 * np.sin(t * 4), np.full(len(w), -.4 + 9.0 * t), -np.sin(w) * r], 1))
    b.loft(S, Mo.holz, w=60, g=(Y, .35)); b.latte((0, 8.0, .13), (1.0, .06, .05), .006); b.schraube((0, 8.0, .185), (0, 0, 1), .014, 'mutter')
    for sg in (-1, 1): b.flach((sg * .55, 7.95, .185), (sg * .02, 7.45, .12), .018, .004, Mo.zink, .001, (0, 0, 1))
    for q in (-.8, 0, .8): b.stab((q, 8.04, .13 if q else 0), (q, 8.1, .13 if q else 0), .011, Mo.zink, 7); b.saule([(.02, 0), (.05, .01), (.052, .03), (.03, .04), (.045, .05), (.047, .07), (.028, .08), (.036, .09), (.034, .12), (.018, .135), (0, .14)], 12, Mo.weiss, (q, 8.07 + (.55 if q == 0 else 0), .13 if q else 0.02))
    if L < 2: [b.stab((sg * .13, .0 + 2.6 + i * .38, 0), (sg * .24, 2.61 + i * .38, 0), .009, Mo.zink, 5) for i in range(12) for sg in (((-1) ** i),)]; b.tafel((0, 1.75, .155), .05, .07, .006, Mo.tafel, (0, 0, 1, 1))
def baumscheibe(b): # Gussrost in vier Teilen um den Stamm, 1,34 m
    L = b.L; H = .67; y = .026
    b.q((0, .012, H - .022), (H, .014, .022), .003, Mo.guss); b.q((0, .012, -H + .022), (H, .014, .022), .003, Mo.guss); [b.q((s * (H - .022), .012, 0), (.022, .014, H - .044), .003, Mo.guss) for s in (-1, 1)]
    if L < 2:
        n = [13, 7][L]
        for sg in (-1, 1):
            for i in range(n):
                x = -H + .05 + (i + .5) * (2 * H - .1) / n; r0 = np.sqrt(max(.27 ** 2 - x * x, 0)); a, e = r0 + .012, H - .044; w = (2 * H - .1) / n * .31; b.q((x, .013, sg * (a + e) / 2), (w, .0095, (e - a) / 2), .002, Mo.guss)
            for z in (.34, .52): b.q((0, .009, sg * z), (H - .05, .007, .012), .001, Mo.guss)
        torus(b, (0, .013, 0), .27, .014, Mo.guss, 'y', 26, 6, prof=recht(.014, .0105)); b.q((0, .014, 0), (.004, .0112, H), .0, Mo.schwarz) if False else None
    b.dr([(0, .004), (H * 1.3, .004)][::-1], 4, Mo.erde, 'y', M=dy(np.pi / 4)) if L < 2 else b.dr([(.27, .016), (H * 1.3, .016)][::-1], 4, Mo.guss, 'y', M=dy(np.pi / 4))
def korb(b): # Basketballkorb: Mast bei z = -.8, Brett bei z = .3, Ring y 3.05 z .62
    L = b.L; b.lage((0, 0, -.8)); fuss(b, .08, .02); b.lage(); b.saule([(.08, 0), (.08, 2.7), (.075, 3.0)], 14, Mo.lack, (0, 0, -.8)); b.rohr(bogen([(0, 2.6, -.8), (0, 3.4, -.8), (0, 3.45, .25)], 6 if L < 2 else 2, .45), .062, Mo.lack, 12, hoch=(1, 0, 0)); b.stab((0, 2.6, -.75), (0, 3.18, .24), .025, Mo.lack, 8)
    b.q((0, 3.48, .29), (.9, .525, .018), .008, Mo.weiss); [b.q((0, 3.48 + s * .5, .309), (.9, .025, .0015), .0008, Mo.schwarz) for s in (-1, 1)]; [b.q((s * .875, 3.48, .309), (.025, .475, .0015), .0008, Mo.schwarz) for s in (-1, 1)]; [b.q((0, 3.35 + s * .2, .309), (.295, .022, .0015), .0008, Mo.lack2) for s in (-1, 1)]; [b.q((s * .273, 3.35, .309), (.022, .2, .0015), .0008, Mo.lack2) for s in (-1, 1)]
    [b.q((x, 3.48, .262), (.02, .48, .012), .003, Mo.zink) for x in (-.6, .6)] if L < 2 else None; torus(b, (0, 3.05, .62), .2286, .0095, Mo.lack2, 'y', 30, 7); b.q((0, 3.045, .35), (.07, .05, .045), .005, Mo.lack2); [b.stab((s * .06, 3.02, .39), (s * .1, 3.045, .43), .008, Mo.lack2, 6) for s in (-1, 1)]
    if L < 2: # Netz
        n = 12
        for j in range(4):
            r0, r1 = .226 - .024 * j, .226 - .024 * (j + 1); y0, y1 = 3.04 - .1 * j, 3.04 - .1 * (j + 1)
            for i in range(n): w = (i + .5 * (j % 2)) / n * 2 * np.pi; [b.stab((np.sin(w) * r0, y0, .62 + np.cos(w) * r0), (np.sin(w + s * np.pi / n) * r1, y1, .62 + np.cos(w + s * np.pi / n) * r1), .0032, Mo.seil, 3) for s in (-1, 1)]
def aufsteller(b): # Klapptafel mit Kreide
    L = b.L
    for sg in (-1, 1):
        M = dx(-sg * .19) if sg > 0 else dx(.19); c = np.array([0, .5, sg * .125]); b.q(c, (.27, .42, .008), .002, Mo.schwarz, M=M); [b.latte(c + M @ np.array([x, 0, sg * .006]), (.022, .5, .013), .004, M=M) for x in (-.285, .285)]; [b.latte(c + M @ np.array([0, y, sg * .006]), (.285, .022, .013), .004, M=M) for y in (-.4, .45)]; N = M @ (np.eye(3) if sg > 0 else dy(np.pi)); b.bild(c + M @ np.array([0, .025, sg * .0095]), .262, .4, Mo.kreide, M=N)
    if L == 0: [b.stab((x, .12, -.2), (x, .12, .2), .002, Mo.zink, 4) for x in (-.285, .285)]; b.stab((-.3, .985, 0), (.3, .985, 0), .008, Mo.zink, 7)
def fahne(b): # Fahnenmast 8,5 m
    fuss(b, .06, .02, Mo.weiss); b.saule([(.085, .02), (.085, .06), (.062, .09), (.06, 1.2), (.034, 8.4), (.04, 8.42), (.03, 8.45)], 16, Mo.weiss); b.kugel((0, 8.52, 0), .075, Mo.lack2, 16, 10); b.L == 0 and (b.rohr(np.array([(.068, 1.1, 0), (.045, 8.3, 0)]), .004, Mo.seil, 4), b.q((.07, 1.2, 0), (.008, .07, .01), .003, Mo.edel))
