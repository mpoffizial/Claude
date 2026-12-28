# Hausteile III: Treppen und Handläufe, Villenmauern und Tore, Becken, Pergola, Rathaus, Zapfsäulen, Brunnen, Pavillon.
# Ursprung an der Wand (z = 0) bzw. auf dem Boden; Nennmaße werden im Spiel gedehnt (Bau.bauteil)
from stoff import *
from netz import sst
from haus1 import strang, ohren, aussen, viertel, schnecke, zy, bahn, beidseitig, gelaender, F_
ARTEN = 'stufe holm stabE saeuleT portikusT treppeT portalT turmT mauerV pfeilerV pfeilerW torV dachV saeuleV glasV tuerV lichtV beckenV pergolaV loungeV vordK tuerK laterneB zapf inselZ dachZ preisZ brunnenP brunnenK pavillonP'.split()
# ---------- Treppe: Blockstufe, Handlauf, Stab
def stufe(b): # Block bis ins Gelände mit überstehender Trittplatte; Ursprung unten hinten, Oberkante y = H
    w, H, D, L = .8, 1., .34, b.L; b.bauteil(w, .6, H, .2, .7, D, .06, .26); f = [.010, .008, 0][L]
    b.q((0, (H - .05) / 2, D / 2), (w - .025, (H - .05) / 2, D / 2 - .001), f, Mo.putz); b.q((0, H - .025, D / 2 + .012), (w, .025, D / 2 + .013), f, Mo.haust)
def holm(b): # Handlauf aus Rundstahl, 1 m, dehnbar entlang x
    b.bauteil(.5, .4); L = b.L; b.rohr([(-.5, 0, 0), (.5, 0, 0)], .019, Mo.lack2, [12, 8, 4][L]) if L < 2 else b.q((0, 0, 0), (.5, .017, .017), 0, Mo.lack2)
def stabE(b): # Vierkantstab mit Fußplatte und Zierknoten, 0,92 m
    H, L = .92, b.L; b.bauteil(.02, 9., H, .62, .84); b.q((0, H / 2, 0), (.0065, H / 2, .0065), 0, Mo.lack2)
    if L == 0: b.q((0, .004, 0), (.024, .004, .024), .002, Mo.lack2); b.kugel((0, .50, 0), .016, Mo.lack2, 8, 6, (1, 1.5, 1)); [b.q((0, y, 0), (.010, .005, .010), .002, Mo.lack2) for y in (.465, .535)]

# ---------- Rathaus
RT = lambda k: dy(k * np.pi / 2)
def umlauf(b, P, prof, m, w=34, zu=False, g=None, M=None): # Profil (Abstand nach außen, Höhe) entlang eines Grundrisses (x, z) mit Gehrungen; außen = links der Laufrichtung (-dz, dx)
    P = np.asarray(P, float); prof = np.asarray(prof, float); n, k = len(P), len(prof); d = np.roll(P, -1, 0) - P; d = d if zu else d[:-1]; d = d / np.linalg.norm(d, axis=1)[:, None]; N = np.column_stack([-d[:, 1], d[:, 0]]); A = np.roll(N, 1, 0) if zu else np.vstack([N[:1], N]); B = N if zu else np.vstack([N, N[-1:]]); G = (A + B) / (1 + np.sum(A * B, 1))[:, None]
    V = np.array([[(P[i, 0] + G[i, 0] * a, y, P[i, 1] + G[i, 1] * a) for a, y in prof] for i in range(n)]).reshape(-1, 3); I = np.arange(n * k).reshape(n, k); J = np.roll(I, -1, 0) if zu else I[1:]; I = I if zu else I[:-1]; T = np.vstack([np.stack([I[:, :-1], J[:, :-1], J[:, 1:]], -1).reshape(-1, 3), np.stack([I[:, :-1], J[:, 1:], I[:, 1:]], -1).reshape(-1, 3)])
    o = int(np.argmax(np.diff(prof[:, 1]))); t = np.array([I[0, o], J[0, o], J[0, o + 1]]); f = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); T = T if f[0] * N[0, 0] + f[2] * N[0, 1] > 0 else T[:, ::-1]
    q = glatt(V, T, m, w); q.G[:] = (0, b.z()) if g is None else g; return b.dazu(q if M is None else q.bewegt(M, (0, 0, 0)))
def reihe_(a, c, t): n = max(1, round((c - a) / t)); return a + (np.arange(n) + .5) * (c - a) / n
def zahn(b, P, d0, d1, y0, y1, br, t, m, M=None): # Zahnschnitt entlang eines Grundrisses
    P = np.asarray(P, float)
    for a, c in zip(P[:-1], P[1:]):
        l = np.linalg.norm(c - a); e = (c - a) / l; n = np.array([-e[1], e[0]]); w = np.arctan2(-e[1], e[0])
        for s in reihe_(0, l, t): p = a + e * s + n * (d0 + d1) / 2; q = kasten(np.array([br / 2, (y1 - y0) / 2, (d1 - d0) / 2]), m); q.G[:] = (0, .5); q = q.bewegt(dy(w), (p[0], (y0 + y1) / 2, p[1])); b.dazu(q if M is None else q.bewegt(M, (0, 0, 0)))
def ring_(r, n, a=0.): w = np.arange(n) / n * 2 * np.pi + a; return np.stack([np.sin(w) * r, np.cos(w) * r], 1) # Vieleck, außen = links
def saeuleT(b): # kannelierte Säule mit Kelchkapitell, Höhe 11,3
    L, H, h = b.L, 11.3, Mo.haust; b.bauteil(.75, 9., H, 1.2, 9.9, wand=False); b.boden = True; f = [.018, .014, 0][L]; b.q((0, .12, 0), (.74, .12, .74), f, h); b.q((0, 11.045, 0), (.70, .065, .70), f, h); b.q((0, 11.205, 0), (.74, .095, .74), f, h)
    b.saule([(.69, .235), (.715, .27), (.72, .30), (.705, .335), (.67, .36), (.625, .375), (.612, .41), (.622, .445), (.648, .455), (.66, .485), (.648, .515), (.612, .53), (.596, .55), (.585, .60)] if L < 2 else [(.72, .24), (.70, .36), (.61, .40), (.65, .5), (.585, .6)], [40, 24, 10][L], h, hart=.9)
    r = lambda y: .583 - .108 * np.clip((y - .6) / 9.75, 0, 1) ** 1.55
    if L < 2:
        n, k = 20, [6, 3][L]; w = np.arange(n * k) / (n * k) * 2 * np.pi; u = np.arange(n * k) % k / k; fl = np.where(u == 0, 0, 1 - np.abs(2 * (u - .5 / k * 0) - 1) ** 2.4) if L else np.array([0, .62, .95, 1., .95, .62])[np.arange(n * k) % k]; Y = [.60, .72, .77, .86, 2.6, 4.6, 6.6, 8.6, 10.08, 10.17, 10.22, 10.35] if L == 0 else [.6, .74, .84, 5.5, 10.1, 10.2, 10.35]
        b.loft(np.array([[(np.sin(a) * (r(y) - .040 * q * e), y, np.cos(a) * (r(y) - .040 * q * e)) for a, q in zip(w, fl)] for y, e in ((y, sst(.71, .86, y) * (1 - sst(10.08, 10.23, y))) for y in Y)]), h, kappen=False, w=44)
        b.saule([(.475, 10.33), (.503, 10.345), (.512, 10.37), (.503, 10.395), (.478, 10.41), (.470, 10.44)], 36, h, hart=.9); bl, kb = 16, [6, 3][L]; w = np.arange(bl * kb) / (bl * kb) * 2 * np.pi; t = np.abs(np.sin(w * bl / 2)) ** .75
        b.loft(np.array([[(np.sin(a) * (rb + am * q), y - .03 * (1 - q) * (am > .02), np.cos(a) * (rb + am * q)) for a, q in zip(w, t)] for y, rb, am in ((10.44, .47, 0), (10.50, .474, .012), (10.62, .486, .024), (10.76, .52, .030), (10.87, .575, .036), (10.935, .628, .040), (10.962, .640, .036), (10.968, .60, .010), (10.98, .55, 0))]), h, kappen=False, w=50)
    else: b.saule([(r(.6), .6), (r(5.5), 5.5), (r(10.4), 10.4), (.52, 10.75), (.66, 10.98)], 10, h)
FT, WT, AL = 2.70, 13.1, np.radians(14.2) # Vorderkante und halbe Breite des Architravs, Giebelneigung
def portikusT(b): # Gebälk, Kassettendecke, Giebel mit Stadtwappen; Ursprung an der Wand auf Höhe der Kapitelle
    L, h = b.L, Mo.haust; b.runden, b.stufe = 2, .35; b.bauteil(WT + .6, 99.); P = [(-WT, 0), (-WT, FT), (WT, FT), (WT, 0)]; f = [.012, .01, 0][L]
    G0 = [(-1.02, .50), (-1.02, 0), (0, 0), (0, .20), (.022, .207), (.022, .42), (.044, .427), (.044, .62), (.088, .645), (.088, .70), (0, .712), (0, 1.28), (.03, 1.292), (.07, 1.33), (.10, 1.352), (.10, 1.48), (.25, 1.484), (.46, 1.50), (.46, 1.512), (.45, 1.64), (.47, 1.652), (.50, 1.70), (.55, 1.745), (.562, 1.79), (.562, 1.80), (-.1, 1.85)]
    umlauf(b, P, G0 if L == 0 else [G0[i] for i in (0, 1, 2, 7, 9, 10, 11, 14, 15, 17, 19, 23, 24, 25)] if L == 1 else [G0[i] for i in (1, 2, 11, 15, 17, 24, 25)], h, w=28)
    if L < 2: zahn(b, P, .10, .20, 1.36, 1.478, .115, .20, h)
    yb = .50; b.q((0, yb + .09, (FT - 1.0) / 2), (WT - 1.0, .04, (FT - 1.0) / 2), 0, h)
    if L < 2: # Unterzüge und Kassetten
        for i in range(8): b.q((-12.6 + 3.6 * i, yb - .06, .85), (.24, .15, .85), f, h) if 0 < i < 7 else None
        for i in range(7):
            x = -10.8 + 3.6 * i
            for e, y in ((.0, .03), (.12, -.0)) if L == 0 else ((.0, .03),): umlauf(b, [(x - 1.48 + e, .10 + e), (x + 1.48 - e, .10 + e), (x + 1.48 - e, 1.60 - e), (x - 1.48 + e, 1.60 - e)][::1], [(-.12, yb + y - .05), (-.12, yb + y + .05), (0, yb + y + .05), (0, yb + y - .05), (-.12, yb + y - .05)], h, zu=True)
    b.q((0, .68, FT + .05), (4.9, .60, .075), f, h); [b.q((0, .68 + s * .57, FT + .13), (4.9, .035, .02), f, h) for s in (-1, 1)]; [b.q((s * 4.865, .68, FT + .13), (.035, .60, .02), f, h) for s in (-1, 1)] # Inschriftentafel
    # Friesplatten: Kegel und Wellen im Wechsel
    if L < 2:
        for x in np.arange(-10.8, 10.9, 3.6):
            if abs(x) < 5.5: continue
            z = FT + .02; b.platte([(x - .62, .78), (x + .62, .78), (x + .16, 1.17), (x + .06, 1.12), (x - .06, 1.12), (x - .16, 1.17)], .05, h, (0, 0, z + .018), r=.012)
            for s in (-1, 1): b.platte([(x + s * .95 - .16, .995), (x + s * .95, .80), (x + s * .95 + .16, .995), (x + s * .95, 1.19)], .04, h, (0, 0, z + .012), r=.012)
        for x in np.arange(-12.6, 12.7, 3.6):
            if abs(x) < 5.6: continue
            for u in (-.19, 0, .19): b.q((x + u, .995, FT + .010), (.055, .27, .022), .010 if L == 0 else 0, h)
    # Giebel: schräge Gesimse, Tympanon, Dachflächen
    W = WT + .562; ta, ca = np.tan(AL), np.cos(AL); yl = 1.80; GS = [(-.05, -.02), (0, -.02), (.03, 0), (.07, .035), (.10, .06), (.10, .17), (.25, .174), (.46, .19), (.46, .20), (.45, .32), (.47, .332), (.50, .38), (.55, .425), (.562, .47), (.562, .48), (-.1, .52)]; GS = GS if L == 0 else [GS[i] for i in (0, 1, 4, 5, 7, 9, 13, 14, 15)] if L == 1 else [GS[i] for i in (0, 1, 5, 7, 14, 15)]; hf = (W * ta)
    for s in (-1, 1):
        S = np.array([[(s * x, yl - .22 + (W - x) * ta + y / ca, FT + d) for d, y in GS] for x in ((W, 0) if s < 0 else (0, W))]); q = glatt(S.reshape(-1, 3), np.vstack([np.stack([np.arange(len(GS) - 1), np.arange(len(GS) - 1) + len(GS), np.arange(len(GS) - 1) + len(GS) + 1], 1), np.stack([np.arange(len(GS) - 1), np.arange(len(GS) - 1) + len(GS) + 1, np.arange(len(GS) - 1) + 1], 1)]), h, 28)
        i = int(np.argmax(np.diff(np.array(GS)[:, 1]))); t = np.array([i, i + len(GS), i + len(GS) + 1]); fn = np.cross(S.reshape(-1, 3)[t[1]] - S.reshape(-1, 3)[t[0]], S.reshape(-1, 3)[t[2]] - S.reshape(-1, 3)[t[0]]); q = q if fn[2] > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (0, .5); b.dazu(q)
        ob = lambda x: yl - .22 + (W - x) * ta + .5 / ca # Dachfläche in Blech mit Stehfalzen
        V = [(s * W, ob(W), FT + .55), (0, ob(0), FT + .55), (0, ob(0), 0), (s * W, ob(W), 0)]; V = V if s > 0 else V[::-1]; q = glatt(np.array(V, float), np.array([[0, 1, 2], [0, 2, 3]]), Mo.zink, 20); q = q if q.N[0, 1] > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (0, .4); b.dazu(q)
        if L == 0: [b.flach((s * W, ob(W) + .02, z), (0, ob(0) + .02, z), .012, .022, Mo.zink) for z in np.arange(.4, 3.2, .55)]
        if L < 2: [b.dazu(kasten(np.array([.0575, .055, .05]), h).bewegt(dz(-s * AL), (s * x, yl - .22 + (W - x) * ta + .115 / ca, FT + .15)), (0, .5)) for x in reihe_(.1, W - .55, .20)]
    b.platte([(-W + .5, yl - .05), (W - .5, yl - .05), (0, yl + hf - .1)], .3, h, (0, 0, FT - .10), r=0)
    # Relief: Vulkan mit Sonne, Wellen, Farnzweige
    z0 = FT - .10; y0 = yl + .12; q = lambda P, d, z=0: b.platte(np.asarray(P, float) + (0, y0), d + .04, h, (0, 0, z0 + d + z), r=min(.035, d * .5) if L == 0 else 0)
    if L < 2:
        ku = [(-2.95, .40), (2.95, .40), (2.1, .62), (1.35, 1.02), (.78, 1.5), (.40, 1.92), (.22, 1.84), (.0, 1.80), (-.2, 1.86), (-.40, 1.94), (-.82, 1.46), (-1.4, .98), (-2.15, .60)]; q(ku, .12); [q(P, .05, .12) for P in ([(-1.9, .42), (-1.25, .42), (-.36, 1.80), (-.5, 1.66)], [(-.75, .42), (-.2, .42), (.02, 1.72), (-.16, 1.76)], [(.45, .42), (1.0, .42), (.34, 1.76), (.2, 1.74)], [(1.6, .42), (2.1, .42), (.62, 1.52), (.52, 1.64)])]
        n = [28, 14][L]; w = np.arange(n) / n * 2 * np.pi; q(np.stack([np.cos(w) * .30, 2.42 + np.sin(w) * .30], 1), .10)
        for i in range(12): a = i * np.pi / 6 + np.pi / 12; c, s_ = np.cos(a), np.sin(a); q([(c * .36 - s_ * .035, 2.42 + s_ * .36 + c * .035), (c * .36 + s_ * .035, 2.42 + s_ * .36 - c * .035), (c * (.50 if i % 2 else .56), 2.42 + s_ * (.50 if i % 2 else .56))], .05) if np.sin(a) > -.75 else None
        for k, (yy, br) in enumerate(((.30, 4.3), (.17, 5.0), (.04, 5.7))): X_ = np.linspace(-br, br, [57, 23][L]); b.zug(np.column_stack([X_, y0 + yy + .045 * np.sin(X_ * 4.6 + k * 2.1), np.full(len(X_), z0 + .02)]), recht(.045, .045, .012 if L == 0 else 0, 1), h)
        for s in (-1, 1): # Farnzweig entlang der Schräge
            A, B = np.array([s * 10.2, .22]), np.array([s * 3.0, 1.72]); C = np.array([s * 6.4, .62]); ku = lambda t: A * (1 - t) ** 2 + 2 * C * t * (1 - t) + B * t * t; T_ = np.linspace(0, 1, [18, 8][L]); b.zug(np.array([(*(ku(t) + (0, y0)), z0 + .03) for t in T_]), recht(.03, .04, .01 if L == 0 else 0, 1), h)
            for i in range([19, 10][L]):
                t = .05 + .95 * (i + .5) / [19, 10][L]; p = ku(t); e = ku(min(t + .02, 1.)) - ku(t - .02); e = e / np.linalg.norm(e); l = (.30 + .42 * np.sin(np.pi * min(t * 1.05, 1))) * (.62 + .38 * (1 - t))
                for sd in (-1, 1): nn = np.array([-e[1], e[0]]) * sd; r_ = e * .62 + nn * .78; o = np.array([-r_[1], r_[0]]); br = .085; B_ = [p, p + r_ * l * .35 + o * br, p + r_ * l * .7 + o * br * .7, p + r_ * l, p + r_ * l * .7 - o * br * .7, p + r_ * l * .35 - o * br]; q(B_ if sd * 1 > 0 else B_, .045)
    for x, y in ((0, yl - .22 + hf + .5 / ca), (-W + .5, ob(W - .5)), (W - .5, ob(W - .5))): # Feuerschalen als Bekrönung
        b.q((x, y + .16, FT + .1), (.30, .24, .30), f, h); b.saule([(.12, y + .40), (.10, y + .46), (.13, y + .52), (.30, y + .62), (.40, y + .74), (.42, y + .80), (.40, y + .82), (.35, y + .80), (0, y + .74)], [24, 12, 8][L], h, (x, 0, FT + .1), hart=.8)
        if L < 2: b.kugel((x, y + .84, FT + .1), .24, Mo.basalt, 10, 6, (1, .8, 1))
    if L < 2: # Hängeleuchten
        for x in (-7.2, 0, 7.2): z = 1.1; b.stab((x, -.72, z), (x, .5, z), .012, Mo.messing, 6); b.saule([(.03, -.60), (.10, -.63), (.22, -.70), (.23, -.73), (.20, -.735)], 20, Mo.messing, (x, 0, z)); b.saule([(.185, -1.30), (.19, -.735)], 20, Mo.milch, (x, 0, z)); b.saule([(.0, -1.35), (.10, -1.345), (.20, -1.33), (.215, -1.31), (.215, -1.285), (.19, -1.28)], 20, Mo.messing, (x, 0, z)); [b.stab((x + np.cos(a) * .205, -1.30, z + np.sin(a) * .205), (x + np.cos(a) * .205, -.73, z + np.sin(a) * .205), .007, Mo.messing, 5) for a in np.arange(6) * np.pi / 3]
def treppeT(b): # Freitreppe: Platte und sieben umlaufende Stufen aus Blöcken, Handläufe
    L, h = b.L, Mo.haust; b.runden, b.stufe = 1, .6; b.bauteil(16.3, 99.); st, tr = .16, .36; f = [.014, .012, 0][L]; X0, Z0 = 14.0, 3.15
    for i in range(7): # Oberkante -i * st
        y = -i * st; x1, z1 = X0 + i * tr, Z0 + i * tr; u = .10 if i else 1.3
        n = [16, 8, 1][L]; K_ = np.linspace(-x1, x1, n + 1) + (np.r_[0, np.full(n - 1, (x1 / n) * (.5 if i % 2 else 0)), 0] if n > 1 else 0)
        for a, c in zip(K_[:-1], K_[1:]): b.q(((a + c) / 2, y - st / 2, z1 - (tr + u) / 2), ((c - a) / 2 - .0015, st / 2, (tr + u) / 2), f, h)
        m_ = [3, 2, 1][L]; Z_ = np.linspace(0, z1 - tr - u, m_ + 1)
        for s in (-1, 1): [b.q((s * (x1 - (tr + u) / 2), y - st / 2, (a + c) / 2), ((tr + u) / 2, st / 2, (c - a) / 2 - .0015), f, h) for a, c in zip(Z_[:-1], Z_[1:])]
    b.q((0, -.09, (Z0 - 1.6) / 2), (X0 - 1.6, .088, (Z0 - 1.6) / 2), 0, h); b.q((0, -1.9, 2.4), (X0 + 6 * tr - .01, .80, Z0 + 6 * tr - 2.41), 0, h)
    if L < 2:
        for x in (-5.4, 5.4): # Handlauf aus Messing
            P = bogen([(x, .92, Z0 - .5), (x, .92, Z0 - .05), (x, .92 - 6 * st, Z0 + 6 * tr - .05), (x, .92 - 6 * st, Z0 + 6 * tr + .35)], 5, .18); b.rohr(P, .024, Mo.messing, 12); [b.kugel(tuple(P[i]), .030, Mo.messing, 10, 6) for i in (0, -1)]
            for z, y in ((Z0 - .35, 0), (Z0 + 3 * tr - .16, -3 * st), (Z0 + 6 * tr - .16, -6 * st)): b.stab((x, y, z), (x, y + .905, z), .019, Mo.messing, 10); b.saule([(.055, y), (.055, y + .008), (.03, y + .014)], 16, Mo.messing, (x, 0, z))
def portalT(b): # zweiflügeliges Portal mit Oberlicht im Steingewände
    L, h = b.L, Mo.haust; w, H = 1.02, 3.5; b.bauteil(w, 9.); f = [.012, .01, 0][L]
    for s in (-1, 1): b.q((s * (w + .17), H / 2, .09), (.17, H / 2, .09), f, h); b.q((s * (w + .17), .22, .11), (.20, .22, .11), f, h); b.q((s * (w + .045), H / 2, .11), (.045, H / 2, .11), f, h)
    b.q((0, H + .17, .09), (w + .34, .17, .09), f, h); strang(b, [(0, H + .34), (.20, H + .34), (.22, H + .37), (.27, H + .40), (.30, H + .42), (.30, H + .49), (.32, H + .52), (.34, H + .58), (0, H + .66)], -w - .52, w + .52, h, w=30)
    for s in (-1, 1): b.loft(np.array([[(s * (w + .22) + u, y, 0) for u, y in ((-.07, H - .1), (.07, H - .1), (.07, H + .34), (-.07, H + .34))], [(s * (w + .22) + u, y, z) for u, y, z in ((-.07, H - .1, .19), (.07, H - .1, .19), (.07, H + .34, .30), (-.07, H + .34, .30))]]), h) if L < 2 else None
    b.q((0, 2.72, .04), (w, .05, .05), f, Mo.holzlack); b.bild((0, 3.13, .022), w - .02, .36, Mo.scheibe, (.6, 0, 1., 1.))
    if L < 2: [b.q((x, 3.13, .035), (.018, .36, .02), 0, Mo.messing) for x in np.linspace(-w + .02, w - .02, 7)]
    for s in (-1, 1): # Flügel mit Kassetten
        x = s * w / 2; b.q((x, 1.335, .02), (w / 2 - .003, 1.335, .03), .004 if L == 0 else 0, Mo.holzlack)
        if L < 2:
            for y0, y1 in ((.22, .78), (.90, 1.46), (1.58, 2.52)):
                umlauf(b, [(x - .37, y0), (x - .37, y1), (x + .37, y1), (x + .37, y0)][::-1] if 0 else [(x - .37, 0), (x + .37, 0)], [(0, 0), (0, .001)], Mo.holzlack) if 0 else None
                for a, c, hh in (((x, y0, .056), (.37, .022, .010), 0), ((x, y1, .056), (.37, .022, .010), 0), ((x - .348, (y0 + y1) / 2, .056), (.022, (y1 - y0) / 2, .010), 0), ((x + .348, (y0 + y1) / 2, .056), (.022, (y1 - y0) / 2, .010), 0)): b.q(a, c, .006 if L == 0 else 0, Mo.holzlack)
                b.platte([(x - .27, y0 + .10), (x + .27, y0 + .10), (x + .27, y1 - .10), (x - .27, y1 - .10)], .02, Mo.holzlack, (0, 0, .064), r=.012)
            b.stab((s * .085, .95, .125), (s * .085, 1.75, .125), .016, Mo.messing, 10); [b.stab((s * .085, y, .05), (s * .085, y, .125), .010, Mo.messing, 8) for y in (1.02, 1.68)]; b.q((x, .10, .053), (w / 2 - .03, .085, .003), .002 if L == 0 else 0, Mo.messing)
def turmT(b): # Uhrturm: Ecklisenen, Gesimse, Zifferblätter, Tambour mit Rundfenstern, Kupferkuppel und Laterne; Ursprung in der Mitte der Turmkrone
    L, h, k2 = b.L, Mo.haust, Mo.lack2; b.runden, b.stufe = 1, .6; b.bauteil(6.6, 99., wand=False); A = 6.0; f = [.022, .018, 0][L]; Q = [(-A, A), (A, A), (A, -A), (-A, -A)]
    for k in range(4):
        b.lage((0, 0, 0), RT(k))
        for s in (-1, 1): # Quader der Ecklisenen: durchgehend mit wechselnder Breite
            n = [20, 10, 1][L]; Y = np.linspace(-22, -.62, n + 1)
            for i, (a, c) in enumerate(zip(Y[:-1], Y[1:])): w = (.62 if i % 2 else .50) if L < 2 else .56; b.q((s * (A + .12 - w), (a + c) / 2, A + .06), (w, (c - a) / 2 - .004, .10), f, h)
        zy_ = -5.6; b.q((0, zy_ + .1, A + .02), (2.96, 3.55, .045), f, h); [b.q((s * 2.90, zy_ + .1, A + .07), (.09, 3.55, .03), f, h) for s in (-1, 1)]; [b.q((0, zy_ + .1 + s * 3.46, A + .07), (2.96, .09, .03), f, h) for s in (-1, 1)]; A2 = A + .045; b.dr([(2.42, -.02), (2.42, .10), (2.46, .16), (2.54, .19), (2.62, .16), (2.68, .12), (2.86, .10), (2.88, .06), (2.88, -.02)], [64, 32, 16][L], k2, 'z', (0, zy_, A2 + .02), hart=.8); b.dr([(2.28, .055), (2.30, .085), (2.40, .085), (2.43, .055)], [64, 32, 16][L], Mo.messing, 'z', (0, zy_, A2 + .02))
        n = [48, 24, 12][L]; w = np.arange(n) / n * 2 * np.pi; V = np.vstack([[(0, 0, 0)], np.stack([np.cos(w) * 2.36, np.sin(w) * 2.36, np.zeros(n)], 1)]) + (0, zy_, A2 + .05); T = np.stack([np.zeros(n, int), np.arange(n) + 1, (np.arange(n) + 1) % n + 1], 1); b.dazu(Netz(V, np.tile([0., 0, 1], (n + 1, 1)), T, Mo.uhr, np.vstack([[(.5, .5)], np.stack([.5 + .5 * np.cos(w), .5 + .5 * np.sin(w)], 1)])))
        if L < 2: [b.platte(np.array([(-.13, 2.78), (.13, 2.78), (.20, 3.22), (-.20, 3.22)]), .26, h, (0, zy_, A2 + .26), r=.02)]
    b.lage()
    G1 = [(0, -.60), (.10, -.58), (.12, -.50), (.12, -.36), (.18, -.33), (.24, -.27), (.24, -.16), (.52, -.14), (.52, -.02), (.55, .0), (.60, .06), (.60, .12), (-.4, .20)]; umlauf(b, Q, G1 if L < 2 else [G1[i] for i in (0, 3, 6, 7, 11, 12)], h, zu=True); umlauf(b, Q, [(0, -11.35), (.06, -11.33), (.08, -11.22), (.20, -11.18), (.24, -11.10), (.24, -11.02), (0, -10.94)], h, zu=True)
    if L < 2: zahn(b, Q + Q[:1], .24, .36, -.27, -.165, .15, .30, h)
    b.q((0, .1, 0), (A - .3, .1, A - .3), 0, h); r8 = 4.75; O8 = ring_(r8, 8, np.pi / 8); umlauf(b, O8, [(.22, .15), (.22, .42), (.14, .48), (0, .52), (0, 2.1), (.06, 2.12), (.10, 2.22), (.26, 2.27), (.30, 2.36), (.30, 2.44), (-.25, 2.52)], h, zu=True)
    ap = r8 * np.cos(np.pi / 8)
    for k in range(8):
        b.lage((0, 0, 0), dy(k * np.pi / 4)); b.dr([(.44, .0), (.44, .07), (.50, .10), (.60, .08), (.64, .04), (.64, 0)], [32, 16, 8][L], h, 'z', (0, 1.32, ap)); b.dr([(.0, .012), (.44, .012)][::-1], [32, 16, 8][L], Mo.schwarz, 'z', (0, 1.32, ap))
        if L < 2: [b.q((0, 1.32 + y, ap + .03), (np.sqrt(max(.43 ** 2 - y * y, 0)), .006, .03), 0, k2, None, dx(.6)) for y in np.arange(-.36, .4, .12)]
    b.lage(); R_, y0 = 4.42, 2.44; n = [48, 24, 16][L]; m_ = [14, 8, 5][L]; W_ = np.linspace(0, 1.36, m_ + 1); b.dr([(R_ * np.cos(a), y0 + 4.9 * np.sin(a)) for a in W_], n, k2)
    for i in range([24, 24, 8][L]): # Rippen: acht starke, dazwischen Stehfalze
        a = i * 2 * np.pi / [24, 24, 8][L] + (np.pi / 8 if L == 2 else np.pi / 8); gr = L == 2 or i % 3 == 0
        if L and not gr: continue
        br, ho = (.13, .10) if gr else (.02, .035); b.zug(np.array([(np.sin(a) * (R_ * np.cos(t) + ho * .5 * np.cos(t)), y0 + 4.9 * np.sin(t) + ho * .5 * np.sin(t), np.cos(a) * (R_ * np.cos(t) + ho * .5 * np.cos(t))) for t in W_[::1 if L < 2 else 1]]), recht(br, ho, .02 if gr and L == 0 else 0, 1), k2, hoch=(np.sin(a), .6, np.cos(a)))
    yk = y0 + 4.9 * np.sin(1.36); b.saule([(1.16, yk - .12), (1.18, yk + .02), (1.06, yk + .10), (1.02, yk + .22), (.60, yk + .24)], [32, 16, 8][L], k2)
    for i in range(8): a = i * np.pi / 4; b.saule([(.075, yk + .22), (.075, yk + .28), (.052, yk + .32), (.046, yk + 1.62), (.075, yk + 1.68), (.075, yk + 1.74)], [12, 6, 4][L], h, (np.sin(a) * .84, 0, np.cos(a) * .84))
    b.saule([(.30, yk + .22), (.30, yk + 1.74)], [16, 8, 6][L], Mo.milch); b.saule([(.86, yk + 1.70), (1.02, yk + 1.74), (1.06, yk + 1.82), (1.02, yk + 1.88), (.86, yk + 2.0), (.62, yk + 2.3), (.34, yk + 2.72), (.13, yk + 3.3), (.05, yk + 4.6), (.03, yk + 5.3)], [28, 14, 8][L], k2)
    b.kugel((0, yk + 4.35, 0), .22, Mo.messing, 20, 12); yv = yk + 5.25
    if L < 2: # Wetterfahne: Kegel und Sonne
        b.stab((0, yv - .1, 0), (0, yv + 1.1, 0), .02, Mo.messing, 8); b.platte([(-.75, .16), (.75, .16), (.20, .62), (.07, .57), (-.07, .57), (-.20, .62)], .02, Mo.messing, (0, yv, .01), r=0); w = np.arange(16) / 16 * 2 * np.pi; b.platte(np.stack([np.cos(w) * .13, .80 + np.sin(w) * .13], 1), .02, Mo.messing, (0, yv, .01), r=0); b.flach((-1.05, yv + .12, 0), (1.05, yv + .12, 0), .01, .02, Mo.messing)

# ---------- Villen: Gartenmauer, Torpfeiler, Schiebetor, Dachrand, Stütze, Glasbrüstung, Haustür, Wandleuchte, Becken, Pergola, Sitzgruppe
def mauerV(b): # Mauerstück mit Sockel und Abdeckplatten; Höhe bis Oberkante Putz = 1
    L = b.L; w = 1.5; b.bauteil(w, 1.3, 1., .3, .8, wand=False); b.boden = True; f = [.010, .008, 0][L]; b.q((0, .5, 0), (w, .5, .10), 0, Mo.putz)
    if L < 2: b.q((0, .10, 0), (w, .10, .118), f, Mo.haust)
    P = [(-.145, 1.0), (-.145, 1.034), (-.135, 1.046), (0, 1.058), (.135, 1.046), (.145, 1.034), (.145, 1.0), *([(.130, 1.0), (.128, 1.007), (.120, 1.007), (.118, 1.0)] if L == 0 else [])] if L < 2 else [(-.145, 1.), (-.145, 1.05), (.145, 1.05), (.145, 1.)]
    for a, c in ((-w, -.5), (-.5, .5), (.5, w)) if L < 2 else ((-w, w),): strang(b, P, a + .0015, c - .0015, Mo.haust, w=24)
def pfeiler_(b, brief): # Torpfeiler mit Deckstein und Leuchtwürfel; brief: Klingel und Briefkasten
    L = b.L; H = 1.75; b.bauteil(.3, 9., H, .3, .9, wand=False); b.boden = True; f = [.012, .010, 0][L]; a = .22; b.q((0, H / 2, 0), (a, H / 2, a), f, Mo.putz); b.q((0, .10, 0), (a + .02, .10, a + .02), f, Mo.haust)
    k = .285; b.loft(np.array([[(x * e, y, z * e) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, y in ((k - .02, H), (k, H + .012), (k, H + .05), (k - .012, H + .062), (.11, H + .085))]), Mo.haust, w=20) if L < 2 else b.q((0, H + .035, 0), (k, .035, k), 0, Mo.haust)
    y = H + .085; b.q((0, y + .012, 0), (.095, .012, .095), .003 if L == 0 else 0, Mo.schwarz); b.q((0, y + .11, 0), (.074, .088, .074), .006 if L == 0 else 0, Mo.milch); b.q((0, y + .212, 0), (.10, .014, .10), .004 if L == 0 else 0, Mo.schwarz); [b.q((s * .082, y + .11, t * .082), (.006, .09, .006), 0, Mo.schwarz) for s in (-1, 1) for t in (-1, 1)] if L < 2 else None
    if brief and L < 2:
        b.q((0, 1.38, a + .006), (.075, .13, .008), .004, Mo.edel); b.dr([(.020, .0), (.020, .004), (.014, .007), (0, .007)], 16, Mo.schwarz, 'z', (0, 1.455, a + .014)); [b.q((0, 1.40 - i * .016, a + .0145), (.03, .003, .001), 0, Mo.schwarz) for i in range(4)] if L == 0 else None; b.dr([(.013, 0), (.013, .004), (.010, .006), (0, .006)], 14, Mo.chrom, 'z', (0, 1.30, a + .014))
        b.q((0, .98, a + .006), (.165, .20, .008), .005, Mo.lack2); b.q((0, 1.09, a + .018), (.14, .026, .006), .004, Mo.edel); b.q((0, .90, a + .0155), (.05, .012, .002), .001, Mo.papier); b.dr([(.011, 0), (.011, .005), (0, .006)], 12, Mo.chrom, 'z', (.12, .92, a + .014))
def pfeilerV(b): pfeiler_(b, 0)
def pfeilerW(b): pfeiler_(b, 1)
def torV(b): # Schiebetor aus Stahlrahmen mit waagerechten Lamellen, 4 m, mit Laufschiene
    L = b.L; w, H = 2.0, 1.42; b.bauteil(w, 9., wand=False); b.boden = True; f = [.004, .003, 0][L]; m = Mo.lack2
    for s in (-1, 1): b.q((s * (w - .03), .08 + H / 2, 0), (.03, H / 2, .025), f, Mo.lack)
    m = Mo.lack; b.q((0, .08 + H - .03, 0), (w, .03, .025), f, m); b.q((0, .11, 0), (w, .04, .03), f, m); b.q((-.66, .08 + H / 2, -.012), (.02, H / 2, .012), f, m); b.q((.66, .08 + H / 2, -.012), (.02, H / 2, .012), f, m)
    n = [13, 13, 1][L]; Y = reihe_(.16, .08 + H - .06, (H - .14) / n)
    for y in Y: b.q((0, y, .006), (w - .06, .040 if L < 2 else (H - .14) / 2, .010), f, Mo.holzlack if L < 2 else Mo.lamelle, (0, b.z()))
    b.q((0, .006, 0), (w, .008, .03), 0, Mo.zink)
    if L < 2: b.q((-.4, .5, .03), (.012, .012, .02), .003, Mo.edel); b.rohr([(w - .10, .86, .03), (w - .10, .86, .07), (w - .10, 1.14, .07), (w - .10, 1.14, .03)], .009, Mo.edel, 8); [b.dr([(.05, -.012), (.05, .012), (0, .012)], 18, Mo.zink, 'z', (x, .05, 0)) for x in (-1.5, 1.5)]
def dachV(b): # Dachrand: Blende mit Tropfkante, Untersicht aus Holzbrettern, Einbaustrahler; Ursprung an der Wand auf Höhe der Dachunterseite
    L = b.L; w, D = 1.5, 1.1; b.bauteil(w, .4, 1., 0, 1, D, .12, D - .15, wand=False); b.boden = False; t = .21
    strang(b, [(D - .02, -.012), (D, -.012), (D, t - .02), (D + .012, t - .012), (D + .012, t + .008), (D - .05, t + .012), (.0, t - .02), (.0, t - .06), (D - .022, t - .05)] if L < 2 else [(0, 0), (D, 0), (D, t), (0, t)], -w, w, Mo.lack, w=24)
    n = [9, 4, 0][L]
    for i in range(n): z0, z1 = D * .98 * i / n, D * .98 * (i + 1) / n; b.q((0, .012, (z0 + z1) / 2), (w, .010, (z1 - z0) / 2 - .002), .003 if L == 0 else 0, Mo.holzlack, (0, b.z()))
    if L < 2: b.dr([(.055, .001), (.055, -.004), (.040, -.006), (.036, .0)], [24, 12, 8][L], Mo.edel, 'y', (0, 0, D * .55)); b.dr([(.038, -.001), (0, -.001)][::-1], 12, Mo.led, 'y', (0, 0, D * .55), M=dx(0))
def saeuleV(b): # schlanke Stahlstütze
    L = b.L; H = 3.3; b.bauteil(.1, 9., H, .3, 2.9, wand=False); b.boden = True; f = [.006, .004, 0][L]; b.q((0, H / 2, 0), (.05, H / 2, .05), f, Mo.lack)
    if L < 2:
        for y in (.006, H - .006): b.q((0, y, 0), (.10, .006, .10), .002, Mo.lack)
        if L == 0: [b.schraube((s * .075, .012, t * .075), (0, 1, 0), .009, 'mutter') for s in (-1, 1) for t in (-1, 1)]
def glasV(b): # Ganzglasbrüstung im Bodenprofil mit Handlauf
    L = b.L; w = .75; b.bauteil(w, .5, wand=False); b.q((0, .055, 0), (w, .055, .032), .004 if L == 0 else 0, Mo.alu); b.bild((0, .56, .0), w - .006, .45, Mo.glasm); b.q((0, 1.02, 0), (w, .012, .020), .004 if L == 0 else 0, Mo.edel)
    if L == 0: b.q((0, .1115, 0), (w, .002, .012), 0, Mo.gummi)
def tuerV(b): # breite Haustür aus senkrechten Brettern, Seitenlicht, Stangengriff
    L = b.L; w, H = .84, 2.5; b.bauteil(w, 9.); f = [.004, .003, 0][L]; m = Mo.schwarz
    for x in (-w + .03, w - .03, .36): b.q((x, H / 2, .04), (.03, H / 2, .04), f, m)
    b.q((0, H - .03, .04), (w, .03, .04), f, m); b.q((0, .012, .06), (w + .02, .012, .07), .004 if L == 0 else 0, Mo.haust); b.bild((.60, (H - .06) / 2, .02), .21, (H - .06) / 2, Mo.scheibe, (.6, 0, 1., 1.))
    n = [8, 8, 1][L]; x0, x1 = -w + .06, .33
    for i in range(n): a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; b.q(((a + c) / 2, H / 2 - .02, .038), ((c - a) / 2 - (.0012 if n > 1 else 0), H / 2 - .045, .020), f, Mo.holzlack, (.5, b.z()))
    if L < 2: b.stab((.24, .55, .115), (.24, 1.95, .115), .017, Mo.edel, 12); [b.stab((.24, y, .05), (.24, y, .115), .010, Mo.edel, 8) for y in (.72, 1.78)]; b.dr([(.028, 0), (.028, .006), (.018, .009), (.012, .009), (.012, .004), (0, .004)], 18, Mo.edel, 'z', (.24, 1.05 - .62, .058)); b.q((.92, 1.42, .008), (.036, .075, .008), .004, Mo.edel); b.dr([(.012, 0), (.012, .004), (0, .005)], 12, Mo.chrom, 'z', (.92, 1.45, .016))
def lichtV(b): # Wandleuchte nach oben und unten
    L = b.L; b.bauteil(.05, 9.); b.q((0, 0, .008), (.045, .06, .008), .003 if L == 0 else 0, Mo.lack2); b.q((0, 0, .03), (.012, .02, .02), 0, Mo.lack2); n = [20, 10, 6][L]; b.dr([(.040, -.105), (.048, -.105), (.048, .105), (.040, .105)], n, Mo.lack2, 'y', (0, 0, .09))
    for s in (-1, 1): b.dr([(.040, s * .100), (0, s * .100)][::-s], n, Mo.led, 'y', (0, 0, .09))
def bretter(b, x0, x1, z0, z1, y, br, m=Mo.holz, loch=None, l=2.4): # Dielen entlang x, loch = (x0, x1, z0, z1) bleibt frei
    n = max(1, round((z1 - z0) / br)); br = (z1 - z0) / n; f = .004 if b.L == 0 else 0
    for i in range(n):
        z = z0 + (i + .5) * br; S = [(x0, x1)] if not loch or z < loch[2] or z > loch[3] else [(x0, loch[0]), (loch[1], x1)]
        for a, c in S:
            if b.L == 0: # versetzte Stöße
                k = max(1, int(np.ceil((c - a) / l))); K_ = np.linspace(a, c, k + 1); K_[1:-1] += (.35 if i % 2 else -.35) if k > 1 else 0; [b.q(((p + q) / 2, y - .012, z), ((q - p) / 2 - .002, .012, br / 2 - .0035), f, m, (0, b.z())) for p, q in zip(K_[:-1], K_[1:])]
            else: b.q(((a + c) / 2, y - .012, z), ((c - a) / 2, .012, br / 2 - (.0035 if b.L < 2 else 0)), 0, m, (0, b.z()))
def beckenV(b): # Gartenbecken 7,2 x 3,6 m: Randsteine, Fliesenfries, Skimmer, Leiter, Leuchten, Holzdeck; y = 0 auf dem Deck
    L = b.L; b.runden, b.stufe = 1, .5; b.bauteil(5.2, 99., wand=False); X0, Z0, r = 3.6, 1.8, .34; f = [.010, .008, 0][L]
    for s in (-1, 1):
        n = [12, 6, 1][L]; K_ = np.linspace(-X0 - r, X0 + r, n + 1); [b.q(((a + c) / 2, .012, s * (Z0 + r / 2)), ((c - a) / 2 - .0015, .028, r / 2), f, Mo.haust) for a, c in zip(K_[:-1], K_[1:])]
        n = [6, 3, 1][L]; K_ = np.linspace(-Z0, Z0, n + 1); [b.q((s * (X0 + r / 2), .012, (a + c) / 2), (r / 2, .028, (c - a) / 2 - .0015), f, Mo.haust) for a, c in zip(K_[:-1], K_[1:])]
        b.q((0, -.05, s * 2.5), (5.17, .008, .68), 0, Mo.schwarz); b.q((s * 4.4, -.05, 0), (.77, .008, Z0 + .02), 0, Mo.schwarz) # dunkler Unterbau unter Randsteinen und Dielen
    if L < 2:
        b.q((X0 - .001, -.10, .9), (.012, .07, .17), .004, Mo.weiss); b.q((X0 - .010, -.10, .9), (.012, .045, .14), .002, Mo.schwarz)
        for z in (-.27, .27): P = bogen([(-X0 - .30, .03, z), (-X0 - .30, .86, z), (-X0 + .12, .86, z), (-X0 + .12, -.75, z)], [6, 3][L], .20); b.rohr(P, .021, Mo.edel, 12); b.saule([(.048, .03), (.048, .04), (.026, .046)], 16, Mo.edel, (-X0 - .30, 0, z))
        for y in (-.18, -.46): b.q((-X0 + .12, y, 0), (.035, .010, .26), .004, Mo.edel)
    bretter(b, -5.2, 5.2, -3.2, 3.2, 0, .145 if L == 0 else .29 if L == 1 else 1.05, Mo.holz, (-X0 - r, X0 + r, -Z0 - r, Z0 + r)); m = Mo.holz
    for s in (-1, 1): b.q((0, -.12, s * 3.19), (5.2, .10, .012), 0, m, (0, .3)); b.q((s * 5.19, -.12, 0), (.012, .10, 3.2), 0, m, (1, .6))
def pergolaV(b): # Holzpergola 3,8 x 3,2 m mit Lamellen
    L = b.L; b.bauteil(1.9, 9., wand=False); b.boden = True; f = [.006, .005, 0][L]; m = Mo.holzlack; H = 2.5
    for x in (-1.75, 1.75):
        for z in (-1.45, 1.45): b.q((x, H / 2 + .02, z), (.06, H / 2 - .02, .06), f, m, (.5, b.z())); b.q((x, .02, z), (.085, .02, .085), .003 if L == 0 else 0, Mo.zink)
        b.q((x, H + .08, 0), (.045, .09, 1.75), f, m, (1, b.z()))
    for z in (-1.45, 1.45): b.q((0, H + .08, z), (2.0, .09, .045), f, m, (0, b.z()))
    for x in reihe_(-1.7, 1.7, [.17, .34, .85][L]): b.q((x, H + .22, 0), (.022, .055, 1.80) if L < 2 else (.10, .05, 1.8), f if L == 0 else 0, m, (1, b.z()))
    if L == 0: [b.zug([(x + s * .0, H - .42, z), (x + s * .42, H + .0, z)], recht(.03, .03, .004, 1), m) for x, s in ((-1.75, 1), (1.75, -1)) for z in (-1.45, 1.45)]
def polster(b, c, h, m, r=.05, M=None, g=None): # weiches Kissen: Kasten mit starker Rundung und leichter Wölbung
    if b.L == 2: b.q(c, h, 0, m, None, M); return
    n = [5, 2][b.L]; h = np.asarray(h, float); P = rundweg([[-h[0], -h[2]], [h[0], -h[2]], [h[0], h[2]], [-h[0], h[2]]], min(r * 1.6, h[0] * .5, h[2] * .5), n); S = []
    for y, e in ((-1, r * .7), (-.72, r * .15), (0, 0), (.62, r * .10), (.9, r * .55), (1, r * 1.8)): S.append([(x * (1 - e / h[0]), y * h[1], z * (1 - e / h[2])) for x, z in P])
    b.loft(np.array(S), m, w=60, g=g); q = b.t.pop(); b.t.append(q.bewegt(np.eye(3) if M is None else M, c))
def loungeV(b): # Ecksofa aus Holz mit Polstern und niedrigem Tisch
    L = b.L; b.bauteil(1.6, 9., wand=False); b.boden = True; f = [.006, .005, 0][L]; m = Mo.holzlack; st = Mo.stoff
    for c, h in (((0, .20, -1.0), (1.55, .04, .42)), ((-1.13, .20, .35), (.42, .04, .93))): b.q(c, h, f, m, (0, b.z()))
    for x, z in ((-1.48, -1.35), (1.48, -1.35), (1.48, -.65), (-1.48, 1.2), (-.78, 1.2), (-.78, -.65)): b.q((x, .09, z), (.03, .09, .03), f, m, (.5, b.z())) if L < 2 else None
    b.q((0, .47, -1.39), (1.55, .23, .025), f, m, (0, b.z())); b.q((-1.52, .47, -.05), (.025, .23, 1.33), f, m, (1, b.z()))
    for x in (-.02, .77) if L < 2 else (.38,): polster(b, (x + (.01 if L < 2 else 0), .31, -.98), (.385 if L < 2 else .78, .085, .39), st); polster(b, (x, .53, -1.30), (.37 if L < 2 else .76, .17, .07), st, M=dx(-.16))
    for z in (-.98, -.19, .60 + .1): polster(b, (-1.11, .31, z), (.39, .085, .385), st); polster(b, (-1.44, .53, z), (.07, .17, .36), st, M=dz(-.16))
    if L < 2: polster(b, (1.05, .52, -1.16), (.20, .19, .06), Mo.wtuch, .045, dy(-.2) @ dx(-.35), (0, .5)); polster(b, (-1.27, .52, .82), (.20, .19, .06), Mo.wtuch, .045, dy(1.9) @ dx(-.35), (0, .62))
    b.q((.35, .33, .25), (.52, .018, .36), f, m, (0, b.z())); [b.q((.35 + s * .44, .16, .25 + t * .28), (.022, .16, .022), f, m, (.5, b.z())) for s in (-1, 1) for t in (-1, 1)] if L < 2 else None
    if L < 2: b.saule([(.05, .348), (.052, .36), (.045, .43), (.052, .47), (.046, .47), (.040, .43), (0, .37)], 16, Mo.weiss, (.18, 0, .20)); b.saule([(.10, .348), (.155, .385), (.16, .39), (.150, .388), (.09, .355), (0, .354)], 22, Mo.weiss, (.55, 0, .30))
# ---------- Wache und Klinik
def vordK(b): # großes Vordach auf zwei Stützen: umlaufende Blende mit Lichtlinie, Paneele, Strahler
    L = b.L; w, H, D = 6., 3.6, 4.1; b.bauteil(w, 4.6, H, .4, 3.0, D, .4, 3.1); f = [.010, .008, 0][L]; b.runden, b.stufe = 1, .5; P = rundweg([[-w, 0], [-w, D], [w, D], [w, 0]], .001, 0) if 0 else [(-w, 0), (-w, D), (w, D), (w, 0)]
    umlauf(b, P, [(-.06, H - .02), (-.05, H - .03), (-.012, H - .03), (0, H - .018), (0, H + .28), (-.012, H + .292), (-.14, H + .292), (-.14, H + .20)] if L < 2 else [(-.05, H - .03), (0, H - .03), (0, H + .29), (-.14, H + .29)], Mo.lack, w=30)
    b.q((0, H + .195, D / 2 - .03), (w - .1, .004, D / 2 - .05), 0, Mo.zink); K_ = np.linspace(-w + .055, w - .055, [9, 5, 2][L]); Z_ = np.linspace(.01, D - .055, [4, 3, 2][L])
    for a, c in zip(K_[:-1], K_[1:]): [b.q(((a + c) / 2, H + .01, (d + e) / 2), ((c - a) / 2 - .004, .014, (e - d) / 2 - .004), .004 if L == 0 else 0, Mo.weiss) for d, e in zip(Z_[:-1], Z_[1:])]
    if L < 2:
        for x in np.linspace(-w + 1.1, w - 1.1, 5): [(b.dr([(.10, H - .003), (.10, H - .010), (.078, H - .012), (.072, H - .004)], [24, 12][L], Mo.edel, 'y', (x, 0, z)), b.dr([(0, H - .006), (.074, H - .006)], [16, 10][L], Mo.led, 'y', (x, 0, z))) for z in (1.2, 2.9)]
    for s in (-1, 1): x, z = s * (w - .7), D - .42; b.saule([(.085, 0), (.085, H)], [24, 14, 8][L], Mo.weiss, (x, 0, z)); b.saule([(.17, 0), (.17, .012), (.10, .016), (.092, .05), (.085, .055)], [24, 12, 8][L], Mo.weiss, (x, 0, z)) if L < 2 else None; [b.schraube((x + np.cos(a) * .135, .012, z + np.sin(a) * .135), (0, 1, 0), .010, 'mutter') for a in (.8, 2.4, 3.9, 5.5)] if L == 0 else None
    if L < 2: P2 = bogen([(w - .7, H + .24, .5), (w - .35, H + .24, .5), (w - .35, H + .24, .06), (w - .35, .3, .06)], 4, .10); b.rohr(P2[:-1], .04, Mo.zink, 10); b.stab((w - .35, .25, .06), (w - .35, H + .18, .06), .04, Mo.zink, 12)
def tuerK(b): # vierflügelige Schiebetür aus Glas mit Flur dahinter
    L = b.L; w, H = 1.7, 2.75; b.bauteil(w, 9.); f = [.004, .003, 0][L]; m = Mo.lack2
    b.q((0, H - .14, .07), (w, .14, .07), f, m); [b.q((s * (w - .03), (H - .28) / 2, .04), (.03, (H - .28) / 2, .04), f, m) for s in (-1, 1)]; b.q((0, .008, .07), (w, .008, .07), 0, Mo.edel)
    for i, (x, z) in enumerate(((-1.23, .03), (-.41, .055), (.41, .055), (1.23, .03))): # Flügel
        h = .41; b.bild((x, (H - .28) / 2, z), h - .02, (H - .28) / 2 - .03, Mo.scheibe, (.52 + i * .12, 0, .52 + (i + 1) * .12, 1.)); [b.q((x + s * (h - .016), (H - .28) / 2, z), (.016, (H - .28) / 2 - .01, .014), f, m) for s in (-1, 1)] if L < 2 else None; [b.q((x, y, z), (h, k, .014), f, m) for y, k in ((.05, .04), (H - .30, .02))]
    if L < 2: b.q((0, H - .10, .143), (.07, .022, .012), .005, Mo.schwarz); [b.dr([(.05, 0), (.05, .001), (0, .001)], 16, Mo.weiss, 'z', (x, 1.45, .058)) for x in (-.41, .41)]; b.q((w + .16, 1.15, .01), (.05, .09, .010), .005, Mo.edel); b.dr([(.026, 0), (.026, .008), (.0, .010)], 16, Mo.chrom, 'z', (w + .16, 1.13, .02)); b.dr([(.10, 0), (.10, .06), (.06, .10), (0, .112)], 20, Mo.schwarz, 'y', (1.1, H - .30, .12), M=dx(np.pi))
def laterneB(b): # Kugellaterne auf Wandarm
    L = b.L; b.bauteil(.2, 9.); m = Mo.lack2; b.q((0, 0, .012), (.055, .16, .012), .005 if L == 0 else 0, m); P = bogen([(0, -.10, .02), (0, -.10, .34), (0, .08, .34)], [5, 3, 1][L], .12); b.rohr(P, .018, m, 10); b.zug(zy([(.02, .10), (.24, -.08)], 0), recht(.006, .012), m, hoch=(1, 0, 0)) if L < 2 else None
    b.saule([(.03, .06), (.085, .09), (.095, .11), (.085, .125)], [20, 10, 6][L], m, (0, 0, .34)); b.kugel((0, .30, .34), .20, Mo.blaulicht, 24, 14); b.saule([(.07, .492), (.05, .515), (.02, .53), (.012, .56), (.0, .565)], [16, 8, 6][L], m, (0, 0, .34))
# ---------- Tankstelle
def pistole(b, x, y, z, s, m): # Zapfpistole in der Halterung; s = Seite (Blick ±z)
    L = b.L; R_ = dy(0 if s > 0 else np.pi); T = lambda *p: tuple(R_ @ np.array(p, float) + (x, y, z)); f = .006 if L == 0 else 0
    b.rohr([T(0, -.17, .035), T(0, -.04, .045), T(0, .03, .065)], .0105, Mo.edel, 10); b.q(T(0, .055, .085), (.020, .034, .030), f, m, None, R_ @ dx(.35)); b.rohr([T(0, .085, .095), T(0, .125, .080), T(0, .145, .045)], .017, m, 10) if L == 0 else b.q(T(0, .11, .08), (.017, .035, .02), 0, m)
    if L == 0: b.rohr([T(0, .045, .118), T(0, .085, .140), T(0, .135, .118), T(0, .150, .070)], .0055, Mo.schwarz, 6); b.q(T(0, .095, .112), (.006, .030, .004), .001, Mo.schwarz, None, R_ @ dx(.3))
    b.saule([(.028, -.03), (.034, -.02), (.034, .0), (.026, .008)], 14, Mo.schwarz, T(0, 0, .055)) if L == 0 else None
def zapf(b): # Zapfsäule mit sechs Schläuchen, beidseitig; eigener Entwurf
    L = b.L; b.bauteil(.5, 9., wand=False); b.boden = True; f = [.016, .012, 0][L]; k, r2 = Mo.lack, Mo.lack2; b.q((0, .05, 0), (.50, .05, .25), .008 if L == 0 else 0, Mo.schwarz); b.q((0, .52, 0), (.49, .42, .225), f, k)
    for s in (-1, 1):
        if L < 2: b.q((-.10, .52, s * .226), (.36, .37, .004), .003, k); b.q((.375, .52, s * .226), (.085, .37, .004), .003, k); b.q((-.42, .52, s * .232), (.008, .05, .004), .002, Mo.edel); [b.q((.375, .30 + i * .022, s * .231), (.06, .005, .002), 0, Mo.schwarz) for i in range(8)] if L == 0 else None
    b.q((0, .955, 0), (.505, .016, .245), .006 if L == 0 else 0, Mo.edel); b.q((0, 1.115, 0), (.47, .145, .155), .008 if L == 0 else 0, Mo.schwarz); [b.q((s * .485, 1.42, 0), (.022, .48, .225), f, r2) for s in (-1, 1)]; b.q((0, 1.515, 0), (.465, .255, .215), f, k); b.q((0, 1.82, 0), (.51, .035, .24), f, r2)
    for s in (-1, 1):
        M = dy(0 if s > 0 else np.pi); b.bild((-.06 * s, 1.565, s * .2165), .34, .165, Mo.anzeige, (0, 0, .5, 1.), M)
        if L < 2:
            [b.q((-.06 * s + a, 1.565 + c, s * .219), d, .003 if L == 0 else 0, Mo.schwarz) for a, c, d in ((0, .175, (.36, .012, .006)), (0, -.175, (.36, .012, .006)), (-.352, 0, (.012, .165, .006)), (.352, 0, (.012, .165, .006)))]; b.q((s * .37, 1.50, s * .222), (.062, .115, .009), .004, Mo.schwarz); b.q((s * .37, 1.572, s * .2325), (.045, .026, .002), 0, Mo.edel); [b.q((s * .37 + (i % 3 - 1) * .030, 1.512 - (i // 3) * .024, s * .2325), (.011, .0085, .003), .002, Mo.edel) for i in range(12)] if L == 0 else None; b.q((s * .37, 1.405, s * .232), (.040, .005, .004), .001, Mo.edel)
        for i, (x, m) in enumerate(((-.27, Mo.gruen), (0, Mo.rot), (.27, Mo.schwarz))):
            if L == 2: b.q((x, 1.10, s * .19), (.02, .10, .03), 0, m); continue
            pistole(b, x, 1.10, s * .155, s, m); b.q((x, 1.225, s * .158), (.10, .018, .004), .002, m); q = .5 if L == 0 else 1
            P = spline(np.array([(x, 1.245, s * .20), (x + .035, 1.18, s * .285), (x + .055, .86, s * .315), (x + .085, .42, s * .325), (x + .120, .28, s * .320), (x + .155, .42, s * .315), (x + .150, .74, s * .290), (x + .120, .93, s * .235)]), [22, 9][L]); b.rohr(P, .0125, Mo.gummi, 8)
        b.q((0, 2.05, s * .035), (.50, .20, .035), f, r2); b.bild((0, 2.05, s * .0712), .46, .115, Mo.schild, (0, 0, 1, 1), M)
def inselZ(b): # Betoninsel mit Anfahrbügeln, 3,2 x 1,1 m
    L = b.L; b.bauteil(1.6, .8, wand=False); b.boden = True; n = [10, 5, 2][L]; w, d = 1.6, .55; R_ = lambda e: np.array([(s * (w - d) + s * np.sin(a) * (d - e), t * np.cos(a) * (d - e)) for s, t, A in ((1, 1, np.linspace(0, np.pi, 2 * n + 1)), (-1, 1, np.linspace(np.pi, 0, 2 * n + 1))) for a in A])
    b.loft(np.array([[(x, y, z) for x, z in R_(e)] for y, e in (((0, 0), (.115, .004), (.128, .012), (.135, .03)) if L < 2 else ((0, 0), (.135, .01)))]), Mo.beton, w=30)
    if L == 0: b.loft(np.array([[(x, y, z) for x, z in R_(e)] for y, e in ((.03, -.0015), (.10, -.0015))]), Mo.gelb, kappen=False)
    for s in (-1, 1): x = s * 1.32; P = bogen([(x, .13, -.36), (x, .92, -.36), (x, .92, .36), (x, .13, .36)], [6, 3, 1][L], .16); b.rohr(P, .038, Mo.gelb, 14); [b.saule([(.075, .135), (.075, .147), (.045, .152)], 16, Mo.gelb, (x, 0, z)) for z in (-.36, .36)] if L < 2 else None; [b.saule([(.0392, y), (.0392, y + .12)], 14, Mo.schwarz, (x, 0, z)) for z in (-.36, .36) for y in (.25, .52)] if L < 2 else None
def dachZ(b): # Tankdach 19,1 x 11,3 m auf vier Stützen; Ursprung am Boden
    L = b.L; b.runden, b.stufe = 1, .7; w, d, y0, y1 = 9.55, 5.65, 4.9, 5.75; b.bauteil(w, 99., wand=False); b.boden = True; n = [6, 3, 1][L]; r = .5; O = rundweg([[-w, d], [w, d], [w, -d], [-w, -d]], r, n) if L < 2 else np.array([[-w, d], [w, d], [w, -d], [-w, -d]], float)
    umlauf(b, O, [(-.10, y0 + .06), (-.09, y0 + .01), (-.015, y0), (0, y0 + .015), (0, y1 - .015), (-.015, y1), (-.18, y1), (-.18, y1 - .12)] if L < 2 else [(-.1, y0), (0, y0), (0, y1), (-.2, y1)], Mo.lack, zu=True, w=30); umlauf(b, O, [(.0, y0 + .26), (.022, y0 + .27), (.022, y0 + .47), (.0, y0 + .48)], Mo.lack2, zu=True, w=30)
    b.q((0, y1 - .14, 0), (w - .15, .02, d - .15), 0, Mo.zink); X_ = np.linspace(-w + .1, w - .1, [15, 8, 2][L]); Z_ = np.linspace(-d + .1, d - .1, [9, 5, 2][L])
    if L == 2: b.q((0, y0 + .055, 0), (w - .1, .012, d - .1), 0, Mo.weiss)
    else:
        for i, (a, c) in enumerate(zip(X_[:-1], X_[1:])):
            for j, (e, g) in enumerate(zip(Z_[:-1], Z_[1:])): b.q(((a + c) / 2, y0 + .055, (e + g) / 2), ((c - a) / 2 - .004, .012, (g - e) / 2 - .004), 0, Mo.weiss)
    for x in (-6.6, -2.2, 2.2, 6.6):
        for z in (-3.6, 0, 3.6): b.bild((x, y0 + .036, z), .42, .42, Mo.led, (0, 0, 1, 1), dx(np.pi / 2)); umlauf(b, [(x - .42, z + .42), (x + .42, z + .42), (x + .42, z - .42), (x - .42, z - .42)], [(0, y0 + .044), (0, y0 + .022), (.05, y0 + .020), (.055, y0 + .044)], Mo.alu, zu=True) if L < 2 else None
    for s in (-1, 1):
        for t in (-1, 1):
            x, z = s * 6.5, t * 2.4; b.q((x, y0 / 2 + .02, z), (.17, y0 / 2 + .02, .17), [.02, .014, 0][L], Mo.lack); b.q((x, .28, z), (.178, .28, .178), [.02, .014, 0][L], Mo.lack2)
            if L < 2: b.q((x, y0 + .02, z), (.24, .03, .24), .006, Mo.lack); b.q((x, 1.95, z + .172), (.10, .15, .003), .002, Mo.weiss); b.q((x, 2.02, z + .1755), (.075, .012, .001), 0, Mo.rot); [b.q((x, 1.95 - i * .035, z + .1755), (.07 - .012 * (i % 2), .005, .001), 0, Mo.schwarz) for i in range(4)] if L == 0 else None
    for s in (-1, 1): b.bild((s * 5.4, y0 + .37, s * (d + .024)), 1.5, .365, Mo.schild, (0, 0, 1, 1), dy(0 if s > 0 else np.pi)); b.q((s * 5.4, y0 + .37, s * (d + .011)), (1.54, .40, .012), .01 if L == 0 else 0, Mo.lack2)
def preisZ(b): # Preismast: Scheibe mit Markenfeld und vier Preiszeilen
    L = b.L; b.bauteil(1., 9., wand=False); b.boden = True; f = [.05, .04, 0][L]; b.q((0, .12, 0), (1.05, .12, .32), .02 if L == 0 else 0, Mo.beton); [b.q((s * .78, .55, 0), (.09, .45, .09), .012 if L == 0 else 0, Mo.lack) for s in (-1, 1)]; b.q((0, 3.55, 0), (.98, 2.65, .15), f, Mo.lack2); b.q((0, 2.55, 0), (.90, 1.45, .158), .03 if L == 0 else 0, Mo.lack)
    for s in (-1, 1):
        M = dy(0 if s > 0 else np.pi); b.bild((0, 5.35, s * .1512), .86, .215, Mo.schild, (0, 0, 1, 1), M)
        for i in range(4): y = 3.62 - i * .72; b.q((s * .02, y, s * .158), (.80, .29, .008), .01 if L == 0 else 0, Mo.schwarz); b.bild((s * .22, y, s * .1668), .52, .24, Mo.anzeige, (.5 + i * .125, 0, .5 + (i + 1) * .125, 1), M); b.q((-s * .52, y, s * .167), (.17, .16, .004), .01 if L == 0 else 0, (Mo.gruen, Mo.rot, Mo.gelb, Mo.inselblau)[i])
# ---------- Brunnen und Pavillon
def quader_(b, r, n, m, prof, fuge=.004, k=3, w=30): # ringförmige Steinreihe: n Blöcke mit Fuge, Profil (r, y) geschlossen
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n + fuge / r, 2 * np.pi * (i + 1) / n - fuge / r; b.loft(np.array([[(np.sin(a) * q, y, np.cos(a) * q) for q, y in prof] for a in np.linspace(a0, a1, k + 1)]), m, w=w)
def basaltsaeulen(b, R0, hoehe, d=.44, m=Mo.fels, nass=1.): # Bündel sechseckiger Basaltsäulen mit Querklüften
    L = b.L; R_ = np.random.default_rng(5); n = int(R0 / d) + 2; P = [(d * (i + .5 * (j % 2)), d * .866 * j) for i in range(-n, n + 1) for j in range(-n, n + 1)]; P = [p for p in P if np.hypot(*p) < R0 * (1 + .10 * np.sin(np.arctan2(*p) * 3 + 1))]
    for x, z in P:
        r = np.hypot(x, z); H = hoehe(r) * R_.uniform(.80, 1.12); w0 = R_.uniform(-.08, .08); rad = d / np.sqrt(3) * .985; ec = [(np.sin(w0 + k * np.pi / 3 + R_.uniform(-.07, .07)) * rad * R_.uniform(.93, 1.03), np.cos(w0 + k * np.pi / 3) * rad * R_.uniform(.93, 1.03)) for k in range(6)]; ne = R_.uniform(-.10, .10, 2); ys = [-.3]
        while ys[-1] < H - .35 and L < 2: ys.append(ys[-1] + R_.uniform(.35, 1.15))
        ys = [y for y in ys if y < H - .2] + [H]; nb = r > R0 - d * 1.6 or True
        for y0, y1 in zip(ys[:-1], ys[1:]):
            o = R_.uniform(-.012, .012, 2) if L < 2 else (0, 0); e = R_.uniform(.975, 1.012) if L < 2 else 1; Q = lambda y, q, ob: [(x + o[0] + u * e * q, y + ((ne[0] * u + ne[1] * v) if ob else 0), z + o[1] + v * e * q) for u, v in ec]; top = y1 == H
            S = [Q(y0 + .008, .97, 0), Q(y0 + .03, 1, 0), Q(y1 - .035, 1, top), Q(y1 - .004, .955, top)] if L == 0 else [Q(y0, 1, 0), Q(y1, .98 if L else 1, top)]; b.loft(np.array(S), m, w=24, g=(nass, float(R_.uniform(0, 1))))
def sonne_(b, y, r, m=Mo.messing): # Sonne aus Messing: Ring, Scheibe, Strahlen
    L = b.L; w = np.linspace(0, 2 * np.pi, [49, 25, 13][L]); b.rohr(np.stack([np.cos(w) * r, y + np.sin(w) * r, 0 * w], 1), r * .055, m, [12, 8, 4][L], kappen=False); b.dr([(0, .10 * r), (r * .30, .085 * r), (r * .40, .03 * r), (r * .40, -.03 * r), (r * .30, -.085 * r), (0, -.10 * r)][::-1], [32, 16, 8][L], m, 'z', (0, y, 0))
    for i in range(12): a = i * np.pi / 6; c, s_ = np.cos(a), np.sin(a); l = r * (1.34 if i % 2 else 1.55); b.zug(np.array([(c * r * .40, y + s_ * r * .40, 0), (c * r * .95, y + s_ * r * .95, 0), (c * l, y + s_ * l, 0)]), recht(r * .035, r * .022), m, hoch=(0, 0, 1), skala=np.array([1.3, 1., .15]))
def brunnenP(b): # Platzbrunnen: Becken aus Kalkstein, in der Mitte ein Bündel Basaltsäulen mit der Sonne aus dem Stadtwappen
    L = b.L; b.runden, b.stufe = 1, .4; b.bauteil(7.6, 99., wand=False); b.boden = True; n = [28, 28, 14][L]; h = Mo.haust
    quader_(b, 7.4, n, h, [(6.80, .0), (7.62, .0), (7.62, .10), (7.58, .13), (7.42, .16), (7.36, .22), (7.34, .50), (7.37, .55), (7.46, .59), (7.50, .63), (7.50, .71), (7.47, .75), (6.86, .76), (6.80, .73), (6.78, .66)] if L == 0 else [(6.8, 0), (7.6, 0), (7.6, .12), (7.38, .2), (7.36, .52), (7.5, .62), (7.5, .75), (6.8, .75)] if L == 1 else [(6.8, 0), (7.5, 0), (7.5, .75), (6.8, .75)], k=[4, 2, 2][L]); b.dr([(6.82, .02), (6.82, .72)][::-1], [56, 28, 14][L], Mo.mosaik)
    basaltsaeulen(b, 2.55, lambda r: .55 + 5.4 * np.exp(-(r / 1.05) ** 2) + 1.2 * np.exp(-(r / 2.1) ** 2)); b.stab((0, 4.6, 0), (0, 8.05, 0), .05, Mo.messing, 12); sonne_(b, 8.75, .70)
    if L < 2: # Speier am Beckenrand und Einstiege
        for i in range(14): a = (i + .5) * 2 * np.pi / 14; s, c = np.sin(a), np.cos(a); b.rohr([(s * 6.86, .60, c * 6.86), (s * 6.70, .62, c * 6.70), (s * 6.58, .78, c * 6.58)], .022, Mo.messing, 8); b.dr([(.045, 0), (.045, .012), (.024, .018)], 14, Mo.messing, 'z', (s * 6.795, .60, c * 6.795), M=dy(a + np.pi))
def brunnenK(b): # flacher Parkbrunnen mit breitem Sitzrand und Düsenkranz
    L = b.L; b.runden, b.stufe = 1, .4; b.bauteil(8.5, 99., wand=False); b.boden = True; n = [32, 32, 16][L]
    quader_(b, 8.2, n, Mo.haust, [(7.78, .0), (8.44, .0), (8.44, .30), (8.50, .335), (8.52, .37), (8.52, .41), (8.49, .44), (7.80, .45), (7.76, .43), (7.76, .36)] if L < 2 else [(7.8, 0), (8.5, 0), (8.5, .44), (7.8, .44)], k=[4, 2, 1][L]); b.dr([(7.79, .0), (7.79, .42)][::-1], [64, 32, 16][L], Mo.mosaik)
    for i in range([12, 12, 0][L]): a = i * np.pi / 6; b.saule([(.07, .10), (.07, .26), (.05, .28), (.03, .40), (.026, .40), (.02, .30)], 12, Mo.messing, (np.sin(a) * 3.6, 0, np.cos(a) * 3.6))
    b.saule([(.85, .0), (.85, .30), (.80, .36), (.62, .40), (.22, .46), (.20, .62), (.14, .66), (.13, .52)], [28, 14, 8][L], Mo.haust); b.saule([(.06, .5), (.06, .78), (.04, .80), (.03, .78)], 12, Mo.messing)
def pavillonP(b): # Musikpavillon: Achteck mit Gusssäulen, Bogenzwickeln, Geländer und geschweiftem Blechdach
    L = b.L; b.runden, b.stufe = 1, .5; b.bauteil(4.6, 99., wand=False); b.boden = True; f = [.010, .008, 0][L]; e = Mo.lack2; a8 = np.pi / 8; C = 3.62; YB = .42; K_ = [np.array([np.sin(a8 + i * np.pi / 4), np.cos(a8 + i * np.pi / 4)]) for i in range(8)]
    for r, y in ((4.75, .14), (4.42, .28), (4.09, YB)): umlauf(b, ring_(r, 8, a8), [(-.02, y - .16), (-.02, y - .035), (0, y - .03), (0, y - .006), (-.006, y), (-.45, y)] if L < 2 else [(0, y - .15), (0, y), (-.45, y)], Mo.haust, zu=True, w=24)
    S8 = ring_(3.72, 8, a8); n = [44, 16, 1][L]; Z_ = np.linspace(-3.44, 3.44, n + 1) # Dielenboden, auf das Achteck zugeschnitten
    for z0, z1 in zip(Z_[:-1], Z_[1:]): z = max(abs(z0), abs(z1)); x = min(3.44, 3.72 * np.cos(a8) * np.sqrt(2) - z) if n > 1 else 3.0; b.q((0, YB - .004, (z0 + z1) / 2), (x, .012, (z1 - z0) / 2 - .002), .003 if L == 0 else 0, Mo.holz, (0, b.z()))
    H = 3.35
    for i, k in enumerate(K_):
        x, z = k * C; b.saule([(.13, YB), (.13, YB + .05), (.105, YB + .08), (.095, YB + .30), (.105, YB + .33), (.105, YB + .36), (.075, YB + .40), (.060, YB + .55), (.050, YB + 1.4), (.047, H - .62), (.062, H - .60), (.066, H - .57), (.055, H - .54), (.055, H - .40), (.075, H - .34), (.085, H - .28), (.095, H - .26), (.095, H - .20)] if L < 2 else [(.09, YB), (.05, YB + .5), (.05, H - .2)], [18, 10, 6][L], e, (x, 0, z))
        t = K_[(i + 1) % 8] * C - k * C; l = np.linalg.norm(t); t = t / l; m = (k + K_[(i + 1) % 8]) * C / 2; wi = np.arctan2(-t[1], t[0]); M = dy(wi); T = lambda u, y, d=0.: (k[0] * C + t[0] * u, y, k[1] * C + t[1] * u)
        b.q((m[0], H - .12, m[1]), (l / 2, .08, .045), f, e, None, M); b.q((m[0], H - .64, m[1]), (l / 2 - .05, .014, .014), 0, e, None, M)
        if L < 2: # Fries aus Ringen und Stäben, Bogenzwickel
            for q in range([11, 6][L]): u = .24 + (l - .48) * (q + .5) / [11, 6][L]; b.stab(T(u, H - .63), T(u, H - .20), .007, e, 6); wr = np.linspace(0, 2 * np.pi, [17, 9][L]); uu = u + (l - .48) / [11, 6][L] / 2; b.rohr(np.array([T(uu + np.cos(o) * .085, H - .415 + np.sin(o) * .085) for o in wr]), .006, e, 5, kappen=False) if q < [10, 5][L] else None
            for s_, u0 in ((1, .05), (-1, l - .05)): w = np.linspace(0, np.pi / 2, [9, 4][L]); b.zug(np.array([T(u0 + s_ * .62 * (1 - np.cos(o)), H - 1.27 + .62 * np.sin(o)) for o in w]), recht(.016, .010), e); w = np.linspace(0, 2 * np.pi, [15, 8][L]); b.rohr(np.array([T(u0 + s_ * (.155 + np.cos(o) * .10), H - .78 + np.sin(o) * .10) for o in w]), .007, e, 5, kappen=False)
        if i != 7: gelaender(b, np.array([k * C + t * .07, k * C + t * (l - .07)]), YB, .95, e, .115, hand=(.026, .012), r=.007, pf=(0, 1), kn=False)
    # Dach: geschweifte Flächen mit Stehfalzen, Holzuntersicht, Laterne
    DP = [(4.62, H + .02), (4.60, H + .10), (4.0, H + .30), (3.2, H + .62), (2.4, H + 1.05), (1.7, H + 1.58), (1.15, H + 2.15), (.82, H + 2.62)] if L < 2 else [(4.6, H + .06), (2.4, H + 1.05), (.82, H + 2.62)]; S = np.array([[(k[0] * r, y, k[1] * r) for k in K_] for r, y in DP]); b.loft(S, e, kappen=False, w=20); b.loft(np.array([[(k[0] * r, y, k[1] * r) for k in K_[::-1]] for r, y in ((4.60, H + .02), (3.75, H - .02), (2.3, H + .55), (.3, H + 1.2))]), Mo.holzlack, kappen=False, w=20)
    if L < 2:
        for i in range(8):
            b.rohr(np.array([(K_[i][0] * r, y + .015, K_[i][1] * r) for r, y in DP]), .028, e, 8)
            if L == 0: [b.zug(np.array([(*(lambda p: (p[0], y + .012, p[1]))((K_[i] * (1 - q) + K_[(i + 1) % 8] * q) * r),) for r, y in DP]), recht(.006, .016), e, hoch=(0, 1, 0)) for q in (.25, .5, .75)]
        G8 = ring_(4.62, 8, a8); umlauf(b, G8, [(.0, H + .02), (.0, H - .10), (.012, H - .10), (.012, H + .03), (.09, H + .03), (.11, H + .07), (.11, H + .11), (.10, H + .11), (.09, H + .05), (.0, H + .05)], e, zu=True, w=24)
        for i in range(8): # Zackenblende
            p, q = G8[i], G8[(i + 1) % 8]; l = np.linalg.norm(q - p); t = (q - p) / l; w = np.arctan2(-t[1], t[0]); nz = round(l / .22)
            for j in range(nz): c = p + t * l * (j + .5) / nz; g = l / nz / 2; b.platte([(-g * .96, 0), (-g * .96, -.05), (-g * .5, -.10), (0, -.135), (g * .5, -.10), (g * .96, -.05), (g * .96, 0)][::1], .008, e, (c[0], H - .09, c[1]), M=dy(w), r=0)
    yl = H + 2.62; b.loft(np.array([[(k[0] * r, y, k[1] * r) for k in K_] for r, y in ((.84, yl - .02), (.90, yl + .04), (.70, yl + .08), (.70, yl + .10))]), e, kappen=False, w=20); [b.saule([(.028, yl + .08), (.028, yl + .62)], [8, 5, 4][L], e, (k[0] * .64, 0, k[1] * .64)) for k in K_]; b.loft(np.array([[(k[0] * r, y, k[1] * r) for k in K_] for r, y in ((.80, yl + .60), (.84, yl + .66), (.55, yl + .84), (.26, yl + 1.12), (.07, yl + 1.55), (.03, yl + 2.0))]), e, w=20); b.kugel((0, yl + 1.72, 0), .10, Mo.messing, 14, 8)
    b.stab((0, H + .15, 0), (0, H + 1.1, 0), .012, e, 6) if L < 2 else None; b.saule([(.02, H + .22), (.16, H + .16), (.34, H - .02), (.36, H - .06), (.34, H - .06), (.02, H + .10)], [24, 12, 8][L], e); b.kugel((0, H - .04, 0), .12, Mo.milch, 14, 8)
