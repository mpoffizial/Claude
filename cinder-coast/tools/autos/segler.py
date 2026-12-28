# Hubschrauber „Mauersegler“: eigener Entwurf mit Glaskanzel, sichelförmigem Höhenleitwerk und gegabeltem Heck. Maße in mm, x links, y oben, z vorn, Boden y = 0.
from moewe import *
from scipy.interpolate import PchipInterpolator
CREME, COGNAC = 59, 60; SCHWL = Mt.leder; LACK, LACK2 = Mt.paint, Mt.paint2; ROT, GRUEN, WEISS = 56, 57, 58; PFD, HIMMELB, EICAS, BLITZR, FUNK, PLEXI = 61, 62, 63, 64, 65, 66
NABE = np.array([0, 2990, -300.]); HECKR = np.array([250, 2150, -6130.])
# ---------------- Rumpf: Schnitte entlang z (z, unten, oben, halbe Breite, Höhe der größten Breite, Exponent oben, unten) --------------
RU_ = np.array([(-6452, 1809, 1821, 7, 1815, 2, 2), (-6440, 1788, 1842, 30, 1815, 2, 2), (-6395, 1757, 1873, 62, 1815, 2, 2), (-6310, 1731, 1899, 88, 1815, 2, 2), (-6180, 1712, 1918, 103, 1815, 2, 2), (-5800, 1684, 1914, 116, 1799, 2, 2), (-4500, 1598, 1898, 151, 1748, 2, 2), (-3200, 1505, 1882, 192, 1694, 2, 2), (-2800, 1448, 1880, 214, 1668, 2.05, 2.02), (-2500, 1352, 1882, 244, 1630, 2.1, 2.05), (-2200, 1196, 1888, 292, 1560, 2.2, 2.1), (-1900, 1010, 1896, 362, 1470, 2.3, 2.15), (-1600, 820, 1908, 448, 1370, 2.4, 2.2),
    (-1300, 650, 1922, 540, 1270, 2.5, 2.3), (-1000, 520, 1940, 622, 1180, 2.6, 2.45), (-700, 444, 1960, 682, 1120, 2.65, 2.6), (-400, 414, 1976, 714, 1088, 2.65, 2.7), (-100, 406, 1984, 730, 1076, 2.65, 2.75), (200, 405, 1980, 738, 1070, 2.6, 2.75), (500, 406, 1958, 740, 1062, 2.55, 2.7), (800, 412, 1908, 734, 1050, 2.5, 2.6), (1100, 426, 1822, 716, 1032, 2.4, 2.5),
    (1400, 456, 1694, 680, 1008, 2.3, 2.4), (1650, 498, 1552, 624, 982, 2.2, 2.3), (1900, 560, 1382, 530, 952, 2.15, 2.2), (2100, 632, 1226, 416, 926, 2.1, 2.1), (2250, 716, 1090, 284, 905, 2, 2.05), (2330, 796, 992, 160, 893, 2, 2), (2362, 878, 900, 22, 889, 2, 2)], float)
_P = PchipInterpolator(RU_[:, 0], RU_[:, 1:])
def spant(z, ab=0., n=72): # Punkte des Spants, um ab nach innen gesetzt, gleich weit auseinander; Start unten Mitte, gegen den Uhrzeiger (von vorn gesehen x links = +)
    u, o, w, m, eo, eu = _P(z); t = np.linspace(-np.pi / 2, 3 * np.pi / 2, 721)[:-1]; c, s = np.cos(t), np.sin(t); e = np.where(s > 0, eo, eu); h = np.where(s > 0, o - m, m - u); P = np.column_stack([w * np.sign(c) * np.abs(c) ** (2 / e), m + h * np.sign(s) * np.abs(s) ** (2 / e)])
    if ab: d = np.roll(P, -1, 0) - np.roll(P, 1, 0); N_ = np.column_stack([-d[:, 1], d[:, 0]]); N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-6); P = P + N_ * min(ab, w * .9, (o - u) * .45)
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]); q = np.arange(n) / n * l[-1]; Q = np.vstack([P, P[:1]]); return np.column_stack([np.interp(q, l, Q[:, 0]), np.interp(q, l, Q[:, 1])])
def breite(z, y): P = spant(z, 0, 240); P = P[P[:, 0] > 0]; o = np.argsort(P[:, 1]); return float(np.interp(y, P[o, 1], P[o, 0]))
def huelle(ab=0., z0=-6452, z1=2362, lod=0, m=-1, w=0.): # Rumpfkörper, allseits um ab kleiner
    k = (44, 26, 14) if lod == 0 else (9, 8, 6) if lod == 1 else (5, 4, 4); Z = np.concatenate([np.linspace(-6180, -2800, 12 if lod == 0 else 3), np.linspace(-2800, 1100, k[0])[1:], np.linspace(1100, 2100, k[1])[1:], 2362 - (2362 - 2100) * np.linspace(1, 0, k[2]) ** 2.0][:]) if False else np.unique(np.concatenate([np.linspace(-6180, -2800, 12 if lod == 0 else 3), np.linspace(-2800, 1100, k[0]), np.linspace(1100, 2100, k[1]), 2362 - 262 * np.linspace(1, 0, k[2]) ** 2])); z1 = z1 - ab * 1.0; Z = np.unique(np.concatenate([[z0], Z[(Z > z0 + 12) & (Z < z1 - 4)], [z1]])); n = 72 if lod == 0 else 20 if lod == 1 else 12
    return loft(np.array([np.column_stack([(p := spant(z, ab, n))[:, 0], p[:, 1], np.full(n, z)]) for z in Z]), m, True, w)
def pris(P, a=-1500, b=1500, ach='x', r=0, n=6, m=-1): return platte(ccw(rundweg(np.asarray(P, float), r, n) if np.any(r) else np.asarray(P, float)), a, b, 0, ach, m)
def vers(P, d): return umr(cs(P).offset(d, JR, 2, 40), .4) # Umriss nach außen (+) oder innen (−) setzen
# Umrisse in (z, y)
TUER_V = rundweg(np.array([(1392, 566), (1310, 1010), (1106, 1452), (800, 1762), (560, 1842), (52, 1874), (30, 1500), (30, 566)], float), [110, 500, 500, 300, 300, 50, 0, 70], 7)
TUER_H = rundweg(np.array([(-6, 566), (-6, 1500), (-26, 1874), (-420, 1862), (-640, 1790), (-748, 1500), (-748, 700), (-690, 566)], float), [70, 0, 50, 300, 200, 300, 120, 70], 7)
FEN_V = rundweg(np.array([(1238, 1000), (1050, 1420), (772, 1700), (560, 1778), (116, 1806), (102, 1400), (102, 1000)], float), [60, 400, 260, 260, 60, 0, 70], 7)
FEN_H = rundweg(np.array([(-78, 1000), (-78, 1400), (-92, 1806), (-400, 1794), (-580, 1734), (-676, 1480), (-676, 1090), (-620, 1000)], float), [70, 0, 60, 260, 160, 260, 90, 60], 7)
FRONT = np.array([(1382, 1030), (1176, 1492), (846, 1826), (780, 2200), (2700, 2200), (2700, 1006), (2200, 996), (1700, 962), (1450, 962)], float); FRONT = rundweg(FRONT, [150, 500, 300, 0, 0, 0, 400, 500, 90], 8)
DACH = lambda s: rundweg(np.array([(s * 92, 430), (s * 470, 470), (s * 430, 740), (s * 92, 742)], float)[::s], 70, 6) # Oberlichter (x, z)
KINN = lambda s: rundweg(np.array([(s * 96, 1560), (s * 430, 1560), (s * 400, 1880), (s * 210, 2120), (s * 96, 2160)], float)[::s], [60, 90, 160, 120, 60], 6) # Kinnfenster (x, z)
def fenster(): # Liste der Prismen: (Bauer(Versatz) → Körper)
    g = Mt.rubber; L = [lambda d: ohne(pris(vers(FRONT, d), m=g), kasten((0, 1500, 1900), (17 - d, 900, 900), 0, g)), lambda d: pris(vers(FEN_V, d), m=g), lambda d: pris(vers(FEN_H, d), m=g)]
    for s in (1, -1): L += [lambda d, s=s: pris(vers(DACH(s), d), 1700, 2300, 'y', m=g), lambda d, s=s: pris(vers(KINN(s), d), 300, 800, 'y', m=g)]
    return L
def streifen(): # zweite Farbe: Schwung vom Bug unter den Türen durch und am Heckausleger hoch
    P = np.array([(2500, 742), (2150, 776), (1500, 700), (600, 640), (-300, 716), (-1100, 980), (-1900, 1330), (-2700, 1590), (-3600, 1690), (-5200, 1770), (-6300, 1812), (-6300, 1560), (-3000, 1380), (-1700, 700), (0, 330), (2500, 330)], float); return rundweg(P, [0] + [600] * 9 + [0, 0, 300, 400, 0, 0], 8)
def zelle(lod=0): # Hülle mit Scheiben, Fugen und Innenverkleidung
    o = []; H = huelle(0, lod=lod); I = lambda ab, z0=-560: ohne(huelle(ab, z0, lod=lod, m=Mt.himmel), kasten((0, 0, 900), (1500, 560, 3000), 0)); F_ = fenster()
    if lod == 2: G = summe(*[f(0) for f in F_[:3]]); gl = H ^ G; st = pris(streifen()[::6]); K = ohne(H, G); o += [fest(ohne(K, st), LACK, 40), fest(K ^ st, LACK2, 40), fest(gl, PLEXI, 40)]; return o, H
    schale = ohne(H, I(16), *[f(0) for f in F_]); st = pris(streifen())
    if lod == 0:
        fu = [];
        for P in (TUER_V, TUER_H): fu.append(ohne(pris(vers(P, 2.2)), pris(vers(P, -2.2))))
        for z in (-2330, -4210, -5740): fu.append(ohne(kasten((0, 1700, z), (700, 900, 1.6), 0), huelle(5, z - 60, z + 60)))
        for s in (1, -1): # Klappen: Batterie, Tank, Heckklappe
            for P in ([(-820, 760), (-1220, 860), (-1220, 1220), (-820, 1220)], [(-1300, 1240), (-1720, 1300), (-1720, 1600), (-1300, 1600)]): q = rundweg(np.array(P, float), 46, 5); fu.append(ohne(pris(vers(q, 1.6), *sorted((0, s * 1500))), pris(vers(q, -1.6), *sorted((0, s * 1500)))))
        k = ohne(summe(*fu), huelle(7)); schale = ohne(schale, k); o.append(fest(ohne(huelle(6.5), huelle(9.5)) ^ summe(*fu), Mt.gap))
        A_, B_ = schale ^ st, ohne(schale, st); o += [fest(A_, LACK2, 40), fest(B_, LACK, 40)]; o.append(fest(ohne(huelle(-.5), huelle(1.5), *[f(4) for f in F_], *fu) ^ ohne(pris(streifen() + [0, 15]), pris(streifen() + [0, 5])) ^ kasten((0, 1200, -2000), (1500, 1300, 4400), 0), Mt.alu, 40)) # Zierlinie
    else: o += [fest(schale ^ st, LACK2, 40), fest(ohne(schale, st), LACK, 40)]
    R1, R2 = ohne(huelle(1.2, lod=lod), huelle(6, lod=lod)), ohne(huelle(2.4, lod=lod), huelle(8, lod=lod))
    o.append(fest(R1 ^ summe(*[f(-9) for f in F_]), PLEXI, 40)); 
    if lod == 0: o.append(fest(R2 ^ summe(*[ohne(f(.0), f(-9.5)) for f in F_]), Mt.rubber, 40)); lin = ohne(I(16.5), I(30), *[f(9) for f in F_], *[ohne(pris(vers(P, 3)), pris(vers(P, -3))) for P in (TUER_V, TUER_H)]); o.append(fest(lin, Mt.himmel, 40))
    else: o.append(fest(ohne(I(16.5), I(40), *[f(4) for f in F_]), Mt.himmel, 40))
    return o, H
def punkt(H, p, n): # Oberfläche treffen: Strahl von außen in Richtung -n durch p
    p, n = np.asarray(p, float), norm(np.asarray(n, float)); h = H.ray_cast(tuple(p + n * 900), tuple(p - n * 900)); return np.array(h[0].position) if h else p
def beschriften(M, wort_, h, c, wo, m, art='breit', dick=1.2, fein=24.): # Schriftzug auf stark gewölbte Flächen: Dreiecke werden vor dem Auflegen geteilt
    from schrift import text
    V, T = text(wort_, h * .001, art); V = V[:, :2] * 1000; V -= [V[:, 0].max() / 2, h / 2]; Q = V[T]
    while True:
        e = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2); i = e.argmax(1); g = e[np.arange(len(Q)), i] > fein
        if not g.any(): break
        q = Q[g]; k = i[g]; r = np.arange(len(q)); a, b, d = q[r, k], q[r, (k + 1) % 3], q[r, (k + 2) % 3]; mi = (a + b) / 2; Q = np.concatenate([Q[~g], np.stack([a, mi, d], 1), np.stack([mi, b, d], 1)])
    P, I = np.unique(np.round(Q.reshape(-1, 2), 3), axis=0, return_inverse=True); W_ = np.zeros((len(P), 3)); N_ = np.zeros((len(P), 3)); ok = np.zeros(len(P), bool)
    for i, (x, y) in enumerate(P):
        z = c[0] - wo * x; f = M.ray_cast((wo * 1500., c[1] + y, z), (0., c[1] + y, z))
        if f: W_[i] = f[0].position; N_[i] = f[0].normal; ok[i] = True
    I = I.reshape(-1, 3); I = I[ok[I].all(1)]; W_ += N_ * dick; g = np.cross(W_[I[:, 1]] - W_[I[:, 0]], W_[I[:, 2]] - W_[I[:, 0]]); f = (g * N_[I[:, 0]]).sum(1) < 0; I[f] = I[f][:, ::-1]; return Netz(W_ * .001, norm(N_ + 1e-9), I, m)
# ---------------- Triebwerk, Haube, Mast --------------------------------------------------------------------------------------------
HA = np.array([(560, 1900, 1968, 150), (430, 1900, 2048, 262), (250, 1900, 2170, 338), (0, 1900, 2310, 386), (-300, 1900, 2392, 404), (-700, 1900, 2394, 398), (-1100, 1880, 2330, 366), (-1500, 1850, 2214, 306), (-1850, 1820, 2084, 244), (-2150, 1800, 1990, 190), (-2380, 1790, 1922, 146), (-2560, 1780, 1868, 110)], float); _H = PchipInterpolator(HA[::-1, 0], HA[::-1, 1:])
def haubenspant(z, ab=0., n=40): u, o, w = _H(z); w -= ab; o -= ab; t = np.linspace(0, np.pi, n); b = min(1950, o - 60); P = np.column_stack([w * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / 2.9), b + (o - b) * np.sin(t) ** (2 / 2.5)]); return np.vstack([[(w * 1.02, 1740)], P, [(-w * 1.02, 1740)]])
def haube_(ab=0., z0=-2560, z1=560, lod=0): Z = np.linspace(z0, z1 - ab, 30 if lod == 0 else 7); return loft(np.array([np.column_stack([(p := haubenspant(z, ab, 40 if lod == 0 else 9))[:, 0], p[:, 1], np.full(len(p), z)]) for z in Z]))
def triebwerk(lod, H):
    o = []; M = haube_(lod=lod); S_ = pris(np.array([(700, 2010), (200, 2090), (-700, 2120), (-1500, 2030), (-2300, 1900), (-2300, 1700), (700, 1700)], float)); ein = lambda s, d=0, t=140: platte(rundweg(np.array([(170, 2130), (-90, 2200), (-330, 2210), (-330, 2060), (150, 2030)], float) + 0, 40, 6 if lod == 0 else 2) if not d else vers(rundweg(np.array([(170, 2130), (-90, 2200), (-330, 2210), (-330, 2060), (150, 2030)], float), 40, 6), d), *sorted((s * (430 - t), s * 700)), 0)
    if lod == 0:
        fu = [ohne(kasten((0, 2100, z), (600, 500, 1.6), 0), haube_(6)) for z in (330, -420, -1130)] + [ohne(kasten((0, 2060 - i * 0, -400), (600, 1.6, 1500), 0), haube_(6)) for i in range(1)]
        M = ohne(M, *[ein(s) for s in (1, -1)], *fu, haube_(14, -1950, 520)); o.append(fest(ohne(haube_(4), haube_(9)) ^ summe(*fu), Mt.gap)) if False else None
        for s in (1, -1): # Einlässe mit Lippe und Lamellen
            o.append(fest(ohne(ein(s, 1, 130), ein(s, -7, 160)) ^ haube_(-7), Mt.alu, 40)); o.append(fest(summe(*[um(kasten((s * 350, 2040 + i * 24, -90), (40, 1.4, 270), 0), 'z', s * 24, (s * 350, 2040 + i * 24, 0)) for i in range(8)]) ^ ein(s, 6, 160) ^ haube_(4), SCHW)); o.append(fest(ein(s, 0, 170) ^ ohne(haube_(60), haube_(66)), Mt.dark))
            for z, y in ((-560, 2170), (-760, 2170), (-960, 2160)): # Lüftungsschlitze
                q = punkt(haube_(), (s * 420, y, z), (s, .25, 0)); o.append(fest(lege(summe(*[kasten((0, k, 1), (60, 3, 6), 1.5) for k in (-24, -8, 8, 24)]), norm(np.array([s, .32, 0])), q, (0, 1, 0)), SCHW))
            for z in (300, 60, -240, -480, -800, -1100, -1300): # Schnellverschlüsse
                q = punkt(haube_(), (s * 420, 2062, z), (s, .1, 0)); o.append(fest(lege(kdreh([(11, -3), (11, 1), (9, 2.4), (0, 2.4)], 14), norm(np.array([s, .12, 0])), q), Mt.alu))
    A_, B_ = M ^ S_, ohne(M, S_); o += [fest(A_, LACK2, 40), fest(B_, LACK, 40)]
    # Abgasrohr: nach hinten oben, Anlauffarben
    n = 40 if lod == 0 else 12; P = weg([(0, 2120, -1130), (0, 2180, -1420), (0, 2246, -1640), (0, 2336, -1860)], 14 if lod == 0 else 5); r = np.linspace(118, 146, len(P)); q = netz.zug(P * .001, kreis(.146, n), TITAN, hochs=hochweg(P), skala=r / 146, hart=.2); q.G[:, 0] = np.clip((q.V[:, 2] * -1000 - 1130) / 780, 0, 1) ** 1.6 * .62; o.append(q)
    t = norm(P[-1] - P[-2]); o.append(fest(lege(kring([(140, -4), (149, -4), (149, 8), (140, 8)], n), t, P[-1]), Mt.brake)); q = netz.zug(P[2:] * .001 - t * .004, kreis(.140, n)[::-1], Mt.dark, hochs=hochweg(P[2:]), skala=r[2:] / 146, hart=.2); o.append(q); o.append(fest(lege(zyl(-6, 0, 128, 0, n), t, P[-4 if lod == 0 else -2]), Mt.dark))
    if lod == 0: o.append(fest(lege(kring([(120, -30), (154, -30), (160, 0), (154, 30), (120, 30)], 40), norm(P[3] - P[2]), P[5]), Mt.alu)); o.append(fest(lege(summe(kasten((0, 0, -120), (34, 6, 120), 2), kasten((0, 0, -120), (4, 40, 110), 1)), t, P[-1] - t * 60), Mt.brake))
    # Mastverkleidung und Taumelscheibe (steht still)
    o.append(fest(kdreh([(210, 2330), (176, 2400), (132, 2452), (104, 2480), (98, 2500)], 44 if lod == 0 else 12, 'y', (0, 0, NABE[2])), LACK, 40))
    if lod == 0:
        o.append(fest(kdreh([(92, 2496), (92, 2512), (84, 2520), (70, 2522), (70, 2600)], 36, 'y', (0, 0, NABE[2])), SCHWARZ)); o.append(fest(kring([(74, 2628), (176, 2628), (182, 2634), (182, 2650), (176, 2656), (74, 2656)], 48, 'y', (0, 0, NABE[2])), Mt.alu))
        for w in (20, 140, 260): c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); a, b = NABE * [0, 0, 1] + [c * 116, 2440, s * 116], NABE * [0, 0, 1] + [c * 152, 2634, s * 152]; o += [schlauch(np.array([a, a * .45 + b * .55]), 15, SCHWARZ, 14), schlauch(np.array([a * .5 + b * .5, b]), 8.5, STAHL, 12), fest(lege(kdreh([(0, -14), (13, -10), (16, 0), (13, 10), (0, 14)], 16), (0, 1, 0), b), Mt.brake)]
    return o
# ---------------- Hauptrotor (eigene Drehung um NABE) -------------------------------------------------------------------------------
def profil(t, n=26, d=.12): # symmetrisch gewölbtes Blattprofil, Sehne 1, Nase bei +.25
    a = np.linspace(0, np.pi, n // 2 + 1); x = .5 * (1 - np.cos(a)); y = 5 * d * (.2969 * np.sqrt(x) - .126 * x - .3516 * x ** 2 + .2843 * x ** 3 - .1036 * x ** 4); w = .018 * np.sin(np.pi * x); O = np.column_stack([.25 - x, w + y]); U_ = np.column_stack([.25 - x, w - y])[::-1][1:-1]; return np.vstack([O, U_]) * t
def blatt(lod, R0=560, R1=4900, sehne=262, verw=(9, -2.5), haengt=70): # Rotorblatt entlang +x: Verwindung, gepfeilte Spitze
    o = []; n = 26 if lod == 0 else 10 if lod == 1 else 4; X = np.concatenate([np.array([R0, R0 + 90, R0 + 260]), np.linspace(1100, 4500, 12 if lod == 0 else 3), np.array([4640, 4740, 4820, 4872, 4900]) if lod == 0 else np.array([4900.])]); R_ = []
    for x in X:
        u = (x - R0) / (R1 - R0); c = np.interp(x, [R0, R0 + 90, R0 + 260, 4600, 4760, 4860, 4900], [120, 150, sehne, sehne, sehne * .86, sehne * .52, sehne * .30]); s = np.interp(x, [R0, 4600, 4760, 4860, 4900], [0, 0, -26, -86, -120]); w = np.radians(np.interp(u, [0, 1], verw)); P = profil(c, n, .30 if x < R0 + 50 else .17 if x < R0 + 200 else .125); z, y = P[:, 0] + s, P[:, 1]; R_.append(np.column_stack([np.full(len(P), x), y * np.cos(w) + z * np.sin(w) - haengt * u ** 2.2 + 26 * u, z * np.cos(w) - y * np.sin(w)]))
    q = loft(np.array(R_), SCHW, True); return q
def rotor(lod=0): # um den Ursprung, Achse y; vier Blätter → (Kopf, Blätter)
    o = []; bl = []; n = 40 if lod == 0 else 10; B = blatt(lod); an = [];
    if lod < 2: G = [(4560, 4640, LACK2), (4640, 4720, Mt.reverse), (4720, 4900, LACK2)]
    else: G = []
    teil_ = lambda a, b: B ^ kasten(((a + b) / 2, 0, 0), ((b - a) / 2, 400, 600), 0); T = [(ohne(B, kasten((4760, 0, 0), (200, 400, 600), 0)) if G else B, SCHW)] + [(teil_(a, b), m) for a, b, m in G]
    if lod == 0: K = B ^ kasten((2900, 0, 150), (1560, 400, 98), 0); T[0] = (ohne(T[0][0], kasten((2900, 0, 150), (1560, 400, 98), 0)), SCHW); T.append((K, STAHL)) # Kantenschutz aus Edelstahl
    for i in range(4):
        d = lambda M: um(M, 'y', 90 * i)
        for M, m in T: bl.append(fest(d(M), m, 40))
        if lod == 0:
            bl.append(fest(d(summe(kasten((3300, 8, -196), (120, 1.2, 34), .4), kasten((2100, 22, -196), (70, 1.2, 26), .4))), Mt.alu)) # Trimmbleche
            R_ = np.array([np.column_stack([np.full(24, x), p[:, 1] + y, p[:, 0]]) for x, b, h, r, y in ((60, 74, 30, 18, 0), (150, 58, 26, 18, 0), (240, 46, 20, 16, 2), (360, 52, 18, 14, 5), (470, 66, 24, 18, 8), (560, 70, 30, 20, 9), (640, 62, 27, 20, 9)) for p in [rund(b, h, r, 5)]]); o.append(fest(d(loft(R_, SCHWARZ)), SCHWARZ, 44)) # Blattarm
            o.append(fest(d(summe(kasten((590, 10, 0), (62, 42, 58), 12), zyl(-58, 74, 17, 3, 24, 'y', (566, 0, 26)), zyl(-58, 74, 17, 3, 24, 'y', (566, 0, -26)))), Mt.alu)); o += [fest(d(lege(sechskant(15), (0, 1, 0), (566, 74, z))), Mt.brake) for z in (26, -26)]
            o.append(fest(d(summe(loft(np.array([np.column_stack([kreis(1, 16)[:, 0] * a + 330, kreis(1, 16)[:, 1] * a, np.full(16, z)]) for z, a in ((30, 24), (120, 18), (170, 20))]), SCHWARZ), zyl(-16, 16, 21, 3, 20, 'y', (330, 0, 172)))), SCHWARZ)); a = np.array([330, -14, 172.]); b = np.array([118, -352, 122.]); A = drehung('y', np.pi / 2 * i); f = lambda p: A @ p # Steuerhorn und Stoßstange
            o += [schlauch(np.array([f(a), f(b)]), 9, STAHL, 12), fest(d(lege(kdreh([(0, -15), (13, -11), (16, 0), (13, 11), (0, 15)], 16), (0, 1, 0), a)), Mt.brake), fest(d(lege(kdreh([(0, -15), (13, -11), (16, 0), (13, 11), (0, 15)], 16), (0, 1, 0), b)), Mt.brake), schlauch(np.array([f(a * .62 + b * .38), f(a * .38 + b * .62)]), 14, Mt.alu, 14)]
        else: o.append(fest(d(kasten((330, 0, 0), (310, 24 if lod == 1 else 30, 46), 0)), SCHWARZ))
    o.append(fest(kdreh([(46, -480), (46, -60), (92, -48), (104, -34), (104, 40), (84, 58), (62, 64), (50, 96), (22, 108), (0, 110)] if lod == 0 else [(46, -480), (46, -40), (110, -34), (100, 60), (0, 100)], n, 'y'), Mt.alu if lod else SCHWARZ, 40))
    if lod == 0:
        o += bolz([(np.cos(a) * 74, 60, np.sin(a) * 74) for a in np.arange(8) / 8 * 2 * np.pi], (0, 1, 0), 8, sechskant); o.append(fest(kring([(60, -372), (150, -372), (156, -366), (156, -346), (150, -340), (60, -340)], 44, 'y'), SCHWARZ)); 
        for w in (45, 225): L1 = platte(rundweg([(44, -196), (52, -168), (168, -246), (176, -262), (164, -272), (150, -270), (60, -214)], [6, 10, 14, 10, 10, 10, 8], 4), -15, 15, 3, 'z'); L2 = platte(rundweg([(176, -262), (172, -244), (156, -244), (112, -330), (112, -348), (136, -348)], [8, 10, 10, 6, 0, 0], 4), -11, 11, 3, 'z'); o += [fest(um(L1, 'y', w), Mt.alu), fest(um(L2, 'y', w), Mt.alu), fest(um(zyl(-21, 21, 9, 2, 16, 'z', (163, -258, 0)), 'y', w), Mt.brake)]
        o.append(fest(kring([(44, -218), (58, -214), (60, -206), (60, -172), (56, -164), (44, -160)], 36, 'y'), SCHWARZ))
    return eins(o), eins(bl)
def heckrotor(lod=0): # um den Ursprung, Achse x; zwei Blätter → (Kopf, Blätter)
    o = []; bl = []; n = 24 if lod == 0 else 8; X = np.array([110, 170, 240, 420, 640, 740, 776, 790.] if lod == 0 else [110, 240, 790.]); R_ = []
    for x in X: u = x / 790; c = np.interp(x, [110, 170, 240, 740, 776, 790], [56, 80, 136, 136, 104, 70]); w = np.radians(12 - 12 * u); P = profil(c, 20 if lod == 0 else 6, .13 if x > 200 else .22); R_.append(np.column_stack([P[:, 1] * np.cos(w) + P[:, 0] * np.sin(w), np.full(len(P), x), P[:, 0] * np.cos(w) - P[:, 1] * np.sin(w)]))
    B = loft(np.array(R_), SCHW); T = [(B, SCHW)] if lod == 2 else [(ohne(B, kasten((0, 660, 0), (200, 40, 300), 0)), SCHW), (B ^ kasten((0, 660, 0), (200, 40, 300), 0), LACK2)]
    for i in range(2):
        for M, m in T: bl.append(fest(um(M, 'x', 180 * i), m, 40))
        if lod == 0: o.append(fest(um(summe(kasten((0, 90, 0), (17, 70, 26), 7), kasten((-22, 78, 44), (6, 14, 30), 3)), 'x', 180 * i), Mt.alu)); o.append(fest(um(summe(*[lege(sechskant(8), (1, 0, 0), (17, y, 0)) for y in (118, 146)]), 'x', 180 * i), Mt.brake)); a = drehung('x', np.pi * i); o.append(schlauch(np.array([a @ np.array([-24, 78, 70.]), a @ np.array([-104, 40, 62.])]), 6, STAHL, 10))
    o.append(fest(kdreh([(24, -200), (24, -30), (40, -24), (40, 22), (30, 32), (0, 36)] if lod == 0 else [(26, -200), (38, 30), (0, 36)], n, 'x'), SCHWARZ))
    if lod == 0: o.append(fest(kring([(26, -116), (62, -112), (66, -100), (62, -90), (26, -86)], 28, 'x'), Mt.alu))
    return eins(o), eins(bl)
# ---------------- Heck: gegabeltes Seitenleitwerk, Sichelflügel ---------------------------------------------------------------------
def flosse(S, lod, m, d=.13): # Flosse aus Schnitten [(y, z vorn, Tiefe, x)]: symmetrisches Profil
    S = np.asarray(S, float); k = PchipInterpolator(S[:, 0], S[:, 1:]); Y = np.linspace(S[0, 0], S[-1, 0], 18 if lod == 0 else 5) if lod < 2 else S[[0, -1], 0]; n = 26 if lod == 0 else 8; R_ = []
    for y in Y: v, t, x = k(y); P = profil(t, n, d); R_.append(np.column_stack([P[:, 1] * 1.0 + x - .0, np.full(len(P), y), P[:, 0] - .25 * t + v]))
    return loft(np.array(R_), m)
def leitwerk(lod, H):
    o = []; o1 = [(1800, -5640, 900, 0), (2100, -5830, 780, 0), (2500, -6120, 610, 0), (2820, -6400, 452, 0), (3010, -6590, 320, 0), (3078, -6690, 214, 0)]; u1 = [(1800, -5640, 900, 0), (1600, -5830, 742, 0), (1330, -6080, 520, 0), (1130, -6290, 310, 0), (1062, -6380, 214, 0)][::-1]
    a, b = flosse(o1, lod, -1), flosse(u1, lod, -1)
    if lod == 0:
        g = lambda y0, s=0: kasten((0, y0, -6300), (200, 1.6, 900), 0); r = um(kasten((0, 2500, -6500), (200, 420, 1.8), 0), 'x', -35, (0, 2500, -6500)); a = ohne(a, r ^ kasten((0, 2560, -6400), (300, 330, 800), 0)) if False else a
    st = pris([(-5500, 2280), (-6200, 2700), (-7200, 3300), (-7200, 3600), (-5500, 3600)] if False else [(-5700, 2360), (-7100, 2900), (-7100, 3300), (-5700, 3300)]); o += [fest(ohne(a, st), LACK, 40), fest(a ^ st, LACK2, 40), fest(b, LACK2, 40)]
    # Sichelflügel: Hinterkante und Vorderkante gebogen wie beim Mauersegler
    n = 26 if lod == 0 else 8 if lod == 1 else 4; U_ = np.linspace(-1, 1, 41 if lod == 0 else 11 if lod == 1 else 5); R_ = []
    for u in U_: a_ = abs(u); t = 430 * (1 - .74 * a_ ** 1.5) * max(1 - a_ ** 16, .25); v = -4300 - 470 * a_ ** 2.1; P = profil(t, n, .115); R_.append(np.column_stack([np.full(len(P), u * 1180), -P[:, 1] + 1752 + 46 * a_ ** 2, P[:, 0] - .25 * t + v]))
    F_ = loft(np.array(R_)); k = lambda a: kasten((0, 1760, -4700), (a, 300, 900), 0)
    if lod < 2: o += [fest(F_ ^ k(760), LACK, 40), fest(ohne(F_, k(760)), LACK2, 40)]
    else: o.append(fest(F_, LACK, 40))
    if lod < 2:
        for s in (1, -1): # Positionslichter an den Flügelspitzen
            c = np.array([s * 1182, 1799, -4822.]); o.append(fest(schieb(loft(np.array([np.column_stack([np.full(14, s * x), kreis(1, 14)[:, 1] * h, kreis(1, 14)[:, 0] * w]) for x, h, w in ((-6, 15, 44), (6, 15, 44), (20, 12, 36), (30, 6, 20), (33, 1, 4))][::s])), c), ROT if s > 0 else GRUEN))
        o.append(fest(lege(kdreh([(16, -10), (16, 6), (12, 18), (5, 25), (0, 26)], 20 if lod == 0 else 8), (0, .1, -1), (0, 3052, -6886)), WEISS)); q = np.array([0, 3088, -6796.]); o.append(fest(schieb(kdreh([(30, -16), (30, 0), (26, 4)], 24 if lod == 0 else 8, 'y'), q), SCHW)); o.append(fest(schieb(kdreh([(25, 3), (25, 26), (20, 40), (10, 48), (0, 50)], 24 if lod == 0 else 8, 'y'), q), BLITZR))
    # Heckrotorgetriebe und Sporn
    n = 32 if lod == 0 else 8; g = HECKR * [0, 1, 1]; o.append(fest(kdreh([(112, -96), (118, -60), (118, 40), (104, 84), (64, 100), (44, 104), (40, 150)] if lod == 0 else [(112, -96), (112, 60), (44, 100), (40, 150)], n, 'x', (0, g[1], g[2])), SCHWARZ)); o.append(schlauch(weg([(0, 1290, -6240), (0, 1100, -6330), (0, 1000, -6480), (0, 975, -6640), (0, 1010, -6800)], 16 if lod == 0 else 4), 15, SCHW, 12 if lod == 0 else 5))
    if lod == 0:
        o += bolz([(118 if False else 100, g[1] + np.cos(a) * 84, g[2] + np.sin(a) * 84) for a in np.arange(8) / 8 * 2 * np.pi], (1, 0, 0), 7, sechskant); o.append(fest(lege(kdreh([(20, 0), (20, 5), (12, 9), (0, 9)], 20), (-1, 0, 0), (-116, g[1], g[2])), Mt.alu)); o.append(fest(lege(kring([(17, 0), (24, 0), (24, 6), (17, 6)], 24), (-1, .2, 0), (-106, g[1] + 62, g[2])), STAHL))
        W2 = np.array([(0, float(_P(z)[1]) + a, z) for z, a in zip(np.linspace(-2300, -5760, 60), np.interp(np.arange(60), [0, 4, 52, 59], [-24, 14, 14, 40]))]); o.append(fest(kzug(W2, rund(46, 34, 26, 5), (0, 1, 0)), LACK, 40)); # Wellentunnel auf dem Ausleger
        for z in (-2900, -3500, -4600, -5150): y = float(np.interp(-z, -W2[:, 2], W2[:, 1])); o.append(fest(schieb(kring([(0, 0), (0, 0)], 3) if False else ohne(platte(rund(49, 37, 28, 6), -9, 9, 1, 'z'), platte(rund(44, 32, 24, 6), -20, 20, 0, 'z')), (0, y, z)), Mt.alu))
        for z, l in ((-3650, 330), (-2650, 250)): c = punkt(H, (0, 1500, z), (0, -1, 0)); o.append(fest(platte(rundweg(np.array([(z + 90, c[1] + 12), (z + 34, c[1] - l * .6), (z - 26, c[1] - l * .6), (z - 60, c[1] + 12)], float), [0, 24, 14, 0], 5), -7, 7, 4), SCHW)) # Flossenantennen
        yt = lambda z: float(_P(z)[1]) + 47; a = yt(-3260); o.append(schlauch(np.array([(0, a + 14, -3260), (0, a + 260, -3330), (0, a + 560, -3440)]), np.array([5, 4, 2.4]), SCHW, 8)); o.append(fest(kdreh([(16, a - 2), (15, a + 20), (8, a + 40), (6, a + 54)], 16, 'y', (0, 0, -3260)), SCHW)); c = np.array([0, yt(-2850), -2850.]); o.append(fest(schieb(kdreh([(48, 0), (46, 14), (34, 24), (0, 28)], 32, 'y'), c), GEL))
    return o
# ---------------- Kufen -------------------------------------------------------------------------------------------------------------
def kufen(lod):
    o = []; k = 40 if lod == 0 else 8; n = 16 if lod == 0 else 6
    for s in (1, -1):
        o.append(schlauch(weg([(s * 1000, 40, -1560), (s * 1000, 40, -900), (s * 1000, 40, 0), (s * 1000, 40, 900), (s * 1000, 42, 1420), (s * 1000, 84, 1720), (s * 1000, 178, 1924), (s * 1000, 296, 2030)], k), 35, SCHW, n))
        if lod < 2: o.append(fest(lege(kdreh([(35, 0), (30, 12), (0, 16)], n), (0, 0, -1), (s * 1000, 40, -1558)), SCHW)); o.append(fest(lege(kdreh([(35, 0), (30, 12), (0, 16)], n), (0, .74, .66), (s * 1000, 295, 2029)), SCHW))
        for z, y0 in ((980, 452), (-640, 470)): # Kufenträger mit Tropfenverkleidung
            P = weg([(s * 300, y0, z), (s * 560, y0 - 28, z), (s * 780, y0 - 130, z), (s * 920, y0 - 278, z), (s * 990, 78, z)], 18 if lod == 0 else 5); t = profil(126, 22 if lod == 0 else 6, .36); t = np.column_stack([t[:, 1], t[:, 0] + 0]); h = hochweg(P, (0, 0, 1)); o.append(fest(kzug(P, t, (0, 0, 1)), LACK, 40))
            if lod == 0: o.append(fest(schieb(um(kring([(36, -56), (43, -56), (46, -50), (46, 50), (43, 56), (36, 56)], 28, 'z'), 'z', 0), (s * 1000, 40, z)), Mt.alu)); o += bolz([(s * 1000, 85, z + d) for d in (-34, 34)], (0, 1, 0), 6, inbus)
        if lod == 0:
            for a, b in ((-1500, -900), (-300, 500), (1000, 1480)): o.append(fest(platte(rund(20, (b - a) / 2, 8, 3, (s * 1000, (a + b) / 2)), 1, 8, 1.5, 'y'), STAHL)) # Verschleißschienen
            o.append(fest(ohne(kasten((s * 930, 330, 330), (78, 7, 430), 3), *[kasten((s * 930, 339, z), (62, 4, 7), 0) for z in range(-60, 721, 26)]), Mt.alu)); 
            for z in (-40, 700): o.append(schlauch(weg([(s * 996, 70, z), (s * 990, 200, z), (s * 950, 322, z)], 10), 11, SCHW, 12)); o.append(schlauch(weg([(s * 900, 324, z), (s * 760, 440, z), (s * 610, 610, z)], 10), 9, SCHW, 12))
            for z in (-1010,): o.append(fest(summe(kasten((s * 1000, 84, z), (12, 16, 40), 4), zyl(-30, 30, 9, 2, 16, 'x', (s * 1000, 92, z))), Mt.alu))
        else: o.append(fest(kasten((s * 930, 330, 330), (78, 7, 430), 0), Mt.alu)) if lod == 1 else None
    return o
# ---------------- Kabine ------------------------------------------------------------------------------------------------------------
FB = 566. # Bodenbelag
def sitz(x, z, lod): # Pilotensitz: Kasten, Schale, Polster, Kopfstütze, Gurte
    o = [fest(ohne(kasten((x, 690, z), (212, 126, 236), 18 if lod == 0 else 0), kasten((x, 660, z + 210), (150, 60, 60), 12 if lod == 0 else 0)), SCHW)]; H0 = np.array([x, 838, z - 222.]); k = lambda M: kipp(M, 9, H0)
    o.append(fest(kissen((x, 812, z), (244, 26, 254), 22, 0, SCHW, lod), SCHW)); o.append(fest(pfeifen((x, 856, z + 8), (166, 40, 214), 5, 'z', r=22, lod=lod, m=SCHWL), SCHWL, 40)); o.append(fest(summe(*[kissen((x + q * 204, 862, z + 4), (42, 50, 234), 32, 4, COGNAC, lod) for q in (1, -1)], kissen((x, 848, z + 232), (244, 42, 40), 32, 3, COGNAC, lod)), COGNAC, 40))
    o.append(fest(k(kissen((x, 1150, z - 292), (240, 330, 24), 22, 0, SCHW, lod)), SCHW)); o.append(fest(k(pfeifen((x, 1130, z - 250), (158, 236, 40), 7, 'x', r=20, lod=lod, m=SCHWL)), SCHWL, 40)); o.append(fest(k(summe(*[kissen((x + q * 200, 1130, z - 242), (46, 254, 52), 34, 0, COGNAC, lod) for q in (1, -1)], kissen((x, 1412, z - 256), (212, 42, 46), 34, 0, COGNAC, lod))), COGNAC, 40)); o.append(fest(k(kissen((x, 1560, z - 256), (132, 84, 44), 34, 0, SCHWL, lod)), SCHWL, 40))
    if lod == 0:
        for q in (1, -1):
            o.append(fest(k(zyl(1450, 1500, 8, 0, 14, 'y', (x + q * 60, 0, z - 262))), STAHL)); A = drehung('x', -np.radians(9)); f = lambda p: A @ (np.asarray(p, float) - H0) + H0
            P = weg([f((x + q * 74, 1462, z - 268)), f((x + q * 78, 1440, z - 204)), f((x + q * 84, 1240, z - 196)), f((x + q * 78, 1010, z - 184)), (x + q * 40, 910, z - 130), (x + q * 22, 902, z - 96)], 24); o.append(fest(kzug(P, rund(23, 1.3, 1, 2), (q * .1, .5, 1)), Mt.rubber)) # Schultergurte
            P = weg([(x + q * 236, 830, z - 190), (x + q * 200, 912, z - 150), (x + q * 90, 908, z - 104), (x + q * 26, 902, z - 94)], 16); o.append(fest(kzug(P, rund(23, 1.3, 1, 2), (0, 1, .2)), Mt.rubber))
        o.append(fest(lege(summe(kdreh([(34, 0), (34, 9), (28, 14), (0, 15)], 28), kasten((0, 0, 15), (17, 4, 3), 1.5)), (0, .93, .36), (x, 904, z - 92)), STAHL)); o.append(fest(platte(rund(212, 20, 12, 4, (x, 700)), z + 235, z + 240, 1, 'z'), Mt.alu))
    return o
def rueckbank(lod):
    o = [fest(platte(rundweg([(-556, FB - 2), (-120, FB - 2), (-108, 600), (-108, 770), (-124, 786), (-556, 786)], [0, 0, 16, 14, 14, 0], 4 if lod == 0 else 1), -640, 640, 0), SCHW, 40)]
    for x in (-420, 0, 420):
        o.append(fest(pfeifen((x, 822, -322), (205, 40, 206), 6, 'x', r=22, lod=lod, m=SCHWL), SCHWL, 40)); o.append(fest(kissen((x, 816, -110), (205, 40, 34), 28, 3, COGNAC, lod), COGNAC, 40)); L = (x, 850, -500); o.append(fest(kipp(pfeifen((x, 1090, -524), (200, 240, 36), 6, 'x', r=20, lod=lod, m=SCHWL), 6, L), SCHWL, 40)); o.append(fest(kipp(kissen((x, 1370, -520), (190, 36, 40), 32, 0, COGNAC, lod), 6, L), COGNAC, 40)); o.append(fest(kipp(kissen((x, 1482, -520), (118, 66, 36), 30, 0, SCHWL, lod), 6, L), SCHWL, 40))
        if lod == 0:
            for q in (1, -1): P = weg([(x + q * 170, 850, -480), (x + q * 120, 884, -400), (x + q * 40, 874, -330), (x + q * 14, 870, -318)], 14); o.append(fest(kzug(P, rund(23, 1.3, 1, 2), (0, 1, .1)), Mt.rubber))
            o.append(fest(schieb(kasten((0, 0, 0), (26, 7, 18), 4), (x, 874, -316)), STAHL))
    return o
def uhr(h, x, y, r, art, w): # Rundinstrument auf der Tafel: Ring, Zifferblatt, Skala, Zeiger
    K_ = lambda M: h(M, x, y); o = [fest(K_(kring([(r - 8, 0), (r, 0), (r, 5), (r - 2, 8), (r - 6, 8), (r - 8, 4)], 36)), SCHW), fest(K_(zyl(-3, 1.4, r - 7, 0, 36)), Mt.dark)]
    if art == 'horizont':
        c = kr(r - 9, n=48); oben = c ^ cs(eck(80, 40, 0, (0, 40))); unten = c ^ cs(eck(80, 40, 0, (0, -40))); o += [fest(K_(um(platte(umr(oben), 1.4, 2.4, 0, 'z'), 'z', w)), HIMMELB), fest(K_(um(platte(umr(unten), 1.4, 2.4, 0, 'z'), 'z', w)), Mt.wood), fest(K_(um(kasten((0, 0, 2.6), (r - 10, .8, .5), 0), 'z', w)), GEL), fest(K_(summe(kasten((-r * .42, 0, 4), (r * .2, 1.2, .5), 0), kasten((r * .42, 0, 4), (r * .2, 1.2, .5), 0), zyl(3.4, 4.6, 1.8, 0, 10))), Mt.turn)]; return o
    a = np.radians(np.linspace(-140, 140, 25)); o.append(fest(K_(summe(*[um(kasten((0, r - 13, 1.7), (.7 if i % 4 else 1.3, 2.2 if i % 4 else 4.2, .5), 0), 'z', -np.degrees(q)) for i, q in enumerate(a)])), GEL)); b = a[15:20]; o.append(fest(K_(summe(*[um(kasten((0, r - 9.6, 1.7), ((r - 9) * .105, 1.1, .5), 0), 'z', -np.degrees(q)) for q in b])), GRUEN if art == 'gruen' else Mt.turn)); o.append(fest(K_(summe(um(kasten((0, (r - 14) * .42, 3.6), (1, (r - 14) * .56, .5), .3), 'z', w), zyl(1.5, 5, 4.2, 1, 14))), GEL if art != 'rot' else Mt.sattel)); return o
def tafel_(lod): # Instrumententafel mit Mittelkonsole
    o = []; f = 5 if lod == 0 else 1; n = norm(np.array([0, .30, -.954])); hoch = np.array([0, .954, .30]); c = np.array([0, 1072, 1330.]); h = lambda M, x=0, y=0, z=0: lege(schieb(M, (x, y, z)), n, c, hoch)
    U_ = rundweg(np.array([(-560, 118), (560, 118), (586, 60), (520, -60), (250, -120), (196, -232), (-196, -232), (-250, -120), (-520, -60), (-586, 60)], float)[::-1], [50, 60, 90, 70, 60, 60, 70, 90, 60, 50], f); o.append(fest(h(platte(ccw(U_), -110, 0, (0, 4) if lod == 0 else 0, 'z')), SCHW, 40))
    # Blendschutz: gewölbte Haube über der Tafel
    R_ = np.array([np.column_stack([np.full(len(p), x), p[:, 1], p[:, 0]]) for x in np.linspace(-606, 606, 25 if lod == 0 else 5) for a in [abs(x) / 606] for p in [rundweg(np.array([(1262, 1222 - 40 * a ** 2), (1500 - 120 * a ** 2.4, 1230 - 66 * a ** 2), (1640 - 210 * a ** 2.4, 1170 - 60 * a ** 2), (1640 - 210 * a ** 2.4, 1110 - 40 * a ** 2), (1350, 1194 - 44 * a ** 2), (1262, 1203 - 40 * a ** 2)], float), [9, 60, 30, 10, 30, 9], 4 if lod == 0 else 1)]]); o.append(fest(loft(R_, SCHW), SCHW, 40))
    k = np.array([(1290, 880), (1070, 700), (1010, 640), (1010, FB - 2), (1420, FB - 2), (1420, 900)], float); o.append(fest(platte(rundweg(k, [40, 60, 40, 0, 0, 20], f), -150, 150, 8 if lod == 0 else 0), SCHW, 40)) # Mittelkonsole
    if lod: o += [tafelbild(c + W.richt(n, hoch) @ np.array([x, 14, 2.]), n, hoch, 292, 156, m) for x, m in ((346, PFD), (-346, EICAS))]; return o
    for x, b in ((-346, 292), (346, 292)): o.append(fest(h(ohne(platte(rund(b / 2 + 14, 92, 14, 5), -4, 14, (0, 4), 'z'), platte(rund(b / 2, 78, 5, 4), 6, 40, 0, 'z')), x, 14), SCHW)); o.append(tafelbild(c + W.richt(n, hoch) @ np.array([x, 14, 7.]), n, hoch, b, 156, PFD if x > 0 else EICAS)); o += [fest(h(platte(rund(9, 5, 2, 3, (x - b / 2 + 24 + i * (b - 48) / 6, -73)), 8, 17, 1, 'z')), Mt.dark) for i in range(7)]
    for x, y, a, w in ((-112, 62, 'gruen', 60), (0, 62, 'horizont', 6), (112, 62, 'gruen', 24), (-112, -44, 'weiss', -70), (0, -44, 'gruen', 88), (112, -44, 'rot', -20)): o += uhr(h, x, y, 48, a, w)
    for i in range(8): x = -168 + i * 48; o.append(fest(h(platte(rund(19, 8, 2, 2, (x, 102)), -2, 3, .6, 'z')), Mt.dark)); o.append(fest(h(kasten((x, 102, 3.4), (15, 4.6, .4), 0)), ROT if i in (0,) else Mt.turn if i in (2, 5) else GRUEN if i in (7,) else Mt.piano)) # Warnfeld
    nk = norm(np.array([0, .77, -.64])); hk = np.array([0, .64, .77]); ck = np.array([0, 792, 1184.]); hh = lambda M, x=0, y=0, z=0: lege(schieb(M, (x, y, z)), nk, ck, hk) # Funk und Schalter auf der Schräge
    for y, m in ((74, FUNK), (6, FUNK), (-62, Mt.piano)): o.append(fest(hh(platte(rund(118, 29, 5, 3), -4, 5, (0, 1.5), 'z'), 0, y), SCHW)); o.append(tafelbild(ck + W.richt(nk, hk) @ np.array([0, y + 5, 5.6]), nk, hk, 118, 30, m)); o += [fest(hh(summe(kdreh([(13, 4), (13, 15), (10, 18)], 20, 'z'), kdreh([(7, 17), (7, 25), (5, 27)], 16, 'z')), q * 92, y), Mt.dark) for q in (1, -1)]; o += [fest(hh(kasten((-44 + i * 22, y - 18, 6), (8, 4, 2), 1)), Mt.alu) for i in range(5)]
    for q in (1, -1): o.append(fest(schieb(kdreh([(30, 0), (30, 3), (24, 5), (0, 5)], 24, 'y'), (q * 560, 1224, 1420)), Mt.dark))
    q = np.array([0, 1246, 1530.]); o.append(fest(summe(kdreh([(40, -14), (38, 4), (30, 12)], 28, 'y', q)), SCHW)); o.append(netz.kugel((q + [0, 34, 0]) * .001, .031, Mt.piano, 22, 14)); o.append(fest(kring([(30, 8), (34, 8), (34, 14), (31, 15)], 28, 'y', q), Mt.alu)) # Kompass
    return o
KNUEPPEL = np.array([340., FB, 980.]); HEBEL = [np.array([-52., 640, 280.]), np.array([618., 640, 280.])] # Lager der Steuerknüppel (beide Seiten) und der Blatthebel (Pilot rechts, Begleiter links)
def knueppel(lod=0): # Steuerknüppel, Lager im Ursprung, z nach vorn
    o = []; n = 12 if lod == 0 else 5; P = weg([(0, 0, 0), (0, 64, 12), (0, 164, -10), (0, 254, -70), (0, 334, -124), (0, 384, -144)], 24 if lod == 0 else 6); o.append(schlauch(P, 14, SCHW, n)); g = lambda M: lege(M, (0, .97, -.20), (0, 380, -144), (0, .2, .97))
    o.append(fest(g(loft(np.array([np.column_stack([rund(a, b, min(a, b) * .85, 4 if lod == 0 else 1), np.full(20 if lod == 0 else 8, z)]) + [0, d, 0] for z, a, b, d in ((-6, 17, 19, 0), (10, 19, 22, 0), (50, 18, 21, 2), (92, 20, 23, 4), (112, 25, 30, 6), (134, 26, 31, 6), (146, 20, 24, 6))]), SCHW)), SCHW, 60))
    if lod == 0: o.append(fest(g(kasten((0, 30, 96), (8, 7, 13), 4)), Mt.sattel)); o += [fest(g(zyl(144, 152, 5.5, 1.5, 14, 'z', (a, b, 0))), Mt.dark if i else Mt.sattel) for i, (a, b) in enumerate(((-10, 14), (10, 14), (0, -6)))]; o.append(schlauch(weg([(0, 380, -132), (4, 320, -96), (10, 200, -10), (8, 80, 30), (0, 20, 16)], 24), 3.2, Mt.rubber, 7))
    return eins(o)
def hebel(lod=0): # Blatthebel, Lager im Ursprung
    o = []; n = 12 if lod == 0 else 5; b = np.array([0, 210, 400.]); a = np.zeros(3); t = norm(b); o.append(schlauch(np.array([a, b]), 15, SCHW, n)); o.append(fest(lege(kdreh([(22, -150), (24, -140), (24, -20), (22, -10)], 20 if lod == 0 else 8), t, b), Mt.rubber)); o.append(fest(lege(kasten((0, 0, 30), (30, 24, 42), 9 if lod == 0 else 0), t, b), SCHW))
    if lod == 0:
        for i in range(9): o.append(fest(lege(kring([(23, -138 + i * 13), (26, -136 + i * 13), (23, -132 + i * 13)], 20), t, b), Mt.rubber))
        o += [fest(lege(summe(zyl(20, 28, 5, 1, 12, 'z', (i * 18 - 18, 0, 0)), zyl(28, 40, 2.2, .6, 8, 'z', (i * 18 - 18, 0, 0))), (0, 1, -.35), b + t * 30), Mt.alu) for i in range(3)]
    return eins(o)
def steuer(lod): # Pedale, Faltenbälge und Lagerkästen (für beide Sitze)
    o = []; n = 12 if lod == 0 else 5
    for s in (-1, 1):
        x = s * 340; h = HEBEL[0 if s < 0 else 1]
        if lod == 0: o.append(fest(schieb(kdreh([(52, 0), (50, 10), (36, 30), (22, 46), (18, 54)], 24, 'y'), (x, FB - 2, KNUEPPEL[2])), Mt.rubber)); o.append(fest(schieb(kasten((0, 0, 0), (24, 70, 90), 10), (h[0], 602, h[2] - 10)), SCHW))
        for q in (1, -1): # Pedale
            c = np.array([x + q * 92, 706, 1236 + (12 if q > 0 else -12)]); o.append(fest(lege(platte(rund(44, 62, 10, 4 if lod == 0 else 1), -4, 4, 2 if lod == 0 else 0, 'z'), (0, .42, -.9), c), Mt.alu)); o.append(schlauch(np.array([c + [0, 0, 6], c + [0, -70, 40], [c[0], FB, c[2] + 30]]), 9, SCHW, n))
            if lod == 0: o.append(fest(lege(summe(*[kasten((0, i * 17 - 42, 5), (38, 3.4, 2.4), 1) for i in range(6)]), (0, .42, -.9), c), Mt.rubber))
        if lod: o += [knueppel(lod).bewegt(np.eye(3), tuple(KNUEPPEL * [s, 1, 1] * .001)), hebel(lod).bewegt(np.eye(3), tuple(h * .001))]
    return o
def kabine(lod=0):
    o = []; I = huelle(17, -556, lod=lod, m=Mt.teppich); o.append(fest(I ^ kasten((0, FB - 6, 900), (1500, 6, 3000), 0), Mt.teppich)); o.append(fest(I ^ kasten((0, 1200, -552), (1500, 1200, 6), 0), Mt.himmel))
    for s in (1, -1): o += [q.bewegt(np.eye(3), (0, -.07, 0)) for q in sitz(s * 340, 420, lod)]
    o += rueckbank(lod) + tafel_(lod) + steuer(lod)
    if lod == 0:
        # Mittelsteg der Frontscheibe innen, Dachkonsole, Feuerlöscher, Kopfhörer, Türgriffe
        Z = np.linspace(2260, 860, 26); P = np.array([(0, float(_P(z)[1]) - 13, z) for z in Z]); o.append(fest(kzug(P, rund(15, 9, 5, 3), (0, 1, 0)), SCHW)); o.append(fest(platte(rundweg([(460, 1950), (860, 1880), (860, 1836), (800, 1816), (500, 1846), (460, 1870)], [0, 0, 16, 26, 26, 16], 5), -78, 78, 8), SCHW, 40))
        for i in range(4):
            for j in (-44, 0, 44): z = 540 + i * 76; y = 1846 - (z - 500) * .1; o.append(fest(lege(summe(kdreh([(8, 0), (8, 4), (6, 6)], 14), schlauch_(26)), (0, -1, -.1), (j, y + 2, z)), Mt.alu))
        o.append(fest(kdreh([(48, 590), (48, 800), (42, 824), (18, 836), (16, 860)], 28, 'y', (0, 0, 60)), Mt.sattel)); o.append(fest(summe(kasten((0, 868, 60), (14, 12, 24), 4), kasten((0, 886, 72), (9, 4, 46), 3)), SCHW)); o.append(fest(ohne(kasten((0, 700, 60), (54, 12, 54), 3), zyl(600, 800, 47, 0, 28, 'y', (0, 0, 60))), Mt.alu))
        for s in (1, -1):
            for z, zz in ((300, 96), (-360, 96)): x = s * (breite(z, 930) - 44); o.append(rohrzug([(x + s * 18, 930, z - zz), (x - s * 26, 930, z - zz + 24), (x - s * 26, 930, z + zz - 24), (x + s * 18, 930, z + zz)], 10, SCHW, 12, 24)); x = s * (breite(z, 650) - 40); o.append(fest(kasten((x, 715, z), (12, 66, 180), 10), SCHW))
            c = np.array([s * 150, 1500, 118.]); 
            for q in (1, -1): o.append(fest(lege(kdreh([(38, -14), (42, -6), (42, 8), (32, 16), (0, 18)], 26), (q, 0, 0), c + [q * 66, 0, 0]), SCHW)); o.append(fest(lege(kring([(20, -26), (38, -26), (42, -18), (38, -12), (20, -12)], 26), (q, 0, 0), c + [q * 66, 0, 0]), SCHWL))
            o.append(fest(kzug(np.array([c + [np.cos(a) * 80, np.sin(a) * 92, 0] for a in np.linspace(.12, np.pi - .12, 26)]), rund(9, 4, 3, 3), (0, 0, 1)), SCHW)); o.append(schlauch(weg([c + [66, -20, 18], c + [60, -70, 60], c + [20, -84, 82]], 12), 3, SCHW, 6)); o.append(fest(schieb(kasten((0, 0, 0), (10, 8, 9), 5), c + [18, -84, 82]), SCHW)); o.append(fest(schieb(kasten((0, 96, 0), (12, 8, 40), 4), c), Mt.alu))
    return o
def schlauch_(l, r=2.4): return kdreh([(r * .8, 0), (r, l * .4), (r * 1.4, l), (0, l + 2)], 10)
# ---------------- Anbauteile an der Zelle --------------------------------------------------------------------------------------------
def anbau(lod, H):
    o = []; n = lambda k: k if lod == 0 else max(k // 3, 6)
    # Landescheinwerfer unter dem Bug, Staurohr, Griffe, Scharniere, Schriftzug
    for s in (1, -1): c = punkt(H, (s * 118, 700, 1980 if False else 1330), (0, -1, 0)); c = np.array([s * 150, c[1], 1330.]); o.append(fest(lege(ohne(kdreh([(76, -30), (76, 6), (70, 14)], n(32)), kdreh([(62, 2), (64, 30)], n(32))), (0, -.94, .34), c), SCHW)); o.append(fest(lege(kdreh([(62, 4), (50, 9), (0, 12)], n(32)), (0, -.94, .34), c), Mt.lens))
    if lod: 
        for s in (1, -1): o.append(beschriften(H, 'PC-SEG', 150, (-3080, 1716), s, Mt.trim, 'breit', 5, 90)) if lod == 1 else None
        return [q for q in o if q is not None]
    for s in (1, -1):
        o.append(schlauch(np.array([punkt(H, (s * 160, 880, 2100), (s * .3, 0, 1)) + [0, 0, -20], (s * 210, 868, 2330), (s * 212, 868, 2560)]), np.array([13, 11, 9]), STAHL, 12))
        for z, y in ((150, 940), (-640, 940)): # versenkte Türgriffe
            q = punkt(H, (s * 700, y, z), (s, 0, 0)); o.append(fest(lege(platte(rund(56, 22, 14, 5), -3, 1.2, .5, 'z'), (s, 0, 0), q), SCHW)); o.append(fest(lege(platte(rund(44, 8, 5, 4), 0, 7, 2, 'z'), (s, 0, 0), q), STAHL))
        for z, y in ((1290, 800), (1270, 1080), (-30, 760), (-30, 1500)): q = punkt(H, (s * 700, y, z), (s, 0, .2 if z > 500 else 0)); o.append(fest(lege(summe(platte(rund(13, 34, 5, 3), -2, 4, 1.4, 'z'), zyl(-30, 30, 6, 1, 14, 'y', (0, 0, 6))), (s, 0, .25 if z > 500 else 0), q), SCHW))
        o.append(beschriften(H, 'INSELPOLIZEI', 106, (-1500, 1690), s, Mt.door, 'breit', .9, 26))
        o.append(beschriften(H, 'MAUERSEGLER', 74, (560, 846), s, Mt.trim, 'kursiv', .9, 40)); o.append(beschriften(H, 'PC-SEG', 150, (-3080, 1716), s, Mt.trim))
    # Tankdeckel, Trittstufen am Rumpf, Unterseite: Sicherheitsleuchte und Antenne
    q = punkt(H, (700, 1060, -1010), (1, 0, 0)); o.append(fest(lege(summe(kdreh([(52, -4), (52, 2), (44, 5), (0, 5)], 32), kasten((0, 0, 7), (30, 7, 4), 2)), norm(np.array([1, .05, -.25])), q), Mt.alu)); c = punkt(H, (0, 300, -560), (0, -1, 0)); o.append(fest(schieb(um(kdreh([(30, -4), (30, 5), (25, 8), (25, 28), (18, 44), (0, 50)], 24, 'y'), 'x', 180), c), BLITZR)); c = punkt(H, (0, 300, 700), (0, -1, 0)); o.append(fest(platte(rundweg(np.array([(780, c[1] + 10), (730, c[1] - 150), (680, c[1] - 150), (640, c[1] + 10)], float), [0, 20, 12, 0], 5), -6, 6, 3.5), SCHW))
    y0 = float(_P(1500)[1]); P = np.array([(0, float(_P(z)[1]) + 4 + 8 * np.sin((z - 1500) / 70.), z) for z in np.linspace(1560, 1400, 14)]) + np.array([(6 * np.sin(i * .9), 0, 0) for i in range(14)]); o.append(schlauch(P, 2.2, Mt.sattel, 6)) # Wollfaden
    return o
def rumpfteil_s(lod=0): o, H = zelle(lod); return eins(o + (triebwerk(lod, H) if lod < 2 else [fest(haube_(lod=1), LACK, 40)]) + leitwerk(lod, H) + (kufen(lod) if lod < 2 else []) + (anbau(lod, H) if lod < 2 else []))
def kabine_s(lod=0): return eins(kabine(lod))
def polizei(lod=0): # Zusatzteil der Polizei: Kamerakugel unter dem Bug, Suchscheinwerfer links am Rumpf
    o = []; k = 36 if lod == 0 else 12; c = np.array([0, 352, 1290.]); o.append(fest(schieb(kdreh([(96, 6), (96, 40), (70, 74)], k, 'y'), c), SCHW)); o.append(netz.kugel((c + [0, -96, 0]) * .001, .118, SCHWARZ, k, k // 2))
    if lod == 0:
        for s in (1, -1): o.append(fest(platte(rundweg([(c[2] - 44, c[1] + 26), (c[2] + 44, c[1] + 26), (c[2] + 30, c[1] - 120), (c[2] - 30, c[1] - 120)], [8, 8, 28, 28], 5), *sorted((s * 119, s * 133)), 2), SCHWARZ))
        n = norm(np.array([.1, -.42, .9])); q = c + [0, -96, 0]; o.append(fest(lege(platte(rund(74, 40, 14, 5), 90, 121, 2, 'z'), n, q, (0, 1, 0)), SCHW)); o += [fest(lege(kdreh([(r, 112), (r, 124), (r - 3, 124)], 28, 'z', (x, 0, 0)), n, q, (0, 1, 0)), Mt.piano) for x, r in ((-34, 27), (30, 31))]
    c = np.array([585, 250, 1180.]); n = norm(np.array([.05, -.30, .95])); hoch = (0, 1, 0); o.append(fest(lege(kdreh([(60, -170), (118, -140), (134, -90), (138, 96), (146, 100), (146, 118), (138, 122)] if lod == 0 else [(60, -170), (134, -90), (142, 120)], k), n, c), SCHWARZ)); o.append(fest(lege(kdreh([(134, 108), (90, 122), (0, 128)], k), n, c), Mt.lens))
    if lod == 0: o += [fest(lege(kring([(134, z), (141, z), (141, z + 5), (134, z + 5)], 40), n, c), SCHWARZ) for z in (-70, -52, -34, -16, 2)]
    o.append(fest(platte(rundweg([(c[2] - 30, c[1] - 10), (c[2] + 30, c[1] - 10), (c[2] + 34, 470), (c[2] - 34, 470)], [20, 20, 6, 6], 4), 436, 450, 3), Mt.alu)); o.append(fest(zyl(438, 470, 26, 4, k, 'x', (0, c[1], c[2])), SCHW)); return eins(o)
def segler(lod): # fest, Kabine, Steuerknüppel, Blatthebel, Hauptrotor (.r Kopf, .b Blätter; Drehachse y in NABE), Heckrotor (.h Kopf, .g Blätter; Achse x in HECKR); Stufe 2: Kufen und Mast getrennt, damit sie beim Vereinfachen bleiben
    r, h = rotor(lod), heckrotor(lod); o = {'': rumpfteil_s(lod), '.r': r[0], '.b': r[1], '.h': h[0], '.g': h[1]}
    if lod < 2: o['.i'] = kabine_s(lod)
    if lod == 0: o['.s'] = knueppel(0); o['.k'] = hebel(0); o['.p'] = polizei(0)
    if lod == 2: o['.kufen'] = eins(kufen(2) + [fest(kdreh([(210, 2330), (104, 2470), (90, 2560)], 6, 'y', (0, 0, NABE[2])), LACK, 40), fest(kdreh([(118, 2080), (146, 2330)], 6, 'y', (0, 0, -1600)), Mt.brake, 40)])
    return o
