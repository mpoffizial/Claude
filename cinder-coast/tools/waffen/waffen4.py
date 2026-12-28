# Elektroschocker, Nahkampfwerkzeuge, Wurfkörper und Kleinteile – eigene Entwürfe
from werk import *
def zitter(L): # Zitterrochen: flacher, breiter Kopf wie ein Rochen, leuchtende Augen, zwei Kupferstacheln
    F = Bau(L, 81); R = 15; e = 5 if L == 0 else 1; k = 56 if L == 0 else 22
    KS = [(-46, 48, 60, 9, 2.4), (-40, 45, 66, 12.5, 2.4), (-20, 42, 73, 14.5, 2.5), (10, 42, 78, 16.5, 2.6), (44, 43, 79, 20, 2.6), (74, 45, 78, 23.5, 2.7), (96, 47, 76, 23, 2.9), (108, 49, 73.5, 20.5, 3.2)]; o = dict(ach='z', n=44 if L == 0 else 12, k=k, f=1.6); q = saeule(KS, **o)
    teil = platte(rundweg([(-60, 58), (-10, 59), (30, 56), (70, 60), (130, 60), (130, 100), (-60, 100)], [0, 10, 14, 14, 0, 0, 0], 5), -60, 60, 0); schl = [] if L else [t for i in range(4) for t in beide(platte(rundweg([(58 + i * 10, 66), (62 + i * 10, 66), (67 + i * 10, 74), (63 + i * 10, 74)], 1.4, 3), 14, 60, 0))]
    oben = ohne(q ^ teil, *schl, tasche(rund(7.5, 20, 4, e, (0, 30)), 78.4, 1.4, 1, .7, 'y'), kasten((0, 80, 98), (3, 3, 20), .4)); F(oben, Mo.gelb); unten = ohne(saeule(KS, -.7, **o), platte(rundweg([(-60, 58.6), (-10, 59.6), (30, 56.6), (70, 60.6), (130, 60.6), (130, 100), (-60, 100)], [0, 10, 14, 14, 0, 0, 0], 5), -60, 60, 0), kasten((0, 61, 112), (13, 8.2, 9), 1)); F(unten, Mo.poly)
    if L == 0: F(ohne(saeule(KS, -2.0, **o), kasten((0, 61, 112), (13, 8.2, 9), 1)), Mo.loch)
    # Augen, Ladeanzeige, Visier
    for s in (1, -1): F(um(schieb(saeule([(-9, -2.4, 2.4, 1.6), (-4, -3.4, 3.4, 2.4), (4, -3.4, 3.4, 2.4), (9, -2.0, 2.0, 1.4)], ach='z', e=2, n=10, k=20, f=.4), (0, 0, 0)), 'y', s * -16).translate([s * 12.6, 76.4, 72]), Mo.tuerkis)
    for i in range(4): F(kasten((0, 77.5, 19 + i * 7.2), (4.6, .55, 2.2), .3), Mo.tuerkis if i < 3 else Mo.poly)
    F(ohne(platte(rundweg([(-34, 64), (-14, 66), (-14, 74), (-20, 84), (-31, 84), (-36, 76)], [0, 0, 6, 1.5, 1.5, 6], 4), -8.6, 8.6, 1.2), kasten((0, 84, -26), (1.9, 3, 19), 0)), Mo.poly); F(platte(rundweg([(88, 74), (104, 74), (101, 84), (95, 84)], [0, 0, 1.2, 1.2], 3), -1.9, 1.9, .5), Mo.poly); F(zyl(94.6, 94.9, 1.1, 0, 12, c=(0, 81.6, 0)), Mo.weiss)
    # Kopf mit zwei Kontaktstacheln und Kabelfenster
    F(ohne(kasten((0, 61, 104), (12.4, 7.6, 7), 1), *[zyl(100, 130, 3.6, 0, 20, c=(s * 6.6, 61, 0)) for s in (1, -1)]), Mo.poly); F(kasten((0, 61, 99), (12, 7, 2), 0), Mo.loch)
    for s in (1, -1): F(dreh([(2.6, 98), (2.6, 106), (1.4, 108), (1.1, 113), (.3, 119)], 18 if L == 0 else 8, c=(s * 6.6, 61, 0)), Mo.kupfer); F(platte(rundweg([(98, 52), (114, 53.4), (115, 56), (98, 56)], [0, 1, 1, 0], 2), s * 17 - 1.6, s * 17 + 1.6, .4), Mo.alu)
    # Griff mit Akku
    GS = [(-58, -22, 25, 14.6), (-52, -23, 25.6, 15.2), (-40, -23, 24, 14.8), (-14, -23.4, 22.6, 14.2), (8, -22.6, 22.4, 13.6), (28, -22, 23, 12.8), (46, -24, 24, 12.4)]; g_ = dict(n=32 if L == 0 else 10, k=48 if L == 0 else 20, f=2); g = um(saeule(GS, **g_), 'x', R); b = zug(bahn([(66, 47), (66, 24), (58, 15), (32, 13), (12, 18)], [10, 9, 14], 8 if L == 0 else 3), rund(2.1, 5.4, 1.4, 3)); F(summe(ohne(g, kasten((0, 70, 0), (40, 16, 80), 0)), b), Mo.poly)
    if L == 0: F(um(belag(GS, rundweg([(-13, -36), (13, -37), (13, -6), (9, 12), (-8, 14), (-14, -4)], [4, 4, 14, 6, 6, 14], 5), .45, .8, **g_), 'x', R), Mo.polyg)
    F(um(saeule([(-65, -23, 26.5, 15.4, 4), (-61, -24, 27.4, 16.2, 4), (-54, -23.4, 26.4, 16, 4)], n=6, k=44 if L == 0 else 18, f=1.4), 'x', R), Mo.gelb); abzug(F, 46, 45, 3.4, Mo.gelb, 23)
    F(platte(rundweg([(12, 50), (34, 50), (36, 52.6), (34, 55), (12, 55)], [1, 1, 1, 1, 1], 2), 14.8, 17.2, .6), Mo.bruen)
    if L == 0:
        for s_, u in ((1, (0, .5)), (-1, (.5, 1))): n_ = (s_ * .995, 0, -.1); F(lege(platte(rund(23, 4.2, 1.6, 4), -4, .9, .4, 'z'), n_, (s_ * 20.5, 53, 57)), Mo.bruen); F.schrift((s_ * 21.4, 53, 56.9), 40, 13, n_, hh=5.2, u=u)
        bolzen(F, L, [(50, -18)], 14.2, 2.4, 'torx')
    return {'': F}
def messer(L): # feststehende Klinge mit Hohlkehle, Griff aus Lederscheiben und Messingringen
    F = Bau(L, 82); n = 64 if L == 0 else 14
    W = welle([(34, 12.6, -13.4, 2.1), (70, 13.0, -13.8, 2.1), (110, 13.0, -14.0, 2.05), (140, 11.4, -13.0, 1.95), (165, 7.4, -9.6, 1.7), (185, 2.6, -4.2, 1.2), (197, -.9, -1.1, .5)], n); R = []
    for z, a, b, t in W: m = b + (a - b) * .6; R.append([[t * .8, a, z], [t, a - .4, z], [t, m, z], [.14, b, z], [-.14, b, z], [-t, m, z], [-t, a - .4, z], [-t * .8, a, z]])
    kl = loft(R, s=False); kl = ohne(kl, *beide(tasche(rund(38, 2.0, 1.9, 5 if L == 0 else 1, (84, 6.6)), 2.08, .8, 1, .35)), *([] if L else [platte([(39 + i * 3.2, 14), (41.6 + i * 3.2, 14), (40.3 + i * 3.2, 11.9)], -5, 5, 0) for i in range(7)])); F(kl, Mo.klinge)
    ha = platte(rundweg([(-5.4, -21), (5.4, -21), (7, -16), (7, 13), (5.4, 18), (-5.4, 18), (-7, 13), (-7, -16)], [3, 3, 3, 3, 3, 3, 3, 3], 3), 27.5, 34.5, 1.6, 'z'); F(ha, Mo.stahl)
    G = [(-70, -10.5, 10.5, 9.0), (-62, -13.2, 12.6, 10.6), (-46, -14.0, 13.0, 11.2), (-24, -13.0, 12.6, 11.0), (-2, -14.4, 13.4, 11.8), (16, -13.4, 12.8, 11.4), (28, -13.0, 12.4, 10.8)]; o = dict(ach='z', e=2.3, n=40 if L == 0 else 10, k=36 if L == 0 else 14, f=.8); g = saeule(G, **o); nut = [] if L else [ohne(kasten((0, 0, z), (30, 30, .32), 0), saeule(G, -.7, **o)) for z in np.arange(-44, 24, 4.9)]; schn = lambda a, b: kasten((0, 0, (a + b) / 2), (40, 40, (b - a) / 2), 0)
    F(ohne(g ^ schn(-50, 23.5), *nut), Mo.leder); F(saeule(G, .25, **o) ^ schn(23.4, 27.6), Mo.messing); F(saeule(G, .25, **o) ^ schn(-53, -49.9), Mo.messing); F(ohne(saeule(G, .5, **o) ^ schn(-72, -52.9), zyl(-30, 30, 2.8, 0, 20, 'x', (0, 0, -63))), Mo.stahl)
    if L == 0: F.schrift((2.1, 0, 0), 1, 1, (1, 0, 0), hh=.1) if 0 else None
    return {'': F}
def schlaeger(L): # gedrehter Holzschläger mit Griffband, Farbringen und Kerben
    F = Bau(L, 83); n = 44 if L == 0 else 16; P = [(-126, 17), (-124, 22), (-119, 25), (-113, 24.4), (-106, 18.5), (-98, 14), (-86, 12.6), (0, 12.5), (90, 13.2), (180, 15.6), (270, 20), (360, 26), (440, 30.6), (520, 33), (600, 33.4), (636, 32.4), (650, 29.6), (657, 25), (660, 18)]; W = welle(P, np.concatenate([np.linspace(-126, -90, 14), np.linspace(-80, 640, 34), [645, 649, 653, 656.5, 659, 660]]) if L == 0 else [-126, -122, -112, -100, -80, 60, 180, 270, 360, 450, 540, 630, 652, 660]); q = dreh([(r, z) for z, r in W] + [(14, 657.5), (7, 655)], n); dl = np.random.default_rng(5)
    if L == 0: q = ohne(q, *[(lambda z, w, r, t: schieb(dreh([(0.01, -r)] + [(r * np.cos(a), r * np.sin(a)) for a in np.linspace(-1.3, 1.3, 12)] + [(0.01, r)], 22), ((33 + r - t) * np.cos(w), (33 + r - t) * np.sin(w), z)))(*x) for x in ((498, 1.1, 26, 1.0), (540, 1.5, 20, .8), (561, .7, 34, 1.1), (472, 4.0, 18, .8), (585, 3.4, 24, 1.0), (530, 5.2, 30, .9))])
    F(q, Mo.holz, (1, .81))
    B = [(12.6, -100)]
    for i in range(17): z = -99 + i * 13.0; B += [(14.4 + (0 if i else .6), z), (13.7, z + 12.6)]
    F(reifen([(12.0, -99), (12.0, 122)] + [(r, z) for r, z in B[::-1]], n) if L == 0 else reifen([(12, -100), (14, -100), (14, 122), (12, 122)], n), Mo.band); r_ = lambda z: float(np.interp(z, [w[0] for w in W], [w[1] for w in W])); F(reifen([(12, 120), (14.5, 120), (14.7, 132), (12, 132)], n), Mo.rot)
    for a, b, m in ((318, 324, Mo.rot), (328, 331, Mo.weiss), (335, 341, Mo.rot), (612, 618, Mo.rot)): F(reifen([(r_(a) - 2, a), (r_(a) + .12, a), (r_(b) + .12, b), (r_(b) - 2, b)], n), m)
    return {'': F}
def brecheisen(L): # Sechskantstahl, lackiert, geschmiedete Enden blank geschliffen
    F = Bau(L, 84); hx = lambda a, b: np.array([[a * .5, -b], [a, 0], [a * .5, b], [-a * .5, b], [-a, 0], [-a * .5, -b]]); P = bahn([(-196, -10), (-150, 0), (392, 0), (452, 16), (466, 62), (446, 92), (396, 106)], [90, 90, 46, 40, 40], 14 if L == 0 else 4); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); l = d[-1]; s_ = np.unique(np.concatenate([np.linspace(0, 58, 10 if L == 0 else 4), np.linspace(58, 500, 6 if L == 0 else 3), d[d > 500], np.linspace(l - 74, l, 14 if L == 0 else 5)])); Q = np.stack([np.interp(s_, d, P[:, i]) for i in range(3)], 1); t = norm(np.gradient(Q, axis=0)); h = np.cross(t, [1.0, 0, 0]); a = np.interp(s_, [0, 6, 58, l - 74, l - 8, l], [13, 13, 10.4, 10.4, 15.5, 15.5]); b = np.interp(s_, [0, 10, 58, l - 74, l - 10, l], [.8, 2.6, 9.0, 9.0, 3.0, .9]); R = [q + np.outer(e[:, 0], [1, 0, 0]) + np.outer(e[:, 1], hh) for q, hh, e in zip(Q, h, (hx(x, y) for x, y in zip(a, b)))]; k = loft(R, s=False)
    e_ = Q[-1]; t_ = t[-1]; kl = np.array([[-4.6, 3], [4.6, 3], [.9, -44], [-.9, -44]]); kerbe = platte(kl, -30, 30, 0, 'z').transform(np.column_stack([np.array([1.0, 0, 0]), t_, np.cross([1.0, 0, 0], t_), e_])); k = ohne(k, kerbe); vorn = kasten((0, 0, -218), (40, 40, 42), 0); zi = kasten((0, 110, 372), (40, 40, 46), 0); F(ohne(k, vorn, zi), Mo.lack); F(k ^ summe(vorn, zi), Mo.stahl)
    return {'': F}
def zuender(F, L, y, r, hy, lang, mb=Mo.lack): # Zünderkopf mit Sicherungsbügel und Ring; Bügel liegt vorn (z) an
    n = 32 if L == 0 else 12; F(ohne(dreh([(r, y), (r, y + 6), (r * .82, y + 8), (r * .82, y + 15), (r * .6, y + 17)], n, 'y'), *([] if L else kerben(r, .6, 5.4, 18, .7, .7, 'y', (0, y, 0)))), Mo.grau); F(kasten((0, y + 17, 1), (r * .52, 5, r * .72), 1.2), Mo.grau)
    P = np.array([[0, y + 21, -r * .55], [0, y + 23.6, 0], [0, y + 23.4, r * .8], [0, y + 20, r * 1.35], [0, y + 12, hy - 3], [0, y - 2, hy + 1.2], [0, y - lang, hy + 1.6], [0, y - lang - 5, hy + 4.6]], float); f = np.linspace(0, 1, len(P)); from scipy.interpolate import PchipInterpolator; t = np.linspace(0, 1, 30 if L == 0 else 8); bg = zug(PchipInterpolator(f, P)(t), rund(5.6, .75, .4, 1), hoch=(1, 0, 0)) if 0 else None; Q = PchipInterpolator(f, P)(t); q = norm(np.gradient(Q, axis=0)); h = np.cross([1.0, 0, 0], q); R = [c + np.array([[-5.8, 0, 0], [5.8, 0, 0], [5.8, 0, 0], [-5.8, 0, 0]]) + np.outer([-.7, -.7, .7, .7], hh) for c, hh in zip(Q, h)]; F(loft(R, s=False), mb, w=24); F(zyl(-r * .62, r * .62, 1.6, .3, 14, 'x', (0, y + 19.5, -r * .4)), Mo.stahl)
    F(draht([[-r * .8, y + 16, 3], [r * 1.0, y + 16, 3]], 1.0, 8, hoch=(0, 1, 0)), Mo.stahl); a = np.linspace(0, 2 * np.pi, 33 if L == 0 else 13)[:-1]; rr = 11.5; c = np.array([-r * .8 - rr, y + 13, 5]); K = kreis(1.15, 8 if L == 0 else 5); Rg = np.array([[c + np.array([np.cos(w), np.sin(w), .22 * np.cos(w)]) * (rr + x) + np.array([-.2, 0, 1.0]) * z for x, z in K] for w in a]); m_ = len(a); kk = len(K); V = Rg.reshape(-1, 3); i = np.arange(m_)[:, None] * kk; j = np.arange(kk)[None]; i2 = ((np.arange(m_) + 1) % m_)[:, None] * kk; j2 = (np.arange(kk) + 1) % kk; T = np.concatenate([np.stack([i + j, i + j2, i2 + j2], -1).reshape(-1, 3), np.stack([i + j, i2 + j2, i2 + j], -1).reshape(-1, 3)]); F(koerper(V, T, fl(len(T), -1, 0.0, True)), Mo.stahl)
def granate(L): # Gusskörper mit Basaltwaben
    F = Bau(L, 85); n = 56 if L == 0 else 20; P = welle([(-41, 12), (-38, 20), (-30, 27.6), (-16, 31.6), (0, 32.6), (12, 31), (22, 25.6), (28, 18), (30, 13)], 26 if L == 0 else 9); q = dreh([(r, y) for y, r in P], n, 'y')
    if L == 0:
        nr = 10; w0 = 2 * np.pi / nr; cut = []; h = 32.6 * w0 / np.sqrt(3) # Kantenlänge der Waben
        for row in range(-2, 2):
            for i in range(nr):
                wi = (i + .5 * (row % 2)) * w0; y = -4 + row * 1.5 * h; ec = [(wi + .5 * w0 * a, y + b * h) for a, b in ((1, .5), (0, 1), (-1, .5), (-1, -.5))]
                for (a1, y1), (a2, y2) in zip(ec[:-1], ec[1:]):
                    p = lambda a, yy, r: np.array([np.sin(a) * r, yy, np.cos(a) * r]); r1, r2 = (np.interp(v, P[:, 0], P[:, 1]) for v in (y1, y2)); m1, m2 = p(a1, y1, r1), p(a2, y2, r2); d = norm(m2 - m1); no = norm(p((a1 + a2) / 2, 0, 1)); se = np.cross(d, no); g = lambda m: [m - no * 1.7 - se * .55, m - no * 1.7 + se * .55, m + no * 3 + se * 1.7, m + no * 3 - se * 1.7]; cut.append(loft([g(m1 - d * .8), g(m2 + d * .8)], s=False))
        q = ohne(q, *cut)
    F(q, Mo.lack); F(dreh([(13.4, 28), (13.4, 33), (11, 34)], n, 'y'), Mo.grau); zuender(F, L, 33, 10.5, 33, 58)
    F.schrift((0, 12, 34.4), 1, 14, (0, 0, 1), hh=.1) if 0 else None
    if L == 0: F.rundschrift((0, -33.5, 0), 25.6, 34, 14, 4.2, 180, Mo.gelb if 0 else Mo.gravur, u=(0, .5))
    return {'': F}
def rauch(L): # gebördelte Dose mit Farbband und Austrittslöchern
    F = Bau(L, 86); n = 56 if L == 0 else 20; q = dreh([(26, -55), (29.4, -55), (30.4, -54), (30.4, -52), (28.8, -50.6), (28.8, 46), (30.2, 47.4), (30.2, 49.6), (29.2, 50.6), (26.6, 50.6), (26.0, 48.6), (12, 48.6)], n, 'y'); F(ohne(q, *([] if L else [zyl(44, 60, 3.0, 0, 16, 'y', (np.cos(a) * 19, 0, np.sin(a) * 19)) for a in np.arange(5) * 2 * np.pi / 5 + .3])), Mo.lack)
    F(reifen([(28, 8), (29.0, 8), (29.0, 34), (28, 34)], n, 'y'), Mo.weiss); F(reifen([(28, 2), (29.0, 2), (29.0, 5), (28, 5)], n, 'y'), Mo.gelb); F(reifen([(28, -44), (29.0, -44), (29.0, -40), (28, -40)], n, 'y'), Mo.gelb)
    if L == 0:
        for w in (90, 270): F.rundschrift((0, 21, 0), 29.0, 62, 14, 10.5, w, Mo.gravurd, u=(.5, 1))
    zuender(F, L, 48, 10.5, 32, 60, Mo.stahl); return {'': F}
def blend(L): # gelochter Stahlkäfig, innen heller Kern, sechseckige Endkappen
    F = Bau(L, 87); n = 48 if L == 0 else 18; k = reifen([(22.6, -36), (25.4, -36), (25.4, 36), (22.6, 36)], n, 'y'); F(ohne(k, *[um(lege(platte(rund(4.2, 7.0, 4.1, 5 if L == 0 else 1), 15, 40, 0, 'z'), (0, 0, 1), (0, y, 0)), 'y', a * 45 + (i % 2) * 22.5) for i, y in enumerate((-22, 0, 22)) for a in range(8)]), Mo.bruen); F(zyl(-37, 37, 17.6, 0, n, 'y'), Mo.grau); F(reifen([(17, -8), (18.0, -8), (18.0, 8), (17, 8)], n, 'y'), Mo.weiss)
    for a, b in ((-49, -35), (35, 46)): F(platte(np.array([[np.cos(w) * 29.0, np.sin(w) * 29.0] for w in np.arange(6) * np.pi / 3]), a, b, 2.0, 'y'), Mo.lack); F(reifen([(25, (a + b) / 2 - 1.4), (29.6, (a + b) / 2 - 1.4), (29.6, (a + b) / 2 + 1.4), (25, (a + b) / 2 + 1.4)], 6, 'y') if 0 else zyl(a - .8 if a < 0 else b - .5, a + .5 if a < 0 else b + .8, 20, .4, n, 'y'), Mo.bruen)
    if L == 0: F.schrift((0, 40.6, 25.17), 24, 15, (0, 0, 1), hh=6.2, u=(0, .5)); F.schrift((0, -42, 25.17), 24, 15, (0, 0, 1), hh=5.4, u=(.5, 1)); F.schrift((0, -42, -25.17), 24, 15, (0, 0, -1), hh=6.2, u=(0, .5))
    zuender(F, L, 44, 10, 29.5, 62, Mo.stahl); return {'': F}
def flasche(L): # Glasflasche mit Stoffstreifen
    F = Bau(L, 88); n = 56 if L == 0 else 20; q = dreh([(12, -96.5), (24, -98), (31, -99.6), (34, -97.6), (35.4, -93), (35.6, -84), (35.0, -80)] + [(r, y) for y, r in welle([(-78, 35.2), (20, 35.2), (38, 34.4), (56, 28), (72, 19), (88, 14.6), (112, 13.4), (132, 13.0)], 26 if L == 0 else 9)] + [(15.4, 133), (15.8, 135), (15.8, 142), (15, 144), (13, 144.6), (10.4, 144.2), (10.0, 140)], n, 'y'); F(q, Mo.flaschenglas)
    et = reifen([(34.4, -58), (35.55, -58), (35.55, 4), (34.4, 4)], n, 'y'); rs = np.random.default_rng(3); F(ohne(et, *([] if L else [kasten((np.sin(a) * 36, y, np.cos(a) * 36), (w, h, 9), 0).rotate([0, 0, float(g)]) if 0 else um(kasten((0, y, 36), (w, h, 6), 0), 'z', g, (0, y, 36)).rotate([0, float(np.degrees(a)), 0]) for a, y, w, h, g in ((.2, 6, 14, 7, 12), (1.3, -60, 10, 6, -14), (2.4, 5, 18, 5, -8), (3.5, -59, 16, 5, 9), (4.6, 4, 9, 9, 22))])), Mo.etikett); F(reifen([(12.6, 100), (14.4, 100), (14.7, 118), (12.8, 118)], n, 'y'), Mo.band)
    # Lappen: zusammengedrückt im Hals, darüber zwei hängende Zipfel
    t = np.linspace(0, 1, 26 if L == 0 else 8); k = 40 if L == 0 else 14; R = []
    for u in t:
        a = np.arange(k) / k * 2 * np.pi; w = np.interp(u, [0, .22, .4, .7, 1], [8.6, 9.6, 14, 15, 9]); d = np.interp(u, [0, .22, .5, 1], [8.6, 9.2, 8.6, 3.0]); f = 1 + np.interp(u, [0, .25, 1], [.06, .12, .2]) * np.sin(a * 5 + u * 4) + .06 * np.sin(a * 9 - u * 7); c = np.array([np.interp(u, [0, .4, 1], [0, 1, 7]), 0, np.interp(u, [0, .4, 1], [0, 1, 6])]); y = 128 + 70 * np.sin(u * 1.5) + 3.0 * np.sin(a * 3 + 1) * u; R.append(np.stack([c[0] + np.cos(a) * w * f, y, c[2] + np.sin(a) * d * f], 1))
    F(loft(R), Mo.stoff, w=70)
    for s, ox, oz, sp in ((1, 9, 8, 0), (-1, -11, 5, 2)):
        R = []; k = 24 if L == 0 else 10
        for u in np.linspace(0, 1, 18 if L == 0 else 6):
            a = np.arange(k) / k * 2 * np.pi; w = np.interp(u, [0, .3, 1], [7, 10, 11]); e = np.array([ox * (.6 + .7 * u) + s * 5 * np.sin(u * 2.4), 158 - 62 * u + 10 * np.sin(u * 3.1), oz + 9 * np.sin(u * 1.8)]); fa = np.sin(np.cos(a) * 5 + u * 3 + sp) * 1.8; R.append(np.stack([e[0] + np.cos(a) * w * .8, np.full(k, e[1]) + np.cos(a) * 2, e[2] + np.sin(a) * 1.3 + fa + np.cos(a) * w * .5 * s], 1))
        F(loft(R), Mo.stoff, w=70)
    return {'': F}
def huelse(L): # Patronenhülse, ausgeworfen
    F = Bau(L, 89); n = 20 if L == 0 else 10; F(reifen([(.6, -9.2), (.9, -9.6), (3.7, -9.6), (4.05, -9.3), (4.05, -8.6), (3.45, -8.3), (3.45, -7.6), (4.0, -7.0), (3.95, 9.5), (3.5, 9.5), (3.45, -6.4), (.6, -6.4)], n), Mo.messing); F(zyl(-9.3, -7, .9, 0, 10), Mo.kupfer); return {'': F}
LISTE = ['zitter', 'messer', 'schlaeger', 'brecheisen', 'granate', 'rauch', 'blend', 'flasche', 'huelse']
