# Möwe: offenes Sportboot, 7,2 m, Außenborder. Eigener Entwurf; Maße in mm (x links, y oben, z nach vorn, Wasserlinie y = 0).
from krad2 import *
TEAK, GEL, NOPPEN, TAU, TUCH, ROTL, GRUENL, BLITZ = 51, 52, 53, 54, 55, 56, 57, 58
CREME, COGNAC = 59, 60 # Polster
STAHL, SCHW = Mt.chrome, NARBE
# ---------------- Linien des Rumpfs ------------------------------------------------------------------------------------------------
#        z     Kiel  Kimm x, y   Deck x, y   Bauch  Wölbung
RI = np.array([(-3400, -455, 985, -190, 1120, 684, 26, 60), (-2400, -458, 1000, -184, 1166, 700, 28, 62), (-1000, -452, 1006, -168, 1202, 724, 26, 66), (200, -440, 986, -132, 1206, 762, 18, 74), (1200, -402, 905, -62, 1164, 812, -2, 78), (2000, -300, 742, 58, 1046, 866, -32, 72), (2600, -122, 548, 214, 868, 914, -52, 60), (3100, 150, 342, 402, 628, 958, -46, 44), (3500, 520, 164, 642, 356, 994, -26, 26), (3720, 832, 54, 878, 154, 1014, -8, 12), (3800, 980, 16, 998, 44, 1022, 0, 4)], float)
linie = lambda z: tafel(RI, np.clip(z, -3400, 3800))
def deck(x, z): l = linie(z); g = l[..., 3] - 40; return l[..., 4] + 30 + l[..., 6] * (1 - np.clip(np.abs(x) / np.maximum(g, 1), 0, 1) ** 2)
def seite(z, t, l=None): # Bordwand: t = 0 Kimm … 1 Deckskante → (x, y)
    ky, cx, cy, gx, gy, b, _ = linie(z) if l is None else l; mx, my = (cx + gx) / 2 + b * 2, (cy + gy) / 2 - b * .3; a, m, e = (1 - t) ** 2, 2 * t * (1 - t), t * t; return np.stack([a * cx + m * mx + e * gx, a * cy + m * my + e * gy], -1)
def knick(z): return .60 + .10 * sst(-3400, 3000, z), 17 * (1 - sst(1700, 3400, z)) # Höhe und Breite des Absatzes in der Bordwand
def schnitt(z, fein): # halber Spant vom Kiel bis Mitte Deck: Punkte und Material je Feld
    l = linie(z); ky, cx, cy, gx, gy, b, cam = l; w = 46 * (1 - sst(1900, 3600, z)) + 4; P, M = [(0, ky), (min(13, cx * .4), ky + 1.5)], [Mt.trim]; a, e = np.array([min(13, cx * .4), ky + 1.5]), np.array([cx - w, cy]); st = 30 * (1 - sst(1500, 3300, z)) + .2
    for f in (.36, .69): p = a + (e - a) * f; k = (e - a)[1] / max((e - a)[0], 1); P += [p, p + (st, 0), p + (st, st * k)]; M += [Mt.trim] * 3
    P += [e, (cx, cy - 7 * (w / 50))]; M += [Mt.trim] * 2; tk, dk = knick(z); T = np.linspace(0, 1, 400); y = seite(z, T, l)[:, 1]; zu = lambda h: float(np.interp(h, y, T)); t1, t2, t3 = zu(6), zu(44), zu(58); s1 = tk - .165 * (1 - sst(-1800, 3000, z)) - .02; t1, t2, t3 = [max(t, .001 * (i + 1)) for i, t in enumerate((t1, t2, t3))]; s1 = max(s1, t3 + .01)
    L = [(t1, 0, Mt.trim), (t2, 0, Mt.paint2), (t3, 0, Mt.paint)] + [(t3 + (s1 - t3) * u, 0, Mt.paint) for u in np.linspace(0, 1, 6 if fein else 3)[1:]] + [(s1 + (tk - s1) * u, 0, Mt.paint2) for u in np.linspace(0, 1, 4 if fein else 2)[1:]] + [(tk + .0008, 1, Mt.paint2)] + [(tk + (1 - tk) * u, 1, Mt.paint) for u in np.linspace(0, 1, 6 if fein else 3)[1:]]
    for t, a_, m in L: q = seite(z, t, l); P.append((q[0] + (dk if a_ else 0), q[1])); M.append(m)
    x0 = gx + dk; P += [(x0, gy + 14), (x0 - 10, gy + 25), (gx - 40, gy + 30)]; M += [GEL] * 3
    for u in np.linspace(0, 1, 9 if fein else 4)[1:]: x = (gx - 40) * (1 - u); P.append((x, float(deck(x, z)))); M.append(GEL)
    return np.array(P, float), M
def rumpf_(lod):
    Z = np.unique(np.concatenate([np.linspace(-3400, 1200, 20 if lod == 0 else 5), np.linspace(1200, 3300, 20 if lod == 0 else 5), np.linspace(3300, 3800, 10 if lod == 0 else 3)])); R_, MM = [], None
    for z in Z: P, M = schnitt(z, lod == 0); Q = np.vstack([P, P[1:-1][::-1] * [-1, 1]]); R_.append(np.column_stack([Q, np.full(len(Q), z)])); MM = M
    n = len(MM); return loft(np.array(R_), GEL, True, mat=lambda i, j: MM[j] if j < n else MM[2 * n - 1 - j])
CB = lambda z: float(linie(z)[3]) - 178 # halbe Breite des Cockpits
BODEN = 112.
def mulde(lod): # Cockpit: senkrechte Wände, runder Übergang zum Boden
    zz = np.linspace(-2130, 640, 9 if lod == 0 else 3); L = [(CB(z), z) for z in zz]; P = ccw(rundweg(np.array(L + [(-x, z) for x, z in L[::-1]]), [130] + [0] * (len(L) - 2) + [60] * 2 + [0] * (len(L) - 2) + [130], 6 if lod == 0 else 2)); r = 60
    H = [(BODEN + r * (1 - np.cos(a)), r * (1 - np.sin(a))) for a in np.linspace(0, np.pi / 2, 6 if lod == 0 else 2)]; return stapel([(h, versatz(P, d)) for h, d in H] + [(1300, P)], 'y', GEL, True), P
def aufdeck(P, hoehe=8, f=2.5, m=TEAK, fein=70, ab=0.): # Belag, der der Deckswölbung folgt: Umriss (x, z)
    M = platte(P, 0, hoehe + 3, (0, f), 'y', m).refine_to_length(fein); return M.warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1] - 3 + ab + deck(V[:, 0], V[:, 2]), V[:, 2]]))
def boot(lod=0):
    o = []; H = rumpf_(lod); C, CP = mulde(lod); cut = [C]
    # Fußraum unter dem Armaturenbrett, Niedergang in der Mitte
    for s in (1, -1): cut.append(kasten((s * 545, 365, 880), (318, 253, 330), 34 if lod == 0 else 0, GEL, 'x'))
    cut.append(kasten((0, 440, 900), (150, 328, 330), 0, Mt.dark))
    # Motorschacht und Badeplattformen
    cut.append(platte(rundweg([(-440, -3500), (440, -3500), (440, -2790), (-440, -2790)], [0, 0, 70, 70], 5 if lod == 0 else 1), 318, 1200, 0, 'y', GEL))
    for s in (1, -1): cut.append(platte(rundweg([(s * 545, -3500), (s * 1400, -3500), (s * 1400, -2960), (s * 545, -2960)][::s], [0, 0, 0, 60] if s > 0 else [60, 0, 0, 0], 5 if lod == 0 else 1), 262, 1200, 0, 'y', GEL))
    if lod == 0:
        for s in (1, -1): # Seitentaschen, Kojenluk für den Anker, Tankdeckelmulde
            cut.append(kasten((s * 1026, 425, -470), (62, 88, 760), 26, GEL, 'x'))
        lu = np.array([(-150, 3080), (150, 3080), (96, 3400), (-96, 3400)]); cut.append(rille(lu, 34))
        cut.append(rille(np.array([(-880, -2760), (880, -2760), (880, -2190), (-880, -2190)]), 60))
    H = ohne(H, *cut); o.append(fest(H, GEL, 38)); return o, H
def rille(P, r, b=5, t=7): # Fuge eines Deckels im Deck
    P = ccw(rundweg(P, r, 6)); q = ohne(platte(P, -t, 40, 0, 'y'), platte(versatz(P, b), -t - 5, 45, 0, 'y')).refine_to_length(90); return q.warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1] + deck(V[:, 0], V[:, 2]), V[:, 2]]))
def dn(x, z): e = 4.; q = np.array([deck(x - e, z) - deck(x + e, z), 2 * e, deck(x, z - e) - deck(x, z + e)], float); return q / np.linalg.norm(q) # Deckslage
def auf(M, x, z, dreh=0, h=0): # Beschlag aufs Deck setzen: z des Teils zeigt nach oben, y nach vorn (um dreh Grad gedreht)
    n = dn(x, z); w = np.radians(dreh); return lege(M, n, np.array([x, float(deck(x, z)), z]) + n * h, (np.sin(w), 0, np.cos(w)))
def sn(z, t, s=1): e = .01; a, b = seite(z, t - e), seite(z, t + e); c, d = seite(z - 20, t), seite(z + 20, t); u = np.array([b[0] - a[0], b[1] - a[1], 0]); v = np.array([d[0] - c[0], d[1] - c[1], 40.]); n = norm(np.cross(u, v)); n = n if n[0] > 0 else -n; k = seite(z, t); tk, dk = knick(z); return np.array([s * (k[0] + (dk if t > tk else 0)), k[1], z]), n * [s, 1, 1] # Punkt und Lage der Bordwand
# ---------------- Beschläge --------------------------------------------------------------------------------------------------------
def klampe(l=105, lod=0): # Klampe: Fuß, zwei Pfosten, Hörner
    if lod: return summe(kasten((0, 0, 6), (13, l * .45, 6), 0), kasten((0, 0, 30), (9, l, 7), 0))
    Y = np.linspace(-l, l, 21); u = np.abs(Y) / l; r = 4.5 + 8.5 * (1 - u ** 2.4); R_ = np.array([np.column_stack([kreis(1, 14)[:, 0] * a * 1.12, np.full(14, y), 33 + 7 * v ** 2 + kreis(1, 14)[:, 1] * a * .82]) for y, a, v in zip(Y, r, u)]); q = loft(R_, STAHL)
    return summe(q, *[loft(np.array([np.column_stack([kreis(1, 16)[:, 0] * a, y + kreis(1, 16)[:, 1] * a * 1.4, np.full(16, z)]) for z, a in ((-4, 15), (3, 15), (7, 11), (16, 8.5), (30, 9))]), STAHL) for y in (-l * .42, l * .42)], platte(rund(16, l * .62, 15, 5), -4, 3, (0, 1.2), 'z', STAHL))
def rohrzug(P, r=12.5, m=STAHL, n=14, k=40, glatt=True): return schlauch(weg(P, k) if glatt else P, r, m, n)
def flansch(x, z, r=24, lod=0): return fest(auf(kdreh([(r, -4), (r, 3), (r - 4, 6), (13, 8)], 20 if lod == 0 else 8), x, z), STAHL)
def aussen_(lod, H): # Scheuerleiste, Vordeck, Reling, Bug
    o = []; Z = np.concatenate([np.linspace(-2950, 1200, 14 if lod == 0 else 5), np.linspace(1200, 3790, 24 if lod == 0 else 7)[1:]]); l = np.array([linie(z) for z in Z]); D_ = np.array([knick(z)[1] for z in Z]); n = 5 if lod == 0 else 1
    for s in (1, -1):
        P = np.column_stack([s * (l[:, 3] + D_ + 2), l[:, 4] + 1, Z]); hin = rundweg([[-10, -19], [15, -13], [21, 0], [15, 13], [-10, 19]], [2, 9, 12, 9, 2], n) if lod == 0 else np.array([[-10, -19], [18, -10], [18, 10], [-10, 19]]); q = hin * [s, 1]; o.append(fest(kzug(P, q, (0, 1, 0)), Mt.rubber))
        if lod == 0: o.append(fest(kzug(P, rundweg([[12, -6.5], [22.5, -6.5], [22.5, 6.5], [12, 6.5]], 2.6, 3) * [s, 1], (0, 1, 0)), STAHL))
        # Plattformkante
        c = seite(-3400, .5); P = np.array([(s * 1130, 236, -2965), (s * 1112, 236, -3380), (s * 1090, 236, -3404), (s * 560, 236, -3404)]); o.append(fest(kzug(bogen(P, 26, 6) if lod == 0 else P, hin * [s, 1] * .8, (0, 1, 0)), Mt.rubber))
    # Stabdeck vorn, in der Mitte Luke, Ankerkasten frei
    zz = np.linspace(1640, 3040, 12 if lod == 0 else 4); g = [(float(linie(z)[3]) - 150, z) for z in zz]; P = ccw(rundweg(np.array(g + [(-x, z) for x, z in g[::-1]]), [40] + [0] * (len(g) - 2) + [30] * 2 + [0] * (len(g) - 2) + [40], 5 if lod == 0 else 1)); q = aufdeck(P, 8, 2.5, TEAK, 90 if lod == 0 else 500)
    if lod == 0: q = ohne(q, platte(rund(292, 292, 60, 6, (0, 2150)), 700, 1200, 0, 'y'))
    o.append(fest(q, TEAK, 40))
    lm = lambda M, h=0: auf(M, 0, 2150, 0, h); o.append(fest(lm(ohne(platte(rund(272, 272, 52, 6 if lod == 0 else 2), -6, 26, (0, 7) if lod == 0 else 0, 'z'), *( [platte(rund(238, 238, 34, 6), 14, 40, 0, 'z')] if lod == 0 else []))), Mt.alu)); o.append(fest(lm(platte(rund(237, 237, 33, 6 if lod == 0 else 2), 0, 25 if lod == 0 else 27, (0, 2) if lod == 0 else 0, 'z')), Mt.piano))
    if lod == 0:
        for x in (-150, 150): o.append(fest(lm(summe(kasten((x, -252, 24), (26, 12, 7), 3), zyl(x - 24, x + 24, 6, 1, 14, 'x', (0, -268, 24)))), STAHL)); o.append(fest(lm(summe(zyl(18, 34, 17, 4, 20, 'z', (x, 196, 0)), kasten((x, 176, 32), (7, 26, 4), 2.5))), SCHW))
    # Bugkorb
    for s in (1, -1):
        X = lambda z, e=96: s * (float(linie(z)[3]) - e); y = lambda z, h: float(linie(z)[4]) + 30 + h; P = [(X(1190), y(1190, 6), 1190), (X(1330), y(1330, 190), 1330), (X(1620), y(1620, 292), 1620), (X(2300), y(2300, 318), 2300), (X(2900, 84), y(2900, 330), 2900), (X(3230, 62), y(3230, 330), 3230), (X(3400, 60), y(3400, 292), 3400), (X(3470, 62), y(3470, 150), 3470), (X(3480, 66), y(3480, 6), 3480)]
        o.append(rohrzug(P, 12.5, STAHL, 14 if lod == 0 else 5, 60 if lod == 0 else 14)); ST = [2010, 2620, 3130]; W_ = weg(P, 200)
        for z in ST: i = np.argmin(np.abs(W_[:, 2] - z - 40)); o.append(rohrzug([(X(z), y(z, 0), z), W_[i]], 11, STAHL, 12 if lod == 0 else 5, 2, False)); 
        if lod == 0:
            for z in ST + [1190, 3480]: o.append(flansch(X(z, 96 if z < 3400 else 66), z))
        # Klampen
        for x, z, w in ((X(3000, 64), 3000, -s * 26), (X(-300, 62), -300, 0), (X(-2560, 74), -2560, 0)): o.append(fest(auf(klampe(100, lod), x, z, w), STAHL))
        # Landelicht im Bug und Positionslichter
        c, nn = sn(3080, .52, s)
        if lod == 0: o.append(fest(lege(kring([(44, -6), (52, -4), (54, 3), (50, 7), (43, 5)], 36), nn, c, (0, 1, 0)), STAHL)); o.append(fest(lege(kdreh([(44, -4), (44, 3), (40, 5), (0, 6)], 32), nn, c), Mt.lens)); o.append(fest(lege(kdreh([(14, 5), (12, 8), (0, 9)], 16), nn, c), STAHL))
        else: o.append(fest(lege(kdreh([(50, -4), (50, 5)], 10), nn, c), Mt.lens))
        x, z = X(1420, 58), 1420; q = loft(np.array([np.column_stack([rund(a, b, min(a, b) * .7, 4)[:, 0], rund(a, b, min(a, b) * .7, 4)[:, 1], np.full(20, h)]) for h, a, b in ((-3, 24, 62), (10, 24, 62), (26, 18, 52), (32, 11, 40))])); o.append(fest(auf(q, x, z, -s * 6), SCHW)); 
        if lod == 0: o.append(fest(auf(kasten((s * 13, 6, 16), (14, 34, 9), 5), x, z, -s * 6), ROTL if s > 0 else GRUENL))
    # Bugrolle mit Pflugschar-Anker
    if lod == 0:
        yb = float(deck(0, 3560)); o.append(fest(summe(*[platte(rundweg([(3440, yb - 10), (3800, yb - 14), (3905, yb + 2), (3905, yb + 40), (3870, yb + 62), (3560, yb + 42), (3440, yb + 14)], [4, 20, 16, 14, 18, 20, 6], 5), *sorted((s * 27, s * 32)), .8) for s in (1, -1)], kasten((0, yb - 2, 3600), (30, 4, 160), 1), zyl(-32, 32, 7, 1, 16, 'x', (0, yb + 40, 3760))), STAHL)); o.append(fest(kdreh([(24, -24), (19, -10), (17, 0), (19, 10), (24, 24)], 24, 'x', (0, yb + 26, 3868)), Mt.rubber))
        sch = kzug([(0, yb + 56, 3440), (0, yb + 58, 3700), (0, yb + 52, 3860), (0, yb - 40, 3960), (0, yb - 130, 3952)], rund(8, 17, 5, 3), (0, 1, 0)) if False else kzug(weg([(0, yb + 62, 3440), (0, yb + 64, 3720), (0, yb + 50, 3890), (0, yb - 30, 3968), (0, yb - 110, 3950)], 18), rund(8, 17, 5, 3), (0, 1, 0)); o.append(fest(sch, GUSS))
        for s in (1, -1): o.append(fest(loft(np.array([np.array([(0, yb - 92, 3966), (0, yb - 124, 3950), (s * 4, yb - 128, 3940), (s * 4, yb - 98, 3930)]) + a for a in [np.zeros(3)]] + [np.array([(s * 70, yb - 120, 3900), (s * 76, yb - 160, 3850), (s * 72, yb - 160, 3846), (s * 66, yb - 122, 3892)]), np.array([(s * 60, yb - 190, 3800), (s * 40, yb - 260, 3778), (s * 36, yb - 258, 3778), (s * 56, yb - 190, 3796)])]), GUSS, False), GUSS, 30))
        o.append(fest(auf(summe(platte(rund(46, 70, 20, 5), -3, 4, (0, 1.5), 'z'), zyl(4, 60, 30, 5, 28, 'z', (0, 10, 0)), zyl(56, 72, 36, 4, 28, 'z', (0, 10, 0))), 0, 3240), STAHL)) # Ankerspill
        for s in (1, -1): o.append(fest(auf(kring([(9, 0), (13, 0), (13, 3), (9, 3)], 20), s * 120, 3130), STAHL))
    # Schriften auf der Bordwand
    if lod < 2:
        for s in (1, -1): o.append(aufkleben(H, 'MÖWE', 118, (-1500 if s > 0 else -1500, 592), s, GEL, 'breit', s * 1.2, .8, 1700.)); o.append(aufkleben(H, 'PC 1187', 76, (2060, 560), s, GEL, 'schmal', s * 4.0, .8, 1700.))
    return o
def hecks(lod, H): # Badeplattformen, Leiter, Motorschacht, Hecklicht
    o = []
    for s in (1, -1):
        P = ccw(rundweg([(s * 590, -3370), (s * 1070, -3370), (s * 1088, -3010), (s * 590, -3010)][::s], 26, 5 if lod == 0 else 1)); o.append(fest(platte(P, 255, 270, (0, 2.5) if lod == 0 else 0, 'y', TEAK), TEAK))
        if lod == 0: o.append(rohrzug([(s * 500, 800, -2830), (s * 498, 870, -2990), (s * 496, 850, -3180), (s * 496, 560, -3260), (s * 498, 420, -3266), (s * 500, 330, -3266)] if False else [(s * 470, 745, -2860), (s * 474, 800, -3000), (s * 478, 800, -3170), (s * 480, 640, -3290), (s * 480, 420, -3310), (s * 480, 268, -3310)], 12.5, STAHL, 14, 40))
        o.append(fest(lege(summe(kring([(17, -8), (31, -8), (31, 8), (17, 8)], 24)), (s, 0, 0), (s * 700, -40, -3410)), STAHL)) if lod == 0 else None
    # Leiter, eingeklappt auf der linken Plattform
    if lod == 0:
        for x in (700, 960): o.append(rohrzug([(x, 292, -3385), (x, 292, -3040)], 12, STAHL, 12, 2, False))
        for z in (-3300, -3190, -3080): o.append(fest(kasten((830, 292, z), (128, 9, 26), 5), Mt.wood if False else SCHW))
        o.append(fest(kasten((830, 286, -3392), (160, 14, 12), 4), STAHL))
    z = -2700; x = -1010; o.append(rohrzug([(x, float(deck(x, z)), z), (x, 1390, z - 20)], 9, STAHL, 12 if lod == 0 else 5, 2, False)); o.append(fest(lege(kdreh([(17, 0), (19, 6), (19, 34), (15, 44), (0, 47)], 20 if lod == 0 else 8), (0, 1, 0), (x, 1386, z - 20)), BLITZ))
    if lod == 0:
        o.append(flansch(x, z, 22)); o.append(fest(auf(summe(kdreh([(46, -3), (46, 4), (42, 7), (0, 7)], 32), kasten((0, 0, 9), (6, 24, 4), 2)), 990, -2380), STAHL)); o.append(fest(auf(ohne(kdreh([(38, -3), (38, 5), (34, 8), (0, 8)], 28), *[kasten((x_, 0, 9), (2.5, 24, 4), 0) for x_ in (-15, -5, 5, 15)]), -990, -2330), SCHW))
        o += bolz([auf_(x_, z_) for x_, z_ in ((-1080, -2840), (1080, -2840))], (0, 1, 0), 4, inbus) if False else []
        # Schläuche und Kabel zum Motor
        o.append(rohrzug([(120, 380, -2830), (140, 430, -3000), (120, 620, -3200), (80, 700, -3420)], 24, Mt.rubber, 14, 24)); o.append(rohrzug([(-110, 370, -2830), (-130, 420, -3010), (-90, 600, -3230), (-60, 690, -3420)], 13, Mt.rubber, 12, 24)); o.append(rohrzug([(-190, 360, -2830), (-220, 400, -3000), (-190, 470, -3260), (-150, 560, -3400)], 8, Mt.rubber, 10, 24))
    return [q for q in o if q is not None]

# ---------------- Polster ----------------------------------------------------------------------------------------------------------
def kissen(c, h, r=26, wulst=6, m=CREME, lod=0): # Kissen mit runden Kanten und leicht gewölbter Oberseite: c Mitte, h halbe Maße (x, y, z)
    n = 4 if lod == 0 else 1; r = min(r, min(h) * .98); a = np.linspace(0, np.pi / 2, n + 1); X = np.concatenate([-(h[0] - r) - r * np.cos(a), (h[0] - r) + r * np.sin(a)]) if lod == 0 else np.array([-h[0], -h[0] + r, h[0] - r, h[0]]); D_ = np.concatenate([r * (1 - np.sin(a)), r * (1 - np.cos(a))]) if lod == 0 else np.array([r * .6, 0, 0, r * .6]); R_ = []
    if lod == 0 and wulst: k = 5; X = np.concatenate([X[:n + 1], np.linspace(-(h[0] - r), h[0] - r, k + 2)[1:-1], X[n + 1:]]); D_ = np.concatenate([D_[:n + 1], np.zeros(k), D_[n + 1:]])
    for x, d in zip(X, D_):
        q = rund(h[2] - d, h[1] - d, max(r - d, .6), n if lod == 0 else 1)
        if lod == 0 and wulst: z = np.linspace(-1, 1, 7)[1:-1] * (h[2] - r); k2 = len(q) // 4; q = np.vstack([q[:k2], np.column_stack([np.full(3, h[2] - d), np.linspace(-1, 1, 5)[1:-1] * (h[1] - r)]), q[k2:2 * k2], np.column_stack([z[::-1], np.full(5, h[1] - d)]), q[2 * k2:3 * k2], np.column_stack([np.full(3, -h[2] + d), -np.linspace(-1, 1, 5)[1:-1] * (h[1] - r)]), q[3 * k2:], np.column_stack([z, np.full(5, -h[1] + d)])])
        y = q[:, 1] + (wulst * (1 - np.abs(x / h[0]) ** 3) * (1 - np.abs(q[:, 0] / h[2]) ** 3) * (q[:, 1] > 0) if wulst else 0); R_.append(np.column_stack([np.full(len(q), x), y, q[:, 0]]))
    return schieb(loft(np.array(R_), m), c)
def pfeifen(c, h, n, achse='x', luecke=1.0, r=16, wulst=5, m=CREME, lod=0): # abgesteppte Polsterfläche aus n Wülsten nebeneinander
    if lod: return kissen(c, h, r, 0, m, 1)
    o = []; i = 0 if achse == 'x' else 2; b = h[i] / n
    for k in range(n): hh = list(h); hh[i] = b + .6; cc = list(c); cc[i] += -h[i] + b * (2 * k + 1); o.append(kissen(cc, hh, min(r, b * .9), wulst if n < 4 else 0, m, 0))
    return summe(*o)
def kipp(M, w, c): return um(M, 'x', -w, c) # Lehne nach hinten kippen
def steuersitz(s, lod): # Sitz am Steuerstand: Sockel, Schale, Sitzfläche, Lehne mit Wangen
    x = s * 400; z = -170; o = []; n = 28 if lod == 0 else 8
    o.append(fest(kdreh([(128, BODEN + 4), (128, BODEN + 14), (118, BODEN + 19), (62, BODEN + 24), (50, BODEN + 34), (48, 372)], n, 'y', (x, 0, z)), STAHL if lod == 0 else Mt.alu)); o.append(fest(kasten((x, 384, z), (150, 16, 165), 6 if lod == 0 else 0), SCHW))
    if lod == 0:
        for q in (-108, 108): o.append(fest(kasten((x + q, 402, z), (12, 8, 170), 3), Mt.alu))
        o.append(rohrzug([(x - 96, 396, z + 178), (x - 96, 396, z + 200), (x + 96, 396, z + 200), (x + 96, 396, z + 178)], 6, STAHL, 10, 24, False))
    o.append(fest(kissen((x, 436, z), (252, 34, 246), 30, 0, GEL, lod), GEL))
    o.append(fest(pfeifen((x, 494, z + 4), (168, 44, 206), 5, 'z', r=24, lod=lod), CREME, 40)); o.append(fest(summe(*[kissen((x + q * 208, 502, z + 2), (44, 56, 226), 34, 4, COGNAC, lod) for q in (1, -1)], kissen((x, 484, z + 226), (250, 46, 44), 34, 3, COGNAC, lod)), COGNAC, 40)) # Sitzfläche mit Wangen und Vorderkante
    L = np.array([x, 500, z - 214.]); k = lambda M: kipp(M, 11, L)
    o.append(fest(k(kissen((x, 766, z - 288), (246, 262, 30), 28, 0, GEL, lod)), GEL)); o.append(fest(k(pfeifen((x, 742, z - 246), (158, 190, 42), 7, 'x', r=20, lod=lod)), CREME, 40)); o.append(fest(k(summe(*[kissen((x + q * 204, 742, z - 236), (48, 212, 56), 36, 0, COGNAC, lod) for q in (1, -1)], kissen((x, 986, z - 250), (232, 58, 54), 42, 0, COGNAC, lod))), COGNAC, 40))
    if lod == 0:
        o.append(rohrzug([k_ for k_ in (np.array([(x - 190, 830, z - 322), (x - 190, 830, z - 372), (x - 150, 842, z - 392), (x + 150, 842, z - 392), (x + 190, 830, z - 372), (x + 190, 830, z - 322)]))], 11, STAHL, 12, 40))
        for q in (1, -1): o.append(fest(lege(kdreh([(24, 0), (24, 6), (18, 12), (0, 14)], 20), (q, 0, 0), (x + q * 252, 470, z - 176)), STAHL))
    return o
def bank(lod): # Rückbank mit Staukasten und Sonnenliege dahinter
    o = []; P = [(-2140, BODEN - 4), (-1540, BODEN - 4), (-1530, 160), (-1530, 392), (-1546, 408), (-2140, 408)]; o.append(fest(platte(rundweg(P, [0, 0, 20, 14, 14, 0], 4 if lod == 0 else 1), -CB(-1800) - 6, CB(-1800) + 6, 0), GEL, 40)); b = CB(-1800) - 14
    for i in range(3):
        w = b * 2 / 3; x = -b + w * (i + .5); o.append(fest(pfeifen((x, 452, -1790), (w / 2 - 3, 46, 250), 6, 'x', r=22, lod=lod), CREME, 40)); L = (x, 470, -2040); o.append(fest(kipp(pfeifen((x, 690, -2068), (w / 2 - 3, 200, 44), 6, 'x', r=22, lod=lod), 10, L), CREME, 40)); o.append(fest(kipp(kissen((x, 868, -2070), (w / 2 - 3, 44, 56), 36, 0, COGNAC, lod), 10, L), COGNAC, 40)); o.append(fest(kissen((x, 446, -1530), (w / 2 - 3, 42, 40), 30, 0, COGNAC, lod), COGNAC, 40))
        if lod == 0:
            for q in (-1, 1): o.append(fest(platte(rund(w / 2 - 16, 116, 12, 4, (x, 262)), -1531, -1526, (0, 1.5), 'z'), GEL)) if q > 0 else None
            o.append(fest(lege(summe(kdreh([(22, 0), (22, 3), (19, 5), (0, 5)], 24), kasten((0, 0, 7), (13, 4, 3), 1.5)), (0, 0, 1), (x, 330, -1526)), STAHL))
    for i in range(3): w = 566; x = -w * 1. + w * i; y = float(deck(abs(x) * .7, -2470)); o.append(fest(auf(pfeifen((0, 0, 30), (w / 2 - 4, 262, 36) if False else (w / 2 - 4, 262, 36), 1, 'x', r=30, lod=lod), x, -2476), CREME, 40)); o += [fest(auf(kissen((0, y_, 34), (w / 2 - 4, 6, 37), 5, 0, COGNAC, lod), x, -2476), COGNAC, 40) for y_ in (-120, 120)] if lod == 0 else []
    return [q for q in o if q is not None]
# ---------------- Steuerstand -------------------------------------------------------------------------------------------------------
HAUBE = [(604, 640), (556, 700), (552, 850), (566, 905), (606, 942), (700, 962), (860, 964), (1060, 950), (1260, 926), (1400, 902), (1486, 868), (1500, 640)]
def haube(lod): # Armaturenträger: läuft seitlich und vorn ins Deck aus
    P = rundweg(np.array(HAUBE, float), [0, 14, 60, 40, 40, 60, 80, 80, 60, 40, 20, 0], 4 if lod == 0 else 1); R_ = []
    for u in np.linspace(-1, 1, 41 if lod == 0 else 9):
        x = u * 985; h = (1 - abs(u) ** 7) ** .5; f = np.array([(z, np.where(y > 700, 700 + (y - 700) * (.62 + .38 * h), y)) for z, y in P]); f[:, 0] = 1000 + (f[:, 0] - 1000) * np.where(f[:, 0] > 1000, .52 + .48 * (1 - abs(u) ** 2.4) ** .5, 1); R_.append(np.column_stack([np.full(len(f), x), f[:, 1], f[:, 0]]))
    return loft(np.array(R_), SCHW)
def tafelbild(c, n, hoch, w, h, m): B = W.richt(n, hoch); L = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]); return Netz((L @ B.T + np.asarray(c, float)) * .001, np.tile(norm(np.asarray(n, float)), (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), m, np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]))
def pult(lod):
    o = [fest(haube(lod), SCHW, 40)]; n = norm(np.array([0, .56, -.83])); hoch = np.array([0, .83, .56]); c = np.array([-400, 884, 548.]); h = lambda M, x=0, y=0, z=0: lege(schieb(M, (x, y, z)), n, c, hoch); f = 5 if lod == 0 else 2
    k = platte(rund(236, 118, 34, f), -120, 26, (0, 6) if lod == 0 else 0, 'z'); o.append(fest(h(k), SCHW, 40)) # Instrumententräger mit Blende
    if lod == 0:
        o.append(fest(h(ohne(platte(rund(240, 122, 38, 6), 14, 62, (0, 5), 'z'), platte(rund(226, 108, 28, 6), 0, 90, 0, 'z'), kasten((0, -118, 60), (300, 44, 60), 0))), SCHW, 40)); o.append(fest(h(platte(rund(222, 104, 24, 6), 20, 28, (0, 1), 'z')), Mt.piano))
        o.append(fest(h(ohne(platte(rund(124, 84, 12, 5), 24, 36, (0, 3), 'z'), platte(rund(110, 68, 5, 4), 30, 50, 0, 'z')), -84, 6), SCHW)); o.append(tafelbild(c + W.richt(n, hoch) @ np.array([-84, 6, 32.]), n, hoch, 218, 134, KSCHIRM))
        for y in (52, -44): # Rundinstrumente mit Skala und Zeiger
            K_ = lambda M: h(M, 104, y); o.append(fest(K_(kring([(38, 26), (46, 26), (46, 34), (42, 39), (38, 37)], 40)), STAHL)); o.append(fest(K_(zyl(24, 30, 39, 0, 40)), Mt.dark)); a = np.radians(np.linspace(-130, 130, 21)); o.append(fest(K_(summe(*[um(kasten((0, 31, 30.4), (.9 if i % 5 else 1.6, 3 if i % 5 else 5, .5), 0), 'z', -np.degrees(w)) for i, w in enumerate(a)])), GEL)); w = 74 if y > 0 else -38; o.append(fest(K_(summe(um(kasten((0, 14, 32.4), (1.1, 17, .5), .3), 'z', w), zyl(30, 34, 5, 1, 16))), Mt.sattel))
        for i in range(4): o.append(fest(h(um(kasten((0, 0, 32), (8, 13, 6), 2.5), 'x', 8 if i % 2 else -8), 170 + (i % 2) * 26, 34 - (i // 2) * 44), SCHW)); o.append(fest(h(kasten((170 + (i % 2) * 26, 56 - (i // 2) * 44, 28.4), (3, 1.4, .6), 0)), GRUENL if i == 0 else Mt.alu))
        o.append(fest(h(summe(kdreh([(13, 26), (13, 32), (10, 34)], 24), kasten((0, 0, 40), (2.4, 11, 8), 1)), 182, -78), STAHL)); W_ = W.richt(n, hoch); p = c + W_ @ np.array([182, -84, 44.]); o.append(schlauch(np.array([p + [6 * np.sin(t * 2.3), -t * 12 - 4, -8 + 6 * np.cos(t * 2.3)] for t in np.linspace(0, 12, 70)]), 2.2, Mt.sattel, 6)) # Zündschloss mit Notaus-Leine
        # Kompass auf der Haube
        q = np.array([-400, 962, 720.]); o.append(fest(summe(kdreh([(62, -14), (62, 6), (54, 16), (48, 18)], 32, 'y', q)), SCHW)); o.append(netz.kugel(q * .001 + [0, .016, 0], .044, Mt.piano, 24, 14)); o.append(fest(kring([(44, 14), (49, 14), (49, 20), (45, 22)], 32, 'y', q), STAHL))
        # Funkgerät mit Handapparat
        q = np.array([-104, 852, 548.]); o.append(fest(lege(summe(platte(rund(74, 32, 8, 4), -60, 12, (0, 3), 'z'), kdreh([(9, 10), (9, 24), (7, 26)], 20, 'z', (52, 8, 0))), n, q, hoch), SCHW)); o.append(tafelbild(q + n * 12.6 + [16, 4, 3], n, hoch, 62, 26, Mt.anzeige) if False else fest(lege(kasten((-8, 4, 12), (34, 14, .8), 0), n, q, hoch), Mt.piano)); r_ = q + [0, -74, -20]; o.append(fest(lege(summe(platte(rund(26, 44, 12, 4), 0, 30, 6, 'z'), kasten((28, 6, 14), (5, 18, 7), 2)), n, r_, hoch), SCHW)); o.append(schlauch(np.array([r_ + [-10 + t * 3 + 8 * np.sin(t * 5.), -48 - 46 * np.sin(t / 10 * np.pi) + 8 * np.cos(t * 5.), 6] for t in np.linspace(0, 10, 110)]), 2.6, Mt.rubber, 6))
        # Handschuhfach und Haltegriff links
        q = np.array([420, 852, 552.]); o.append(fest(lege(platte(rund(236, 84, 26, 6), -20, 6, (0, 2.5), 'z'), n, q, hoch), SCHW)); o.append(fest(lege(summe(kdreh([(17, 4), (17, 9), (14, 11)], 24, 'z', (0, -48, 0)), kasten((0, -48, 12), (10, 3, 3), 1)), n, q, hoch), STAHL)); o.append(wort('MÖWE', 26, q + W.richt(n, hoch) @ np.array([0, 2, 6.2]), n, hoch, dick=.7, m=Mt.alu)); o.append(rohrzug([(610, 926, 600), (616, 968, 560), (560, 990, 540), (280, 990, 540), (224, 968, 560), (230, 926, 600)], 12, STAHL, 14, 50))
        for x in (250, 340): o.append(fest(kring([(38, 958), (48, 958), (48, 966), (44, 969), (39, 966)], 32, 'y', (x, 0, 700)), STAHL)); o.append(fest(zyl(958, 964.5, 39, 0, 24, 'y', (x, 0, 700)), Mt.dark))
    # Lenksäule, Fahrhebel
    a = np.array([-400, 905, 330.]); o.append(fest(lege(summe(zyl(20, 260, 26, 0, 20 if lod == 0 else 6), kdreh([(58, 226), (52, 200), (30, 180)][::-1], 28 if lod == 0 else 8)), (0, -np.sin(.66), np.cos(.66)), a), SCHW))
    q = np.array([-770, 800, 420.]); o.append(fest(summe(platte(rundweg([(330, 700), (560, 700), (560, 846), (470, 858), (360, 812), (326, 770)], [4, 4, 20, 50, 40, 20], 4 if lod == 0 else 1), -824, -716, 8 if lod == 0 else 0)), SCHW)); o.append(fest(lege(zyl(0, 16, 40, 4 if lod == 0 else 0, 28 if lod == 0 else 8), (1, 0, 0), (-718, 800, 452)), STAHL)); o.append(rohrzug([(-706, 800, 452), (-698, 856, 470), (-706, 930, 498), (-716, 966, 512)], 10, STAHL, 12 if lod == 0 else 5, 16)); o.append(fest(lege(platte(rund(15, 38, 13, 5 if lod == 0 else 1), -20, 20, 6 if lod == 0 else 0, 'z'), (0, .5, -.86), (-718, 982, 518), (1, 0, 0)), SCHW))
    # Tür zur Vorpiek
    o.append(fest(ohne(platte(rund(150, 328, 14, 4 if lod == 0 else 1, (0, 440)), 636, 652, 0, 'z'), platte(rund(128, 304, 10, 4 if lod == 0 else 1, (0, 440)), 600, 700, 0, 'z')), Mt.alu)); o.append(fest(platte(rund(130, 306, 10, 4 if lod == 0 else 1, (0, 440)), 646, 654, 0, 'z'), Mt.piano))
    if lod == 0: o.append(fest(kasten((98, 440, 634), (7, 44, 8), 4), STAHL)); q = (930, 250, 700); o.append(fest(kdreh([(44, 130), (44, 330), (38, 352), (16, 362), (14, 384)], 28, 'y', (800, 0, 1090)), Mt.sattel)); o.append(fest(summe(kasten((800, 392, 1090), (14, 12, 22), 4), kasten((800, 410, 1080), (9, 4, 44), 3)), SCHW))
    return o
def scheibe_(lod): # Frontscheibe: gebogene Klarscheiben im Alurahmen, Mitteltür
    from scipy.interpolate import CubicSpline
    U = np.array([(1012, 340), (1004, 680), (930, 1010), (742, 1250), (430, 1392), (0, 1446)], float); H_ = np.array([(958, 1052, 236), (948, 1132, 520), (868, 1166, 800), (676, 1184, 1010), (390, 1192, 1130), (0, 1196, 1172)], float); B = np.array([(x, float(deck(x, z)) + (6 if x > 960 else 10), z) for x, z in U]); voll = lambda Q: np.vstack([Q, Q[-2::-1] * [-1, 1, 1]]); B, H_ = voll(B), voll(H_); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]); s /= s[-1]; n = 81 if lod == 0 else 17; t = np.linspace(0, 1, n); u, o_ = CubicSpline(s, B)(t), CubicSpline(s, H_)(t); o = []; k = 9 if lod == 0 else 2
    e = np.linspace(0, 1, k); V = u[:, None] * (1 - e[None, :, None]) + o_[:, None] * e[None, :, None]; a = norm(np.gradient(V, axis=0)); b = norm(V[:, -1:] - V[:, :1]); N = norm(np.cross(np.broadcast_to(b, V.shape), a)); N = np.where((N * [1, 0, 0]).sum(-1, keepdims=True) * V[..., :1] < 0, N, N); c = np.array([0, 1100, 300.]); N = np.where(((V - c) * N).sum(-1, keepdims=True) < 0, -N, N); I = np.arange(n * k).reshape(n, k); T = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); o.append(richtig(Netz(V.reshape(-1, 3) * .001, N.reshape(-1, 3), T, Mt.cover)))
    r = 4 if lod == 0 else 1; o.append(fest(kzug(u, rund(9, 13, 5, r), (0, 1, 0)), Mt.alu)); o.append(fest(kzug(o_, rund(9, 11, 6, r), (0, 1, 0)), Mt.alu))
    for q in (0, .19, .40, .60, .81, 1): i = int(round(q * (n - 1))); o.append(fest(kzug([u[i] - [0, 4, 0], o_[i]], rund(11 if .3 < q < .7 else 9, 8, 4, r), norm(a[i, 0])), Mt.alu))
    if lod == 0:
        o.append(fest(kzug(u - [0, 13, 0], rund(17, 5, 4, 3), (0, 1, 0)), Mt.rubber))
        for q in (.41, .59): i = int(round(q * (n - 1))); o += [fest(lege(zyl(-24, 24, 7, 1, 16), norm(o_[i] - u[i]), u[i] * (1 - f) + o_[i] * f + [0, 0, 10]), STAHL) for f in (.2, .8)]
        i = 6; o.append(rohrzug([o_[i] + [0, 4, 0], o_[i] + [20, 1300 - 1140, -40], o_[i] + [40, 900, -190]], 4.5, SCHW, 8, 20)); o.append(fest(lege(kdreh([(15, -6), (15, 14), (9, 40), (7, 70)], 20), (.05, 1, -.1), o_[i]), SCHW)) # Funkantenne
        for x, w in ((-560, 16), (560, -16)): # Scheibenwischer
            j = np.argmin(np.abs(u[:, 0] - x)); p = u[j] + N[j, 0] * 12; q = o_[j] * .8 + u[j] * .2 + N[j, 0] * 12; o.append(fest(lege(kdreh([(16, -8), (16, 6), (10, 14)], 20), N[j, 0], p), SCHW)); p2 = q + [np.sign(x) * -170, 0, 0]; i2 = np.argmin(np.abs(u[:, 0] - p2[0])); p2 = o_[i2] * .7 + u[i2] * .3 + N[i2, 0] * 12; o.append(schlauch(np.array([p, p2]), 4, SCHW, 8)); o.append(schlauch(weg([p2 * .5 + p * .5 + N[j, 0] * -5 + [0, -60, 0], p2 + N[i2, 0] * -5, p2 + (p2 - p) * .35 + [0, 20, 0] + N[i2, 0] * -7], 12), 5, Mt.rubber, 8))
    return o
def innen_(lod):
    C, CP = mulde(lod); o = [fest(platte(versatz(CP, 74), BODEN - 4, BODEN + 8, (0, 2.5) if lod == 0 else 0, 'y', TEAK), TEAK)]
    for s in (1, -1): # Polsterwulst auf dem Süllrand, Griffleisten, Lautsprecher
        zz = np.linspace(-1960, 520, 12 if lod == 0 else 4); P = np.array([(s * (CB(z) + 22), float(deck(CB(z) + 22, z)) + 10, z) for z in zz]); q = rund(50, 25, 23, 5 if lod == 0 else 1); o.append(fest(kzug(P, q, (0, 1, 0)), COGNAC, 40)); 
        if lod == 0: o.append(schlauch(P + [-s * 42, 14, 0], 3.2, CREME, 8)); o.append(rohrzug([(s * (CB(200) - 2), 640, 250), (s * (CB(180) - 46), 640, 190), (s * (CB(-300) - 46), 640, -300), (s * (CB(-700) - 46), 640, -790), (s * (CB(-800) - 2), 640, -850)], 11, STAHL, 12, 40))
        if lod == 0:
            for z in (430, -1330): q = lambda M: lege(M, (-s, 0, 0), (s * (CB(z) - 1), 430 if z > 0 else 560, z)); o.append(fest(q(kring([(66, 0), (84, 0), (84, 5), (78, 9), (66, 6)], 40)), GEL)); o.append(fest(q(kdreh([(66, -2), (60, 3), (20, 5), (18, 9), (0, 11)], 32)), SCHW))
            o.append(fest(kasten((s * (CB(-470) + 40), 352, -470), (30, 9, 700), 3), Mt.teppich if False else SCHW))
    if lod == 0: # Tau, aufgeschossen hinten rechts
        t = np.linspace(0, 7.6 * 2 * np.pi, 420); r = 62 + 74 * np.abs(((t / (2 * np.pi)) % 2.6) / 1.3 - 1); P = np.column_stack([-760 + r * np.cos(t), BODEN + 20 + 10 * np.floor(t / (2 * np.pi * 1.3)) + 3 * np.sin(t * 1.7), -1250 + r * np.sin(t)]); q = schlauch(P, 7.5, TAU, 8); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); i = np.argmin(((q.V[:, None, :] - P[None, ::4] * .001) ** 2).sum(-1), 1) * 4; q.G[:] = np.column_stack([(l[i] / 26 / 255) % 1.0, np.tile(np.arange(8) / 8, len(q.V) // 8 + 1)[:len(q.V)]]); o.append(q)
    for s in (1, -1): o += steuersitz(s, lod)
    return o + bank(lod) + pult(lod) + scheibe_(lod)
# ---------------- Außenborder und Lenkrad ------------------------------------------------------------------------------------------
def fluegelrad(R0, R1, n, steig, sehne, dick, m, c, s=1): # Schraube: n Blätter mit Steigung, Achse z
    o = []
    for i in range(n):
        R_ = []
        for u in np.linspace(0, 1, 14): r = R0 + (R1 - R0) * u; w = np.arctan(steig / (2 * np.pi * r)); L = sehne * (.62 + 1.1 * u - .9 * u ** 2 - .45 * u ** 6) * max(1 - u ** 14, .05); d = dick * (1 - .75 * u); q = np.array([(np.cos(a) * L / 2, np.sin(a) * d / 2 * (1 + .3 * np.cos(a))) for a in np.arange(16) / 16 * 2 * np.pi]); x = q[:, 0] * np.cos(w) - q[:, 1] * np.sin(w); z = q[:, 0] * np.sin(w) + q[:, 1] * np.cos(w); g = x / r + u * .35; R_.append(np.column_stack([r * np.sin(g), r * np.cos(g), z * s - 12 * u]))
        o.append(um(loft(np.array(R_), m), 'z', 360 / n * i))
    return schieb(summe(*o), c)
def motorteil(lod=0):
    o = []; k = 44 if lod == 0 else 12; F_ = lambda T, e: np.array([np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1]]) for y, hx, a, b in T for p in [oval(hx, a, b, e, k)]])
    T = np.array([(628, 138, -3925, -3446), (660, 172, -3962, -3422), (720, 192, -4002, -3404), (800, 204, -4030, -3392), (900, 210, -4048, -3384), (1010, 208, -4056, -3384), (1110, 198, -4052, -3394), (1190, 176, -4030, -3420), (1240, 144, -3990, -3462), (1268, 104, -3930, -3520), (1280, 50, -3850, -3600)], float); T = T if lod < 2 else T[[0, 3, 6, 8, 10]]
    y = np.linspace(628, 1280, 34) if lod == 0 else T[:, 0]; Q = tafel(T, y); q = loft(F_(np.column_stack([y, Q]), 3.1), Mt.piano); 
    if lod == 0:
        g = lambda y0, t: ohne(platte(rund(400, 500, 5, 2, (0, -3720)), y0, y0 + 5, 0, 'y'), loft(F_(np.column_stack([[y0 - 3, y0 + 8], tafel(T, np.array([y0 - 3., y0 + 8])) + [[-t, t, -t]] * 2]), 3.1))); q = ohne(q, g(792, 6)); 
        for s in (1, -1): # Seitenmulde mit Lufteinlass
            q = ohne(q, nische([(-3990, 1010), (-3800, 1096), (-3760, 1080), (-3900, 940), (-3985, 936)], 196, .0, -3900, 9, s) if False else platte(rundweg([(-4100, 1050), (-3880, 1120), (-3840, 1090), (-3920, 960), (-4100, 930)], [0, 26, 26, 26, 0], 5), *sorted((s * 188, s * 300)), 0, 'x', SCHW))
        o.append(fest(summe(*[kasten((s * 190, 962 + i * 27, -3960 + i * 8), (60, 4.5, 90), 1.5) for s in (1, -1) for i in range(5)]) ^ loft(F_(np.column_stack([y, Q + [[-5, 5, -5]]]), 3.1)), SCHW))
    o.append(fest(q, Mt.piano, 38))
    if lod < 2:
        for s in (1, -1): o.append(aufkleben(q, 'BASALTO', 62, (-3640, 1010), s, GEL, 'breit', 0, .8, 900.)); o.append(aufkleben(q, '250', 96, (-3640, 868), s, Mt.paint2, 'kursiv', 0, .8, 900.))
    if lod == 0: r = lambda y0, y1, d: loft(F_(np.column_stack([[y0, y1], tafel(T, np.array([y0, y1], float)) + [[d, -d, d]] * 2]), 3.1)); o.append(fest(ohne(r(740, 752, 1.6), r(735, 757, -4)), Mt.paint2))
    S_ = [(640, 118, -3870, -3462), (520, 98, -3830, -3474), (400, 80, -3806, -3486), (240, 66, -3790, -3498), (80, 56, -3780, -3506), (-120, 46, -3772, -3512), (-300, 36, -3768, -3518)]; o.append(fest(loft(F_(S_[::-1], 2.6)), SCHWARZ)); S_ = [(-340, 34, -3764, -3520), (-440, 24, -3752, -3526), (-540, 20, -3744, -3530), (-590, 20, -3740, -3534)]; o.append(fest(loft(F_(S_[::-1], 2.2)), SCHWARZ))
    P = [(-60, -3500), (-128, -3600), (-150, -3760), (-138, -3960), (-60, -4020)]; P = ccw(rundweg(np.array(P + [(-x, z) for x, z in P[::-1]]), 40, 4 if lod == 0 else 1)); o.append(fest(platte(P, -324, -313, 3 if lod == 0 else 0, 'y'), SCHWARZ)); o.append(fest(platte(rundweg([(-3990, -324), (-3900, -324), (-3910, -392), (-3984, -400)], 10, 3), -5, 5, 2 if lod == 0 else 0), GUSS))
    o.append(fest(kdreh([(6, 3462), (30, 3482), (48, 3516), (58, 3570), (62, 3640), (62, 3740), (56, 3812), (52, 3830)], 32 if lod == 0 else 10, 'z', (0, -566, 0)).transform([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0]]) if False else schieb(kdreh([(52, -3830), (56, -3812), (62, -3740), (62, -3640), (58, -3570), (48, -3516), (30, -3482), (6, -3462)], 32 if lod == 0 else 10, 'z'), (0, -566, 0)), SCHWARZ)); o.append(fest(platte(rundweg([(-3560, -600), (-3790, -600), (-3800, -720), (-3770, -796), (-3730, -800), (-3640, -700)], [0, 0, 20, 20, 20, 40], 4 if lod == 0 else 1), -7, 7, 4 if lod == 0 else 0), SCHWARZ))
    if lod < 2: o.append(fest(schieb(kdreh([(30, -3962), (44, -3952), (50, -3900), (52, -3834)], 32 if lod == 0 else 10, 'z'), (0, -566, 0)), GUSS)); o.append(fest(fluegelrad(46, 186, 3, 480, 150, 10, STAHL, (0, -566, -3894)), STAHL, 60) if lod == 0 else fest(schieb(summe(*[um(kasten((0, 116, 0), (52, 70, 5), 0), 'z', 120 * i) for i in range(3)]), (0, -566, -3894)), STAHL))
    # Aufhängung
    if lod < 2:
        for s in (1, -1): o.append(fest(platte(rundweg([(-3340, 322), (-3340, 372), (-3470, 416), (-3560, 372), (-3570, 250), (-3520, 40), (-3450, -70), (-3406, -70), (-3406, 322)], [6, 14, 40, 40, 60, 60, 30, 6, 6], 4 if lod == 0 else 1), *sorted((s * 104, s * 124)), 3 if lod == 0 else 0), SCHWARZ))
        if lod == 0:
            o.append(fest(zyl(-150, 150, 17, 2, 20, 'x', (0, 372, -3486)), STAHL)); o.append(fest(zyl(-104, 104, 34, 4, 28, 'x', (0, 372, -3486)), SCHWARZ)); o.append(fest(zyl(-230, 230, 22, 3, 24, 'x', (0, 452, -3452)), SCHWARZ)); o.append(fest(zyl(-300, 300, 10, 2, 20, 'x', (0, 452, -3452)), STAHL)); o.append(schlauch(np.array([(296, 452, -3452), (296, 470, -3478), (60, 480, -3530)]), 11, STAHL, 12))
            for s in (1, -1): o.append(schlauch(np.array([(s * 62, -20, -3436), (s * 62, 150, -3500)]), 24, SCHWARZ, 20)); o.append(schlauch(np.array([(s * 62, 140, -3496), (s * 62, 240, -3534)]), 12, STAHL, 16)); o += bolz([(s * 126, 260, -3440), (s * 126, 100, -3440), (s * 126, 20, -3440)], (s, 0, 0), 9, inbus)
    return eins(o)
def lenkradteil(lod=0): # Achse z, Fahrerseite -z
    R_, r = 176, 14.5; n = 72 if lod == 0 else 18; q = kreis(1, 14 if lod == 0 else 6); o = [fest(kring(np.column_stack([R_ + q[:, 0] * r, q[:, 1] * r * 1.08]), n), SCHW)]
    for w in (90, 210, 330): o.append(fest(um(loft(np.array([np.column_stack([np.full(12 if lod == 0 else 4, x), p[:, 0], p[:, 1] + z]) for x, b, d, z in ((34, 21, 3, 34), (70, 17, 2.6, 28), (110, 14, 2.4, 13), (150, 13, 2.4, 3), (168, 14, 2.4, 0)) for p in [rund(b, d, min(b, d) * .8, 2 if lod == 0 else 0) if lod == 0 else eck(b, d, 0)]])), 'z', w), STAHL, 40))
    o.append(fest(lege(kdreh([(46, -36), (46, -22), (40, -10), (0, -6)] if lod == 0 else [(46, -36), (44, -8)], 40 if lod == 0 else 10), (0, 0, -1), (0, 0, 0)), SCHW))
    if lod == 0: o.append(fest(lege(kring([(36, -9), (41, -11), (41, -7), (36, -6)], 40), (0, 0, -1)), STAHL)); f = lambda P: platte(np.array(P, float), 0, 1.6, .4, 'z'); o.append(fest(lege(summe(*[f(rundweg([(0, -7), (s * 9, 1), (s * 20, 5), (s * 30, 1), (s * 19, 10), (s * 8, 7), (0, 1)][::-s], [1, 6, 8, .4, 8, 6, 1], 4)) for s in (1, -1)]), (0, 0, -1), (0, 0, 8 if False else 7), (0, 1, 0)), STAHL))
    return eins(o)
def rumpfteil(lod=0): o, H = boot(lod); return eins(o + aussen_(lod, H) + hecks(lod, H))
def cockpit(lod=0): return eins(innen_(lod))
def moewe(lod): return {'': rumpfteil(lod), '.i': cockpit(lod), '.m': motorteil(lod), '.l': lenkradteil(lod)} # fest, Cockpit, Außenborder (schwenkt um x = 0, z = -3480), Lenkrad (Achse z)
