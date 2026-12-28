# Libelle 600, zweiter Teil: Rahmen, Zweizylinder, Tank, Sitz, Heck, Auspuff, Kühler, Lampenmaske, Seitenständer. Eigener Entwurf; Maße in mm.
from krad import *
from krad import _rille
def ringe(Z, q): return np.array([q(z) for z in Z]) # Schnitte entlang z
def tafel(T, z): T = np.asarray(T, float); from scipy.interpolate import PchipInterpolator; return PchipInterpolator(T[:, 0], T[:, 1:])(z)
def schild(P, x, dick, bieg, m, f=1.6, fein=16, s=1): # gewölbte Verkleidungsplatte: Umriss in (z, y), Lage x + bieg(y, z)
    M = platte(P, 0, dick, f).refine_to_length(fein); M = M.warp_batch(lambda V: np.column_stack([V[:, 0] + x + bieg(V[:, 1], V[:, 2]), V[:, 1], V[:, 2]])); return fest(M if s > 0 else kspiegel(M), m, 40)
def bahnrohr(P, r, m, n=12, k=26): return schlauch(weg(P, k), r, m, n)
def aufkleben(M, t, h, c, wo, m, art='breit', kipp=0, dick=.35, weit=400.): # Schriftzug auf die Seite eines Körpers projizieren: c = (z, y) der Mitte, wo = +1 links, -1 rechts
    V, T = text(t, h * .001, art); V = V * 1000; V[:, 0] -= V[:, 0].max() / 2; V[:, 1] -= h / 2; k = np.radians(kipp); V[:, :2] = V[:, :2] @ np.array([[np.cos(k), np.sin(k)], [-np.sin(k), np.cos(k)]]); z = c[0] - wo * V[:, 0]; y = c[1] + V[:, 1]; P = np.zeros((len(V), 3)); ok = np.zeros(len(V), bool)
    for i in range(len(V)):
        H = M.ray_cast((wo * weit, y[i], z[i]), (0., y[i], z[i]))
        if H: P[i] = H[0].position; ok[i] = True
    P[:, 0] += wo * dick; T = T[ok[T].all(1)]; I = T.ravel(); Q = P[I]; g = norm(np.cross(Q[1::3] - Q[0::3], Q[2::3] - Q[0::3])); f = np.sign(g[:, 0]) != wo; Q = Q.reshape(-1, 3, 3); Q[f] = Q[f][:, ::-1]; g[f] *= -1; return Netz(Q.reshape(-1, 3) * .001, np.repeat(g, 3, 0), np.arange(len(I)).reshape(-1, 3), m)
def wappen(c, n, hoch, r, m=Mt.alu, dick=.9): # eigenes Zeichen: Libelle von oben – Leib aus Gliedern, vier Flügel
    o = []; el = lambda x, y, a, b, w: np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]]).dot((kreis(1, 20) * [a, b]).T).T + [x, y]
    for i, (y, a) in enumerate(((.62, .13), (.40, .15), (.16, .11), (-.08, .085), (-.29, .075), (-.49, .065), (-.68, .055), (-.86, .045))): o.append(el(0, y * r, a * r, .115 * r, 0))
    for s in (1, -1): o += [el(s * .53 * r, .60 * r, .45 * r, .10 * r, s * .30), el(s * .50 * r, .26 * r, .40 * r, .095 * r, -s * .16)]
    return fest(lege(summe(*[platte(p, -.4, dick, (0, .35), 'z') for p in o]), n, c, hoch), m)
# ---------------- Rahmen ---------------------------------------------------------------------------------------------------------
HOLM = [(46, 886, 428, 60, 15), (112, 850, 330, 55, 14), (147, 782, 190, 48, 13), (152, 704, 48, 45, 12.5), (147, 616, -74, 46, 12.5), (138, 522, -152, 50, 13), (133, 424, -188, 56, 14)]
def holm(s, lod):
    Q = np.array(HOLM, float); k = 30 if lod == 0 else 9; u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]); from scipy.interpolate import CubicSpline; W_ = CubicSpline(u, Q)(np.linspace(0, u[-1], k)); P = W_[:, :3] * [s, 1, 1]; t = norm(np.gradient(P, axis=0)); a = np.array([1., 0, 0]); a = norm(a - t * (t @ a)[:, None]); v = norm(np.cross(a, t)); v = np.where((v[:, 1] < 0)[:, None], -v, v); R_ = []
    for p, uu, vv, h, d in zip(P, a, v, W_[:, 3], W_[:, 4]): q = rund(d, h, 7, 3 if lod == 0 else 1); R_.append(p + np.outer(q[:, 0], uu) + np.outer(q[:, 1], vv))
    return loft(np.array(R_), GUSS)
def nische(P, x0, k, z0, tief, s): # Aussparung in die schräge Außenseite eines Holms: Boden x = x0 + k (z - z0) - tief
    M = platte(rundweg(P, 10, 4), 0, 60, 0).transform(np.array([[1, 0, k, x0 - tief - k * z0], [0, 1, 0, 0], [0, 0, 1, 0.]])); return M if s > 0 else kspiegel(M)
def rahmen_(lod):
    n = 36 if lod == 0 else 10; h = lambda M: lege(M, A, sa(0), NV); q = summe(holm(1, lod), holm(-1, lod), h(kdreh([(30, 578), (34, 581), (34, 606), (31, 616), (31, 694), (34, 704), (34, 720), (31, 723)], n))); o = []
    if lod == 0:
        for s in (1, -1):
            q = summe(q, platte(rundweg([(-150, 470), (-214, 470), (-262, 402), (-232, 352), (-176, 330), (-130, 372), (-120, 440)], 14, 4), *sorted((s * 124, s * 143)), 3), platte(rundweg([(150, 760), (232, 780), (214, 672), (186, 640), (160, 652)], 12, 4), *sorted((s * 139, s * 153)), 2.4)) # Schwingenlager, Motorhalter
            q = ohne(q, *[nische(P, x0, k, z0, t, s) for P, x0, k, z0, t in (([(210, 838), (296, 872), (304, 842), (208, 778)], 145, -.2326, 257, 5.5), ([(62, 766), (184, 822), (186, 762), (68, 692)], 162.4, -.033, 126, 5.5), ([(-56, 688), (38, 746), (42, 678), (-50, 602)], 162.6, .043, -8, 5.5), ([(-130, 606), (-86, 646), (-76, 574), (-126, 518)], 156.8, .09, -103, 5.5))])
            o += bolz([(s * 153, 668, 188), (s * 143, 352, -196)], (s, 0, 0), 7.5, inbus); o.append(fest(lege(summe(kdreh([(21, -3), (21, 5), (19, 7)], 28), kdreh([(13, 6), (13, 13), (12, 14)], 6, facette=True)), (s, 0, 0), (s * 144, 430, -190)), Mt.brake))
    o.append(fest(q, GUSS, 40))
    for s in (1, -1): # Rahmenheck aus Rohr
        o.append(schlauch(weg([(s * 138, 690, -62), (s * 124, 742, -190), (s * 100, 792, -400), (s * 72, 826, -600), (s * 40, 836, -700)], 20 if lod == 0 else 6), 12.5, Mt.trim, 14 if lod == 0 else 6)); o.append(schlauch(weg([(s * 136, 566, -132), (s * 122, 668, -290), (s * 100, 764, -430), (s * 88, 800, -500)], 16 if lod == 0 else 5), 11, Mt.trim, 14 if lod == 0 else 6))
    if lod == 0:
        for z, y, x in ((-250, 756, 116), (-520, 813, 86)): o.append(schlauch(np.array([(-x, y, z), (0, y + 2, z), (x, y, z)]), 10, Mt.trim, 12))
        o.append(fest(zyl(-140, 140, 12, 1, 20, 'x', (0, 430, -190)), Mt.brake))
    return o
# ---------------- Motor: wassergekühlter Zweizylinder ------------------------------------------------------------------------------
ZW = np.radians(18); ZD = np.array([0, np.cos(ZW), np.sin(ZW)]); ZF = np.array([0, -np.sin(ZW), np.cos(ZW)]); Z0 = np.array([0, 468, 92.])
def zk(M, h=0): return lege(M, ZD, Z0 + ZD * h, ZF) # Zylinderkoordinaten: x quer, y nach vorn, z die Bohrung hinauf
def zp(x, v, h): return Z0 + ZD * h + ZF * v + np.array([x, 0, 0.])
def motor(lod):
    o = []; n = 56 if lod == 0 else 14
    G = rundweg([(-122, 262), (-140, 320), (-142, 420), (-122, 500), (-62, 540), (24, 516), (176, 470), (232, 430), (238, 330), (204, 262), (124, 232), (-60, 230)], 24, 5 if lod == 0 else 2); g = platte(G, -108, 108, 7 if lod == 0 else 0); g = ohne(g, zyl(84, 140, 64, 0, 40, 'x', (0, 440, -96)), kasten((112, 440, -150), (28, 58, 56), 0))
    if lod == 0:
        g = ohne(g, platte(rundweg([(-200, 398.6), (300, 398.6), (300, 400.2), (-200, 400.2)], 0, 1), 104, 140, 0), platte(rundweg([(-200, 398.6), (300, 398.6), (300, 400.2), (-200, 400.2)], 0, 1), -140, -104, 0)); g = summe(g, *[kasten((x, 268, z), (3, 22, 60), 1) for x in (-60, 0, 60) for z in (160,)], *[platte(rundweg([(-120, 300), (-60, 300), (-70, 312), (-112, 312)], 3, 2) + [0, k], -112, 112, 2) for k in (0, 34, 68)])
    o.append(fest(g, SCHWARZ, 40))
    # Ölwanne
    W_ = [(230, 100, 176, -74), (212, 94, 168, -64), (192, 78, 140, -40), (180, 70, 128, -28)]; R_ = np.array([np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1] + (a + b) / 2]) for y, hx, a, b in W_ for p in [rund(hx, (a - b) / 2, 16, 4 if lod == 0 else 1)]]); q = loft(R_); o.append(fest(summe(q, *[kasten((x, 196, 60), (2, 17, 84), .8) for x in range(-60, 61, 20)]) if lod == 0 else q, SCHWARZ))
    # Zylinder, Kopf, Deckel
    f = 5 if lod == 0 else 0; e = lambda hx, hy, r: rund(hx, hy, r, 4 if lod == 0 else 1); b = platte(e(126, 70, 16), -14, 88, f and 2, 'z')
    if lod == 0: b = summe(b, *[platte(e(130, 74, 18), z, z + 3.2, 1.1, 'z') for z in range(10, 84, 11)])
    o.append(fest(zk(b), SCHWARZ)); o.append(fest(zk(platte(e(127, 71, 16), 88, 90, 0, 'z')), Mt.brake)); k = platte(e(134, 78, 20), 90, 178, f and 3, 'z')
    if lod == 0:
        k = summe(k, *[kasten((x, s * 78, 128), (4, 6, 40), 2) for x in (-118, -96, 0, 96, 118) for s in (1, -1)], *[kdreh([(36, 0), (36, 12), (33, 15)], 40, 'z').transform(np.column_stack([W.richt((0, 1, -.25), (1, 0, 0)), [x, 74, 130]])) for x in (-48, 48)], *[kdreh([(33, 0), (33, 14), (30, 17)], 40, 'z').transform(np.column_stack([W.richt((0, -1, .3), (1, 0, 0)), [x, -74, 136]])) for x in (-48, 48)])
    o.append(fest(zk(k), SCHWARZ)); d = ohne(summe(platte(e(128, 72, 22), 178, 196, 0, 'z'), *[um(zyl(-122, 122, 32, 10 if lod == 0 else 0, 40 if lod == 0 else 10, 'x'), 'x', 0).translate([0, v, 194]) for v in (-36, 36)], platte(e(118, 38, 8), 190, 214, f and 3, 'z')), *([kasten((x, 0, 214), (17, 17, 6), 2) for x in (-48, 48)] if lod == 0 else [])); o.append(fest(zk(d), Mt.trim if False else SCHWARZ))
    ket = platte(rundweg([(-60, 300), (-84, 420), (-86, 470), (-40, 500), (60, 500), (86, 470), (84, 420), (60, 300)], 14, 3), 0, 1, 0) if False else None
    # Steuerkettenschacht rechts
    kp = [zp(0, v, h) for v, h in ((-52, -30), (-56, 176), (56, 176), (52, -30))]; o.append(fest(platte(rundweg([(p[2], p[1]) for p in kp], 18, 4 if lod == 0 else 1), -150, -122, 4 if lod == 0 else 0), SCHWARZ))
    if lod == 0:
        o += bolz([zp(s * 121, v, 197) for v in (-62, 62) for s in (1, -1)] + [zp(x, 0, 214) for x in (-92, 0, 92)], ZD, 5, inbus); o += [fest(zk(schieb(summe(zyl(206, 236, 13, 2.5, 24), kasten((0, -14, 226), (9, 14, 8), 2.5)), (x, 0, 0))), Mt.dark if False else NARBE) for x in (-48, 48)]; o += [schlauch(weg([zp(x, -26, 226), zp(x, -60, 232), zp(x * .7, -92, 218), zp(20, -120, 190)], 14), 4.2, Mt.rubber, 8) for x in (-48, 48)]; o += bolz([(-151, *zp(0, v, h)[1:]) for v, h in ((-46, 20), (-48, 90), (-48, 158), (48, 158), (48, 90), (46, 20))], (-1, 0, 0), 4.2, inbus)
    # linker Deckel: Lichtmaschine
    L = np.array([0, 350, 106.]); c = weich(kr(96, (106, 350)) + kr(40, (206, 318)) + cs([(30, 420), (150, 440), (150, 262), (30, 270)]), 14, 20); P = umr(c, .25); st = lambda *l: stapel([(h_, versatz(P, d_)) for h_, d_ in l], 'x'); o.append(fest(st((106, 0), (116, 0), (118, 1.5)) if lod == 0 else st((106, 0), (118, 0)), SCHWARZ)); z = lambda pr, m, w=40: fest(kdreh(pr, n, 'x', L), m, w)
    o.append(z([(86, 116), (86, 124), (83, 130), (76, 136), (74, 146), (69, 151), (47, 153.5), (45, 152), (44, 149), (0, 149)], SCHWARZ)); o.append(z([(42.5, 147), (42.5, 150.5), (41, 152), (0, 152.6)], Mt.alu if lod else GUSS))
    if lod == 0:
        o.append(wappen(L + [152.4, -1, 0], (1, 0, 0), (0, 1, 0), 34, Mt.trim)); o += bolz([L + [118, np.cos(w) * 90.5, np.sin(w) * 90.5] for w in np.radians((-58, -100, -142, 184, 142, 58, 20, -20))] + [(118, 300, 224), (118, 340, 232)], (1, 0, 0), 4.6, inbus); o.append(fest(summe(*[um(kasten((139, 0, 62), (4, 2.2, 14), 1), 'x', w).translate([0, L[1], L[2]]) for w in range(0, 360, 30)]), SCHWARZ))
        # Wasserpumpe, Schläuche
        w = np.array([0, 304, 206.]); o.append(fest(summe(kdreh([(33, 116), (33, 126), (28, 131), (26, 144), (20, 149), (0, 149)], 40, 'x', w), loft(np.array([np.outer(k_[:, 0], (0, .9, -.3)) + np.outer(k_[:, 1], (0, .3, .9)) + w + [135, 0, 0] + np.array([0, 0, 0]) for k_ in [kreis(1, 4)]])) if False else lege(zyl(0, 62, 15, 1, 24), (.05, .55, .83), w + [132, 6, 12])), GUSS)); o += bolz([w + [128, np.cos(a) * 29, np.sin(a) * 29] for a in np.radians((60, 180, 300))], (1, 0, 0), 4, inbus)
        o.append(bahnrohr([w + [134, 34, 50], w + [136, 60, 88], (142, 410, 330), (150, 450, 352), (152, 480, 356)], 17, Mt.rubber, 16)); o.append(bahnrohr([(-152, 690, 306), (-146, 712, 270), (-118, 700, 224), zp(-84, 70, 160)], 17, Mt.rubber, 16)); o += [fest(lege(kring([(17.2, -5), (19.2, -5), (19.2, 5), (17.2, 5)], 28), d_, p), Mt.alu) for p, d_ in ((w + [134.4, 41, 60], (.05, .6, .8)), ((152, 474, 356), (.05, .98, .1)), ((-150, 700, 296), (-.2, .7, -.7)))]
    # Ritzeldeckel links, Kupplungsdeckel rechts
    o.append(fest(platte(rundweg([(-140, 398), (-150, 470), (-112, 500), (-60, 492), (-34, 452), (-44, 392), (-90, 376)], 18, 5 if lod == 0 else 1), 109, 136, 5 if lod == 0 else 0), NARBE))
    if lod == 0: o += bolz([(136, 484, -106), (136, 392, -86), (136, 452, -48)], (1, 0, 0), 4.6, inbus); o.append(fest(summe(*[platte(rundweg([(-128 + k * 18, 410), (-118 + k * 18, 410), (-104 + k * 18, 470), (-114 + k * 18, 470)], 3, 2), 135, 138, 1) for k in range(4)]), NARBE))
    c = weich(kr(108, (-26, 372)) + kr(74, (118, 348)) + cs([(-26, 480), (118, 420), (118, 276), (-26, 264)]), 12, 26); P = umr(c, .25); l = [(-106, 0), (-118, 0), (-120, 1.6)]; o.append(fest(stapel([(h_, versatz(P, d_)) for h_, d_ in l[::-1]], 'x'), SCHWARZ)); l = [(-118, 11), (-138, 13), (-144, 18), (-147, 26)] if lod == 0 else [(-118, 11), (-146, 20)]; o.append(fest(stapel([(h_, versatz(P, d_)) for h_, d_ in l[::-1]], 'x'), SCHWARZ, 40)); K = np.array([0, 372, -26.]); y = lambda pr, m: fest(kdreh([(r, -x) for r, x in pr][::-1], n, 'x', K), m, 40); o.append(y([(84, 140), (84, 156), (80, 163), (72, 166), (54, 166.5), (52, 164.5), (50, 164.5), (48, 167), (0, 168.5)], SCHWARZ))
    if lod == 0:
        o.append(fest(kring([(74, -167), (80, -164), (80.6, -160), (74, -160)], 64, 'x', K), GUSS)); rand_ = netz.rundweg(versatz(P, 5.5), 0, 1); u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([rand_, rand_[:1]]), axis=0), axis=1))]); X = [np.array([np.interp(t, u, np.r_[rand_[:, k], rand_[0, k]]) for k in (1, 0)]) for t in np.linspace(0, u[-1], 15)[:-1]]; o += bolz([(-120, *p) for p in X], (-1, 0, 0), 4.6, inbus); o += [wort('FORJA BASALTO', 9, K + np.array([-168.6, 8, 0]), (-1, 0, 0), dick=.5, m=Mt.alu), wort('600', 20, K + np.array([-168.8, -14, 0]), (-1, 0, 0), dick=.5, m=Mt.alu)]
        o.append(fest(lege(summe(kdreh([(20, 0), (20, 6), (18, 8)], 28), kasten((0, 0, 12), (17, 4, 7), 2)), (-1, .15, 0), (-146, 436, 74)), Mt.paint2)); o.append(fest(lege(kdreh([(17, 0), (17, 3), (12, 3.4)], 28), (-1, 0, 0), (-146, 300, -64)), Mt.alu)); o.append(fest(lege(zyl(0, 2.6, 11.5, .4, 24), (-1, 0, 0), (-147, 300, -64)), Mt.wood))
        # Ölfilter, Anlasser, Stopfen, Halter
        o.append(fest(lege(summe(kdreh([(28, -6), (34, 0), (35, 4), (35, 56), (33, 62), (27, 68)], 14, facette=True)), (0, -.25, 1), (-38, 330, 232)), NARBE)); o.append(fest(summe(zyl(-74, 58, 31, 3, 36, 'x', (0, 558, 6)), zyl(58, 74, 22, 2, 30, 'x', (0, 558, 6))), NARBE)); o += bolz([(-76, 572, 22), (-76, 544, -10)], (-1, 0, 0), 4, inbus); o.append(fest(lege(sechskant(9, 8), (0, -1, 0), (20, 180, 40)), Mt.brake))
        # Drosselklappen und Ansaugstutzen
        for x in (-48, 48): p = zp(x, -78, 140); d_ = norm(np.array([0, .62, -.78])); o += [fest(lege(kdreh([(31, 0), (34, 4), (31, 9), (31, 17), (34, 21), (31, 26)], 28), d_, p), Mt.rubber), fest(lege(zyl(26, 70, 29, 2, 28), d_, p), GUSS), fest(lege(zyl(70, 120, 33, 2, 28), d_, p), Mt.rubber), fest(lege(kring([(31, 10), (33.4, 10), (33.4, 16), (31, 16)], 28), d_, p), Mt.alu)]
        o.append(fest(kasten((0, 640, -14), (78, 10, 10), 2), Mt.trim)); o.append(fest(lege(kdreh([(22, -8), (22, 8), (19, 11)], 24), (1, 0, 0), (92, 672, -14)), NARBE))
    o.append(fest(platte(rundweg([(-70, 720), (-86, 812), (150, 826), (170, 772), (90, 736)], 14, 3), -106, 106, 4 if lod == 0 else 0), NARBE)) # Luftfilterkasten
    return o
# ---------------- Auspuff ---------------------------------------------------------------------------------------------------------
def auspuff(lod):
    o = []; k, n = (46, 18) if lod == 0 else (10, 7)
    for s in (1, -1):
        a = zp(s * 48, 84, 128); P = weg([a, a + [0, -14, 34], (s * 50, 520, 316), (s * 46, 380, 316), (s * 38, 262, 282), (s * 24, 206, 196), (s * 17 - 6, 190, 110)], k); q = schlauch(P, 20.5, TITAN, n); t = np.repeat(np.linspace(0, 1, k), n); q.G = _hitze(q, P); o.append(q)
        if lod == 0: o.append(fest(lege(summe(platte(rundweg([(-40, -14), (-26, -24), (26, -24), (40, -14), (40, 14), (26, 24), (-26, 24), (-40, 14)], 7, 3), 0, 7, 1.4, 'z')), norm(np.array([0, -.38, 1.])), a + [0, -1, 3]), Mt.alu)); o += bolz([a + [d, -5, 12] for d in (-32, 32)], norm(np.array([0, -.38, 1.])), 5.5, sechskant)
    P = weg([(-6, 190, 126), (-14, 184, 60), (-40, 180, -40), (-92, 196, -130), (-150, 236, -208), (-186, 268, -262)], 30 if lod == 0 else 8); q = schlauch(P, np.interp(np.linspace(0, 1, len(P)), [0, .06, .14, 1], [26, 33, 33, 27]), TITAN, 24 if lod == 0 else 8); q.G[:, 0] = .12; o.append(q)
    a, b = np.array([-184, 262, -250.]), np.array([-200, 362, -548.]); d = norm(b - a); l = np.linalg.norm(b - a); ov = lambda r, z, f=1: np.column_stack([kreis(1, 40 if lod == 0 else 12) * [43 * r, 55 * r], np.full(40 if lod == 0 else 12, z)]); h = lambda M: lege(M, d, a, (0, 1, .3)); v = [(.50, -14), (.62, -4), (.98, 34), (1.0, 40), (1.0, l - 52), (.99, l - 46)]; o.append(fest(h(loft(np.array([ov(r, z) for r, z in v]))), TITAN if False else Mt.trim, 60))
    e = loft(np.array([ov(r, z) for r, z in ((1.02, l - 46), (1.02, l - 30), (.94, l + 4), (.80, l + 22), (.76, l + 24))])); e = ohne(e, *[lege(zyl(l - 10, l + 60, 15, 0, 28), (0, 0, 1), (0, y, 0)) for y in (-17, 17)]); o.append(fest(h(e), NARBE)); o += [fest(h(kring([(12.4, l - 40), (15, l - 40), (15, l + 27), (12.4, l + 27)], 28).translate([0, y, 0])), Mt.brake) for y in (-17, 17)]; o += [fest(h(zyl(l - 44, l - 30, 14, 0, 20).translate([0, y, 0])), Mt.dark) for y in (-17, 17)]
    if lod == 0:
        o.append(fest(h(summe(loft(np.array([ov(1.03, z) for z in (l * .56, l * .56 + 18)])), kasten((26, 44, l * .56 + 9), (9, 22, 7), 2))), Mt.alu)); s1 = h(loft(np.array([ov(r, z) for r, z in v]))); o.append(aufkleben(s1, 'LIBELLE', 15, (-352, 303), -1, Mt.reverse, 'kursiv', -18.5)); o.append(fest(platte(rundweg([(-214, 258), (-196, 336), (-150, 356), (-140, 330), (-172, 300), (-186, 246)], 8, 3), -160, -152, 1.4), GUSS)) # Schelle, Schriftzug, Halter
        # Hitzeschild
        o.append(fest(h(summe(*[platte(rundweg([(-14, z0), (14, z0), (14, z0 + 30), (-14, z0 + 30)], 5, 3), -47, -45, .5) for z0 in ()])), Mt.alu) if False else fest(kasten((-6, 188, 118), (30, 22, 14), 5), TITAN))
    return o
def _hitze(q, P): # Anlauffarben nach Bahnlänge: am Krümmerflansch blau, dann violett, gold, blank
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); V = q.V * 1000; i = np.argmin(((V[:, None] - P[None]) ** 2).sum(-1), 1); g = np.zeros((len(V), 2)); g[:, 0] = np.interp(s[i], [0, 40, 110, 200, 330, 480], [.95, .82, .62, .42, .24, .10]); return g
# ---------------- Kühler ----------------------------------------------------------------------------------------------------------
def kuehler(lod):
    n = norm(np.array([0, np.sin(np.radians(12)), np.cos(np.radians(12))])); c = np.array([0, 590, 338.]); h = lambda M: lege(M, n, c, (0, 1, 0)); o = []; hx, hy = 146, 124
    for d, s in ((11, 1), (-11, -1)): B = W.richt(n, (0, 1, 0)); L = np.array([[-hx, -hy, d], [hx, -hy, d], [hx, hy, d], [-hx, hy, d]], float); V = (L @ B.T + c) * .001; o.append(Netz(V, np.tile(n * s, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]) if s > 0 else np.array([[0, 2, 1], [0, 3, 2]]), LAMELLE, np.array([[0, 0], [1, 0], [1, 1], [0, 1.]])))
    r = lambda y: kasten((0, y, 0), (hx + 2, 7, 16), 2); q = summe(r(hy + 5), r(-hy - 5), *[kasten((s * (hx + 11), 0, 0), (12, hy + 11, 17), 5) for s in (1, -1)]); o.append(fest(h(q), Mt.trim))
    if lod == 0:
        o.append(fest(h(summe(ohne(kasten((0, 6, -26), (112, 104, 13), 4), zyl(-60, 0, 92, 0, 48, c=(0, 6, 0))), kasten((0, 6, -34), (100, 7, 4), 1), kasten((0, 6, -34), (7, 98, 4), 1), zyl(-46, -22, 30, 2, 32, c=(0, 6, 0)), *[um(um(kasten((0, 58, 0), (15, 34, 1.4), .5), 'y', 32), 'z', i * 360 / 7).translate([0, 6, -26]) for i in range(7)])), NARBE)); o.append(fest(h(summe(lege(zyl(0, 22, 21, 2, 28), (0, 1, -.35), (-118, hy + 6, -6)), lege(kdreh([(24, 20), (24, 28), (18, 31)], 8, facette=True), (0, 1, -.35), (-118, hy + 6, -6)))), Mt.alu))
        o += [fest(h(lege(zyl(0, 34, 15, 1, 24), d_, p)), Mt.trim) for p, d_ in (((152, -100, -4), (0, -.4, -1)), ((-152, 92, -4), (0, .1, -1)))]
        # Hupe
        o.append(fest(lege(summe(kdreh([(38, -10), (42, -6), (42, 6), (38, 11), (30, 12), (28, 9), (12, 9), (10, 14)], 36), kasten((0, 34, -8), (9, 22, 2.4), .8)), (.35, 0, 1), (92, 436, 344)), NARBE))
    return o
# ---------------- Tank, Verkleidung, Sitz, Heck -----------------------------------------------------------------------------------
TANK = [(-116, 838, 812, 58, 786, 50, 2.3), (-60, 866, 826, 82, 786, 68, 2.3), (0, 904, 846, 110, 790, 82, 2.35), (80, 944, 872, 146, 800, 102, 2.45), (160, 966, 890, 167, 806, 122, 2.55), (240, 968, 897, 170, 812, 128, 2.6), (300, 953, 896, 156, 822, 116, 2.5), (340, 932, 890, 128, 836, 96, 2.4), (356, 914, 884, 104, 848, 80, 2.3)]
def tankform(lod):
    Z = np.linspace(-116, 356, 84 if lod == 0 else 14 if lod == 1 else 7); n1, n2 = (22, 13) if lod == 0 else (6, 4) if lod == 1 else (3, 2); T = tafel([(t[0], *t[1:]) for t in TANK], Z); R_ = []
    for z, (yt, yw, w, yb, wb, e) in zip(Z, T):
        a = np.linspace(0, np.pi / 2, n1) ** 1.0; x = w * np.sin(a) ** (2 / e); y = yw + (yt - yw) * np.maximum(np.cos(a), 0) ** (2 / e); y = y + 3.4 * np.exp(-(x / 26) ** 2) * sst(-116, -20, z) * (1 - sst(60, 120, z)) # Kiel hinter dem Verschluss
        u = np.linspace(0, 1, n2 + 1)[1:]; knie = 15 * sst(150, 40, z) * sst(-110, -30, z); xu = w + (wb - w) * u ** .8 - knie * np.sin(np.pi * np.minimum(u * 1.15, 1)) ** 1.3; yu = yw + (yb - yw) * u; X = np.r_[x, xu]; Y = np.r_[y, yu]; R_.append(np.column_stack([np.r_[X, -X[:0:-1]], np.r_[Y, Y[:0:-1]], np.full(2 * len(X) - 1, z)]))
    return loft(np.array(R_))
def fluegel(z, y, l, h, w): # schlanker Libellenflügel als Umriss in (z, y): Spitze hinten, w Neigung
    t = np.linspace(0, 1, 26); o = h * np.sin(np.pi * t ** .62) ** .8; P = np.vstack([np.column_stack([-l * t, o * .72]), np.column_stack([-l * t[::-1], -o[::-1] * .28])[1:-1]]); c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); return np.column_stack([z + P[:, 0] * c - P[:, 1] * s, y + P[:, 0] * s + P[:, 1] * c])
def verkleidung(lod):
    o = []; t = tankform(lod); c = np.array([0, 967, 176.]); nk = norm(np.array([0, 1, -.12])); h = lambda M: lege(M, nk, c, (0, 0, 1))
    if lod == 0:
        t = ohne(t, h(zyl(-3.2, 40, 66, 0, 72, m=Mt.gap)), *[um(kasten((0, 0, 0), (1.0, 130, 330), 0, Mt.gap), 'y', s * 5.5).translate([s * 88, 905, 60]) if False else kasten((0, 0, -900), (1, 1, 1), 0) for s in ()])
    q = fest(t, Mt.paint, 38)
    if lod < 2: # Flügelzeichnung in der zweiten Farbe, scharf in die Flanke geschnitten
        P2 = q.V[:, [2, 1]] * 1000
        for F_ in (fluegel(292, 906, 350, 40, 11),):
            d = abstand(q.V[:, [2, 1]] * 1000, F_) if lod else abstand(q.V[:, [2, 1]] * 1000, F_); d = np.where(np.abs(q.V[:, 0]) > .06, d, 50.0) * .001; d = q.linien(d, (0,)); sel = q.zwischen(d, -9, 0) & (q.m == Mt.paint) & (np.abs(q.mitte()[:, 0]) > .06); q.m[sel] = Mt.paint2
            if lod == 0: d = q.linien(d, (.0024, .0042)); sel = q.zwischen(d, .0024, .0042) & (q.m == Mt.paint) & (np.abs(q.mitte()[:, 0]) > .06); q.m[sel] = Mt.paint2
    o.append(q)
    if lod == 0:
        o.append(fest(h(summe(kdreh([(47.6, -3), (47.6, 2), (49, 3.2), (62, 3.2), (64.6, 1), (64.6, -3.2), (47.6, -3.2)][::-1] if False else [(64.6, -3.2), (64.6, 1), (62, 3.2), (49, 3.2), (47.6, 2), (47.6, -3)], 72) if False else kring([(47.6, -3.2), (64.4, -3.2), (64.4, .8), (62, 3), (49, 3), (47.6, 1.6)], 72))), Mt.alu)); o.append(fest(h(ohne(kdreh([(46.8, -3.2), (46.8, 1.8), (45, 3.2), (30, 4.2), (0, 4.6)], 64), schieb(kasten((0, 0, 5), (9, 15, 1.6), 1), (0, -14, 0)))), Mt.alu)); o.append(fest(h(summe(platte(rund(8, 14, 6, 4) + [0, -14], 2, 4.6, .8, 'z'))), Mt.trim)); o += bolz([c + W.richt(nk, (0, 0, 1)) @ np.array([np.cos(w) * 55.6, np.sin(w) * 55.6, 3]) for w in np.arange(7) / 7 * 2 * np.pi], nk, 3.6, inbus)
        o.append(aufkleben(t, 'LIBELLE', 23, (118, 848), 1, Mt.reverse, 'kursiv', 6, .3)); o.append(aufkleben(t, 'LIBELLE', 23, (118, 848), -1, Mt.reverse, 'kursiv', -6, .3)); o.append(fest(platte(rundweg([(-64, 0), (-40, -50), (40, -50), (64, 0), (40, 44), (-40, 44)], 14, 4), 0, 1.2, .5, 'z').transform(np.column_stack([W.richt((0, 1, -.5), (0, 0, 1)), [0, 921, 28]])) if False else kasten((0, 700, 0), (2, 2, 2), .5), Mt.trim))
    # Luftschaufeln neben dem Kühler (zweite Farbe), innen dunkel
    P = rundweg([(452, 846), (446, 806), (398, 742), (300, 668), (232, 664), (150, 716), (92, 792), (150, 806), (270, 822), (372, 850)], [10, 16, 40, 24, 24, 40, 12, 60, 60, 12], 5 if lod == 0 else 1); b = lambda y, z: 20 * sst(80, 300, z) - 12 * sst(360, 470, z) + .10 * (y - 760) - .0011 * (y - 770) ** 2
    for s in (1, -1):
        o.append(schild(P, 150, 5, b, Mt.paint2, 1.8 if lod == 0 else 0, 14 if lod == 0 else 60, s))
        if lod == 0:
            P2 = rundweg([(404, 806), (392, 778), (300, 704), (246, 700), (190, 738), (300, 772)], 12, 4); o.append(schild(P2, 153.4, 3.0, b, NARBE, .8, 14, s)); o += [schild(rundweg([(z0, 748), (z0 - 62, 716), (z0 - 66, 723), (z0 - 6, 757)], 2.5, 2), 155.4, 3, b, Mt.trim, .7, 14, s) for z0 in (380, 352, 324, 296)]; o += bolz([(s * (155 + b(824, 402)), 824, 402), (s * (155 + b(794, 140)), 794, 140)], (s, .06, 0), 5, inbus)
    # Seitendeckel unter dem Sitz
    P = rundweg([(-52, 800), (-34, 736), (-96, 688), (-150, 684), (-300, 742), (-410, 800), (-392, 822), (-250, 796), (-150, 792)], [14, 20, 20, 20, 40, 10, 10, 60, 40], 4 if lod == 0 else 1); b2 = lambda y, z: -16 * sst(-150, -400, z) - 26 * sst(-150, -30, z) - .0016 * (y - 750) ** 2
    for s in (1, -1):
        o.append(schild(P, 134, 4, b2, NARBE, 1.4 if lod == 0 else 0, 14 if lod == 0 else 60, s))
        if lod == 0: o += bolz([(s * (138 + b2(760, -132)), 760, -132), (s * (138 + b2(796, -356)), 796, -356)], (s, 0, 0), 5, inbus); o += [schild(fluegel(-84, 742, 236, 21, -13), 137.4, 1.4, b2, Mt.paint2, .5, 12, s), schild(fluegel(-96, 722, 170, 15, -17), 137.4, 1.4, b2, Mt.paint2, .5, 12, s)]
    return o
def sitzform(lod):
    Z = np.linspace(-52, -444, 80 if lod == 0 else 12); T = tafel([(-444, 868, 100, 800), (-416, 846, 114, 796), (-370, 818, 128, 786), (-300, 805, 139, 780), (-220, 803, 134, 776), (-150, 811, 104, 780), (-90, 826, 74, 786), (-52, 842, 56, 792)], Z); k = 26 if lod == 0 else 8; R_ = []
    for z, (y, w, u) in zip(Z, T):
        a = np.linspace(-np.pi / 2, np.pi / 2, k); x = w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .62; v = np.maximum(np.cos(a), 0) ** .5; Y = u + 8 + (y - u - 8) * v; Y = Y - 3 * np.exp(-(x / 60) ** 2) * sst(-160, -240, z) * sst(-430, -360, z) # leichte Mulde
        if lod == 0: ph = (z + 6 * np.abs(x) / 30) / 26; g = np.abs((ph % 1) - .5) * 26; inn = sst(-120, -150, z) * sst(-424, -405, z) * (np.abs(x) < w * .74); Y = Y - 2.6 * np.exp(-(g / 2.2) ** 2) * inn; Y = Y - 2.4 * np.exp(-((np.abs(x) - w * .76) / 2.0) ** 2) * sst(-90, -120, z)
        R_.append(np.column_stack([np.r_[x, w * .93, -w * .93], np.r_[Y, u, u], np.full(k + 2, z)]))
    return loft(np.array(R_)[::-1])
def heckform(lod, luft=0): # Heck: läuft in Gliedern aus wie ein Libellenleib
    Z = np.linspace(-326, -782, 90 if lod == 0 else 9); T = tafel([(-782, 874, 852, 34, 846), (-740, 884, 848, 48, 834), (-660, 886, 838, 68, 816), (-560, 876, 826, 88, 796), (-450, 850, 812, 106, 780), (-380, 832, 804, 116, 776), (-326, 822, 800, 122, 778)], Z); k = 13 if lod == 0 else 4; R_ = []
    for z, (yt, yw, w, yb) in zip(Z, T):
        a = np.linspace(0, np.pi / 2, k); x = w * np.sin(a) ** .8; y = yw + (yt - yw) * np.maximum(np.cos(a), 0) ** .8; X = np.r_[x, w * .82, w * .6]; Y = np.r_[y, (yw + yb) / 2 - 2, yb]
        R_.append(np.column_stack([np.r_[X, -X[:0:-1]], np.r_[Y, Y[:0:-1]], np.full(2 * len(X) - 1, z)]))
    return loft(np.array(R_)[::-1])
def hinterteil(lod):
    o = []; n = 28 if lod == 0 else 8; o.append(fest(sitzform(lod), Mt.leder, 48)); h = heckform(lod)
    if lod == 0: # Glieder: umlaufende Fugen, dazwischen Lack; Griffmulde unter dem Rand
        h = ohne(h, *[platte([(z, 700), (z + 2.6, 700), (z + 2.6 + 26, 920), (z + 26, 920)], -150, 150, 0, m=Mt.gap) ^ ohne(kasten((0, 830, z + 20), (150, 90, 60), 0, Mt.gap), schieb(heckform(1).scale((.94, 1, 1)), (0, -3.5, 0))) for z in (-548, -620, -684, -738)])
    o.append(fest(h, Mt.paint, 40))
    # Soziuspolster
    Z = np.linspace(-452, -690, 44 if lod == 0 else 6); T = tafel([(-690, 892, 40, 878), (-660, 903, 56, 876), (-600, 906, 72, 868), (-530, 900, 86, 856), (-480, 888, 92, 846), (-452, 870, 88, 838)], Z); k = 20 if lod == 0 else 6; R_ = []
    for z, (y, w, u) in zip(Z, T): a = np.linspace(-np.pi / 2, np.pi / 2, k); x = w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6; Y = u + 4 + (y - u - 4) * np.maximum(np.cos(a), 0) ** .5; g = np.abs((((z + np.abs(x) * .2) / 26) % 1) - .5) * 26; Y = Y - (2.4 * np.exp(-(g / 2.2) ** 2) * (np.abs(x) < w * .72) if lod == 0 else 0); R_.append(np.column_stack([np.r_[x, w * .94, -w * .94], np.r_[Y, u - 26, u - 26], np.full(k + 2, z)]))
    o.append(fest(loft(np.array(R_)[::-1]), Mt.leder, 48))
    # Rücklicht: schmale Spange aus Segmenten um das Heckende
    w = np.radians(np.linspace(-150, 150, 45 if lod == 0 else 7)); B = np.column_stack([np.sin(w) * 40 * (1 + .25 * np.cos(w)), 862 + 0 * w, -748 - np.cos(w) * 40]); pr = rund(4.5, 7.5, 2.4, 2); o.append(fest(kzug(B, pr, (0, 1, 0)), Mt.tail)); o.append(fest(kasten((0, 862, -780), (24, 12, 5), 2), Mt.dark))
    # Kennzeichenhalter
    a = lambda M: M; P = weg([(0, 836, -716), (0, 800, -756), (0, 730, -806), (0, 640, -846)], 20 if lod == 0 else 5); W_ = np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [30, 22, 26]); R_ = []; t = norm(np.gradient(P, axis=0))
    for p, tt, b in zip(P, t, W_): v = norm(np.cross((1., 0, 0), tt)); q = rund(b, 8, 5, 3 if lod == 0 else 1); R_.append(p + np.outer(q[:, 0], (1, 0, 0)) + np.outer(q[:, 1], v))
    o.append(fest(loft(np.array(R_)), NARBE)); nr = norm(np.array([0, .30, -1.])); c = np.array([0, 652, -858.]); B = W.richt(nr, (0, 1, 0)); L = np.array([[-90, -50, 4], [90, -50, 4], [90, 50, 4], [-90, 50, 4]], float); o.append(fest(lege(platte(rund(94, 54, 6, 3), -2, 3.2, 1, 'z'), nr, c, (0, 1, 0)), Mt.trim)); o.append(Netz((L @ B.T + c) * .001, np.tile(nr, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), Mt.plate, np.array([[0, 0], [1, 0], [1, 1], [0, 1.]])))
    o.append(fest(kasten((0, 716, -826), (26, 7, 13), 3), NARBE)); o.append(fest(kasten((0, 709.4, -828), (18, 1.4, 7), .5), Mt.reverse)); o.append(fest(lege(platte(rund(26, 17, 5, 3), 0, 6, 1, 'z'), nr, (0, 580, -838), (0, 1, 0)), Mt.redLight)); o.append(fest(lege(platte(rund(30, 21, 6, 3), -5, 1, 1, 'z'), nr, (0, 580, -838), (0, 1, 0)), NARBE))
    for s in (1, -1): o += blinker((s * 26, 762, -790), (s * 118, 768, -796), s, -1, lod)
    return o
def blinker(a, b, s, v, lod): # Stiel und schmales Blinklicht; v = +1 vorn, -1 hinten
    a, b = np.array(a, float), np.array(b, float); d = norm(b - a); o = [schlauch(np.array([a, a + d * 30, b]), np.array([6.5, 5.2, 5]), Mt.rubber, 10 if lod == 0 else 5)]; P = rundweg([(-26, -7), (22, -9), (30, 0), (20, 9), (-26, 8)], 5, 3 if lod == 0 else 1); P = P * [s, 1]; o.append(fest(lege(platte(P, -13, 4, 3 if lod == 0 else 0, 'z'), (0, 0, v), b + d * 18, (0, 1, 0)), Mt.trim)); o.append(fest(lege(platte(versatz(ccw(P), 2.2), 3, 8, (0, 2.4) if lod == 0 else 0, 'z'), (0, 0, v), b + d * 18, (0, 1, 0)), Mt.turn)); return o
# ---------------- Fußrasten, Hebel, Kleinteile --------------------------------------------------------------------------------------
PEG = np.array([0, 352, -236.])
def raste(s, p, l, lod, m=Mt.alu): # Raste: gefräster Dorn mit Rippen
    n = 14 if lod == 0 else 6; pr = [(8, 0), (9, 2), (9, 12)]
    if lod == 0:
        for i in range(int((l - 18) // 7)): x = 14 + i * 7; pr += [(12, x), (12, x + 3.4), (10, x + 4.4), (10, x + 6)]
    return fest(lege(kdreh(pr + [(12.5, l - 4), (12.5, l - 1), (11, l)], n), (s, 0.02, -.04), p), m)
def kleinteile(lod):
    o = []; n = 28 if lod == 0 else 8
    for s in (1, -1):
        p = PEG * [0, 1, 1] + [s * 152, 0, 0]; q = platte(rundweg([(-178, 452), (-206, 458), (-262, 382), (-262, 336), (-220, 328), (-204, 372), (-176, 418)], 9, 4 if lod == 0 else 1), *sorted((s * 143, s * 154)), 2.4 if lod == 0 else 0); o.append(fest(q, GUSS)); o.append(raste(s, p, 88, lod)); 
        if lod == 0:
            o += bolz([(s * 154, 438, -198), (s * 154, 400, -218)], (s, 0, 0), 6, inbus); o.append(fest(platte(rundweg([(-262, 388), (-300, 400), (-318, 470), (-286, 486), (-256, 430)], 12, 4), *sorted((s * 150, s * 153)), .8), NARBE)); o.append(fest(lege(kdreh([(3, 0), (3, 16), (4, 18), (2, 21)], 12), (0, -1, 0), p + [s * 76, -12, -3]), Mt.brake))
            # Soziusrasten
            o += [schlauch(np.array(q_, float), 8.5, Mt.trim, 12) for q_ in ([(s * 110, 722, -336), (s * 133, 524, -430)], [(s * 98, 772, -452), (s * 133, 524, -440)])]; o.append(fest(zyl(s * 134 - 9, s * 134 + 9, 17, 2, 24, 'x', (0, 516, -434)), Mt.trim)); o.append(raste(s, np.array([s * 134, 516, -434.]), 68, lod, Mt.rubber))
    if lod == 0:
        # Schalthebel links mit Gestänge, Bremspedal rechts
        o.append(schlauch(weg([(160, 344, -232), (168, 336, -190), (166, 338, -130), (164, 346, -72)], 14), np.interp(np.linspace(0, 1, 14), [0, 1], [8, 6]), Mt.alu, 12)); o.append(fest(zyl(158, 200, 9, 1.6, 20, 'x', (0, 348, -70)), Mt.rubber)); o.append(schlauch(np.array([(160, 372, -210), (158, 400, -140), (156, 422, -78)], float), 4, Mt.brake, 10)); o += [fest(lege(zyl(-7, 7, 8, 1, 20), (1, 0, 0), p), Mt.alu) for p in ((160, 372, -210), (156, 422, -78))]; o.append(fest(platte(rundweg([(-88, 428), (-68, 428), (-72, 392), (-84, 392)], 6, 3), 146, 153, 1.4), Mt.alu))
        o.append(schlauch(weg([(-160, 342, -234), (-170, 330, -196), (-172, 326, -130), (-176, 336, -78)], 14), np.interp(np.linspace(0, 1, 14), [0, 1], [9, 7]), Mt.alu, 12)); o.append(fest(kasten((-186, 340, -68), (22, 4, 15), 1.6), Mt.alu)); o.append(fest(summe(*[kasten((-186, 344.6, z), (20, 1.6, 1.4), .5) for z in (-78, -72, -66, -60)]), Mt.brake)); o.append(fest(summe(lege(zyl(-26, 22, 11, 2, 24), (0, 1, .1), (-148, 408, -262)), kasten((-146, 392, -258), (9, 8, 12), 2)), Mt.trim)); o.append(bahnrohr([(-148, 430, -260), (-142, 480, -270), (-128, 560, -260), (-118, 640, -230)], 4, Mt.rubber, 8, 16))
        # Federbein mit Feder
        fa, fb = np.array([-34, 676, -128.]), np.array([-34, 442, -262.]); d = norm(fb - fa); l = np.linalg.norm(fb - fa); o.append(fest(lege(summe(zyl(20, l * .55, 22, 2, 28), zyl(l * .5, l - 10, 8, 0, 16), kdreh([(38, l * .28), (40, l * .28 + 3), (40, l * .28 + 10)], 32), kdreh([(38, l - 34), (40, l - 30), (40, l - 22), (30, l - 16)], 32), lege(zyl(-20, 20, 15, 2, 24), (1, 0, 0)), lege(zyl(-20, 20, 15, 2, 24), (1, 0, 0), (0, 0, l))), d, fa, (1, 0, 0)), Mt.trim)); o.append(fest(lege(feder(l * .28 + 10, l - 34, 32, 5.6, 6.5), d, fa, (1, 0, 0)), Mt.paint2)); o.append(fest(lege(summe(zyl(-10, 74, 18, 3, 24)), norm(np.array([0, .3, -1.])), (-86, 676, -118)), GOLD)); o.append(bahnrohr([(-34, 664, -140), (-56, 690, -130), (-80, 684, -124)], 5, Mt.rubber, 8, 12))
        o.append(fest(lege(summe(zyl(-9, 9, 21, 2, 28), kasten((0, 26, 0), (14, 18, 8), 2)), (1, 0, 0), (112, 262, -112)), SCHWARZ)) # Lager des Seitenständers
        # Batteriekasten, Regler, Kabelstränge, Sicherungskasten
        o.append(fest(platte(rundweg([(-96, 700), (-108, 778), (-262, 770), (-262, 690), (-190, 640), (-130, 640)], 10, 3), -84, 84, 3), NARBE)); o.append(fest(summe(kasten((62, 566, -148), (34, 26, 9), 2), *[kasten((62, y, -160), (32, 1.6, 7), .5) for y in range(546, 590, 8)]), Mt.alu)); o += [bahnrohr(P, r, Mt.rubber, 8, 18) for P, r in (([(120, 812, 300), (128, 756, 190), (126, 676, 70), (118, 596, -40), (96, 540, -110)], 6.5), ([(-118, 806, 300), (-126, 748, 196), (-124, 660, 60), (-112, 592, -30)], 5.5), ([(96, 540, -110), (106, 500, -20), (112, 470, 60), (110, 446, 110)], 5))]
        o.append(fest(lege(summe(zyl(0, 26, 24, 2, 28), zyl(26, 34, 17, 1, 24)), (1, 0, 0), (102, 600, -96)), NARBE))
    return o
# ---------------- Lampenmaske, Windschild, Anzeige, vordere Blinker (lenken mit) -----------------------------------------------------
def maske(lod):
    o = []; r = lambda P, k: np.asarray(P) * k + np.array([0, 856.]) * (1 - k); g = 4 if lod == 0 else 1
    U = rundweg([(0, 944), (64, 936), (116, 908), (110, 862), (74, 812), (44, 770), (0, 760), (-44, 770), (-74, 812), (-110, 862), (-116, 908), (-64, 936)], [10, 26, 18, 30, 30, 16, 10, 16, 30, 30, 18, 26], g); U = ccw(U)
    L = [(478, r(U, .66)), (492, r(U, .84)), (520, r(U, .95)), (560, U), (580, r(U, .985)), (592, r(U, .93)), (597, r(U, .87))] if lod == 0 else [(478, r(U, .66)), (520, r(U, .95)), (575, U), (596, r(U, .88))]
    bug = lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] + np.clip((V[:, 2] - 478) / 90, 0, 1) * (30 * (1 - (np.abs(V[:, 0]) / 118) ** 1.7) - .16 * (V[:, 1] - 856))])
    M = stapel(L, 'z', weich=True).refine_to_length(13 if lod == 0 else 60).warp_batch(bug); au = rundweg([(24, 866), (34, 846), (90, 878), (103, 902), (88, 909), (32, 890)], [6, 9, 12, 6, 8, 10], 4 if lod == 0 else 1)
    for s in (1, -1): M = ohne(M, platte(au * [s, 1], 566, 720, 0, 'z', Mt.dark))
    if lod == 0: M = ohne(M, platte(rundweg([(-3.4, 798), (3.4, 798), (4, 850), (-4, 850)], 2.4, 3), 612, 720, 0, 'z', Mt.dark), *[platte(rundweg([(s * 30, 898), (s * 92, 917), (s * 96, 922), (s * 30, 906)], 2, 2), 590, 720, 0, 'z', Mt.dark) for s in (1, -1)])
    q = fest(M, Mt.paint, 42); F_ = rundweg([(-15, 905), (15, 905), (24, 838), (62, 800), (40, 758), (-40, 758), (-62, 800), (-24, 838)], [8, 8, 14, 10, 14, 14, 10, 14], 4); d = np.where(q.V[:, 2] > .5, abstand(q.V[:, :2] * 1000, F_), 40.0) * .001
    if lod < 2: d = q.linien(d, (0,)); q.m[q.zwischen(d, -9, 0) & (q.m == Mt.paint) & (q.mitte()[:, 2] > .5)] = NARBE # dunkles Mittelfeld
    o.append(q)
    for s in (1, -1): # zwei Linsen je Auge, Glas bündig zur Maske
        for x, y, q in ((47, 869, 13.5), (76, 885, 12)):
            c = np.array([s * x, y, 566.]); o.append(fest(lege(kdreh([(q + 3, 0), (q + 3, 14), (q + 1.6, 16), (q + .6, 13), (q, 10)], 32 if lod == 0 else 8), (0, 0, 1), c), Mt.reflektor if False else Mt.chrome)); o.append(fest(lege(kdreh([(q, 8), (q, 11), (q * .92, 15), (q * .72, 19), (q * .4, 21.6), (0, 22.4)], 28 if lod == 0 else 8), (0, 0, 1), c), Mt.lens))
        if lod < 2: G = platte(versatz(ccw(au * [s, 1]), .8), 594, 596.4, 0, 'z').refine_to_length(12 if lod == 0 else 60).warp_batch(bug); o.append(fest(G, Mt.cover))
    if lod == 0: # Tagfahrlicht: Leib und zwei Flügellinien
        o.append(fest(platte(rundweg([(-2.6, 799), (2.6, 799), (3.2, 849), (-3.2, 849)], 1.8, 3), 600, 616, 1.4, 'z').refine_to_length(12).warp_batch(lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] + 22 - .16 * (V[:, 1] - 856)])), Mt.drl)); o += [fest(platte(rundweg([(s * 31, 898.8), (s * 92, 917.6), (s * 95, 921.2), (s * 31, 905)], 1.6, 2), 576, 594.2, 1, 'z').refine_to_length(12).warp_batch(bug), Mt.drl) for s in (1, -1)]
        for s in (1, -1): # Halter an die Standrohre
            o.append(fest(lege(kring([(27.3, -13), (33, -13), (33, 13), (27.3, 13)], 36), A, ga(640, s * LK)), NARBE)); o.append(fest(loft(np.array([np.column_stack([np.full(12, x), p[:, 1] + y, p[:, 0] + z]) for x, y, z, k in ((s * 100, 886, 502, 1), (s * 78, 878, 524, .9)) for p in [rund(12 * k, 17 * k, 4, 2)]])), NARBE))
        o.append(fest(platte(rundweg([(-52, 776), (52, 776), (30, 742), (-30, 742)], 9, 3), 520, 566, 3, 'z'), NARBE))
    # Windschild aus dunklem Glas, Rand mit Schrauben
    S_ = ccw(rundweg([(-90, 926), (90, 926), (78, 1006), (36, 1052), (-36, 1052), (-78, 1006)], [12, 12, 30, 24, 24, 30], g)); wb = lambda V: np.column_stack([V[:, 0], V[:, 1], V[:, 2] + 566 - .62 * (V[:, 1] - 926) - .0042 * V[:, 0] ** 2]); o.append(fest(platte(S_, 0, 3, .8 if lod == 0 else 0, 'z').refine_to_length(16 if lod == 0 else 70).warp_batch(wb), Mt.glass, 40))
    if lod == 0: q = wb(np.array([[s * 66, y, 3.] for s in (1, -1) for y in (944,)])); o += bolz(list(q), norm(np.array([0, .53, .85])), 5, inbus)
    # Anzeige: Farbbildschirm im Gehäuse, zum Fahrer geneigt
    n = norm(np.array([0, .72, -.69])); c = np.array([0, 1056, 474.]); h = lambda M_: lege(M_, n, c, (0, 1, 0)); o.append(fest(h(platte(rund(76, 48, 9, g), -13, 6, 2.4 if lod == 0 else 0, 'z')), Mt.trim)); B = W.richt(n, (0, 1, 0)); L = np.array([[-69, -41, 6.3], [69, -41, 6.3], [69, 41, 6.3], [-69, 41, 6.3]]); o.append(Netz((L @ B.T + c) * .001, np.tile(n, (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), KSCHIRM, np.array([[0, 0], [1, 0], [1, 1], [0, 1.]])))
    if lod == 0: o.append(fest(loft(np.array([np.outer(p[:, 0], (1, 0, 0)) + np.outer(p[:, 1], (0, 0, 1)) + [0, y, z] for y, z, k in ((966, 420, 1), (1004, 444, .8), (1046, 474, .9)) for p in [rund(34 * k, 9, 4, 2)]])), NARBE)); o.append(bahnrohr([(0, 1040, 484), (10, 1000, 486), (14, 940, 480), (20, 880, 470)], 6, Mt.rubber, 8, 14)); o.append(fest(summe(zyl(-14, 13, 17, 1.6, 28), kdreh([(10, 12), (10, 15), (9, 16)], 24)).transform(np.column_stack([W.richt(A), sa(740, 0, 40)])), Mt.trim)); o.append(fest(lege(kasten((0, 0, 3), (9, 1.6, 9), .8), A, sa(757, 0, 40)), Mt.alu))
    for s in (1, -1): o += blinker((s * 104, 862, 520), (s * 172, 866, 524), s, 1, lod)
    return o
def vorn(lod=0): import krad; return netz.eins([krad.vorn(lod)] + maske(lod))
def staender(lod=0): # Seitenständer, ausgeklappt gezeichnet; Drehpunkt (118, 262, -112), Achse x. Eingeklappt dreht ihn das Spiel nach hinten
    p = np.array([118, 262, -112.]); e = np.array([200, 41, -96.]); n = 14 if lod == 0 else 6; o = [schlauch(weg([p, p + (e - p) * .5 + [6, 0, 0], e], 10), np.linspace(10.5, 8, 10), Mt.trim, n), fest(lege(platte(rundweg([(-19, -36), (19, -36), (16, 26), (-16, 26)], 9, 3), 0, 7, 1.6, 'z'), norm(np.array([-.158, 1, 0])), e + [6, -9, 0], (0, 0, 1)), Mt.trim), fest(lege(summe(zyl(-10, 10, 15, 2, 24), kdreh([(9, 9), (9, 16), (8, 17)], 6, facette=True)), (1, 0, 0), p), Mt.trim)]
    if lod == 0: d = norm(e - p); o.append(fest(lege(feder(10, 118, 5.6, 1.4, 22, k=6, ns=8), d, p + [15, 0, -10], (0, 0, 1)), Mt.brake)); o.append(schlauch(np.array([p + d * 150 + [4, 0, 0], p + d * 160 + [22, 4, 6], p + d * 162 + [40, 8, 10]]), 4.5, Mt.trim, 8))
    return netz.eins(o)
def rumpf(lod=0): return netz.eins(rahmen_(lod) + motor(lod) + auspuff(lod) + kuehler(lod) + verkleidung(lod) + hinterteil(lod) + kleinteile(lod))
