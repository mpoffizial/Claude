# Sturmgewehr Falke, Maschinengewehr Habicht, Präzisionsgewehr Nebel und Werfer Krater – eigene Entwürfe
from werk import *
def falke(L):
    F, S, G = Bau(L, 41), Bau(L, 42), Bau(L, 43); n = 44 if L == 0 else 16; YL = 72.0; e = 5 if L == 0 else 1
    # ---- Gehäuse oben mit eingefrästen Federn, Auswurf rechts, Schlitz für den Spannhebel links ----
    q = rundweg([(-15.6, 57), (15.6, 57), (18.2, 62), (18.2, 86), (11.5, 100.6), (-11.5, 100.6), (-18.2, 86), (-18.2, 62)], [.6, .6, 1.2, 1.4, .8, .8, 1.4, 1.2], 2); o = platte(q, -112, 152, (2.0, 1.0), 'z')
    fe = [] if L else [t for i in range(4) for t in beide(tasche(rundweg([(-100 + i * 18, 66), (-91 + i * 18, 66), (-80 + i * 18, 82.5), (-89 + i * 18, 82.5)], 1.6, 3), 18.2, 1.1, 1, .5))]
    o = ohne(o, tasche(rund(30, 8.4, 2.4, 4, (46, 73)), -18.2, 11, -1, .7), zyl(-90, 146, 12.4, 0, 32, c=(0, 73, 0)), tasche(rund(50, 2.7, 2.7, 6, (92, 81)), 18.2, 9, 1, .5), *fe); F(o, Mo.bruen); F(schiene(-104, 150, 100.5), Mo.bruen)
    F(platte(rund(28.5, 7.4, 1.5, 3, (46, 56.2)), -20.5, -19.3, .3), Mo.bruen); F(zyl(15, 77, 1.3, .2, 10, c=(-19.3, 63.9, 0)), Mo.stahl); F(platte([(-17, 14), (-17, -6), (-19, -6), (-23, 8), (-23, 14)], 65, 84, .9, 'y'), Mo.bruen)
    v = ohne(zyl(-70, 142, 11.8, .8, 36, c=(0, 73, 0)), kasten((-12, 73, 74.6), (4, 6, 1), 0), kasten((-11.5, 68.6, 46), (2, 1.2, 24), .2)); S(v, Mo.stahl); S(zyl(10, 27, 3.6, .6, 24, 'x', (0, 81, 138)), Mo.bruen); S(ohne(zyl(20, 34, 5.8, 1.4, 28, 'x', (0, 81, 138)), *([] if L else [reifen([(5.2, 23 + i * 2.6), (7, 22.6 + i * 2.6), (7, 24 + i * 2.6)], 28, 'x', (0, 81, 138)) for i in range(4)])), Mo.poly)
    # ---- Handschutz in der Lackfarbe, ringsum schräg durchbrochen; Lauf und Gasrohr sind innen sichtbar ----
    hq = rundweg([(-14, 45), (14, 45), (20.8, 55), (20.8, 86), (12, 101.6), (-12, 101.6), (-20.8, 86), (-20.8, 55)], 1.8, 3 if L == 0 else 1); h = platte(hq, 153, 412, (1.0, 2.6), 'z')
    h = ohne(h, platte(versatz(ccw(hq), 3.0), 140, 430, 0, 'z'), *[tasche(rundweg([(z, 59), (z + 17, 59), (z + 27, 83), (z + 10, 83)], 4.2, e), s * 20.8, 8, s, .9) for z in range(172, 380, 34) for s in (1, -1)], *[tasche(rund(5.2, 11, 5, e, (0, z)), 45, 8, -1, .9, 'y') for z in range(190, 400, 34)]); F(h, Mo.lack); F(schiene(154, 410, 101.0), Mo.bruen)
    bolzen(F, L, [(56, 160), (84, 160)], 20.7, 2.4, 'torx')
    F(zyl(150, 500, 8.8, .4, n, c=(0, YL, 0)), Mo.stahl); F(zyl(150, 346, 4.4, .3, 16, c=(0, 90, 0)), Mo.stahl); F(summe(zyl(344, 374, 12.6, 1, n, c=(0, YL, 0)), kasten((0, 86, 359), (7.5, 9, 14), 1.2)), Mo.bruen); F(ohne(zyl(151, 170, 15.4, 1, n, c=(0, YL, 0)), *([] if L else kerben(15.4, 150, 172, 14, 2.2, 1.8, c=(0, YL, 0)))), Mo.bruen)
    mz = reifen([(4.6, 489), (11.2, 489), (12.4, 490.2), (12.4, 500), (11.2, 501.5), (11.2, 503.5), (13.4, 505.7), (13.4, 545.5), (11, 550), (6.2, 550), (4.6, 548)], n, c=(0, YL, 0)); mz = ohne(mz, *[platte(rundweg([(z, 62.5), (z + 6.5, 62.5), (z + 11, 81.5), (z + 4.5, 81.5)], 1.6, e), -30, 30, 0) for z in (507.5, 519.5, 531.5)], *([] if L else [bohrer((0, YL + 13.4, z), (0, 1, 0), 1.7, 12, .5, 16) for z in (511, 523, 535)]), *[kasten((s * 13.2, YL, 495), (1.9, 6, 4), 0) for s in (1, -1)]); F(mz, Mo.bruen); F(zyl(502, 503, 5, 0, 18, c=(0, YL, 0)), Mo.loch)
    F(platte(rundweg([(318, 46.5), (352, 46.5), (346, 28), (338, 27), (326, 38)], [0, 0, 4, 3, 10], 5), -8.5, 8.5, 2.4), Mo.poly) # Handstopp
    # ---- Gehäuse unten mit Magazinschacht, Griff und Abzugsbügel ----
    u = platte(rundweg([(-110, 61), (151, 61), (151, 40), (84, 33), (58, 34.5), (8, 33), (-22, 40), (-64, 47), (-110, 50)], [1, 1, 3, 4, 8, 10, 16, 20, 2.5], 4), -15.6, 15.6, 1.8); sch = platte(rundweg([(88, 50), (153, 50), (156.5, 12), (89, 8)], [2, 2, 2.6, 2.6], 4), -15.0, 15.0, 2.4); g = gewehrgriff(F, L, 22, tief=-58, oben=38); b = zug(bahn([(94, 24), (82, 8), (64, 3.0), (36, 3.0), (15, 12)], [14, 12, 16], 9 if L == 0 else 4), rund(2.4, 6.2, 1.7, 4)); u = summe(u, sch, b, g)
    u = ohne(u, kasten((0, 0, 121), (11.4, 48, 28.6), 1), *([] if L else beide(tasche(rundweg([(95, 45), (147, 45), (149, 18), (95, 15)], 3, 4), 15.0, .9, 1, .5))), *beide(tasche(rundweg([(-102, 56), (-32, 56), (-32, 47), (-62, 52.5), (-102, 53.5)], 1.2, 3), 15.6, .8, 1, .4))); F(u, Mo.poly)
    if L == 0:
        for i in range(5): [F(platte(rundweg([(96 + i * 10.6, 22), (99.4 + i * 10.6, 22), (104.4 + i * 10.6 - (2 if i == 4 else 0), 41), (101 + i * 10.6 - (2 if i == 4 else 0), 41)], .8, 2), 13.8 if s > 0 else -15.3, 15.3 if s > 0 else -13.8, .4), Mo.poly) for s in (1, -1)]
    bolzen(F, L, [(54, 80), (55, -84)], 15.5, 3.4, 'inbus'); bolzen(F, L, [(47, 40), (44, 60)], 15.5, 2.0, 'schlitz', Mo.stahl); wahlhebel(F, L, 48, 4, 15.6); abzug(F, 53, 36, 3.4, h=27)
    F(platte(rundweg([(99, 62), (113, 62), (113, 51), (107, 46), (99, 50)], 1.6, 4), 15.0, 18.2, .8), Mo.bruen); F(ohne(zyl(-19, -14, 4.4, .8, 28, 'x', (0, 44, 81)), *([] if L else [kasten((-19, 44 + d, 81), (.5, .4, 4), 0) for d in (-2, 0, 2)])), Mo.bruen)
    # ---- Schulterstütze: durchbrochener Rahmen auf Führungsrohr, höhenverstellbare Wange ----
    F(ohne(zyl(-262, -108, 14.6, 1, n, c=(0, 80, 0)), *([] if L else [kasten((0, 64.4, z), (3, 2.6, 5), .5) for z in range(-160, -112, 16)])), Mo.alu); F(ohne(zyl(-118, -107, 17.6, 1.4, n, c=(0, 80, 0)), *([] if L else kerben(17.6, -120, -105, 10, 2, 2.2, c=(0, 80, 0)))), Mo.bruen)
    st = platte(rundweg([(-150, 98), (-300, 99.5), (-300, -18), (-288, -22), (-272, -8), (-214, 42), (-166, 59), (-150, 61)], [3, 5, 7, 7, 14, 40, 14, 3], 6 if L == 0 else 2), -13.0, 13.0, 3.0); st = summe(st, saeule([(-306, 62, 98, 18.4), (-280, 61.5, 98.5, 18.8), (-165, 61.5, 98.5, 18.8), (-146, 63, 97, 18.0)], ach='z', e=3.0, n=18 if L == 0 else 6, k=44 if L == 0 else 20, f=2)); st = ohne(st, tasche(rundweg([(-282, 53), (-282, 12), (-232, 48), (-222, 53)], [5, 7, 20, 3], e), 13, 30, 1, 1.2), tasche(rundweg([(-282, 53), (-282, 12), (-232, 48), (-222, 53)], [5, 7, 20, 3], e), -13, 14, -1, 1.2)); F(st, Mo.poly)
    wa = saeule([(-284, 99.6, 113, 12), (-270, 99.4, 115.5, 14.5), (-190, 99.4, 115.5, 14.5), (-172, 99.6, 112, 12)], ach='z', e=2.6, n=18 if L == 0 else 6, k=40 if L == 0 else 16, f=1.6); F(wa, Mo.polyg)
    for z in (-256, -204): F(zyl(80, 108, 4.4, .3, 20, 'y', (0, 0, z)), Mo.stahl)
    F(ohne(zyl(17.4, 22.4, 7.4, 1, 32, 'x', (0, 80, -230)), *([] if L else kerben(7.4, 18.4, 21.4, 20, .6, .7, 'x', (0, 80, -230)))), Mo.bruen)
    pad = saeule([(-24, -309, -297, 10.5), (-18, -314.5, -297, 13.6), (30, -314, -297, 14.6), (90, -313, -297, 15), (101, -311, -297, 12.5)], ach='y', e=3.4, n=24 if L == 0 else 8, k=40 if L == 0 else 16, f=1.4); F(ohne(pad, *([] if L else [um(kasten((0, -12 + i * 8.6, -315.6), (20, 1.3, 2.8), .3), 'x', 0) for i in range(13)])), Mo.gummi)
    F(draht(bahn([(-262, -1), (-262, -15), (-246, -15), (-246, 13)], [6, 6], 5), 1.7, 10 if L == 0 else 5), Mo.stahl)
    # ---- Visiere ----
    rohrvisier(F, L, 105.7, 140, 14, 86, 17.3, 19.6)
    for z in (-86, 388): F(summe(kasten((0, 108.0, z), (9.5, 2.6, 13), 1), kasten((0, 111.2, z + 1), (5.4, 1.6, 11), .8)), Mo.poly); F(lege(inbus(2.4, 1.6) if L == 0 else zyl(0, 1.6, 2.4, 0, 8), (1, 0, 0), (9.4, 108, z)), Mo.stahl)
    F.schrift((15.0, 30, 121), 46, 7, (1, 0, 0), hh=5.6, u=(0, .5)); F.schrift((-15.0, 30, 121), 46, 7, (-1, 0, 0), hh=3.4, u=(.5, 1)); F.schrift((18.2, 67.5, 92), 78, 1, (1, 0, 0), hh=2.9); F.schrift((15.6, 57.6, 14), 34, 11, (1, 0, 0), hh=2.4, u=(.5, 1))
    # ---- Magazin mit Sichtfenstern ----
    mg, ort = magazin(L, 121, 47, 166, 27, 27.6, 10.6, 2.6); w = []
    if L == 0:
        for a in (.34, .5, .66, .82): y, z, k = ort(a, 3); w += [um(t, 'x', -k, (0, y, z)) for t in beide(tasche(rund(15, 6.2, 2.2, 4, (z, y)), 10.6, 3.4, 1, .6))]
        for a in np.linspace(.27, .92, 9): y, z, k = ort(a, -21); w += [um(t, 'x', -k, (0, y, z)) for t in beide(tasche(rund(3.4, 1.2, 1, 3, (z, y)), 10.6, .8, 1, .3))]
    G(ohne(mg, *w), Mo.poly)
    if L == 0:
        for a in (.34, .5, .66, .82):
            for d in (-3.4, 3.4): y, z, k = ort(a, 3); [G(um(zyl(z - 14.6, z + 14.6, 4.3, 0, 14, c=(s * 6.0, y + d, 0)), 'x', -k, (0, y, z)), Mo.messing) for s in (1, -1)]
    y, z, k = ort(1.0); G(um(kasten((0, y - 1, z), (12.2, 4.4, 30.2), 1.8), 'x', -k, (0, y, z)), Mo.poly); y, z, k = ort(.945); G(um(kasten((0, y, z), (11.6, 2.0, 28.8), .8), 'x', -k, (0, y, z)), Mo.polyg)
    if L == 0:
        for i, x in ((0, 3.0), (1, -3.0)): [G(schieb(t, (x, 51 - i * 8.4, 95.5)), mm) for t, mm in zip(patrone(4.75, 37, 2.8, 12.5, flasche=3.15), (Mo.messing, Mo.kupfer))]
    return {'': F, '.slide': S, '.mag': G}
def habicht(L):
    F, S, G = Bau(L, 51), Bau(L, 52), Bau(L, 53); n = 44 if L == 0 else 16; YL = 88.0; e = 5 if L == 0 else 1
    # ---- Blechgehäuse mit Sicken und Nieten ----
    r = platte(rundweg([(-21, 46), (21, 46), (21, 107), (-21, 107)], [4, 4, 1.5, 1.5], 3), -128, 198, (2, 1), 'z'); r = ohne(r, tasche(rund(68, 3.0, 3.0, 6, (62, 82)), -21, 9, -1, .5), kasten((0, 101, 112), (30, 8.5, 45), .5), tasche(rund(30, 7, 3, 4, (108, 60)), -21, 12, -1, .6), *([] if L else [t for p in (rund(42, 4.2, 4, 5, (-74, 88)), rund(42, 4.2, 4, 5, (-74, 74)), rund(26, 3.4, 3.2, 5, (166, 60))) for t in beide(tasche(p, 21, 1.3, 1, .7))]), tasche(rund(48, 3.2, 3, 5, (36, 84)), 21, 1.3, 1, .7)); F(r, Mo.bruen)
    if L == 0:
        for z in (-118, -96, -74, -52, -30, 172, 190): [F(lege(dreh([(2.4, -.4), (2.3, .5), (1.4, 1.05), (.2, 1.2)], 14), (s, 0, 0), (s * 21, 52, z)), Mo.bruen) for s in (1, -1)]
        for z in (-118, 190): [F(lege(dreh([(2.4, -.4), (2.3, .5), (1.4, 1.05), (.2, 1.2)], 14), (s, 0, 0), (s * 21, 101, z)), Mo.bruen) for s in (1, -1)]
    # ---- Deckel in der Lackfarbe mit Rippen, Scharnier vorn, Riegel hinten ----
    d = platte(rundweg([(-22.4, 107.8), (22.4, 107.8), (22.4, 113), (14, 125), (-14, 125), (-22.4, 113)], [1, 1, 3, 5, 5, 3], 4 if L == 0 else 1), -48, 164, (3, 3), 'z'); d = ohne(d, *([] if L else [tasche(rund(10.5, 12.5, 3, 4, (0, z)), 125, 1.6, 1, .8, 'y') for z in (-24, 8, 40, 72, 104, 136)]), um(kasten((0, 137, 176), (30, 14, 30), 0), 'x', 24, (0, 125, 146))); F(d, Mo.lack); F(zyl(-20, 20, 5.2, .8, 28, 'x', (0, 110.5, 170)), Mo.bruen); F(kasten((0, 107, 178), (16, 4, 10), 1.5), Mo.bruen)
    for s in (1, -1): F(kasten((s * 11, 113, -52), (6, 5, 5), 1.4), Mo.bruen); F(lege(schlitz(2.6, .9) if L == 0 else zyl(0, 1, 2.6, 0, 8), (s, 0, 0), (s * 19.9, 110.5, 170)), Mo.stahl)
    # ---- Kimme mit Seitentrieb hinten, Korn mit Schutzbacken vorn ----
    F(kasten((0, 111, -86), (12.5, 5, 18), 1.6), Mo.bruen); k = platte([(-10, 114), (10, 114), (11.5, 150.2), (2.3, 150.2), (2.3, 145.2), (-2.3, 145.2), (-2.3, 150.2), (-11.5, 150.2)], -90, -86.4, .5, 'z', weich=False); F(ohne(k, *([] if L else [platte(rund(5.6, 9.5, 2, 4, (0, 129)), -100, -70, 0, 'z')])), Mo.bruen); F(ohne(zyl(-19, 19, 5.0, .9, 28, 'x', (0, 119, -88)), *([] if L else kerben(5.0, 13, 18, 18, .5, .5, 'x', (0, 119, -88)) + kerben(5.0, -18, -13, 18, .5, .5, 'x', (0, 119, -88)))), Mo.bruen)
    if L == 0: [F(lege(zyl(0, .25, 1.5, 0, 14), (0, 0, -1), (s * 7, 147, -90)), Mo.weiss) for s in (1, -1)]
    F(platte(rundweg([(438, 108), (474, 108), (463, 140), (450, 140)], [0, 0, 3, 3], 4), -4.2, 4.2, 1), Mo.bruen); F(zyl(138, 150.2, 1.5, .15, 14, 'y', (0, 0, 456)), Mo.stahl); F(zyl(454.4, 454.7, 1.0, 0, 10, c=(0, 148.6, 0)), Mo.weiss)
    for s in (1, -1): F(ohne(um(platte(rundweg([(447, 132), (466, 132), (463, 158), (451, 158)], [3, 3, 4, 4], 4), -1.4, 1.4, .5), 'z', -s * 7, (0, 132, 456)).translate([s * 7.4, 0, 0])), Mo.bruen)
    F(kasten((0, 137, 456), (9, 2.4, 8), 1), Mo.bruen)
    # ---- Lauf im gelochten Mantel, Feuerdämpfer, Gaskolben ----
    man = reifen([(19.6, 197), (22.6, 197), (22.6, 470), (21.4, 471.5), (19.6, 471.5)], n if L == 0 else 18, c=(0, YL, 0)); loch = [um(lege(platte(rund(4.6, 13.5, 4.5, 5 if L == 0 else 1), 12, 40, 0, 'z'), (0, 1, 0), (0, YL, 220 + i * 40), hoch=(0, 0, 1)), 'z', j * 60 + (i % 2) * 30, (0, YL, 0)) for i in range(6) for j in range(6)]; F(ohne(man, *loch), Mo.bruen); F(zyl(190, 642, 10.4, .4, n, c=(0, YL, 0)), Mo.stahl); F(zyl(470, 484, 15, 1.2, n, c=(0, YL, 0)), Mo.bruen)
    fd = reifen([(6.2, 636), (12.8, 636), (13.8, 637), (13.8, 652), (13, 654), (17.4, 702), (16.4, 705), (14.4, 705), (11, 672), (6.2, 664)], n, c=(0, YL, 0)); F(ohne(fd, *[um(platte(rund(2.3, 19, 2.2, e, (0, 681)), YL + 4, YL + 30, 0, 'y'), 'z', w, (0, YL, 0)) for w in range(0, 360, 60)]), Mo.bruen); F(zyl(655, 656, 6.6, 0, 18, c=(0, YL, 0)), Mo.loch)
    F(zyl(196, 446, 8.4, .4, 32, c=(0, 58, 0)), Mo.stahl); F(ohne(summe(zyl(440, 472, 25, 1.4, n, c=(0, YL, 0)), platte(rundweg([(-13, 46), (13, 46), (13, 92), (-13, 92)], [6, 6, 1, 1], 5), 440, 472, 1.4, 'z')), zyl(400, 500, 22.5, 0, n, c=(0, YL, 0))), Mo.bruen); F(ohne(zyl(471, 486, 8.6, 1, 28, c=(0, 58, 0)), *([] if L else kerben(8.6, 474, 484, 16, .8, .8, c=(0, 58, 0)))), Mo.bruen)
    # ---- Handschutz unten ----
    hq = rundweg([(-25, 76), (-25, 53), (-16, 40), (16, 40), (25, 53), (25, 76)], [1, 5, 5, 5, 5, 1], 4 if L == 0 else 1); h = platte(hq, 200, 350, (2.4, 4), 'z'); h = ohne(h, zyl(180, 400, 23.4, 0, n, c=(0, YL, 0)), zyl(180, 400, 10, 0, 28, c=(0, 58, 0)), *([] if L else [platte(rund(1.5, 40, 1.4, 3, (z, 40)), -40, 40, 0) ^ ohne(platte(versatz(ccw(hq), -3), 190, 360, 0, 'z'), platte(versatz(ccw(hq), 1.5), 180, 370, 0, 'z')) for z in range(222, 342, 9)])); F(h, Mo.lack)
    # ---- Tragegriff, zur linken Seite geklappt ----
    F(zug(np.array([[21, 100, 214], [33, 108, 214], [40, 116, 216], [42, 118, 226], [42, 118, 236]], float), kreis(3.4, 12), hoch=(0, 0, 1)), Mo.bruen); gr = dreh([(8, 222), (9.6, 224), (10.4, 240), (10.8, 276), (10.4, 312), (9.6, 328), (8, 330)], 28 if L == 0 else 12, c=(42, 118, 0)); F(ohne(gr, *([] if L else [reifen([(10.0, 236 + i * 6.4), (12, 235 + i * 6.4), (12, 239.4 + i * 6.4), (10.0, 238.4 + i * 6.4)], 28, c=(42, 118, 0)) for i in range(13)])), Mo.poly); F(kasten((21, 102, 214), (6, 5, 8), 1.4), Mo.bruen)
    # ---- Zweibein, nach vorn an den Lauf geklappt ----
    F(kasten((0, 48, 456), (15, 6, 11), 2), Mo.bruen)
    for s in (1, -1):
        F(zyl(452, 560, 5.6, .8, 20, c=(s * 11.5, 52, 0)), Mo.alu); F(zyl(556, 628, 4.2, .6, 18, c=(s * 11.5, 52, 0)), Mo.stahl); F(ohne(zyl(552, 566, 7.2, 1, 24, c=(s * 11.5, 52, 0)), *([] if L else kerben(7.2, 554, 564, 14, .6, .7, c=(s * 11.5, 52, 0)))), Mo.bruen); F(saeule([(624, 45, 60, 6), (628, 43.5, 62, 7.2), (642, 42, 63, 7.6), (647, 44, 61, 6.4)], ach='z', n=10, k=20 if L == 0 else 10, f=1.2).translate([s * 11.5, 0, 0]), Mo.gummi); F(lege(inbus(3.4, 2) if L == 0 else zyl(0, 2, 3.4, 0, 8), (s, 0, 0), (s * 16.8, 50, 456)), Mo.stahl)
    # ---- Abzugsgruppe, Griff, Schulterstütze ----
    ab = platte(rundweg([(-70, 49), (80, 49), (80, 38), (58, 34.5), (8, 33), (-22, 40), (-70, 45)], [1, 1, 3, 8, 10, 16, 2], 4), -14.6, 14.6, 1.8); g = gewehrgriff(F, L, 20, tief=-58, oben=40, breit=15); b = zug(bahn([(80, 41), (80, 14), (70, 3.4), (36, 2.6), (15, 12)], [12, 14, 16], 9 if L == 0 else 4), rund(2.4, 6.6, 1.7, 4)); F(summe(ab, g, b), Mo.poly); abzug(F, 52, 36, 3.6, h=27); wahlhebel(F, L, 41, 2, 14.4)
    KS = [(-330, -12, 104, 19), (-318, -14, 105, 19.8), (-262, 10, 105.4, 19.6), (-200, 34, 105.4, 19.2), (-160, 45, 105.4, 19.4), (-124, 47, 105.6, 20.6)]; ks = saeule(KS, ach='z', e=3.6, n=30 if L == 0 else 10, k=52 if L == 0 else 24, f=2); ks = ohne(ks, *([] if L else beide(tasche(rundweg([(-300, 84), (-160, 84), (-160, 66), (-206, 60), (-264, 40), (-300, 30)], [5, 5, 6, 20, 20, 6], 5), 19.9, 2.2, 1, 1.0)))); F(ks, Mo.poly)
    if L == 0:
        P = rundweg([(-297, 81), (-163, 81), (-163, 68), (-206, 63), (-264, 43.5), (-297, 34)], [4, 4, 5, 20, 20, 5], 5); F(ohne(saeule(KS, -.9, ach='z', e=3.6, n=30, k=52, f=2) ^ platte(P, -60, 60, 0), saeule(KS, -2.6, ach='z', e=3.6, n=30, k=52, f=2)), Mo.polyg)
    F(saeule([(-16, -335, -328, 17.4), (-12, -336, -328, 19.2), (104, -336, -328, 19.2), (108, -335, -328, 17)], ach='y', e=4, n=12 if L == 0 else 5, k=36 if L == 0 else 16, f=1), Mo.bruen); pad = saeule([(-14, -341, -334, 15), (-9, -344, -334, 17.4), (98, -344, -334, 17.4), (104, -341, -334, 15)], ach='y', e=3.6, n=20 if L == 0 else 6, k=36 if L == 0 else 16, f=1.2); F(ohne(pad, *([] if L else [kasten((0, -4 + i * 8, -345), (20, 1.2, 2.4), .3) for i in range(13)])), Mo.gummi); F(draht(bahn([(-306, -10), (-306, -26), (-286, -26), (-286, 4)], [7, 7], 5), 2.0, 10 if L == 0 else 5), Mo.stahl)
    F.schrift((21, 60, -62), 74, 8, (1, 0, 0), hh=7.4, u=(0, .5)); F.schrift((-21, 60, -62), 66, 8, (-1, 0, 0), hh=3.8, u=(.5, 1)); F.schrift((21, 97.4, 20), 74, 5, (1, 0, 0), hh=2.9)
    # ---- Verschluss mit Spanngriff rechts (beweglich) ----
    S(kasten((-10, 82, 60), (9.6, 7.6, 66), 1), Mo.stahl); S(zyl(-34, -17, 4.0, .6, 22, 'x', (0, 82, 118)), Mo.bruen); S(ohne(zyl(-46, -26, 7.4, 1.8, 28, 'x', (0, 82, 118)), *([] if L else kerben(7.4, -44, -28, 16, .7, .8, 'x', (0, 82, 118)))), Mo.poly)
    # ---- Gurtkasten unter dem Gehäuse, Gurt läuft links nach oben ----
    kq = rundweg([(62, 42), (178, 42), (178, -50), (166, -62), (74, -62), (62, -50)], [3, 3, 8, 8, 8, 8], 5 if L == 0 else 1); ka = platte(kq, -26, 46, 3); ka = ohne(ka, *([] if L else [t for z in (80, 104, 128, 152) for t in (tasche(rund(7.4, 34, 3, 4, (z + 4, -12)), 46, 2.0, 1, .9), tasche(rund(7.4, 34, 3, 4, (z + 4, -12)), -26, 2.0, -1, .9))]), kasten((34, 46, 118), (9, 10, 46), 1)); G(ka, Mo.poly); G(kasten((10, 33, 60.6), (16, 5, 2.6), 1), Mo.bruen); G(platte(rundweg([(66, 43.6), (174, 43.6), (174, 40), (66, 40)], .5, 2), -27, 24, .5), Mo.bruen)
    for z in (62, 178): G(kasten((10, 22, z), (9, 11, 2.6), 1), Mo.bruen)
    weg = np.array([[34, 30], [35.5, 44], [37, 58], [37.5, 72], [35, 86], [27, 96.5], [15, 101], [1.5, 101.5], [-12, 101.5]], float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(weg, axis=0), axis=1))]); ds = np.arange(0, d[-1], 13.6); W = np.stack([np.interp(ds, d, weg[:, i]) for i in (0, 1)], 1)
    for i, (x, y) in enumerate(W):
        pa = patrone(5.9, 51, 3.9, 27, flasche=4.3, n=16 if L == 0 else 7); [G(schieb(t, (x, y, 73)), mm) for t, mm in zip(pa, (Mo.messing, Mo.kupfer))]
        if L == 0:
            for z in (84, 104): G(reifen([(5.7, z), (6.9, z), (6.9, z + 7), (5.7, z + 7)], 14, c=(x, y, 0)), Mo.bruen)
            if i: a = (W[i] + W[i - 1]) / 2; t = W[i] - W[i - 1]; [G(um(kasten((a[0], a[1], z + 3.5), (3.2, .9, 3), .2), 'z', np.degrees(np.arctan2(t[1], t[0])), (a[0], a[1], 0)), Mo.bruen) for z in (84, 104)]
    return {'': F, '.slide': S, '.mag': G}
def nebel(L):
    F, S, G = Bau(L, 61), Bau(L, 62), Bau(L, 63); n = 48 if L == 0 else 18; YL, YZ = 74.0, 128.0; e = 5 if L == 0 else 1; C = (0, YL, 0); Z = (0, YZ, 0)
    # ---- System: kantiger Stahlkörper, Patronenlager rechts offen ----
    a = platte(rundweg([(-12, 56), (12, 56), (19, 64), (19, 82), (13, 91.8), (-13, 91.8), (-19, 82), (-19, 64)], 1.2, 2), -74, 178, (2, 1.4), 'z'); a = ohne(a, tasche(rund(44, 9.4, 3, 4, (86, 77)), -19, 14, -1, .8), zyl(-100, 168, 11.0, 0, 36, c=C), kasten((-19, 71, 9), (11, 5.4, 9), .5), *([] if L else beide(tasche(rund(28, 3.0, 2.9, 5, (-34, 73)), 19, 1.0, 1, .6)))); F(a, Mo.bruen); F(schiene(-66, 172, 91.5), Mo.bruen)
    # ---- Kammerverschluss mit gewendelten Nuten, Kammerstängel rechts ----
    v = dreh([(7, -92), (10.0, -92), (10.4, -91.4), (10.4, 118), (9.4, 120), (9.4, 128)], 40 if L == 0 else 16, c=C)
    if L == 0:
        t = np.linspace(0, 1, 26); v = ohne(v, *[draht(np.stack([np.cos(w) * 11.2, YL + np.sin(w) * 11.2, -40 + 120 * t], 1), 1.9, 8, hoch=(0, 0, 1)) for w in (j * np.pi / 2 + t * 2.4 for j in range(4))])
    S(v, Mo.stahl); hl = dreh([(3.4, -112), (8.6, -112), (11.0, -109), (12.6, -98), (12.6, -76), (11.8, -75)], 36 if L == 0 else 14, c=C); S(ohne(hl, *([] if L else kerben(12.6, -96, -80, 18, .7, .8, c=C))), Mo.bruen); S(zyl(-114.4, -111, 3.0, .6, 18, c=C), Mo.rot)
    pf = np.array([[-8, 72, 9], [-20, 70, 9], [-31, 64, 8], [-42, 54, 5], [-50, 45, 2]], float); S(draht(pf, 4.3, 16 if L == 0 else 7, hoch=(0, 0, 1)), Mo.bruen); kn = dreh([(4.4, -2), (5.2, 0), (9.6, 7), (10.6, 13), (10.2, 19), (7.6, 24), (3, 26)], 32 if L == 0 else 12); kn = ohne(kn, *([] if L else [reifen([(9.2, 9 + i * 3.4), (12, 8.6 + i * 3.4), (12, 10.6 + i * 3.4), (9.2, 10.2 + i * 3.4)], 32) for i in range(4)])); S(lege(kn, (-8, -9, -3), (-49, 46, 2.2)), Mo.poly)
    # ---- Lauf mit blanken Längsnuten, kantige Mündungsbremse ----
    la = dreh([(15.4, 176), (15.4, 232), (12.8, 330), (11.2, 798)], n, c=C); la = ohne(la, *([] if L else [um(draht([[0, YL + 15.6, 300], [0, YL + 14.4, 340], [0, YL + 13.2, 764], [0, YL + 15.6, 776]], 3.3, 14, m=Mo.stahl), 'z', j * 60 + 30, C) for j in range(6)])); F(la, Mo.bruen)
    mb = platte(rundweg([(-9, YL - 14.6), (9, YL - 14.6), (16.4, YL - 7), (16.4, YL + 7), (9, YL + 14.6), (-9, YL + 14.6), (-16.4, YL + 7), (-16.4, YL - 7)], 1.6, 3 if L == 0 else 1), 796, 861, (1.6, 2.2), 'z'); mb = ohne(mb, zyl(780, 900, 5.6, 0, 24, c=C), *[platte(rundweg([(z, YL - 9.6), (z + 9, YL - 9.6), (z + 4, YL + 9.6), (z - 5, YL + 9.6)], 1.4, e), -40, 40, 0) for z in (816, 832, 848)], *[tasche(rund(1.3, 7, 1.2, 4, (0, z)), YL + 14.6, 6, 1, .5, 'y') for z in (822, 840)]); F(mb, Mo.bruen); F(zyl(803, 804, 6, 0, 18, c=C), Mo.loch); F(ohne(zyl(784, 797, 13.8, 1, n, c=C), *([] if L else kerben(13.8, 786, 795, 24, .7, .8, c=C))), Mo.stahl)
    # ---- Schaftsystem in der Lackfarbe: Vorderschaft kantig, Längsfenster, unten Schiene ----
    hq = rundweg([(-13, 30), (13, 30), (23, 42), (23, 62), (16, 71), (-16, 71), (-23, 62), (-23, 42)], 1.8, 3 if L == 0 else 1); vs = platte(hq, 98, 454, (0, 3), 'z'); vs = ohne(vs, um(kasten((0, 12, 520), (40, 20, 130), 0), 'x', -9, (0, 32, 392)), zyl(178, 470, 18.4, 0, n, c=C), *[t for z in range(196, 420, 44) for t in beide(tasche(rundweg([(z - 14, 45.5), (z + 9, 45.5), (z + 15, 58.5), (z - 8, 58.5)], 3.6, e), 23, 5.5, 1, .9))], *([] if L else [platte(rundweg([(-6, 27), (6, 27), (6, 33), (9, 36), (-9, 36), (-6, 33)], .4, 1), 170, 372, 0, 'z')])); F(vs, Mo.lack)
    mi = platte(rundweg([(-76, 63), (100, 63), (140, 63), (143, 30), (141, 12), (58, 9), (56, 32), (8, 32), (-24, 36), (-76, 34)], [2, 0, 2, 4, 3, 3, 8, 10, 14, 3], 4), -19.4, 19.4, 3.0); mi = ohne(mi, kasten((0, 0, 100), (11.8, 52, 37.4), 1), *beide(tasche(rundweg([(-66, 57), (40, 57), (46, 48), (40, 40), (-14, 42), (-66, 40)], 3, 4), 19.4, 1.1, 1, .7))); g = gewehrgriff(F, L, 14, tief=-60, oben=36, breit=15); b = zug(bahn([(62, 26), (60, 8), (52, 2.0), (28, 2.0), (12, 10)], [8, 12, 12], 9 if L == 0 else 4), rund(2.4, 6.4, 1.7, 4)); F(summe(mi, b), Mo.lack); F(g, Mo.poly); abzug(F, 40, 34, 3.4, Mo.stahl, 27)
    bolzen(F, L, [(48, 60), (48, 132)], 19.3, 3.6, 'inbus'); bolzen(F, L, [(50, 6)], 19.3, 2.2, 'schlitz', Mo.stahl); wahlhebel(F, L, 41, -30, 19.2, 24)
    # ---- Hinterschaft: Rohrholm, Dreiecksfenster, verstellbare Wange und Schaftkappe ----
    hs = platte(rundweg([(-72, 61), (-300, 61), (-300, -44), (-288, -48), (-272, -36), (-256, -16), (-206, 14), (-140, 32), (-72, 35)], [2, 4, 6, 7, 12, 30, 60, 60, 2], 6 if L == 0 else 2), -14.5, 14.5, 3.0); hs = ohne(hs, platte(rundweg([(-286, 40), (-286, -22), (-262, -2), (-208, 26), (-176, 40)], [6, 7, 30, 60, 5], 6 if L == 0 else 2), -40, 40, 0), *beide(tasche(rund(92, 3.2, 3, 5, (-184, 50.5)), 14.5, 1.2, 1, .6))); F(hs, Mo.lack)
    wa = saeule([(-292, 85, 104, 11), (-278, 83.4, 107.4, 14.6), (-196, 83.4, 107.4, 14.6), (-182, 85, 103, 11)], ach='z', e=2.6, n=18 if L == 0 else 6, k=40 if L == 0 else 16, f=1.6); F(wa, Mo.polyg)
    for z in (-262, -212): F(zyl(56, 96, 4.8, .3, 20, 'y', (0, 0, z)), Mo.stahl); F(ohne(zyl(60, 69, 9.4, 1.2, 32 if L == 0 else 12, 'y', (0, 0, z)), *([] if L else kerben(9.4, 61.4, 67.6, 22, .8, .9, 'y', (0, 0, z)))), Mo.bruen)
    for y in (44, -26): F(zyl(-318, -296, 4.6, .3, 18, c=(0, y, 0)), Mo.stahl)
    F(ohne(zyl(-308.5, -301.5, 12, 1, 36 if L == 0 else 12, c=(0, 10, 0)), *([] if L else kerben(12, -307.4, -302.6, 28, .8, .9, c=(0, 10, 0)))), Mo.bruen); F(zyl(-318, -296, 3.4, .2, 14, c=(0, 10, 0)), Mo.stahl)
    F(saeule([(-50, -317, -311, 14), (-44, -318, -311, 16), (92, -318, -311, 16), (98, -317, -311, 14)], ach='y', e=4, n=10 if L == 0 else 4, k=36 if L == 0 else 14, f=1), Mo.bruen); pad = saeule([(-52, -326, -317, 13), (-46, -333, -317, 16.6), (20, -329, -317, 17.4), (92, -333, -317, 17), (99, -327, -317, 13.5)], ach='y', e=3.2, n=26 if L == 0 else 8, k=40 if L == 0 else 16, f=1.6); F(ohne(pad, *([] if L else [kasten((0, -40 + i * 9.4, -333), (22, 1.4, 3.4), .3) for i in range(15)])), Mo.gummi)
    # ---- Zielfernrohr ----
    ro = dreh([(17.6, -104), (20.6, -104), (21.8, -102.8), (21.8, -62), (20.6, -58), (15.4, -40), (15.4, 146), (17, 150), (28.8, 184), (29.4, 188), (29.4, 236), (30.4, 238), (30.4, 247), (29.4, 248.4), (26, 248.4)], n, c=Z); ro = ohne(ro, dreh([(17.4, -97), (18.0, -105)], n, c=Z, m=Mo.loch), dreh([(25.6, 232), (26.8, 249)], n, c=Z, m=Mo.loch)); F(ro, Mo.alu); F(dreh([(17.5, -97.6), (17.5, -96.8), (10, -95.4), (0, -94.8)][::-1] if 0 else [(17.5, -97.4), (17.5, -96.6)], n, c=Z), Mo.glas); F(zyl(231.6, 232.6, 25.8, 0, n, c=Z), Mo.glas)
    F(ohne(zyl(-104.6, -96, 23.2, 1.2, n, c=Z), zyl(-120, -90, 18.6, 0, n, c=Z)), Mo.gummi); F(ohne(zyl(-46, -31, 17.8, 1, n, c=Z), *([] if L else kerben(17.8, -44, -33, 34, .7, .8, c=Z))), Mo.bruen); F(kasten((0, YZ + 18.4, -38.5), (1.8, 4, 5), .8), Mo.bruen)
    for i, (r_, hh) in enumerate((((0, 1, 0), 28), ((-1, 0, 0), 24), ((1, 0, 0), 22))):
        t = dreh([(13.6, 12), (13.6, 16.8), (11.6, 17.8), (11.6, 18.6), (12.8, 19.4), (12.8, hh + 2), (11.4, hh + 3.6), (6, hh + 3.6)], 40 if L == 0 else 12); t = ohne(t, *([] if L else kerben(12.8, 20.5, hh + .8, 30, .6, .7)), *([] if L else [kasten((0, 0, hh + 3.8), (5.6, .9, 1.1), 0)])); F(lege(t, r_, (0, YZ, 52)), Mo.alu)
        if L == 0: [F(lege(um(kasten((0, 13.65, 14.6), (.24, .1, 1.3 if k % 5 else 2.0), 0), 'z', k * 12), r_, (0, YZ, 52)), Mo.weiss) for k in range(30)]
    F(kasten((0, YZ, 52), (15.8, 15.8, 17), 4), Mo.alu)
    for z in (2, 112):
        F(ohne(summe(zyl(z - 11, z + 11, 20.4, 1.4, n, c=Z), platte(rundweg([(-13.6, 97), (13.6, 97), (13.6, 103), (10, 108), (10, 124), (-10, 124), (-10, 108), (-13.6, 103)], [.5, .5, 2, 4, 0, 0, 4, 2], 4), z - 11, z + 11, 1.2, 'z'), kasten((0, YZ, z), (24, 4.6, 11), 1.2)), zyl(z - 30, z + 30, 15.3, 0, n, c=Z), kasten((0, YZ, z), (30, .5, 14), 0)), Mo.bruen)
        for s in (1, -1):
            F(kasten((s * 12.8, 93.6, z), (1.8, 4.4, 10), .8), Mo.bruen); F(lege(inbus(3.6, 3) if L == 0 else zyl(0, 3, 3.6, 0, 8), (s, 0, 0), (s * 14.4, 95, z)), Mo.stahl); [F(lege(inbus(2.0, 1.4) if L == 0 else zyl(0, 1.4, 2, 0, 6), (0, 1, 0), (s * 21.6, YZ + 4.5, z + d)), Mo.stahl) for d in (-5.5, 5.5)]
    # ---- Zweibein nach vorn geklappt ----
    F(kasten((0, 34, 436), (18, 7, 13), 2.2), Mo.bruen); F(zyl(-22, 22, 5.4, .8, 24, 'x', (0, 33, 440)), Mo.stahl)
    for s in (1, -1):
        be = platte(rundweg([(-5, -5), (5, -5), (6.4, 0), (5, 5), (-5, 5), (-6.4, 0)], 1, 2), 436, 566, 1, 'z'); be = ohne(be, *([] if L else [kasten((-s * 6.4, 0, z), (1.6, 2.2, 3), .3) for z in range(470, 552, 13)])); q = [(be, Mo.alu), (zyl(560, 646, 3.9, .5, 18), Mo.stahl), (ohne(zyl(556, 572, 7.6, 1, 28), *([] if L else kerben(7.6, 558, 570, 16, .7, .8))), Mo.bruen), (dreh([(4.6, 640), (7.6, 643), (8.6, 650), (7.8, 657), (4, 660)], 22 if L == 0 else 9), Mo.gummi)]
        if L == 0: q.append((feder(446, 500, 1.7, .45, 17, c=(s * 8.6, 0)), Mo.federstahl))
        for t, mm in q: F(schieb(um(t, 'y', s * 1.6, (0, 0, 440)), (s * 15, 33, 0)), mm)
    F.schrift((23, 52, 122), 40, 9, (1, 0, 0), hh=6.4, u=(0, .5)); F.schrift((-19.4, 24, 98), 54, 9, (-1, 0, 0), hh=4, u=(.5, 1)); F.schrift((19, 85.0 - 3, 120), 72, 5, (1, 0, 0), hh=2.7)
    # ---- Kastenmagazin ----
    mg = platte(rund(35.6, 36, 3, 4, (100, -2)), -10.8, 10.8, 1.6); G(ohne(mg, *([] if L else [t for z in (76, 92, 108, 124) for t in beide(tasche(rund(4.6, 22, 2.4, 4, (z, -4)), 10.8, 1.0, 1, .6))])), Mo.bruen); G(kasten((0, -36, 100), (12.4, 3.4, 38), 1.8), Mo.poly)
    if L == 0: [G(schieb(t, (0, 39.5, 68)), mm) for t, mm in zip(patrone(6.4, 44, 4.2, 19, flasche=4.6), (Mo.messing, Mo.kupfer))]
    return {'': F, '.slide': S, '.mag': G}
def gefechtskopf(B, L, z0, stiel=True): # Rakete: Spitze bei z0 + 716
    n = 56 if L == 0 else 18; B(dreh([(5, 716), (6.4, 715), (7.4, 706), (9.6, 700), (9.6, 692)][::-1], n, c=(0, 0, z0)), Mo.messing); w = np.linspace(0, 1, 14 if L == 0 else 6); B(dreh([(25, 404), (26, 405), (26, 476), (34.6, 520), (35.4, 522), (35.4, 556)] + [(35.4 * np.sqrt(np.clip(1 - (.965 * t) ** 2.1, 0, 1)), 556 + 137 * t) for t in w[1:]], n, c=(0, 0, z0)), Mo.grau)
    for a, b, m in ((530, 536, Mo.gelb), (539, 541, Mo.gelb), (600, 604, Mo.rot)): r = 35.4 if a < 556 else 35.4 * np.sqrt(1 - (.965 * (a + 2 - 556) / 137) ** 2.1); B(reifen([(r - 2, a), (r + .35, a), (r + .35 - (1.2 if a > 556 else 0), b), (r - 2, b)], n, c=(0, 0, z0)), m)
    if L == 0: B(ohne(reifen([(35, 512.5), (36.2, 513), (36.2, 521), (35, 522)], n, c=(0, 0, z0)), *kerben(36.2, 511, 523, 12, .9, 2.2, c=(0, 0, z0))), Mo.bruen)
def krater(L):
    F, G = Bau(L, 71), Bau(L, 73); n = 64 if L == 0 else 22; YR = 115.0; C = (0, YR, 0); e = 5 if L == 0 else 1
    # ---- Rohr, vorderer Ring, Strahlkegel ----
    F(reifen([(37.6, -444), (41.6, -444), (42, -443), (42, 458), (41.4, 459), (37.6, 459)], n, c=C), Mo.lack); vr = reifen([(37.4, 446), (44.6, 446), (46.4, 448), (46.4, 486), (45, 488), (37.4, 488)], n, c=C); F(ohne(vr, *([] if L else kerben(46.4, 454, 480, 20, 1.6, 2.6, c=C))), Mo.bruen); F(reifen([(37.2, 487), (44.6, 487), (45.4, 490), (45.4, 500), (43, 503), (38.4, 503), (37.2, 501)], n, c=C), Mo.gummi)
    F(reifen([(37.4, -432), (46.4, -432), (47, -433), (47, -447), (43.6, -452), (45, -466), (62, -508), (60.6, -511), (58.4, -510.4), (42.4, -468), (37.4, -455)], n, c=C), Mo.titan); F(reifen([(37.6, -300), (38.2, -300), (38.2, 200), (37.6, 200)], n, c=C) if 0 else zyl(-301, -300, 37.7, 0, n, c=C), Mo.loch); F(zyl(299, 300, 37.7, 0, n, c=C), Mo.loch)
    # ---- Hitzeschutz mit umlaufenden Rippen ----
    P = [(41.8, -76), (45.4, -76), (46.2, -74)]
    for i in range(15): z = -68 + i * 14.6; P += [(46.2, z), (47.6, z + 1.6), (47.6, z + 8.4), (46.2, z + 10), (45.0, z + 11), (45.0, z + 13.4)]
    P += [(46.2, 152), (45.4, 154), (41.8, 154)]; F(reifen(P if L == 0 else [(41.8, -76), (46.8, -76), (46.8, 154), (41.8, 154)], n, c=C), Mo.poly)
    # ---- Spannringe mit Schrauben ----
    for z in (-258, 196, 398):
        F(ohne(summe(zyl(z - 9, z + 9, 45.6, 1.2, n, c=C), kasten((0, YR - 48, z), (9, 7, 9), 1.4)), zyl(z - 30, z + 30, 41.9, 0, n, c=C), kasten((0, YR - 52, z), (1.1, 12, 20), 0)), Mo.bruen); F(lege(inbus(3.6, 2.6) if L == 0 else zyl(0, 2.6, 3.6, 0, 8), (1, 0, 0), (9, YR - 50, z)), Mo.stahl); F(ohne(zyl(9, 11.6, 4.2, .4, 6, 'x', (0, YR - 50, z)).mirror([1, 0, 0])), Mo.stahl)
    for z in (-258, 398): F(draht([[-44, YR - 14, z - 10], [-52, YR - 16, z - 9], [-55, YR - 17, z], [-52, YR - 16, z + 9], [-44, YR - 14, z + 10]], 2.2, 10 if L == 0 else 5, hoch=(0, 1, 0)), Mo.stahl)
    # ---- Schulterauflage ----
    sp = platte(rundweg([(-34, 84), (-31, 58), (-14, 52), (14, 52), (31, 58), (34, 84), (26, 92), (-26, 92)], [6, 12, 10, 10, 12, 6, 2, 2], 6 if L == 0 else 2), -222, -96, (7, 7), 'z'); sp = ohne(sp, zyl(-250, -60, 42, 0, n, c=C), zyl(-50, 50, 88, 0, 48, 'x', (0, -28, -160)), *([] if L else [kasten((0, 52, -210 + i * 9), (40, 9, 1.2), .3) for i in range(13)])); F(sp, Mo.gummi)
    # ---- Griffstück mit Sicherung und Abzug ----
    gs = platte(rundweg([(-52, 80), (112, 80), (112, 60), (94, 40), (58, 35), (8, 34), (-24, 42), (-52, 56)], [2, 2, 8, 12, 8, 10, 16, 6], 5), -15.6, 15.6, 2.4); g = gewehrgriff(F, L, 14, tief=-58, oben=42, breit=15); b = zug(bahn([(88, 42), (84, 16), (70, 4), (34, 3), (14, 12)], [12, 14, 16], 9 if L == 0 else 4), rund(2.4, 6.4, 1.7, 4)); gs = ohne(summe(gs, g, b), zyl(-80, 140, 41.8, 0, n, c=C), *beide(tasche(rundweg([(-44, 66), (100, 66), (90, 47), (10, 43), (-44, 56)], 4, 4), 15.6, 1.1, 1, .7))); F(gs, Mo.poly); abzug(F, 52, 37, 3.6, Mo.bruen, 28); wahlhebel(F, L, 55, 2, 14.6); bolzen(F, L, [(61, 92), (60, -40)], 15.4, 3.2, 'inbus')
    F(kasten((-15, 56, 40), (3.6, 5, 12), 1), Mo.bruen); F(zyl(-20.4, -17, 3.2, .5, 24, 'x', (0, 56, 44)), Mo.rot)
    # ---- Vordergriff ----
    VG = [(-54, 224, 256, 14.4), (-48, 222, 258, 16), (-34, 223, 257, 15.4), (0, 224.5, 255.5, 14.4), (30, 224, 256, 14.6), (52, 220, 260, 15.6), (66, 214, 266, 16.4)]; o = dict(n=34 if L == 0 else 10, k=44 if L == 0 else 18, f=2.2, e=2.3); vg = ohne(saeule(VG, **o), zyl(180, 300, 41.8, 0, n, c=C)); F(ohne(vg, *([] if L else [ohne(schieb(kasten((0, 0, 240), (30, 1.2, 30), 0), (0, y, 0)), saeule(VG, -1.4, **o)) for y in np.arange(-38, 40, 6.6)])), Mo.poly); F(ohne(summe(kasten((0, 67, 240), (17, 6, 30), 2), kasten((0, 72, 240), (22, 4, 30), 2)), zyl(180, 300, 41.8, 0, n, c=C)), Mo.bruen)
    # ---- Visier links am Rohr ----
    X = 66.0; V = lambda M, m=0, **k: F(schieb(M, (X, 0, 0)), m, **k); arm = platte(rundweg([(34, 118), (52, 118), (60, 136), (78, 136), (78, 143), (54, 143), (40, 132), (34, 132)], [0, 2, 5, 1, 1, 5, 4, 0], 4), 0, 46, 1.4, 'z'); F(ohne(arm, zyl(-20, 80, 41.9, 0, n, c=C)), Mo.bruen); F(ohne(schiene(-12, 60, 142.6, x=X), *[]), Mo.bruen); reflexvisier(V, L, 147.8, 167, 34, 15.4, 12.6)
    for y in (124,): F(lege(inbus(3.2, 2.4) if L == 0 else zyl(0, 2.4, 3.2, 0, 8), (1, 0, 0), (51.6, y, 12)), Mo.stahl); F(lege(inbus(3.2, 2.4) if L == 0 else zyl(0, 2.4, 3.2, 0, 8), (1, 0, 0), (51.6, y, 34)), Mo.stahl)
    # ---- Warnringe und Beschriftung ----
    for a, b, m in ((-424, -410, Mo.gelb), (-410, -396, Mo.poly), (-396, -382, Mo.gelb), (424, 432, Mo.gelb)): F(reifen([(41, a), (42.25, a), (42.25, b), (41, b)], n, c=C), m)
    if L == 0:
        for s in (1, -1): F(platte(rund(62, 11, 2, 4, (-316, YR)), s * 42.2 - .7, s * 42.2 + .7, .3), Mo.bruen); F.schrift((s * 42.9, YR, -316), 104, 12, (s, 0, 0), hh=13, u=(0, .5))
        F(platte(rund(36, 8, 2, 4, (322, YR)), 41.5, 42.9, .3), Mo.gelb); F.schrift((42.9, YR, 322), 62, 12, (1, 0, 0), hh=9.6, m=Mo.gravurd, u=(.5, 1)); F.schrift((15.6, 71.4, 40), 90, 5, (1, 0, 0), hh=3.4)
    gefechtskopf(lambda M, m=0, **k: G(schieb(M, (0, YR, 0)), m, **k), L, 0.0); G(zyl(330, 406, 17, 1, 32 if L == 0 else 12, c=C), Mo.poly)
    return {'': F, '.mag': G}
def rakete(L): # fliegendes Geschoss, Leitwerk entfaltet
    B = Bau(L, 74); gefechtskopf(B, L, -441.0); n = 36 if L == 0 else 12; B(dreh([(15, -204), (17, -202), (17, -40), (24, -36)], n), Mo.poly); B(reifen([(9, -220), (15.6, -220), (13, -206), (17, -200), (17, -196), (9, -196)], n), Mo.titan); B(zyl(-205, -204, 9.4, 0, n), Mo.loch)
    for j in range(4): B(um(platte([(-196, 15), (-128, 15), (-150, 76), (-164, 82), (-200, 82)], -1.3, 1.3, .5), 'z', j * 90 + 45), Mo.alu); B(um(kasten((0, 17.5, -162), (3.2, 3, 32), 1), 'z', j * 90 + 45), Mo.bruen)
    return {'': B}
LISTE = ['falke', 'habicht', 'nebel', 'krater', 'rakete']
