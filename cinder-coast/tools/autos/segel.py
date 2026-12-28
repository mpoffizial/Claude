# Sturmschwalbe: Segelyacht, 10,6 m, am Liegeplatz mit gerefften Segeln. Eigener Entwurf; Maße in mm (x links, y oben, z nach vorn, Wasserlinie y = 0).
from moewe import *
from segler import beschriften, punkt
TUCH2, TUCHW, PIANO, ALU, SEIL = 67, 68, 25, 30, 69 # Tuch in der zweiten Bootsfarbe, helles Tuch, Rauchglas, Aluminium, Stahlseil (bleibt auch weit weg mindestens einen Bildpunkt breit)
#        z     Kiel  unten  Deck  Kante
LI = np.array([(-5300, 30, 1130, 1370, 1030), (-4700, -95, 1290, 1490, 1026), (-3600, -270, 1450, 1630, 1032), (-2200, -410, 1550, 1725, 1052), (-600, -475, 1560, 1745, 1084), (1000, -460, 1370, 1660, 1130), (2400, -385, 1020, 1430, 1182), (3500, -265, 640, 1090, 1236), (4400, -95, 300, 690, 1290), (4950, 110, 110, 370, 1328), (5200, 420, 34, 170, 1346), (5300, 900, 6, 70, 1354)], float)
li = lambda z: tafel(LI, np.clip(z, -5300, 5300))
def dk(x, z): l = li(z); g = np.maximum(l[..., 2] - 14, 8); return l[..., 3] + 16 + .043 * l[..., 2] * (1 - np.clip(np.abs(x) / g, 0, 1) ** 2) # Deckshöhe
def halb(z, n=300): # halber Spant ohne Deck: dichte Linie vom Kiel zur Deckskante
    k, bu, bd, s = li(z); yt = max(150., k + 40); a = np.linspace(0, np.pi / 2, n); p = 2.3; U = np.column_stack([bu * np.sin(a) ** (2 / p), k + (yt - k) * (1 - np.cos(a) ** (2 / p))]); t = np.linspace(0, 1, n)[1:, None]
    A, B, C = np.array([bu, yt]), np.array([bu + .10 * (bd - bu), yt + .46 * (s - yt)]), np.array([bd, s]); return np.vstack([U, (1 - t) ** 2 * A + 2 * t * (1 - t) * B + t * t * C])
def spant(z, fein):
    D = halb(z); le = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]); le /= le[-1]; ty = lambda y: float(np.interp(y, D[:, 1], le)); s = D[-1, 1]; T = [ty(v) for v in (52, 112, 126, 142, s - 176, s - 150)]
    for i in range(6): T[i] = max(T[i], (T[i - 1] if i else 0) + .004)
    T = [min(t, 1 - .004 * (6 - i)) for i, t in enumerate(T)]; L, M = [0.], []
    for a, b, n, m in ((0, T[0], 10 if fein else 4, Mt.trim), (T[0], T[1], 1, Mt.paint2), (T[1], T[2], 1, Mt.paint), (T[2], T[3], 1, Mt.paint2), (T[3], T[4], 9 if fein else 3, Mt.paint), (T[4], T[5], 1, Mt.paint2), (T[5], 1, 2 if fein else 1, Mt.paint)): L += list(a + (b - a) * np.linspace(0, 1, n + 1)[1:]); M += [m] * n
    P = [(float(np.interp(t, le, D[:, 0])), float(np.interp(t, le, D[:, 1]))) for t in L]; bd, s = P[-1]; g = max(bd - 14, 8); P += [(bd - (bd - g) * .25, s + 11), (g, s + 16)]; M += [GEL] * 2
    for u in np.linspace(0, 1, 9 if fein else 3)[1:]: x = g * (1 - u); P.append((x, float(dk(x, z)))); M.append(GEL)
    return np.array(P, float), M
def rumpf(lod):
    a, b = (26, 24) if lod == 0 else (7, 8) if lod == 1 else (5, 5); Z = np.unique(np.concatenate([np.linspace(-5300, 1800, a), np.linspace(1800, 5000, b), np.linspace(5000, 5300, 8 if lod == 0 else 3)])); R_, MM = [], None
    for z in Z: P, M = spant(z, lod == 0); Q = np.vstack([P, P[1:-1][::-1] * [-1, 1]]); w = np.clip((-4600 - z) / 700, 0, 1) ** 2; v = np.clip((z - 4700) / 600, 0, 1) ** 2; R_.append(np.column_stack([Q, z + w * (Q[:, 1] - 1000) * .16 + v * (Q[:, 1] - 1350) * .05])); MM = M
    n = len(MM); return loft(np.array(R_), GEL, True, mat=lambda i, j: MM[j] if j < n else MM[2 * n - 1 - j])
# ---------------- Aufbau ------------------------------------------------------------------------------------------------------------
KA = np.array([(-1290, 932, 432), (-500, 946, 442), (400, 915, 428), (1300, 806, 372), (2100, 648, 268), (2700, 482, 150), (3050, 350, 44)], float)
ka = lambda z: tafel(KA, np.clip(z, -1290, 3050))
def dach(x, z): q = ka(z); w, h = q[..., 0], q[..., 1]; t = w - .30 * h; return li(z)[..., 3] + 16 + h + 42 * (1 - np.clip(np.abs(x) / np.maximum(t, 1), 0, 1) ** 2)
def kajuete(lod, auf=0., m=GEL): # flaches Kajütdach, nach vorn ins Deck laufend
    Z = np.linspace(-1290 - auf, 3050, 26 if lod == 0 else 8); R_ = []; n = 6 if lod == 0 else 2
    for z in Z:
        w, h = ka(z); s = float(li(z)[3]) + 16; t = w - .30 * h; r = max(min(.34 * h, 120.), 8.); k = 8 if lod == 0 else 2; x = np.linspace(t - r * .9, 0, k); O = [(w + auf + 24, s - 90), (w + auf, s + 6), (w + auf - .30 * (h - r) * .98, s + h - r + auf * .3)]; a = np.linspace(.2, 1.32, n); O += [(t - r * .9 + (r + auf) * np.cos(q) * .95, s + h - r + (r + auf) * np.sin(q)) for q in a]; O += [(q, float(s + h + auf + 42 * (1 - min(q / t, 1) ** 2))) for q in x[1:]]
        O = np.array(O); Q = np.vstack([O, O[:-1][::-1] * [-1, 1]]); R_.append(np.column_stack([Q, np.full(len(Q), z)]))
    return loft(np.array(R_), m, True)
def seitenfenster(lod): # drei geschwungene Scheiben je Seite: Umriss in (z, y)
    y = lambda z, t: float(li(z)[3]) + 16 + 96 + (ka(z)[1] - 168) * t; o = []
    for a, b in ((-1010, -120), (-50, 830), (900, 1730)): zz = np.linspace(a, b, 7 if lod == 0 else 3); P = [(z, y(z, 0)) for z in zz] + [(z - 46, y(z - 46, 1)) for z in zz[::-1]]; o.append(platte(ccw(rundweg(np.array(P), [34] + [0] * (len(zz) - 2) + [34] * 2 + [0] * (len(zz) - 2) + [34], 5 if lod == 0 else 1)), -1500, 1500, 0, 'x'))
    return summe(*o)
BO, SI, SE, VO, HI = 612., 912., 1300., -1290., -3120. # Boden, Sitz, Süll, Vorder- und Hinterkante der Bänke
def plicht(lod): # Ausschnitt des Cockpits
    n = 5 if lod == 0 else 1; r = lambda x0, x1, z0, z1, q: rundweg(np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float), q, n); g = GEL
    return [platte(r(-340, 340, HI - 10, VO, 55), BO, 1900, (0, 0), 'y', g), platte(r(-880, 880, HI - 10, VO, 60), SI, 1900, (0, 0), 'y', g), platte(r(-1080, 1080, -4960, HI, 70), BO, 1900, (0, 0), 'y', g), platte(r(-410, 410, -5500, -4900, 0), BO, 1900, (0, 0), 'y', g)]
def suell(lod): # Süllrand um das Cockpit, nach hinten abfallend, in den Aufbau übergehend
    o = []
    for s in (1, -1):
        P = np.array([(850, -1180), (1150, -1180), (1196, -2200), (1236, -3300), (1206, -4500), (1150, -5010), (1050, -5010), (1070, -3180), (850, -3180)], float) * [s, 1]; P = ccw(rundweg(P, [0, 0, 300, 400, 300, 60, 30, 40, 60], 6 if lod == 0 else 1)); M = platte(P, 900, SE, (0, 26 if lod == 0 else 14), 'y', GEL)
        o.append((M.refine_to_length(130) if lod == 0 else M).warp_batch(lambda V: np.column_stack([V[:, 0], np.where(V[:, 1] > 1000, V[:, 1] - 70 * sst(-2600, -4900, V[:, 2]) + 60 * sst(-2000, -1300, V[:, 2]), V[:, 1]), V[:, 2]])))
    return o
def helmsitze(lod): return [kasten((s * 745, 780, -4790), (335, 170, 172), 26 if lod == 0 else 0, GEL, 'y') for s in (1, -1)]
def koerper_(lod):
    H = rumpf(lod); K = kajuete(lod); C = plicht(lod); ab = []
    if lod == 0: K = summe(K, kajuete(0, 2.2, PIANO) ^ seitenfenster(0)); ab = [fuge(np.array([(-300, 3920), (300, 3920), (150, 4620), (-150, 4620)]), 70), *[fuge(np.array([(s * 430, -3080), (s * 850, -3080), (s * 850, -1900), (s * 430, -1900)][::s]), 40, lambda x, z: np.full_like(x, SI)) for s in (1, -1)]]
    elif lod == 1: K = summe(K, kajuete(1, 5, PIANO) ^ seitenfenster(1))
    M = ohne(summe(H, K, *(suell(lod) if lod < 2 else [])), *C, *ab); return summe(M, *helmsitze(lod)) if lod < 2 else M, H
def fuge(P, r, boden=None, b=5, t=6): # Deckelfuge, folgt dem Deck
    f = boden or dk; P = ccw(rundweg(P, r, 6)); q = ohne(platte(P, -t, 40, 0, 'y'), platte(versatz(P, b), -t - 5, 45, 0, 'y')).refine_to_length(110); return q.warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1] + f(V[:, 0], V[:, 2]), V[:, 2]]))
def decklage(x, z, f=dk): e = 4.; q = np.array([f(x - e, z) - f(x + e, z), 2 * e, f(x, z - e) - f(x, z + e)], float); return q / np.linalg.norm(q)
def drauf(M, x, z, dreh=0, h=0, f=dk): n = decklage(x, z, f); w = np.radians(dreh); return lege(M, n, np.array([x, float(f(x, z)), z]) + n * h, (np.sin(w), 0, np.cos(w)))
def belag(P, f, m=TEAK, d=8, fein=140): M = platte(P, 0, d + 3, (0, 2), 'y', m).refine_to_length(fein); return M.warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1] - 3 + f(V[:, 0], V[:, 2]), V[:, 2]]))
eben = lambda h: (lambda x, z: np.full_like(np.asarray(x, float), h))
def winsch(r=62, h=150, lod=0): # Winsch: Sockel, taillierte Trommel, Kranz mit Leinenführung
    if lod: return kdreh([(r * 1.2, 0), (r * .9, h * .4), (r * 1.1, h)], 8, m=STAHL)
    return summe(kdreh([(r * 1.32, -5), (r * 1.32, 14), (r * 1.18, 20)], 28, m=ALU), kdreh([(r * 1.12, 18), (r * 1.02, 30), (r * .82, 46), (r * .80, h * .62), (r * .98, h * .78), (r * 1.10, h * .80), (r * 1.10, h * .86), (r * 1.0, h * .88), (r * 1.12, h * .92), (r * 1.12, h * .98), (r * .9, h)], 32, m=STAHL), kdreh([(r * .5, h - 2), (r * .5, h + 6), (r * .3, h + 7)], 20, m=SCHW), *[um(kasten((0, r * .80, h * .5), (3, 5, h * .24), 1, ALU), 'z', i * 30) for i in range(12)])
def luk(b, l, lod=0): # Decksluk: gerundeter Alurahmen mit Rauchglas
    if lod: return platte(eck(b, l, b * .2), -8, 26, 6, 'z', PIANO)
    R_ = rund(b, l, 58, 6); return summe(ohne(platte(R_, -10, 24, (0, 6), 'z', ALU), platte(versatz(R_, 26), 12, 60, 0, 'z')), platte(versatz(R_, 26.5), -4, 21, (0, 3), 'z', PIANO), *[kasten((s * b * .55, -l - 6, 14), (22, 10, 9), 3, ALU) for s in (1, -1)], *[kasten((s * b * .5, l - 50, 25), (11, 20, 6), 2, SCHW) for s in (1, -1)])
RG = lambda z: float(li(z)[2]) - 52 # Reling: Abstand von der Mitte
def reling(lod): # Bug- und Heckkorb, Stützen, Durchzüge
    o = []; r = 12.5 if lod == 0 else 17 if lod == 1 else 30; n, k = (12, 34) if lod == 0 else (4, 9) if lod == 1 else (3, 5); f = lambda x, z, h: (x, float(dk(x, z)) + h, z); Hh, Hm = 640, 330
    for s in (1, -1):
        o.append(rohrzug([f(s * RG(3560), 3560, 0), f(s * RG(3570), 3575, Hh - 60), f(s * RG(3700), 3700, Hh), f(s * RG(4400), 4400, Hh + 30), f(s * (RG(4950) + 30), 4960, Hh + 62), f(s * 190, 5230, Hh + 66), f(s * 176, 5290, Hh - 20), f(s * 120, 5150, 0)], r, STAHL, n, k)); o.append(rohrzug([f(s * RG(4450), 4450, 0), f(s * RG(4450), 4450, Hh + 32)], r, STAHL, n, 2, False))
        o.append(rohrzug([f(s * RG(3570), 3572, Hm), f(s * RG(4450), 4450, Hm + 10), f(s * 214, 5215, Hm + 60)], r * .8, STAHL, n, 10)) if lod < 2 else None
        HK = [f(s * RG(-3900), -3900, 0), f(s * RG(-3910), -3915, Hh - 60), f(s * RG(-4050), -4050, Hh), f(s * RG(-4800), -4800, Hh), f(s * (RG(-5100) - 40), -5080, Hh), f(s * 960, -5190, Hh), f(s * 470, -5200, Hh), f(s * 440, -5200, Hh - 60), f(s * 440, -5190, 0)]; o.append(rohrzug(HK, r, STAHL, n, k)); o += [rohrzug([f(s * RG(-4700), -4700, 0), f(s * RG(-4700), -4700, Hh)], r, STAHL, n, 2, False)]
        if lod < 2: o.append(rohrzug([f(s * RG(-3910), -3912, Hm), f(s * RG(-4800), -4800, Hm), f(s * (RG(-5100) - 40), -5080, Hm), f(s * 960, -5190, Hm), f(s * 445, -5200, Hm)], r * .8, STAHL, n, 16))
        ST = (2350, 1050, -350, -1750, -2900); w = 3.2 if lod == 0 else 6 if lod == 1 else 0
        for z in ST: o.append(rohrzug([f(s * RG(z), z, 0), f(s * RG(z), z, Hh - 20)], 12 if lod == 0 else r, STAHL, 10 if lod == 0 else 4, 2, False)); o += [fest(drauf(kdreh([(30, -4), (30, 5), (17, 12), (16, 60)], 18), s * RG(z), z), ALU)] if lod == 0 else []
        for h in ((Hh - 26, Hm - 10) if w else ()): Z = [3575, *ST, -3912]; o.append(rohrzug([p for a, b in zip(Z[:-1], Z[1:]) for p in (f(s * RG(a), a, h), f(s * RG((a + b) / 2), (a + b) / 2, h - 7))] + [f(s * RG(-3912), -3912, h)], w, SEIL, 6 if lod == 0 else 3, 2, False))
        if lod < 2: # Positionslichter am Bugkorb, Fußreling
            p = f(s * 200, 5190, Hh + 92); o.append(fest(schieb(kdreh([(26, -26), (30, -18), (30, 18), (26, 26)], 16 if lod == 0 else 8, m=GRUENL if s < 0 else ROTL).rotate([-90, 0, 0]), p), STAHL)); Z = np.concatenate([np.linspace(-5150, 1800, 22 if lod == 0 else 6), np.linspace(1800, 5060, 26 if lod == 0 else 7)[1:]]); x = np.array([float(li(z)[2]) for z in Z]) - 26
            o.append(fest(loft(np.array([[(s * (a - 5), dk(a - 5, z) - 4, z), (s * (a + 5), dk(a + 5, z) - 4, z), (s * (a + 4), dk(a, z) + 34, z), (s * (a - 7), dk(a, z) + 34, z)][::s] for a, z in zip(x, Z)]), ALU, False), ALU))
    if lod == 0: o.append(rohrzug([f(470 * 1, -5200, 560), (0, 1560, -5215), f(-470, -5200, 560)], 3.2, SEIL, 6, 9)) # Durchzug über dem Heckdurchgang
    return o
def deckszeug(lod, H): # Beschläge, Luken, Belag, Steuerstand
    o = []; d2 = lambda x, z: dach(x, z); l1 = 0 if lod == 0 else 1
    if lod == 0:
        o += [fest(belag(ccw(np.array([(s * (float(li(z)[2]) - 96), z) for z in np.linspace(-4900, 3350, 20)] + [(s * max(float(ka(z)[0]) + 60, 0) if z > -1290 else s * 1275, z) for z in np.linspace(3350, -4900, 20)], float)), dk, NOPPEN, 3, 220), NOPPEN) for s in (1, -1)]
        o.append(fest(belag(ccw(np.array([(s_ * (float(li(z)[2]) - 96), z) for s_, zz in ((1, np.linspace(3500, 4980, 9)), (-1, np.linspace(4980, 3500, 9))) for z in zz], float)), lambda x, z: dk(x, z) + 0, NOPPEN, 3, 200), NOPPEN))
        for s in (1, -1): o.append(fest(belag(ccw(rundweg(np.array([(s * 352, HI + 6), (s * 866, HI + 6), (s * 866, VO - 14), (s * 352, VO - 14)]), 46, 5)), eben(SI)), TEAK)); o.append(fest(belag(ccw(rundweg(np.array([(s * 430, -4940), (s * 1060, -4940), (s * 1060, -4636), (s * 430, -4636)]), 26, 4)), eben(950)), TEAK))
        o.append(fest(belag(ccw(np.array([(-328, HI), (328, HI), (328, VO - 12), (-328, VO - 12)])), eben(BO)), TEAK)); o.append(fest(belag(ccw(np.array([(-1066, -4600), (1066, -4600), (1066, HI - 12), (-1066, HI - 12)])), eben(BO)), TEAK)); o.append(fest(belag(ccw(np.array([(-398, -5290), (398, -5290), (398, -4600), (-398, -4600)])), eben(BO)), TEAK))
        # Dach: Noppenfelder zwischen den Luken
        o += [fest(belag(ccw(np.array([(s * (ka(z)[0] - .3 * ka(z)[1] - 90), z) for z in np.linspace(-1000, 2500, 9)] + [(s * 330, 2500), (s * 330, -1000)], float)), d2, NOPPEN, 3, 260), NOPPEN) for s in (1, -1)]
    # Niedergang: Steckschott, Schiebeluk, Garage
    y1 = float(dach(0, VO)); o.append(fest(platte(rundweg(np.array([(-300, SI - 40), (300, SI - 40), (330, y1 + 16), (-330, y1 + 16)]), [20, 20, 30, 30], 4 if lod == 0 else 1), VO - 16, VO + 8, (3, 0), 'z', PIANO), PIANO)); o.append(fest(kasten((0, y1 + 14, -880), (352, 22, 420), 8 if lod == 0 else 0, PIANO, 'y'), PIANO))
    if lod < 2: o.append(fest(kasten((0, float(dach(0, -120)) + 14, -130), (400, 34, 360), 16 if lod == 0 else 0, GEL, 'y'), GEL)); o += [fest(kasten((s * 372, y1 + 8, -870), (18, 20, 430), 5 if lod == 0 else 0, ALU, 'y'), ALU) for s in (1, -1)]
    o += [fest(drauf(luk(255, 255, l1), 0, 1980, f=d2), ALU), fest(drauf(luk(270, 270, l1), 0, 3480), ALU)] + ([fest(drauf(luk(130, 200, 0), s * 330, 560, f=d2), ALU) for s in (1, -1)] if lod == 0 else [])
    for s in (1, -1): # Winschen, Klemmen, Handläufe
        o.append(fest(schieb(winsch(66, 158, l1).rotate([-90, 0, 0]), (s * 1148, 1262, -2980)), STAHL)); o.append(fest(drauf(winsch(50, 128, l1), s * 520, -1090, f=d2), STAHL))
        if lod: continue
        for i in range(4): o.append(fest(drauf(summe(platte(eck(16, 62, 5), -4, 40, (0, 7), 'z', SCHW), um(schieb(kasten((0, 0, 0), (12, 46, 6), 3, ALU), (0, -10, 48)), 'x', -9)), s * (440 + i * 36), -840, f=d2), SCHW))
        P = [(s * 700, z) for z in np.linspace(-700, 1300, 6)]; q = lambda z: float(ka(z)[0] - .3 * ka(z)[1] - 74); pt = lambda z, h: (s * q(z), float(dach(q(z), z)) + h, z); o.append(rohrzug([pt(-760, -4), pt(-720, 58), pt(-200, 62), pt(500, 62), pt(1150, 60), pt(1190, -4)], 11, STAHL, 10, 40)); o += [rohrzug([pt(z, -4), pt(z, 60)], 9, STAHL, 8, 2, False) for z in (-120, 520)]
        o.append(rohrzug([(s * 1236, 1112, -1500), (s * 1290, float(dk(1290, -400)) + 26, -400), (s * 1180, float(dk(1180, 1200)) + 26, 1200)], 9, ALU, 6, 14))
        for z, w in ((4180, 22), (-4980, -10), (-500, 0)): x = float(li(z)[2]) - 74; o.append(fest(drauf(klampe(120), s * x, z, s * -w), STAHL))
    if lod < 2:
        # Steuersäulen mit Rad, Plotter und Kompass
        for s in (1, -1):
            c = np.array([s * 690, 0, -3560.]); S_ = [(BO - 4, 92, 120, 0), (BO + 60, 74, 100, 4), (1100, 58, 82, 60), (1290, 66, 92, 84), (1336, 70, 78, 92)]; o.append(fest(loft(np.array([np.column_stack([rund(a, b, 34, 5 if lod == 0 else 1)[:, 0] + c[0], np.full(24 if lod == 0 else 8, y), rund(a, b, 34, 5 if lod == 0 else 1)[:, 1] + c[2] + z]) for y, a, b, z in S_]), GEL, True), GEL))
            o.append(rad((c[0], 1262, -3700), lod)); o.append(tafelbild((c[0], 1392, -3530), (0, .55, -.84), (0, .84, .55), .22, .14, SCHW) if 0 else fest(lege(kasten((0, 0, 0), (118, 80, 22), 10 if lod == 0 else 0, SCHW), (0, .5, -.86), (c[0], 1392, -3476)), SCHW))
            if lod == 0: o.append(fest(lege(kasten((0, 0, 23), (100, 62, 1.5), 0, PIANO), (0, .5, -.86), (c[0], 1392, -3476)), PIANO)); o.append(fest(schieb(kdreh([(44, 0), (44, 14), (36, 30), (18, 40)], 24, m=SCHW).rotate([-90, 0, 0]), (c[0], 1336, -3440)), SCHW)); o.append(rohrzug([(c[0] - 130, 1330, -3380), (c[0] - 130, 1440, -3370), (c[0] + 130, 1440, -3370), (c[0] + 130, 1330, -3380)], 11, STAHL, 10, 30))
        # Cockpittisch mit Klappflügeln
        o.append(fest(kasten((0, 930, -2350), (74, 320, 470), 14 if lod == 0 else 0, GEL, 'y'), GEL)); o.append(fest(kasten((0, 1262, -2350), (92, 12, 520), 4 if lod == 0 else 0, TEAK, 'y'), TEAK)); o += [fest(kasten((s * 106, 1080, -2350), (10, 186, 520), 4 if lod == 0 else 0, TEAK, 'y'), TEAK) for s in (1, -1)]
        # Bugbeschlag, Anker, Ankerwinde, Badeleiter
        y = float(li(5300)[3]) + 18; o += [fest(kasten((s * 46, y + 14, 5330), (5, 42, 210), 4 if lod == 0 else 0, STAHL, 'x'), STAHL) for s in (1, -1)]; o.append(fest(anker(lod), STAHL)); o.append(fest(drauf(summe(platte(rund(90, 130, 40, 5), -6, 26, (0, 6), 'z', STAHL), schieb(zyl(-70, 70, 58, 14, 24 if lod == 0 else 8, 'x', m=STAHL), (0, 20, 78))), 0, 4720), STAHL))
        o += [fest(platte(rund(150 if s else 420, 20, 6, 2), -5316, -5290, 2, 'z', ALU), ALU) for s in ()]; o.append(rohrzug([(-150, 560, -5330), (-150, 120, -5400), (-140, 60, -5405), (140, 60, -5405), (150, 120, -5400), (150, 560, -5330)], 12, STAHL, 8 if lod == 0 else 4, 24 if lod == 0 else 8)); o += [fest(kasten((0, 150 + i * 150, -5396 + i * 24), (146, 9, 22), 3 if lod == 0 else 0, TEAK, 'y'), TEAK) for i in range(3)]
        # Rettungskragen am Heckkorb, Heckflaggenstock
        a = np.linspace(-2.55, 2.55, 22 if lod == 0 else 9); c = np.array([1060, 1390, -5205.]); o.append(schlauch(np.column_stack([c[0] + 170 * np.sin(a), c[1] - 190 * np.cos(a) * -1, np.full(len(a), c[2] - 60)]), 58, 59, 12 if lod == 0 else 5)); o.append(rohrzug([(-1080, 1080, -5190), (-1130, 2250, -5420)], 11, TEAK, 8 if lod == 0 else 4, 2, False))
    return o
def rad(c, lod): # Steuerrad: Reif mit Leder, fünf Speichen, Nabe
    a = np.linspace(0, 2 * np.pi, 49 if lod == 0 else 13); q = kring if 0 else None; R_ = 405; t = np.array([(R_ * np.cos(w), R_ * np.sin(w), 0) for w in a[:-1]]); k = 10 if lod == 0 else 4; b = np.linspace(0, 2 * np.pi, k + 1)[:-1]; r = 14 if lod == 0 else 18
    V = np.array([[((R_ + r * np.cos(u)) * np.cos(w), (R_ + r * np.cos(u)) * np.sin(w), r * np.sin(u)) for u in b] for w in a[:-1]]); n = len(V); I = lambda i, j: (i % n) * k + j % k; T = np.array([t_ for i in range(n) for j in range(k) for t_ in ((I(i, j), I(i + 1, j), I(i + 1, j + 1)), (I(i, j), I(i + 1, j + 1), I(i, j + 1)))]); N = np.array([[(np.cos(u) * np.cos(w), np.cos(u) * np.sin(w), np.sin(u)) for u in b] for w in a[:-1]]).reshape(-1, 3)
    Q = Netz(V.reshape(-1, 3) * .001, N, T, Mt.leder); L = [Q, fest(zyl(-20, 24, 40, 6, 20 if lod == 0 else 8, m=STAHL), STAHL)]
    for i in range(5): w = 2 * np.pi * (i / 5 + .05); L.append(schlauch(np.array([(30 * np.cos(w), 30 * np.sin(w), 10), (200 * np.cos(w), 200 * np.sin(w), 14), (R_ * np.cos(w), R_ * np.sin(w), 0)]), 6 if lod == 0 else 9, STAHL, 8 if lod == 0 else 3))
    return eins(L).bewegt(drehung('x', -.14), np.asarray(c) * .001)
def anker(lod): # Pflugscharanker eigener Form in der Bugrolle
    y = float(li(5300)[3]) + 40; S_ = platte(np.array([(-300, 0), (120, -6), (250, -90), (286, -80), (150, 34), (-300, 28)]), -8, 8, 2, 'x', STAHL); F_ = loft(np.array([[(-w, h + 30, z), (0, h - 8, z + 10), (w, h + 30, z), (w * .9, h + 40, z), (0, h + 6, z + 6), (-w * .9, h + 40, z)] for z, w, h in ((200, 60, -130), (250, 150, -170), (330, 120, -240), (400, 14, -300))]), STAHL, False); return schieb(summe(S_, F_), (0, y, 5240))
def haube_(lod, M): # Sprayhood: Tuch über Bügeln, Fußkante liegt auf Dach, Schulter und Süll auf; vorn klare Fenster
    if lod == 2: return []
    S_ = [(-430, 74, 10, .80), (-560, 60, 150, .66), (-780, 47, 316, .57), (-1030, 36, 420, .52), (-1300, 26, 480, .50), (-1600, 25, 500, .50), (-1760, 25, 494, .50)]; n = 26 if lod == 0 else 9; a = np.linspace(0, np.pi, n); R_ = []; F_ = []
    def fuss(z, w): # Auflagepunkt: Strahl von außen auf die Mitte des Aufbaus
        w = np.radians(w); c = np.array([0 if z > VO else 420., 1210. if z > VO else 1160., z]); d = np.array([np.cos(w), np.sin(w), 0]); h = M.ray_cast(tuple(c + d * 2200), tuple(c)); return np.array(h[0].position)[:2] if h else (c + d * 700)[:2]
    for i, (z, w, h, e) in enumerate(S_):
        x, y = fuss(z, w); F_.append((x, y)); O_ = lambda d: np.column_stack([-(x + 10 - d) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, y - 6 + (1580 + h - y - d) * np.abs(np.sin(a)) ** e, np.full(n, z)]); O = O_(0); O[:, 1] -= (9 * np.sin(a * 7) ** 2 * np.sin(a) if lod == 0 and 0 < i < 6 and i % 2 else 0); R_.append(np.vstack([O, O_(9)[::-1]]))
    N_ = 2 * n; W_ = lambda i, j: i in (1, 2) and any(lo <= (j if j < n else N_ - 1 - j) / n < hi for lo, hi in ((.20, .37), (.42, .57), (.62, .79))); o = [fest(loft(np.array(R_), TUCH2, True, mat=lambda i, j: 26 if W_(i, j) else TUCH2), TUCH2)]
    for i in (3, 5): z, _, h, e = S_[i]; x, y = F_[i]; q = np.linspace(0, np.pi, 24 if lod == 0 else 8); o.append(rohrzug(np.column_stack([-(x - 14) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, y - 4 + (1580 + h - y - 24) * np.abs(np.sin(q)) ** e, np.full(len(q), z)]), 11, STAHL, 8 if lod == 0 else 4, 40, False))
    if lod == 0: z, _, h, e = S_[6]; x, y = F_[6]; q = np.linspace(.04, np.pi - .04, 40); o.append(schlauch(np.column_stack([-(x + 4) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, y - 6 + (1580 + h - y - 4) * np.abs(np.sin(q)) ** e, np.full(len(q), z)]), 8, TUCH2, 8)) # Saum
    return o
def fender(lod): # Fender mit Stoffbezug an der Bordwand
    o = []
    for s in (1, -1):
        for z in (2150, -500, -3250):
            D = halb(z); x = float(np.interp(520, D[:, 1], D[:, 0])) + 118; y = 500.; r, h = 112, 300; p = [(18, -h - 52), (30, -h - 40), (r * .55, -h - 26), (r * .86, -h), (r, -h + 52), (r, h - 52), (r * .86, h), (r * .55, h + 26), (30, h + 40), (22, h + 70), (10, h + 74)] if lod == 0 else [(r * .4, -h - 40), (r, -h + 30), (r, h - 30), (r * .4, h + 40)]
            o.append(fest(schieb(kdreh(p, 24 if lod == 0 else 6, m=TUCH2, ms=[GEL] * 3 + [TUCH2] * 3 + [GEL] * 4 if lod == 0 else None).rotate([-90, 0, 0]), (s * x, y, z)), TUCH2)); o.append(rohrzug([(s * x, y + h + 66, z), (s * (float(li(z)[2]) + 16), float(li(z)[3]) + 20, z), (s * (RG(z) + 14), float(dk(RG(z), z)) + 300, z), (s * RG(z), float(dk(RG(z), z)) + 616, z)], 5 if lod == 0 else 9, TAU, 6 if lod == 0 else 3, 12 if lod == 0 else 3))
    return o
def kiel(lod): # Flosse, Bombe und Ruder; nur im klaren Wasser zu ahnen
    if lod: return []
    P = lambda l, d, n=9: np.array([(d * (2.2 * np.sqrt(t) - 1.0 * t - 1.2 * t ** 2) * .5 * s, -l * t) for s, tt in ((1, np.linspace(0, 1, n)), (-1, np.linspace(1, 0, n)[1:-1])) for t in tt]); L = []
    for (l0, d0, z0, y0), (l1, d1, z1, y1) in (((1500, 170, 620, -380), (1150, 130, 380, -1750)), ((520, 90, -4150, -120), (330, 50, -4230, -1480))): L.append(fest(loft(np.array([np.column_stack([P(l, d)[:, 0], np.full(len(P(l, d)), y), P(l, d)[:, 1] + z]) for l, d, z, y in ((l0, d0, z0, y0), (l1, d1, z1, y1))]), Mt.trim, True), Mt.trim))
    L.append(fest(kdreh([(6, -1050), (90, -800), (150, -300), (160, 100), (120, 420), (40, 560), (4, 590)], 16, m=Mt.trim).translate([0, -1800, -120]), Mt.trim)); return L
# ---------------- Rigg ---------------------------------------------------------------------------------------------------------------
MZ, MF, MT, BY = 900., 1560., 15150., 2380. # Mast: Ort, Fuß, Topp; Höhe des Baums
def rigg(lod): # Mast, Salinge und Wanten; gepackt: Baum mit Segelkleid, gerolltes Vorsegel, Schoten; gesetzt: Groß und Genua am Wind
    o = []; st = o; n = 28 if lod == 0 else 8 if lod == 1 else 4; prof = lambda k: np.column_stack([62 * k * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .85, 96 * k * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85]) if len(a := np.linspace(0, 2 * np.pi, n + 1)[:-1]) else None; mz = lambda y: MZ - 90 * ((y - MF) / (MT - MF)) ** 2; dr = 4.2 if lod == 0 else 8 if lod == 1 else 15; e = 6 if lod == 0 else 3
    Y = np.concatenate([np.linspace(MF - 60, 12000, 8 if lod == 0 else 3), np.linspace(12000, MT, 6 if lod == 0 else 2)[1:]]); o.append(fest(loft(np.array([np.column_stack([prof(k)[:, 0], np.full(n, y), prof(k)[:, 1] + mz(y)]) for y in Y for k in [1 if y < 12000 else 1 - .34 * (y - 12000) / (MT - 12000)]]), ALU, True), ALU))
    if lod == 0: o.append(fest(kasten((0, (MF + 13400) / 2, mz(8000) - 96), (13, (13400 - MF) / 2 - 300, 8), 2, STAHL, 'x').refine_to_length(900).warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] - mz(8000) + MZ - 90 * ((V[:, 1] - MF) / (MT - MF)) ** 2 + 2])), STAHL)); o.append(fest(kasten((0, MF + 24, MZ), (120, 26, 160), 10, ALU, 'y'), ALU)); o += [fest(kasten((s * 66, MF + 260 + i * 70, MZ - 30 + 40 * i), (10, 34, 22), 4, STAHL, 'x'), STAHL) for s in (1, -1) for i in range(2)]
    SP = [(6250, 1090, 24), (10750, 830, 24)]
    for y, l, w in SP:
        for s in (1, -1): # Salinge: flaches Flügelprofil, nach hinten gepfeilt
            c, q = np.cos(np.radians(w)), np.sin(np.radians(w)); R_ = []
            for t in (0, .5, .94, 1): b, d = 62 - 30 * t, (15 - 7 * t); p = kreis(1, 14 if lod == 0 else 4); x = 50 + (l - 50) * t; R_.append(np.column_stack([np.full(len(p), s * x * 1.0), y + 60 * t + p[:, 1] * d, mz(y) - q / c * x + p[:, 0] * b]))
            o.append(fest(loft(np.array(R_), ALU, True), ALU))
    tip = lambda i, s: np.array([s * SP[i][1], SP[i][0] + 60, mz(SP[i][0]) - np.tan(np.radians(24)) * SP[i][1]]); PZ = 330.; px = float(li(PZ)[2]) - 40; pu = lambda s, z=PZ: np.array([s * px, float(dk(px, z)) + 20, z])
    for s in (1, -1): # Wanten: Ober-, Mittel- und Unterwant, Achterstag geteilt
        o += [rohrzug([pu(s), tip(0, s), tip(1, s), (s * 40, 14300, mz(14300))], dr, SEIL, e, 2, False), rohrzug([pu(s, PZ + 60), (s * 55, 6190, mz(6200))], dr, SEIL, e, 2, False), rohrzug([tip(0, s), (s * 50, 10680, mz(10700))], dr, SEIL, e, 2, False), rohrzug([(s * (float(li(-5150)[2]) - 70), 1064, -5140), (0, 4300, -4470)], dr, SEIL, e, 2, False)]
        if lod == 0:
            for z in (PZ, PZ + 60): p = pu(s, z); o.append(schlauch(np.array([p, p + (0, 60, 0), p + np.array([0, 280, 0])]), 8, STAHL, 8)); o.append(fest(kasten(p + (0, -4, 0), (5, 24, 30), 3, STAHL, 'x'), STAHL))
    o.append(rohrzug([(0, 4300, -4470), (0, MT - 20, mz(MT) - 150)], dr, SEIL, e, 2, False)); o.append(fest(kasten((0, MT + 10, mz(MT) - 40), (40, 16, 150), 4 if lod == 0 else 0, ALU, 'y'), ALU))
    # Topp: Dreifarbenlaterne, Antenne, Windmesser
    if lod < 2: o.append(fest(schieb(kdreh([(34, 0), (36, 10), (36, 74), (26, 86)], 16 if lod == 0 else 6, m=BLITZ).rotate([-90, 0, 0]), (0, MT + 24, mz(MT) + 40)), BLITZ)); o.append(rohrzug([(30, MT, mz(MT) - 120), (34, MT + 960, mz(MT) - 130)], 5 if lod == 0 else 9, SCHW, 6 if lod == 0 else 3, 2, False)); o.append(rohrzug([(0, MT + 20, mz(MT) + 100), (0, MT + 120, mz(MT) + 420), (0, MT + 230, mz(MT) + 430)], 5 if lod == 0 else 9, SCHW, 6 if lod == 0 else 3, 8 if lod == 0 else 2))
    if lod == 0: o += [fest(schieb(um(kdreh([(3, 0), (26, 3), (30, 16), (26, 28)], 12, m=SCHW), 'x', 90), (62 * np.cos(w), MT + 238, mz(MT) + 430 + 62 * np.sin(w))), SCHW) for w in (0, 2.09, 4.19)]
    # Radom am Mast
    if lod < 2: o.append(fest(schieb(kdreh([(150, -8), (200, 10), (222, 60), (222, 120), (196, 176), (110, 206), (10, 214)], 32 if lod == 0 else 10, m=GEL).rotate([-90, 0, 0]), (0, 5150, mz(5150) + 340)), GEL)); o.append(fest(kasten((0, 5136, mz(5150) + 170), (52, 12, 200), 4 if lod == 0 else 0, ALU, 'y'), ALU))
    # Baum
    o = pk = []; zb, ze = MZ - 120, -3350.; b = 14 if lod == 0 else 4; p = kreis(1, b * 2 if lod == 0 else 6); by = lambda z: BY + (zb - z) * .018; o.append(fest(loft(np.array([np.column_stack([p[:, 0] * 58 * k, by(z) + p[:, 1] * 92 * k, np.full(len(p), z)]) for z, k in ((zb, .9), (zb - 60, 1), (ze + 60, 1), (ze, .92))]), ALU, True), ALU)); o += segelkleid(lod, zb, ze, by)
    # Kicker, Großschot, Dirk, Lazyjacks
    o.append(rohrzug([(0, 1700, MZ - 130), (0, by(-420) - 96, -420)], 24 if lod == 0 else 26, ALU, 12 if lod == 0 else 4, 2, False)); L = [(0, by(-2300) - 100, -2300)]
    if lod < 2:
        for dx in (-34, -12, 12, 34) if lod == 0 else (0,): o.append(rohrzug([(dx, by(-2300) - 120, -2300), (dx * 2.2, 1300, -2190)], 5 if lod == 0 else 12, TAU, 6 if lod == 0 else 3, 2, False))
        o.append(rohrzug([(0, by(ze) + 60, ze + 30), (0, MT - 60, mz(MT) - 130)], 3.4 if lod == 0 else 6, TAU, 5 if lod == 0 else 3, 2, False))
        for s in (1, -1): A = np.array([s * 330, SP[0][0] + 20, mz(6250) - 150.]); K = np.array([s * 210, 4250, -900.]); o.append(rohrzug([A, K], 3 if lod == 0 else 5, TAU, 5 if lod == 0 else 3, 2, False)); o += [rohrzug([K, (s * 104, by(z) + h, z)], 3 if lod == 0 else 5, TAU, 5 if lod == 0 else 3, 2, False) for z, h in ((-100, 470), (-1300, 390), (-2500, 310))]
    # Vorsegel auf der Rollanlage
    A, B = np.array([0, 1470., 5085]), np.array([0, 14250., mz(14250) + 90]); D_ = B - A; o.append(rohrzug([A, B], dr * 1.4, SEIL, e, 2, False)); T = np.linspace(.028, .93, 90 if lod == 0 else 10 if lod == 1 else 4); k = 16 if lod == 0 else 6 if lod == 1 else 4; f, u_, v_ = norm(D_), np.array([1., 0, 0]), norm(np.cross(D_, [1, 0, 0])); R_ = []
    for t in T: r = float(np.interp(t, [.028, .05, .12, .45, .75, .9, .93], [22, 46, 70, 74, 56, 32, 16])); w = np.linspace(0, 2 * np.pi, k + 1)[:-1]; sp = ((w / (2 * np.pi) + t * 21) % 1); rr = r * (1 + (.10 * sp - .05 if lod == 0 else 0)); R_.append(A + D_ * t + np.outer(rr * np.cos(w), u_) + np.outer(rr * np.sin(w), v_))
    o.append(fest(loft(np.array(R_), TUCH2, True), TUCH2))
    if lod < 2: o.append(fest(lege(kdreh([(70, 0), (92, 6), (92, 12), (56, 20), (56, 92), (92, 100), (92, 106), (60, 116), (30, 170)], 24 if lod == 0 else 8, m=ALU), f, A + D_ * .012), ALU))
    if lod == 0: # Fallen am Mast, Leinen zum Cockpit, aufgeschossene Leine, Vorschoten
        for x, z in ((-40, 104), (40, 104), (70, 40), (-70, 40)): o.append(rohrzug([(x, MF + 120, MZ + z), (x * .9, 7000, mz(7000) + z * .97), (x * .5, 13900, mz(13900) + z * .7)], 5, TAU, 6, 14))
        for s in (1, -1):
            for i in range(3): X = s * (440 + i * 36); o.append(rohrzug([(s * (60 + i * 26), float(dach(80, 800)) + 26, 780), (s * (260 + i * 40), float(dach(300, 420)) + 24, 420), (X, float(dach(420, -600)) + 24, -600), (X, float(dach(460, -900)) + 22, -960)], 5, TAU, 6, 22))
            o.append(rohrzug([(0, 2700, 4560), (s * 420, 1900, 3200), (s * 1180, float(dk(1180, 900)) + 60, 900), (s * 1236, 1190, -900), (s * 1210, 1300, -2920)], 6.5, TAU, 8, 40))
        a = np.linspace(0, 2 * np.pi * 5.5, 120); o.append(schlauch(np.column_stack([700 + (62 + 5 * np.sin(a * .7)) * np.cos(a) * .6, 1230 + 150 * np.sin(a) - 40, -2985 + 70 * np.cos(a * .5 + 1) * .2 - 180 + a * .8]), 6.5, TAU, 6))
    return st, pk, gesetzt(lod, mz, by, dr, e)
def gesetzt(lod, mz, by, dr, e): # Halbwindkurs, Wind von rechts: Segel stehen nach links aus, verwunden und bauchig
    o = []; L = MZ - 120 + 3350.; B0 = np.array([0, BY, MZ - 60.]); wb = np.radians(24); m, k = (30, 16) if lod == 0 else (12, 8) if lod == 1 else (5, 4); T_, U_ = np.linspace(0, 1, m), np.linspace(0, 1, k); H0, H1 = BY + 130., 14720.
    def gross(t, u): # t Höhe, u Vorliek → Achterliek
        y = H0 + (H1 - H0) * t; c = (L - 120) * (1 - t) ** .86 * (1 + .52 * t * (1 - t)) + 130; w = wb + .34 * t; b = .115 * c * 4 * u * (1 - u) * (1.25 - .5 * u); d, n = np.array([np.sin(w), 0, -np.cos(w)]), np.array([np.cos(w), 0, np.sin(w)]); return np.array([0, y - 40 * u * (1 - t), mz(y) - 100.]) + d * c * u + n * b
    A, C, Kp = np.array([0, 1640., 5040]), np.array([0, 13950., mz(13950) + 130]), np.array([1370., 1760, -760.])
    def genua(t, u):
        a = A + (C - A) * t; c = Kp + (C - Kp) * t; c = c + np.array([170 * np.sin(np.pi * t), 0, 260 * np.sin(np.pi * t)]); q = c - a; l = np.linalg.norm(q); n = np.cross(q / l, norm(C - A)); n = n * np.sign(n[0] + 1e-9); return a + q * u + n * l * .125 * 4 * u * (1 - u) * (1.3 - .6 * u)
    for f in (gross, genua):
        P = np.array([[f(t, u) for u in U_] for t in T_]); N = norm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); d = 3. if lod == 0 else 6.; o.append(fest(loft(np.concatenate([P + N * d, (P - N * d)[:, ::-1]], 1), TUCHW, True), TUCHW))
        if lod == 0: # Lieken, Latten, Verstärkungen
            for u in (0, 1): o.append(schlauch(np.array([f(t, u) for t in np.linspace(0, 1, 26)]), 7 if u else 9, TUCH2 if f is genua and u else TUCHW, 6))
            if f is gross: o += [schlauch(np.array([f(t, u) for u in np.linspace(.03, 1, 12)]), 7, TUCHW, 5) for t in (.17, .34, .51, .68, .85)]
    D = drehung('y', -wb) if 0 else np.array([[np.cos(wb), 0, -np.sin(wb)], [0, 1, 0], [np.sin(wb), 0, np.cos(wb)]]); p = kreis(1, 28 if lod == 0 else 6); R_ = np.array([np.column_stack([p[:, 0] * 58 * q, by(z) + p[:, 1] * 92 * q, np.full(len(p), z)]) for z, q in ((MZ - 120, .9), (MZ - 180, 1), (-3290, 1), (-3350, .92))]); dreh_ = lambda V: (np.asarray(V, float) - B0) @ D.T + B0
    o.append(fest(loft(np.array([dreh_(r) for r in R_]), ALU, True), ALU)); K = dreh_(np.array([[0, by(-2300) - 100, -2300], [0, by(-420) - 96, -420]])); o.append(rohrzug([(0, 1700, MZ - 130), K[1]], 24, ALU, 12 if lod == 0 else 4, 2, False)); o.append(rohrzug([K[0], (300, 1310, -2190)], 9 if lod == 0 else 14, TAU, 6 if lod == 0 else 3, 2, False)); o.append(rohrzug([Kp, (1470, 1180, -2300), (1210, 1300, -2920)], 7 if lod == 0 else 12, TAU, 6 if lod == 0 else 3, 8, False))
    o.append(rohrzug([(0, 1470., 5085), (0, 14250., mz(14250) + 90)], dr * 1.4, SEIL, e, 2, False)); return o
def segelkleid(lod, zb, ze, by): # Segelkleid auf dem Baum: gepackte Lagen drücken das Tuch, zwischen den Haltern hängt es durch
    m, k = (46, 26) if lod == 0 else (7, 8) if lod == 1 else (3, 5); Z = np.linspace(zb + 330, ze + 90, m); R_ = []; rg = np.random.default_rng(5); ph = rg.uniform(0, 6.28, 6)
    for z in Z:
        t = (zb - z) / (zb - ze); h = np.interp(t, [-.09, 0, .06, .5, 1], [330, 470, 480, 380, 250]); b = np.interp(t, [-.09, -.05, 0, .1, .6, 1], [60, 118, 132, 128, 112, 84]); h_ = h * (1 - .05 * np.sin(np.pi * ((t * 3.3) % 1)) ** 2); a = np.linspace(0, 1, k); O = []
        for u in a: w = 2 * np.pi * u; y = .5 - .5 * np.cos(w); x = np.sign(np.sin(w)) * np.abs(np.sin(w)) ** .8 * (1.12 - .72 * y ** 1.5); f = (.045 * np.sin(z * .011 + 5 * y + ph[0] + (3 if x > 0 else 0)) + .035 * np.sin(z * .023 - 9 * y + ph[1] + x) + .02 * np.sin(z * .051 + 14 * y + ph[2])) if lod == 0 else 0; O.append((b * x * (1 + f * 1.6), by(z) - 84 + (h_ + 84) * y * (1 + f * .25)))
        O = np.array(O[:-1]); R_.append(np.column_stack([O, np.full(len(O), z)]))
    o = [fest(loft(np.array(R_), TUCH2, True), TUCH2)]
    if lod == 0: Q = np.array([R_[i][np.argmax(R_[i][:, 1])] + (0, 5, 0) for i in range(0, m, 2)]); o.append(schlauch(Q, 6, SCHW, 6)); o += [rohrzug([(sx * 134, by(z) + 60, z), (sx * 104, by(z) - 60, z), (0, by(z) - 112, z)], 5, TAU, 6, 8) for z in np.linspace(zb - 200, ze + 300, 7) for sx in (1, -1)]
    return o
# ---------------- Festmacher und Namen ------------------------------------------------------------------------------------------------
FEST = [(4180, 5300), (-4980, -5600), (-500, 2300), (-500, -3100)] # Klampe an Bord (z), Klampe am Steg (z)
def lippe(z0, z1): return np.array([float(li(z0)[2]) + 10, float(li(z0)[3]) + 58, z0 + np.sign(z1 - z0) * 90.]) # Stelle, an der die Leine über die Fußreling läuft
def schlinge(c, l, r, h, n): # Kopfschläge um eine Klampe entlang z
    a = np.linspace(0, 2 * np.pi * n, int(26 * n)); return np.column_stack([c[0] + 21 * np.sin(2 * a), c[1] + h + r * .9 * (a / a[-1]) * 2 + 7 * np.cos(4 * a), c[2] + l * np.sin(a)])
def leinen(lod=0): # Bordteil der Festmacher, linke Seite: Schläge um die Klampe und Lauf bis über die Fußreling
    o = []; e = 8 if lod == 0 else 4
    for z0, z1 in FEST:
        x0 = float(li(z0)[2]) - 74; y0 = float(dk(x0, z0)); s = np.sign(z1 - z0); m = lippe(z0, z1); o.append(rohrzug([(x0, y0 + 42, z0 + s * 34), (x0 + 30, y0 + 40, z0 + s * 62), m + (-26, 4, -s * 10), m], 8, TAU, e, 12 if lod == 0 else 5))
        if lod == 0 and (z0 != -500 or s > 0): o.append(tau(schlinge((x0, y0, z0), 52, 8, 36, 2.5)))
    return eins(o)
def tau(P, r=8, n=7, takt=13.): # geschlagenes Tauwerk: Ringe im halben Schlagabstand, damit der Drall in den 8-Bit-Koordinaten genau aufgeht
    P = np.asarray(P, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); k = max(2, int(round(l[-1] / takt))); w = np.linspace(0, l[-1], k + 1); Q = np.column_stack([np.interp(w, l, P[:, i]) for i in range(3)]); q = schlauch(Q, r, TAU, n)
    i = np.arange(k + 1) % 508; i = np.where(i > 254, 508 - i, i) / 255.; m = k + 1; G = np.zeros((len(q.V), 2))
    for a in range(n):
        for b in (0, 1): c = (2 * a + b) * m; G[c:c + m, 0] = i; G[c:c + m, 1] = (a + b) / n
    q.G[:] = G; return q
def stegklampe(lod=0): # Klampe auf dem Steg (x zum Boot, y = 0 Bohle) mit Schlägen und aufgeschossenem Ende
    o = [fest(klampe(150).rotate([-90, 0, 0]), STAHL)]
    if lod == 0: o.append(tau(schlinge((0, 0, 0), 66, 8, 40, 3))); a = np.linspace(0, 2 * np.pi * 5.6, 170); r = 34 + a * 17.2 / (2 * np.pi); C = np.column_stack([-235 + r * np.cos(a), np.full(len(a), 9.), 150 + r * np.sin(a)]); o.append(tau(np.vstack([C, [(-90, 10, 110), (-30, 22, 60), (0, 40, 30)]])))
    else: o.append(fest(kdreh([(130, 0), (130, 9), (30, 16)], 10, m=TAU).rotate([-90, 0, 0]).translate([-235, 0, 150]), TAU))
    return eins(o)
def stegsaeule(lod=0): # Versorgungssäule: Aluschaft, Leuchtkopf, Steckdosen, Wasserhahn mit Schlauch; Vorderseite +x
    n = 6 if lod == 0 else 2; R = lambda a, b, r: rund(a, b, r, n); o = [fest(platte(R(150, 130, 20), 0, 14, (0, 3), 'y', STAHL), STAHL), fest(platte(R(112, 92, 34), 10, 1010, 0, 'y', GEL), GEL), fest(platte(R(104, 84, 30), 1005, 1130, 0, 'y', BLITZ), BLITZ), fest(platte(R(122, 102, 40), 1125, 1162, (4, 16), 'y', SCHW), SCHW)]
    if lod == 0:
        o += [fest(platte(R(114, 94, 35), y - 5, y + 5, 2, 'y', SCHW), SCHW) for y in (1008, 700)]; o.append(fest(kasten((113, 850, 0), (6, 110, 66), 4, SCHW, 'x'), SCHW))
        for y in (905, 800): o.append(fest(um(kdreh([(38, 0), (38, 10), (31, 34), (28, 36)], 24, m=57 if 0 else 11), 'y', 90).translate([116, y, 0]), 11)); o.append(fest(um(kdreh([(30, 0), (34, 2), (34, 12), (20, 20)], 24, m=SCHW), 'y', 70).translate([132, y + 10, 0]), SCHW))
        o.append(fest(um(zyl(-4, 70, 11, 2, 16, m=STAHL), 'y', 90).translate([112, 560, 0]), STAHL)); o.append(rohrzug([(176, 560, 0), (190, 560, 0), (196, 540, 0), (196, 490, 0)], 10, STAHL, 10, 12)); o.append(fest(kasten((160, 590, 0), (8, 5, 34), 3, TAIL_, 'y'), TAIL_)); a = np.linspace(0, 2 * np.pi * 4.6, 120); o.append(schlauch(np.vstack([np.array([(196, 492, 0), (200, 440, 20), (186, 380, 70)]), np.column_stack([150 + 7 * np.sin(a * .8) + a * 1.0, 330 + 118 * np.cos(a), 118 * np.sin(a) * 1.0])]), 9, GRUENS, 8)); o.append(fest(kasten((130, 440, 0), (22, 8, 40), 3, STAHL, 'y'), STAHL))
    return eins(o)
TAIL_, GRUENS = 24, 12
NAMEN = ['MARESIA', 'NEBLINA', 'LUAR', 'ANDORINHA', 'ONDINA', 'SAUDADE']
def name(i): # Bootsname beidseits am Heck, Heimathafen am Spiegel
    H = rumpf(0); return eins([beschriften(H, NAMEN[i], 165, (-4080, 690), s, Mt.paint2) for s in (1, -1)])
def segel(lod=0):
    M, H = koerper_(lod); b = [fest(M, GEL, 38)] + reling(lod) + deckszeug(lod, H) + haube_(lod, M) + (fender(lod) if lod < 2 else []) + kiel(lod); r, p, s = rigg(lod)
    if lod == 0: b.append(wort('PORTO CINZA', 74, (0, 330, -5415), (0, .16, -1), (0, 1, .16), 4, Mt.paint2))
    return {'': eins(b), '.r': eins(r), '.p': eins(p), '.s': eins(s)}
def segelteil(lod=0): T = segel(lod); return eins([T[''], T['.r'], T['.p'], leinen(lod)])
def segelfahrt(lod=0): T = segel(lod); return eins([T[''], T['.r'], T['.s']])
if __name__ == '__main__': print([[round(float(v) * .001, 3) for v in lippe(*z)] for z in FEST])
