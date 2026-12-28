# Maschinenpistole Wespe und Schrotflinte Brandung 12 – eigene Entwürfe
from werk import *
from waffen1 import beide
def wespe(L):
    F, S, G = Bau(L, 21), Bau(L, 22), Bau(L, 23); n = 44 if L == 0 else 18; YL = 83.0
    # ---- Gehäuse oben: Stahl, seitliche Sicken, Hülsenauswurf rechts, Spannhebelschlitz links ----
    o = platte(rundweg([(-16.4, 72), (16.4, 72), (16.4, 92.5), (10.2, 101.5), (-10.2, 101.5), (-16.4, 92.5)], [.5, .5, 1.0, 1.0, 1.0, 1.0], 2), -92, 182, (1.6, 1.0), 'z')
    o = ohne(o, tasche(rund(25, 6.4, 2.2, 4, (34, 84.4)), -16.4, 9.5, -1, .6), tasche(rund(46, 2.7, 2.7, 6, (112, 88.6)), 16.4, 9, 1, .5), zyl(-60, 170, 11.2, 0, 32, c=(0, 85, 0)), *beide(tasche(rund(30, 1.7, 1.7, 5, (-52, 88)), 16.4, 1.1, 1, .5)), *beide(tasche(rund(30, 1.7, 1.7, 5, (-52, 81)), 16.4, 1.1, 1, .5))); F(o, Mo.bruen); F(schiene(-58, 150, 101.4), Mo.bruen)
    F(zyl(-90, -86, 10.5, .5, 24, c=(0, 85, 0)), Mo.loch); F(kasten((0, 80, -91.5), (13.5, 12.5, 2.0), 1.0), Mo.poly); F(lege(inbus(3.2, 1.6), (0, 0, -1), (0, 84, -93.4)), Mo.stahl)
    # Verschluss mit Spannhebel (beweglich)
    v = ohne(zyl(-20, 158, 10.6, .8, 36, c=(0, 85, 0)), kasten((-12, 84.5, 58.6), (4, 5.5, 1.2), 0), kasten((-11, 81, 30), (3, 1.3, 22), .3)); S(v, Mo.stahl); S(ohne(zyl(10, 29, 4.0, .8, 28, 'x', (0, 88.6, 148)), *[]), Mo.bruen); S(ohne(zyl(19, 33, 5.4, 1.2, 28, 'x', (0, 88.6, 148)), *([] if L else [reifen([(5.0, 21 + i * 2.2), (6, 20.6 + i * 2.2), (6, 21.8 + i * 2.2)], 28, 'x', (0, 88.6, 148)) for i in range(5)])), Mo.gummi)
    # ---- Gehäuse unten: Kunststoff mit Magazinschacht ----
    u = platte(rundweg([(-92, 74.5), (146, 74.5), (146, 30), (98, 28), (94, 41), (60, 40), (10, 38), (-24, 42), (-64, 54), (-92, 58)], [1, 1, 3, 3, 5, 3, 10, 14, 14, 3], 4), -15.4, 15.4, 1.6); sch = platte(rundweg([(96, 40), (147, 40), (149, 25), (94, 23)], [2, 2, 2.5, 2.5], 4), -14.4, 14.4, 2.2); g = gewehrgriff(F, L, 15, tief=-55, oben=40, breit=14.8)
    b = zug(bahn([(104, 32), (90, 17), (76, 12.4), (44, 11.6), (18, 15)], [14, 12, 16], 9 if L == 0 else 4), rund(2.3, 6.0, 1.6, 4)); u = summe(u, sch, b, g)
    u = ohne(u, um(kasten((0, 20, 121.5), (11.0, 60, 19.2), 1), 'x', 0), *([] if L else beide(tasche(rundweg([(101, 48), (142, 48), (142, 35), (101, 33)], 2.5, 4), 15.4, .9, 1, .5))), *beide(tasche(rundweg([(-84, 69), (-30, 69), (-30, 60), (-60, 63), (-84, 65)], 1.6, 3), 15.4, .8, 1, .4)), bohrer((15.4, 55, 6), (1, 0, 0), 6.6, 1.0, .5, 32), bohrer((-15.4, 55, 6), (-1, 0, 0), 6.6, 1.0, .5, 32)); F(u, Mo.poly)
    if L == 0:
        for i in range(4): [F(kasten((s * 14.7, 45.2 - i * 3.1, 121.5), (.9, .7, 17), .35), Mo.poly) for s in (1, -1)]
    bolzen(F, L, [(66, 88), (66, -18), (46, 60)], 15.3, 2.8, 'torx')
    # Feuerwahlhebel links, Punkte weiß und rot
    F(zyl(14.2, 17.4, 5.8, .7, 32, 'x', (0, 55, 6)), Mo.bruen); F(um(platte(rundweg([(-3, 51.8), (24, 53), (26, 55), (24, 57), (-3, 58.2)], [2, 1.5, 1.5, 1.5, 2], 4), 16.2, 19.4, .8), 'x', 28, (0, 55, 6)), Mo.bruen)
    for w, mm in ((28, Mo.weiss), (0, Mo.rot), (-28, Mo.rot)): a = np.radians(w); F(zyl(15.0, 15.62, 1.15, .1, 16, 'x', (0, 55 - np.sin(a) * -0 + np.sin(-a) * 23, 6 + np.cos(a) * 23)), mm)
    F(ohne(zyl(13.5, 17.8, 4.6, .8, 28, 'x', (0, 35, 89)), kasten((18, 35, 89), (1, .5, 5), 0)), Mo.bruen); abzug(F, 52, 41, 3.4)
    # ---- Vorderschaft in der Lackfarbe: tiefer Bauch als Handauflage, schräge Kühlschlitze ----
    VS = [(150, 15, 73, 16.0), (156, 10, 73.4, 18.2), (170, 8.4, 73.8, 18.8), (188, 13, 74, 18.6), (206, 27, 74, 18.0), (222, 42, 74, 17.2), (233, 50, 74, 16.4), (238, 54, 73, 15.2)]; vs = summe(saeule(VS, ach='z', e=3.4, n=34 if L == 0 else 11, k=56 if L == 0 else 24, f=2.0), platte(rundweg([(-18, 60), (18, 60), (18, 91), (11.4, 100), (-11.4, 100), (-18, 91)], [1, 1, 1.4, 1.4, 1.4, 1.4], 2), 182.4, 236, (1.0, 2.2), 'z'))
    vs = ohne(vs, zyl(180, 250, 13.4, 0, 36, c=(0, YL, 0)), *[tasche(rundweg([(z, 76), (z + 5.4, 76), (z + 11, 91), (z + 5.6, 91)], 1.8, 4), s * 18, 9, s, .6) for z in (186, 197.5, 209, 220.5) for s in (1, -1)], *([] if L else beide(tasche(rundweg([(160, 58), (214, 58), (208, 46), (192, 30), (178, 23), (160, 23)], [4, 4, 8, 14, 8, 5], 5), 20, 1.6, 1, 0)))); F(vs, Mo.lack)
    if L == 0:
        P = rundweg([(161, 57), (213, 57), (207, 46.6), (191, 31), (177.6, 24), (161, 24)], [4, 4, 8, 14, 8, 5], 5); bl = ohne(saeule(VS, .1, ach='z', e=3.4, n=34, k=56, f=2.0) ^ platte(P, -60, 60, 0), saeule(VS, -1.9, ach='z', e=3.4, n=34, k=56, f=2.0)); F(bl, Mo.polyg)
    # ---- Lauf mit geringeltem Mündungsstück ----
    F(zyl(176, 270, 7.6, .4, n, c=(0, YL, 0)), Mo.stahl); mz = reifen([(5.2, 236), (12.2, 236), (13.6, 238), (13.6, 283), (12.4, 285), (6.6, 285), (5.2, 283)], n, c=(0, YL, 0)); mz = ohne(mz, *[reifen([(12.7, z - 2.4), (15, z - 3.3), (15, z + 3.3), (12.7, z + 2.4)], n, c=(0, YL, 0)) for z in (243.5, 252.5)], *[um(lege(platte(rund(8.5, 2.1, 2.0, 4), 4, 20, 0, 'z'), (1, 0, 0), (0, YL, 271)), 'z', w, (0, YL, 0)) for w in range(0, 360, 60)]); F(mz, Mo.bruen); F(zyl(240, 250, 5.4, 0, 18, c=(0, YL, 0)), Mo.loch)
    for z in (243.5, 252.5): F(reifen([(12.0, z - 2.2), (12.95, z - 2.2), (12.95, z + 2.2), (12.0, z + 2.2)], n, c=(0, YL, 0)), Mo.gelb)
    # ---- Schulterstütze aus Stahldraht, eingeschoben ----
    for s in (1, -1): F(draht([[s * 14.0, 88, -30], [s * 14.0, 88, -90], [s * 14.0, 88, -236], [s * 13.4, 87.6, -243]], 3.3, 14 if L == 0 else 7), Mo.stahl); F(kasten((s * 14.4, 88, -84), (3.6, 5.6, 9), 1.2), Mo.bruen)
    F(draht(bahn([(-236, 86), (-228, 60), (-240, 30)], [18], 7), 2.8, 12 if L == 0 else 6), Mo.stahl); but = saeule([(18, -247, -238, 9), (24, -251, -237, 11.5), (50, -252, -237.5, 12.4), (84, -252, -237.5, 14.6), (93, -250.5, -238, 14), (97, -247, -239, 11)], ach='y', e=3.2, n=20 if L == 0 else 8, k=32 if L == 0 else 16, f=1.2); F(ohne(but, *([] if L else [kasten((0, 28 + i * 5.2, -253.4), (14, .8, 2.6), .3) for i in range(13)])), Mo.gummi)
    reflexvisier(F, L, 106.8, 129.5, 30, 15.4, 14.0)
    # Klappkorn flach auf der Schiene
    F(kasten((0, 109.4, 132), (8.6, 3.4, 13), 1.2), Mo.poly); F(lege(torx(2.2, .8), (1, 0, 0), (8.5, 109, 140)), Mo.stahl)
    if L == 0: F.schrift((16.4, 95.6 - 6.4, 38), 34, 10, (1, 0, 0), hh=5.0, u=(0, .5)); F.schrift((16.4, 81, 38), 40, 10, (1, 0, 0), hh=3.0, u=(.5, 1)); F.schrift((-16.4, 76, 20), 60, 1, (-1, 0, 0), hh=2.6); F.schrift((15.42, 66.6, 24), 34, 11, (1, 0, 0), hh=2.6, u=(.5, 1))
    # ---- Magazin: leicht gebogenes Stangenmagazin, 32 Schuss, Sichtlöcher ----
    t = np.linspace(0, 1, 15 if L == 0 else 7); zc = 121.5 + 15 * t ** 2; yc = 44 - 186 * t; ri = []
    for a, z, y in zip(t, zc, yc): k = np.arctan2(30 * a, 186); p = rund(17.4, 10.2, 2.6, 3); ri.append(np.column_stack([p[:, 1], y + p[:, 0] * np.sin(k), z + p[:, 0] * np.cos(k)]))
    mg = loft(ri); lo_ = [] if L else [zyl(8, 14, 1.9, 0, 16, 'x', (0, 44 - 186 * a, 121.5 + 15 * a * a - 9 + 1.5 * (i % 2) * 0)) for i, a in enumerate(np.linspace(.32, .9, 8))]; G(ohne(mg, *lo_, *[spiegel(q) for q in lo_], *([] if L else beide(loft([np.array([[9.6, y + d, z + 5 + e2], [12, y + d, z + 5 + e2], [12, y + d, z + 9 + e2], [9.6, y + d, z + 9 + e2]]) for y, z, d, e2 in zip(yc[4:], zc[4:], [0] * 20, [0] * 20)])))), Mo.bruen)
    if L == 0: [G(zyl(-9.9, 9.9, 4.4, 0, 14, 'x', (0, 44 - 186 * a, 121.5 + 15 * a * a - 9)), Mo.messing) for a in np.linspace(.32, .9, 8)]
    k = np.degrees(np.arctan2(30, 186)); G(um(kasten((0, -145, 136.5), (12.2, 3.6, 20.5), 1.8), 'x', -k, (0, -142, 136.5)), Mo.poly)
    if L == 0:
        for i, x in ((0, 2.6), (1, -2.6)): h, sp = patrone(4.85, 19, 4.45, 10.5); [G(schieb(q, (x, 48.6 - i * 7.8, 106.5)), mm) for q, mm in ((h, Mo.messing), (sp, Mo.kupfer))]
    return {'': F, '.slide': S, '.mag': G}
def brandung(L):
    F, S, G = Bau(L, 31), Bau(L, 32), Bau(L, 33); n = 48 if L == 0 else 18; YL, YM = 80.0, 52.0
    # ---- Schaft aus einem Stück Nussholz: Kolben und Pistolengriff gehen weich ineinander über ----
    KS = [(-356, -78, 57, 20.0), (-320, -70, 59, 20.6), (-250, -52, 62, 20.8), (-170, -27, 65.5, 19.6), (-110, -5, 70, 18.0), (-70, 8, 76, 17.0), (-44, 12, 84, 17.2), (-10, 14, 91, 17.2), (30, 20, 91, 17.0)]; GS = [(-70, -22, 24, 15.2), (-56, -24, 26, 16.6), (-32, -23.4, 23.8, 15.8), (0, -22.6, 21.6, 14.8), (30, -24, 22, 15.0), (52, -28, 24, 15.6)]
    def f(x, y, z):
        a = np.maximum(quer(x, y, z, KS, 2.35), np.maximum(-352 - z, z - 24)); g, v = griffform(x, y, z, GS, 30, 2.3); g = netz.R(g, np.maximum(-62 - v, v - 40), 7); return netz.U(a, g, 20)
    ho = implizit(f, (-24, -96, -362), (24, 98, 62), 3.6 if L == 0 else 9); ho = ohne(ho, platte(rundweg([(-48, 38), (70, 37), (70, 120), (-40, 120), (-48, 78)], [8, 0, 0, 10, 20], 5), -30, 30, 0)); F(ho, Mo.holz, (1, .62), fein=.03)
    if L == 0:
        def fo(d): return lambda x, y, z: f(x, y, z) - d
        P = rundweg([(-33, -2), (-20, 9), (4, 7), (12, 1), (2, -20), (-10, -44), (-24, -50), (-42, -40), (-34, -20)], [5, 7, 6, 4, 30, 6, 6, 6, 16], 5); bl = ohne(implizit(fo(.35), (-24, -96, -110), (24, 60, 62), 3.0) ^ platte(P, -40, 40, 0), implizit(fo(-1.0), (-24, -96, -110), (24, 60, 62), 3.0)); F(bl, Mo.holzg, (1, .62), fein=.03)
    pad = saeule([(-81, -378, -353.5, 17), (-76, -379.5, -353.5, 19.6), (-40, -377, -353.5, 20.8), (10, -373.5, -353.5, 20.9), (50, -374, -353.5, 19.6), (58, -372, -353.5, 16.5)], ach='y', e=3.6, n=24 if L == 0 else 9, k=44 if L == 0 else 20, f=1.6); F(ohne(pad, *([] if L else [platte(rund(4.2, 3.0, 1.4, 3, (-364, -66 + i * 11.4)), -40, 40, 0) for i in range(11)])), Mo.gummi); F(schieb(saeule([(-78, -354.4, -350.6, 18.6), (57, -354.4, -350.6, 18.6)], ach='y', e=3.4, n=4, k=36, f=.6), (0, 0, 0)), Mo.poly)
    # ---- Gehäuse: brünierter Stahl mit eingravierten Wellen ----
    k = platte(rundweg([(-50, 58), (-46, 78), (-34, 91), (-18, 96), (166, 96), (166, 38), (112, 35), (20, 35), (-30, 37), (-48, 42)], [10, 18, 14, 12, 2, 2, 4, 6, 8, 6], 6), -17.2, 17.2, 2.6)
    k = ohne(k, tasche(rund(33, 9.4, 3, 4, (96, 77)), -17.2, 10, -1, .7), platte(rund(9.6, 42, 5, 5, (0, 92)), 20, 44, 0, 'y'), tasche(rund(5.2, 74, 1, 3, (0, 62)), 96, .5, 1, .2, 'y'), *([] if L else [tasche(eck(.4, 73, 0, (x, 62)), 95.5, .3, 1, 0, 'y') for x in (-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9)]))
    if L == 0:
        t = np.linspace(0, 3 * 2 * np.pi, 66); W = []
        for y0, am, ph in ((56, 3.2, 0), (64.5, 4.2, 1.1), (74.5, 5.2, 2.2)):
            z = -29 + 27.2 / (2 * np.pi) * (t - .86 * np.sin(t + ph) + .86 * np.sin(ph)); y = y0 - am * np.cos(t + ph)
            for s in (1, -1): W.append(zug(np.column_stack([np.full(66, s * 17.45), y, z]), [(-.8, .55), (.8, .55), (0, -.8)] if s > 0 else [(-.8, -.55), (.8, -.55), (0, .8)], hoch=(1, 0, 0), s=False))
        k = ohne(k, *W)
    F(k, Mo.bruen); vb = ohne(kasten((-5, 77, 97), (9.2, 8.4, 40), 1.2), kasten((-14.4, 72, 90), (1.2, 1.4, 34), .3), kasten((-14, 80, 128), (1.6, 3.2, 5), .4)); F(vb, Mo.stahl)
    bolzen(F, L, [(44, 14), (43, 84)], 17.1, 2.8, 'schlitz', Mo.bruen); F(zyl(-20.4, 20.4, 3.6, .9, 24, 'x', (0, 40.2, -14)), Mo.stahl); F(zyl(19.4, 20.5, 2.0, .2, 20, 'x', (0, 40.2, -14)), Mo.rot)
    F(zug(bahn([(88, 38), (84, 14), (74, 3), (42, -2.4), (22, 1), (14, 14), (10, 38)], [10, 12, 20, 14, 10], 10 if L == 0 else 4), rund(2.4, 6.4, 1.8, 4)), Mo.bruen); abzug(F, 46, 38, 3.8, Mo.stahl, 28)
    # Patronenhalter links mit vier Schrotpatronen
    if 1:
        F(platte(rundweg([(62, 44), (162, 44), (162, 88), (62, 88)], 3, 4), 17.0, 19.4, .6), Mo.poly)
        for i in range(4):
            z = 75 + i * 24.4; huel = dreh([(9.4, -28), (10.2, -27.2), (10.2, 20), (9.4, 22.5), (6.5, 22.2), (0, 20.6)], n if L == 0 else 12, m=Mo.huelse); kopf = dreh([(4, -39.0), (4, -39.6), (11.1, -39.6), (11.5, -39.2), (11.5, -37.8), (10.45, -37.2), (10.45, -25), (10.25, -24.6)], n if L == 0 else 12, m=Mo.messing); [F(q.transform(np.column_stack([richt((0, -1, 0), (0, 0, 1)), (29.0, 60, z)])), mm) for q, mm in ((huel, Mo.huelse), (kopf, Mo.messing))]
            F(ohne(reifen([(10.4, 52), (12.6, 52), (12.6, 78), (10.4, 78)], n if L == 0 else 12, 'y', (29.0, 0, z)), *([] if L else [])), Mo.poly)
    # ---- Lauf mit belüfteter Schiene ----
    F(reifen([(9.3, 150), (12.6, 150), (12.2, 260), (11.4, 420), (11.0, 612), (11.7, 614), (11.7, 619), (11.0, 620.4), (10.0, 620.4), (9.3, 619.4)], n, c=(0, YL, 0)), Mo.bruen); F(zyl(152, 156, 10, 0, 20, c=(0, YL, 0)), Mo.loch)
    r = platte([(166, 94.6), (609, 94.6), (609, 97.0), (166, 97.0)], -3.8, 3.8, .5); r = ohne(r, *([] if L else [tasche(eck(3.4, .8, 0, (0, 178 + i * 7.0)), 97.0, .45, 1, 0, 'y') for i in range(40)])); F(r, Mo.bruen); F(summe(*[platte([(z, 89), (z + 11, 89), (z + 9.5, 95), (z + 1.5, 95)], -2.0, 2.0, .3) for z in range(178, 600, 38)]), Mo.bruen)
    # ---- Röhrenmagazin mit Kappe und Laufschelle ----
    F(zyl(160, 548, 12.9, .4, n, c=(0, YM, 0)), Mo.bruen); kp = dreh([(13.6, 540), (14.2, 540.8), (14.2, 560), (13.2, 563), (10, 566.5), (4, 568), (0, 568)], n, c=(0, YM, 0)); F(ohne(kp, *([] if L else [um(platte([(14.9, 541.5), (13.5, 541.5), (13.5, 558.5), (14.9, 558.5)], -.5, .5, 0).transform(np.array([[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], float)) if 0 else schieb(kasten((0, 14.4, 550), (.55, .8, 8.5), 0), (0, YM, 0)), 'z', w, (0, YM, 0)) for w in range(0, 360, 15)])), Mo.bruen)
    sl = summe(zyl(512, 526, 15.4, 1, n, c=(0, YM, 0)), zyl(512, 526, 14.2, 1, n, c=(0, YL, 0)), kasten((0, 66, 519), (7.5, 14, 7), 1)); F(ohne(sl, zyl(500, 540, 11.3, 0, n, c=(0, YL, 0))), Mo.bruen); F(lege(inbus(3.2, 2), (1, 0, 0), (7.4, 66, 519)), Mo.stahl); F(ohne(reifen([(4.6, -1.6), (7.2, -1.6), (7.2, 1.6), (4.6, 1.6)], 24, 'x', (0, YM - 21, 519))), Mo.stahl)
    # ---- Visier: Lochkimme hinten, rot leuchtendes Korn ----
    F(platte(rundweg([(-34, 95.6), (6, 95.6), (4, 98.6), (-10, 99.4), (-14, 100.5), (-27, 100.5), (-32, 98.4)], [0, 0, 1, 2, 2, 1, 1], 3), -7.2, 7.2, .7), Mo.bruen); F(ohne(summe(zyl(-23, -17.4, 7.2, .8, 36, c=(0, 104.6, 0)), kasten((0, 100, -20.2), (5.2, 3, 2.8), .5)), zyl(-40, 0, 4.3, 0, 32, c=(0, 104.6, 0)), dreh([(4.3, -22), (6.0, -24)], 32, c=(0, 104.6, 0))), Mo.bruen); F(zyl(7, 11.5, 2.6, .5, 22, 'x', (0, 99.6, -20)), Mo.bruen)
    F(platte(rundweg([(580, 96.4), (608, 96.4), (608, 99), (605, 104), (596, 104)], [0, 0, 1, 1, 2], 2), -2.0, 2.0, .4), Mo.bruen); F(zyl(592, 607, 1.35, .2, 16, c=(0, 104.4, 0)), Mo.rotlicht)
    if L == 0: F.schrift((17.2, 49.5, 10), 48, 6, (1, 0, 0), hh=6, u=(0, .5)); F.schrift((-17.2, 47, 40), 62, 5, (-1, 0, 0), hh=3.4); F.schrift((-17.2, 53, 10), 36, 6, (-1, 0, 0), hh=3.6, u=(.5, 1))
    # ---- Vorderschaft (beweglich) mit Schubstangen ----
    VS = [(246, 30.5, 71, 20), (252, 28.2, 73, 22), (268, 27.4, 73.6, 22.8), (320, 27.2, 73.6, 23), (372, 28, 73, 22.6), (388, 30, 71.6, 21), (396, 33, 69.5, 18.6)]; vs = saeule(VS, ach='z', e=2.9, n=40 if L == 0 else 10, k=56 if L == 0 else 24, f=1.4); vs = ohne(vs, zyl(230, 410, 13.6, 0, n, c=(0, YM, 0)), zyl(230, 410, 13.4, 0, n, c=(0, YL + 2, 0)), *([] if L else [ohne(schieb(kasten((0, 50, 0), (40, 40, 1.35), 0), (0, 0, z)), saeule(VS, -1.5, ach='z', e=2.9, n=40, k=56, f=1.4)) for z in np.arange(262, 384, 7.6)])); S(vs, Mo.holz, (1, .3))
    for s in (1, -1): S(kasten((s * 14.6, YM, 208), (1.5, 4.6, 44), .5), Mo.stahl)
    S(ohne(zyl(240, 247.5, 17.4, .8, n, c=(0, YM, 0)), zyl(230, 260, 13.3, 0, n, c=(0, YM, 0))), Mo.bruen)
    # Einzelpatrone für das Nachladen
    G(dreh([(9.4, -22), (10.2, -21.4), (10.2, 14), (9.4, 16), (0, 15)], 24 if L == 0 else 10), Mo.huelse); G(dreh([(4, -34.4), (4, -35), (11.1, -35), (11.5, -34.6), (11.5, -33.4), (10.45, -32.8), (10.45, -19)], 24 if L == 0 else 10), Mo.messing)
    return {'': F, '.slide': S, '.mag': G}
LISTE = ['wespe', 'brandung']
