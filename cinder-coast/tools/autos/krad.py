# Libelle 600: eigener Entwurf eines unverkleideten Motorrads. Maße in mm (x links, y oben, z vorn, Boden y = 0); Ausgabe in Metern.
# Gruppen: rumpf (Rahmen, Motor, Tank, Sitz), vorn (lenkt: Gabelbrücken, Standrohre, Lenker, Lampe), unten (federt: Gleitrohre, Kotflügel, Sättel), schwinge (Arm, Kette, Federbein), Räder kradv und kradh
from fest import *
from form import *
from schrift import text
import netz
GUSS, SCHWARZ, GOLD, TITAN, KETTE, LAMELLE, KSCHIRM, NARBE = 43, 44, 45, 46, 47, 48, 49, 50 # weitere Stoffe, siehe carMaterial.js
RAKE = np.radians(24.5); A = np.array([0, np.cos(RAKE), -np.sin(RAKE)]); NV = np.array([0, np.sin(RAKE), np.cos(RAKE)]); VA = np.array([0, 310, 730.]); HA = np.array([0, 310, -690.]); S0 = VA - NV * 32; SP = np.array([0, 430, -185.])
def sa(t, x=0, n=0): return S0 + A * t + NV * n + np.array([x, 0, 0.]) # Punkt an der Lenkachse
def ga(t, x=0, n=0): return VA + A * t + NV * n + np.array([x, 0, 0.]) # Punkt am Gabelholm
def lenk(M, t=0): return lege(M, A, sa(t), NV) # Körper aus der Ebene der Gabelbrücke: x rechts, y nach vorn, z die Achse hinauf
CS = m3.CrossSection; JR = m3.JoinType.Round
def cs(P): return CS([ccw(P).astype(float)])
def kr(r, c=(0, 0), n=40): return CS([(kreis(r, n) + np.asarray(c, float))])
def weich(c, a, b=None, q=36): b = a if b is None else b; return c.offset(-a, JR, 2, q).offset(a + b, JR, 2, q).offset(-b, JR, 2, q) # Ecken außen mit a, innen mit b runden
def umr(c, tol=.05): return ccw(max((np.asarray(p, float) for p in c.simplify(tol).to_polygons()), key=lambda p: abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))))
def scheibe(c, a, b, f=1.0, ach='z', m=-1): # ebenes Teil aus einem Querschnitt mit Löchern: Außenrand gefast, Löcher gefast
    L = [np.asarray(p, float) for p in c.to_polygons()]; fl_ = [np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) for p in L]; f2 = f if np.isscalar(f) else f[0]; q = summe(*[platte(p, a, b, f, ach, m) for p, w in zip(L, fl_) if w > 0]); lo = [p[::-1] for p, w in zip(L, fl_) if w < 0]
    if not lo: return q
    def loch(p): e = .5; return stapel([(a - e, versatz(p, -(f2 + e))), (a + f2, p), (b - f2, p), (b + e, versatz(p, -(f2 + e)))], ach, m)
    return ohne(q, *[loch(p) for p in lo])
def bolz(orte, n, r=5, art=sechskant, m=Mt.brake, dreh_=True, hoch=None): # Schrauben mit Richtung n an vielen Orten
    out = []
    for i, p in enumerate(orte): out.append(fest(lege(um(art(r, m=m), 'z', (i * 37) % 60 if dreh_ else 0), n, p, hoch), m))
    return out
def flach(P): return np.asarray(P, float)
# ---------------- Schrift: Buchstaben als Netz auf eine Ebene ---------------------------------------------------------------------
def wort(t, h, c, n, hoch=(0, 1, 0), dick=.8, m=Mt.brake, art='breit'): V, T = text(t, h * .001, art, dick * .001); V[:, 0] -= V[:, 0].max() / 2; V[:, 1] -= h * .0005; B = W.richt(n, hoch); I = T.ravel(); P = (V @ B.T + np.asarray(c, float) * .001)[I]; g = norm(np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])); return Netz(P, np.repeat(g, 3, 0), np.arange(len(P)).reshape(-1, 3), m)
# ---------------- Räder ----------------------------------------------------------------------------------------------------------
def reifenprofil(hb, rm=310, rf=219): # runder Motorradreifen: halbe Breite hb, Halbmesser rm, Felge rf
    w = np.linspace(0, 1, 15); P = [(rm - (hb * .92) * (1 - np.sqrt(np.maximum(1 - (t * .985) ** 2.15, 0))) * .72, hb * t) for t in w]; r0, x0 = P[-1]; return P, r0, x0
def reifen_krad(hb, lod, rillen):
    n = {0: 96, 1: 36, 2: 20}[lod]; P, r0, x0 = reifenprofil(hb); P = P if lod == 0 else P[::3] if lod == 1 else P[::7]; S = [(r0 - 9, x0 * .995), (r0 - 26, x0 * .965), (238, x0 * .90), (226, x0 * .84), (219, x0 * .80), (214, x0 * .78)] if lod == 0 else [(238, x0 * .90), (214, x0 * .78)]
    L = [(r, x) for r, x in P] + S; L = [(r, -x) for r, x in L[::-1]] + L[1:]; q = aussen(netz.dreh([(r * .001, x * .001) for r, x in L][::-1], n, Mt.flanke, 'x', hart=.2)); C = q.mitte(); q.m[np.hypot(C[:, 1], C[:, 2]) > (r0 - 6) * .001] = Mt.lauf
    return [q] if lod else [netz.einfach(_rille(q, rillen, r0), 1, .0006, .02, zelle=9)]
def aussen(q): # Drehkörper um x: Normalen vom Rad weg nach außen richten
    r = q.V * [0, 1, 1]
    if np.einsum('ij,ij->i', q.N, r).sum() < 0: q.N = -q.N
    return richtig(q)
def _rille(q, rillen, r0): # Dreiecke der Lauffläche verfeinern, dann entlang der Rillenränder schneiden und versenken
    C = q.mitte(); k = q.m == Mt.lauf; a, b = Netz(q.V, q.N, q.T[k], q.m[k]), Netz(q.V, q.N, q.T[~k], q.m[~k]); a = teile4(teile4(a)); f = lambda V: rillen(np.arctan2(V[:, 2], V[:, 1]), V[:, 0] * 1000) * .001; d = f(a.V); d = a.linien(d, (0,)); sel = a.zwischen(d, -9, 0); a.senke(sel, .0045, Mt.dark, Mt.dark, .25); return eins([a, b])
def teile4(q): # jedes Dreieck in vier teilen, Normalen mitteln (für Drehkörper: Punkte bleiben auf der Sehne, das genügt)
    T = q.T; E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = len(q.V); key, inv = np.unique(E.min(1) * n + E.max(1), return_inverse=True); a, b = key // n, key % n; i = q.neu((q.V[a] + q.V[b]) / 2, norm(q.N[a] + q.N[b])); e = i[inv.reshape(3, -1).T]; o = Netz(q.V, q.N, np.vstack([np.stack([T[:, 0], e[:, 0], e[:, 2]], 1), np.stack([e[:, 0], T[:, 1], e[:, 1]], 1), np.stack([e[:, 2], e[:, 1], T[:, 2]], 1), e]), np.tile(q.m, 4)); return o
def rille_v(a, x): # Muster: geschwungene Doppelpfeile, zur Schulter hin auslaufend
    n = 11; w = 2 * np.pi / n; o = []
    for s, ph in ((1, 0.0), (-1, .5)):
        u = ((a / w + ph + .5) % 1 - .5) * w * 310; y = s * x; m = 34 - 26 * (y / 40) + 20 * (y / 60) ** 2; b = 3.0 * np.clip((56 - y) / 30, .25, 1) * np.clip((y - 2) / 10, .3, 1); d = np.abs(u - m) * .8 - b; d = np.maximum(d, np.maximum(4 - y, y - 52)); m2 = m - 46; d2 = np.maximum(np.abs(u - m2) * .8 - b * .8, np.maximum(20 - y, y - 50)); o += [d, d2]
    return np.min(o, 0)
def rille_h(a, x):
    n = 10; w = 2 * np.pi / n; o = []
    for s, ph in ((1, 0.0), (-1, .5)):
        u = ((a / w + ph + .5) % 1 - .5) * w * 310; y = s * x; m = -30 + 34 * (y / 60) + 16 * (y / 80) ** 2; b = 3.6 * np.clip((84 - y) / 40, .2, 1) * np.clip((y - 4) / 14, .3, 1); d = np.maximum(np.abs(u - m) * .84 - b, np.maximum(6 - y, y - 80)); m2 = m + 62; d2 = np.maximum(np.abs(u - m2) * .84 - b * .8, np.maximum(34 - y, y - 78)); o += [d, d2]
    return np.min(o, 0)
def felge(hf, lod, m=Mt.felge2): # Felgenring mit Hump und Hörnern (Drehkörper), hf halbe Maulweite
    n = {0: 96, 1: 36, 2: 20}[lod]; P = [(214, hf + 6), (222, hf + 8), (225, hf + 5), (224, hf + 1.5), (218, hf - 1), (214, hf - 3), (210, hf - 9), (204, hf - 22), (199, hf * .35)] if lod == 0 else [(224, hf + 7), (214, hf - 3), (200, hf * .35)]; L = P + [(r, -x) for r, x in P[::-1]]; q = netz.dreh([(r * .001, x * .001) for r, x in L], n, m, 'x', hart=.35); r = q.V * [0, 1, 1]; s = np.einsum('ij,ij->i', q.N, -r); q.N = np.where((s < 0)[:, None] & (np.hypot(q.V[:, 1], q.V[:, 2]) < .2135)[:, None], q.N * [1, -1, -1], q.N); return richtig(q)
def speichen(lod, hx, rn, x0, m=Mt.felge2): # fünf Flügelpaare: schlanke, zur Felge hin gespreizte Doppelspeichen, wie Libellenflügel geneigt
    out = []; k = 9 if lod == 0 else 4
    for i in range(5):
        for s in (1, -1):
            w0 = i * 72 + s * 7; w1 = i * 72 + s * 22; R_ = []
            for t in np.linspace(0, 1, k): r = rn - 6 + (204 - rn + 6) * t; w = np.radians(w0 + (w1 - w0) * (t * t * (3 - 2 * t) * .7 + t * .3)); b = 18.5 - 10 * t + 12 * max(t - .8, 0) / .2 * .5; h = hx * (1 - .45 * t) + (5 * max(t - .85, 0) / .15); y = np.array([0, np.cos(w), np.sin(w)]) * r; e = np.array([0, -np.sin(w), np.cos(w)]); p = rund(h, b / 2 + 1.2, 4.2, 3 if lod == 0 else 1); R_.append(y + np.outer(p[:, 0], (1, 0, 0)) + np.outer(p[:, 1], e) + np.array([x0 * (1 - t), 0, 0]))
            out.append(loft(np.array(R_), m))
    return summe(*out)
def bremsscheibe(x, ra, ri, lod, d=2.6, s=1): # schwimmende Scheibe mit Wellenrand; Bohrmuster kommt aus dem Material
    if lod: return [fest(kring([(ri, x - d), (ra, x - d), (ra, x + d), (ri, x + d)], 24, 'x'), Mt.scheibe)]
    w = np.arange(200) / 200 * 2 * np.pi; a = np.stack([np.cos(w), np.sin(w)], 1); c = CS([a * (ra + 2.2 * np.cos(10 * w))[:, None]]) - CS([a * (ri + 1.8 * np.cos(10 * w))[:, None]]); q = [fest(scheibe(c, x - d, x + d, .4, 'x'), Mt.scheibe)]; k = summe(kring([(62, x - 3.5 - s * 3), (76, x - 3.5 - s * 3), (76, x + 3.5 - s * 3), (62, x + 3.5 - s * 3)], 48, 'x'), *[um(kasten((x - s * 2, (74 + ri + 3) / 2, 0), (2.6, (ri + 3 - 70) / 2, 7.2), 1, -1), 'x', i * 36) for i in range(10)]); q.append(fest(k, Mt.alu if s else GOLD)); q += [fest(um(zyl(x - 4.4, x + 4.4, 7.2, .8, 16, 'x', (0, ri - 1, 0)), 'x', i * 36), Mt.brake) for i in range(10)]; q += [fest(um(schieb(um(inbus(4.4, 4), 'y', 90), (x - s * 3 + 3.4, 69, 0)), 'x', i * 60 + 18), Mt.brake) for i in range(6)]; return q
def rad_v(lod): # Vorderrad 120er mit zwei Scheiben; Achse x, Mitte 0
    q = reifen_krad(60, lod, rille_v) + [felge(44, lod)]; n = 40 if lod == 0 else 12; q.append(fest(summe(speichen(lod, 19, 52, 0), kdreh([(28, -46), (40, -44), (44, -34), (50, -20), (50, 20), (44, 34), (40, 44), (28, 46)], n, 'x')), Mt.felge2, 40)); q.append(fest(zyl(-58, 58, 17, 1.2, 24, 'x'), Mt.alu))
    for s in (1, -1): q += bremsscheibe(s * 62, 155, 106, lod, s=s)
    if lod == 0: q += ventil(0, 200)
    return netz.eins(q)
def ventil(x, r): return [fest(schieb(um(kdreh([(5.5, -4), (5.5, 2), (3.4, 5), (2.6, 12), (2.6, 24), (3.9, 25), (3.9, 33), (3, 34)], 12), 'x', 90 + 0), (x, r, 0)), Mt.dark)]
def rad_h(lod): # Hinterrad 180er: Kettenblatt links, Scheibe rechts
    q = reifen_krad(90, lod, rille_h) + [felge(70, lod)]; n = 40 if lod == 0 else 12; q.append(fest(summe(speichen(lod, 27, 62, 0), kdreh([(30, -62), (52, -60), (58, -40), (60, -20), (60, 30), (66, 44), (72, 52), (72, 74), (40, 76)], n, 'x')), Mt.felge2, 40)); q.append(fest(zyl(-92, 100, 20, 1.2, 24, 'x'), Mt.alu)); q += bremsscheibe(-86, 112, 78, lod, s=-1) if lod else _hscheibe()
    z = 42; ra, rk = 15.875 / 2 / np.sin(np.pi / z) + 3.2, 15.875 / 2 / np.sin(np.pi / z) - 5.2
    if lod == 0:
        w = np.linspace(0, 1, 9)[:-1]; pr = np.array([rk, rk + .6, rk + 3, ra - 1, ra, ra - 1, rk + 3, rk + .6]); W_ = (np.arange(z)[:, None] + w[None]) / z * 2 * np.pi; c = CS([np.stack([np.cos(W_) * pr, np.sin(W_) * pr], -1).reshape(-1, 2)]) - kr(58, n=48)
        for i in range(6): t = (i + .5) / 6 * 2 * np.pi; k = CS([rundweg([(68, -14), (92, -20), (92, 20), (68, 14)], 6, 3)]).rotate(i * 60 + 30); c = c - k
        q.append(fest(scheibe(c, 97, 104.5, .7, 'x'), Mt.brake)); q += [fest(um(schieb(um(mutter(7, 7, 4.5), 'y', 90), (104.5, 64, 0)), 'x', i * 60), Mt.brake) for i in range(6)]; q += ventil(0, 200)
    else: q.append(fest(kring([(58, 97), (ra, 97), (ra, 104), (58, 104)], 24, 'x'), Mt.brake))
    return netz.eins(q)
def _hscheibe():
    ra, ri, x, d = 112, 72, -86, 2.6; w = np.arange(160) / 160 * 2 * np.pi; a = np.stack([np.cos(w), np.sin(w)], 1); c = CS([a * (ra + 2 * np.cos(8 * w))[:, None]]) - CS([a * (ri + 1.6 * np.cos(8 * w))[:, None]])
    for i in range(24): c = c - kr(3.6, (np.cos(i * .2618) * (86 + 7 * (i % 3)), np.sin(i * .2618) * (86 + 7 * (i % 3))), 12)
    return [fest(scheibe(c, x - d, x + d, .4, 'x'), Mt.alu), fest(summe(kring([(40, x + 1), (60, x + 1), (60, x + 9), (40, x + 9)], 40, 'x'), *[um(kasten((x + 3, 66, 0), (3, 14, 9), 1.2), 'x', i * 72) for i in range(5)]), Mt.felge2)] + [fest(um(schieb(um(inbus(5, 5), 'y', -90), (x - 2, 74, 0)), 'x', i * 72), Mt.brake) for i in range(5)]
# ---------------- Vorderbau, gefedert: Gabelbrücken, Standrohre, Lenker, Armaturen, Lampe ---------------------------------------------
LK = 105 # halber Abstand der Gabelholme
GR = [(0, 1020, 410), (52, 1020, 410), (122, 1040, 405), (196, 1050, 392), (252, 1046, 376), (384, 1036, 337)] # Lenkerbahn links
GD = norm(np.array(GR[5]) - np.array(GR[4])); G0 = np.array(GR[4], float) # Griffrichtung nach außen, Griffanfang
def griffpunkt(s, d=0): p = G0 + GD * d; return p * [s, 1, 1]
def bruecke(t, d, mitte, lod, oben): # Gabelbrücke: Klemmaugen, Steg, Schlitze, Klemmschrauben
    c = kr(39, (LK, 32)) + kr(39, (-LK, 32)) + kr(33, (0, 2)) + cs([(-LK, 10), (LK, 10), (LK, 50), (-LK, 50)] if oben else [(-LK, 4), (LK, 4), (LK, 58), (-LK, 58)]); c = weich(c - (kr(30, (0, 78)) if oben else kr(26, (0, 84))), 5, 14)
    for s in (1, -1): c = c - (cs([(s * 88, -20), (s * 92, -20), (s * 92, 12), (s * 88, 12)][::s]) if lod == 0 else CS()) - kr(26.9, (s * LK, 32), 48)
    if oben and lod == 0: c = c - weich(cs([(24, 24), (64, 16), (64, 40), (30, 44)]), 5) - weich(cs([(-24, 24), (-64, 16), (-64, 40), (-30, 44)]), 5)
    q = scheibe(c, -d / 2, d / 2, 1.6 if lod == 0 else 0); o = [fest(lenk(q, t), GUSS if not oben else Mt.alu)]
    if lod == 0:
        for s in (1, -1):
            for k in ((0,) if oben else (-11, 11)): o += bolz([lenk_p(t, s * 82, 4 if oben else -2, k)], -NV, 4.2, inbus)
    return o
def lenk_p(t, x, n, d=0): return sa(t + d, -x, n)
def gabelrohr(s, lod):
    n = 40 if lod == 0 else 12; h = lambda M: lege(M, A, ga(0, s * LK), NV); o = []
    o.append(fest(h(kdreh([(24, 326), (27, 330), (27, 420), (28, 424), (28, 545), (26.6, 552), (26.6, 742), (25.4, 744)], n)), GOLD, 40)); o.append(fest(h(kdreh([(22, 318), (28.6, 318), (29.4, 321), (29.4, 333), (27, 336)], n)), Mt.rubber))
    o.append(fest(h(summe(zyl(740, 752, 24, 1.4, n), kdreh([(17, 751), (17, 758), (15.6, 760)], 6, facette=True), zyl(757, 765, 8.5, 1, 20))), Mt.brake if s > 0 else Mt.alu)); 
    if lod == 0: o.append(fest(h(kring([(8.5, 758.4), (11, 758.4), (11, 760.6), (8.5, 760.6)], 24)), GOLD)); o += [fest(h(kring([(26.9, z), (27.35, z), (27.35, z + 1.2), (26.9, z + 1.2)], 40)), Mt.trim) for z in (344, 348)]
    return o
def hebel(s, lod): # Hebel: links Kupplung, rechts Bremse; Drehpunkt vor dem Griff, Kugel am Ende
    p0 = griffpunkt(s, 2) + np.array([0, -2, 52]); d = GD * [s, 1, 1]; f = norm(np.array([0, 0, 1.]) - d * d[2]); P = weg([p0, p0 + d * 28 - f * 2, p0 + d * 62 + f * 5, p0 + d * 100 - f * 1, p0 + d * 134 - f * 13, p0 + d * 152 - f * 15], 22 if lod == 0 else 8); w = np.interp(np.linspace(0, 1, len(P)), [0, .12, .3, .8, 1], [15, 12.5, 9.5, 8, 7]); h = np.interp(np.linspace(0, 1, len(P)), [0, .2, 1], [6.5, 5.5, 4.6]); R_ = []; t = norm(np.gradient(P, axis=0))
    for p, tt, a, b in zip(P, t, w, h): v = np.array([0, 1., 0]); v = norm(v - tt * (v @ tt)); u = np.cross(v, tt); q = rund(a, b, min(a, b) * .85, 3 if lod == 0 else 1); R_.append(p + np.outer(q[:, 0], u) + np.outer(q[:, 1], v))
    o = [fest(summe(loft(np.array(R_)), lege(kdreh([(8.6 * np.sin(x), -8.6 * np.cos(x)) for x in np.linspace(.25, np.pi - .25, 8)], 16), d, P[-1])), Mt.alu if lod == 0 else Mt.alu, 60)]
    if lod == 0: o += bolz([p0 + [0, 8, 0]], (0, 1, 0), 5.5, sechskant); o.append(fest(lege(kerben_rad(11, 9), np.cross(d, [0, 1., 0]) * 1.0, p0 + d * 30 + f * 13), Mt.trim))
    return o
def kerben_rad(r, h): return ohne(zyl(-h / 2, h / 2, r, 1, 32), *[um(zyl(-h, h, 1.3, 0, 8, c=(r + .5, 0, 0)), 'z', i * 30) for i in range(12)]) # Stellrad
def griff(s, lod):
    d = GD * [s, 1, 1]; n = 32 if lod == 0 else 10; h = lambda M: lege(M, d, griffpunkt(s), (0, 1, 0)); pr = [(24, 4), (25, 6), (25, 9), (19, 11), (16.4, 14)]
    if lod == 0:
        for i in range(16): z = 20 + i * 5.6; pr += [(16.8, z), (16.8, z + 3.4), (15.7, z + 4.1), (15.7, z + 5)]
    pr += [(16.8, 112), (17.2, 118), (16.2, 121)]; o = [fest(h(kdreh(pr, n)), Mt.rubber), fest(h(kdreh([(11, 118), (17, 122), (18.6, 126), (18.6, 144), (16.5, 148), (7, 148.6)], n)), Mt.alu)]
    if lod == 0: o += [fest(h(kring([(18.4, z), (18.9, z), (18.9, z + 1.4), (18.4, z + 1.4)], 32)), Mt.gap) for z in (131, 136)]
    return o
def armatur(s, lod): # Schalter und Gehäuse neben dem Griff
    d = GD * [s, 1, 1]; h = lambda M: lege(M, d, griffpunkt(s, -26), (0, 1, 0)); o = [] # lokal: x = hoch × d, y oben, z nach außen
    v = -s; b = scheibe(weich(cs([(-19, -26), (17, -27), (21, 4), (18, 20), (-14, 21), (-22, 2)]), 7), -26, 25, 2.2 if lod == 0 else 0); o.append(fest(h(b), NARBE))
    if lod == 0:
        o.append(fest(h(kring([(18.8, -1), (26.6, -1), (26.6, 0.6), (18.8, 0.6)], 6)), Mt.gap)) if False else None
        rs = lambda y, z, a, b_, m, tief=0: fest(h(kasten((-v * 0, y, z), (a, b_, 1), .6)), m) # Platzhalter
        hinten = norm(np.array([0, 0, -1.]) - d * -d[2]); p = griffpunkt(s, -26); q = np.cross(d, hinten); auf = lambda dz, dy, hx, hy, tief, m, r=2.5: fest(lege(scheibe(cs(rund(hx, hy, min(r, hx * .9, hy * .9), 3)), 0, tief, .7), hinten, p + d * dz + np.array([0, dy, 0]) + hinten * 19, (0, 1, 0)), m)
        if s > 0: o += [auf(-13, 11, 8, 5, 5, Mt.trim), auf(8, 11, 8, 5, 4.2, Mt.trim), auf(-2, -4, 11, 5.4, 5, Mt.trim), auf(-2, -4, 4, 6.4, 7.6, Mt.trim, 1.2), auf(-10, -17, 6, 4.4, 4, Mt.trim), auf(8, -17, 6, 4.4, 4, Mt.turn)]
        else: o += [auf(-4, 10, 10, 6.4, 5, Mt.sattel), auf(-4, 10, 3, 5, 6.6, Mt.trim, 1), auf(-10, -9, 7, 6, 4, Mt.trim), auf(8, -9, 6, 6, 4.4, Mt.trim)]
    return o
def geber(s, lod): # Hydraulikgeber mit Vorratsbehälter
    d = GD * [s, 1, 1]; p = griffpunkt(s, -20) + np.array([0, 6, 34]); h = lambda M: lege(M, d, p, (0, 1, 0)); o = [fest(h(summe(zyl(-52, 26, 12.5, 2, 24 if lod == 0 else 10), kasten((0, -4, 22), (11, 7, 14), 2), kasten((0, -6, -6), (13, 13, 9), 2.4))), Mt.trim)]; b = p + d * -26 + np.array([0, 38, 4]); o.append(fest(lege(kdreh([(15, -14), (18, -11), (18.4, 12), (20.6, 13), (20.6, 21), (19, 23)], 32 if lod == 0 else 10), (0, 1, 0), b), Mt.housing if False else Mt.trim)); o.append(fest(lege(zyl(-9, 11, 18.6, 0, 32 if lod == 0 else 10), (0, 1, 0), b), Mt.kabel if False else NARBE))
    if lod == 0: o += [fest(lege(summe(*[um(kasten((20.4, 0, 17), (1.0, 1.4, 4), .5), 'z', i * 20) for i in range(18)]), (0, 1, 0), b), Mt.trim), schlauch(bogen([b + [0, -13, 0], b + [0, -24, 0], p + d * -30 + [0, 11, 0]], 6), 4, Mt.rubber, 8)]; o += bolz([p + d * -6 + [0, 7, 6], p + d * -6 + [0, -19, 6]], (0, 0, 1), 4, inbus)
    return o
def spiegel_krad(s, lod): # Stiel und Spiegelkopf; Umriss: abgerundetes Trapez
    a = griffpunkt(s, -34) + np.array([0, 14, 4]); k = np.array([s * 372, 1186, 420.]); o = [schlauch(weg([a, a + [s * 4, 34, 6], [s * 262, 1120, 398], [s * 312, 1160, 412], k + [s * -30, -8, 6]], 18 if lod == 0 else 6), np.linspace(7.5, 5.2, 18 if lod == 0 else 6), Mt.trim, 12 if lod == 0 else 6), fest(lege(summe(zyl(-9, 10, 9.5, 1.5, 20), kdreh([(8, 8), (8, 15), (6, 17)], 6, facette=True)), (0, 1, 0), a), Mt.trim)]
    P = weich(cs([(-78, -30), (52, -40), (76, -6), (66, 34), (-46, 40), (-82, 10)]), 18); P = P if s > 0 else P.mirror((1, 0)); n = norm(np.array([-s * .13, .02, -1.])); u = umr(P, .15); L = [(16, versatz(u, 26)), (12, versatz(u, 12)), (5, versatz(u, 3)), (-3, u), (-7, versatz(u, .8))] if lod == 0 else [(14, versatz(u, 16)), (-6, u)]; M_ = stapel([(-h_, p) for h_, p in L], 'z', weich=True); o.append(fest(lege(M_, n, k, (0, 1, 0)), Mt.trim, 60)); o.append(fest(lege(platte(versatz(u, 4), 7.0, 7.9, 0, 'z'), n, k, (0, 1, 0)), Mt.mirror)); return o
def lenker(lod):
    o = []; L = [np.array(p, float) for p in GR]; P = bogen([L[5] * [-1, 1, 1]] + [p * [-1, 1, 1] for p in L[4:0:-1]] + L[1:], [40, 60, 60, 40, 40, 60, 60, 40], 7 if lod == 0 else 3); r = np.interp(np.abs(P[:, 0]), [0, 70, 170, 400], [14.3, 14.3, 11.1, 11.1]); o.append(schlauch(P, r, Mt.trim, 16 if lod == 0 else 8))
    for s in (1, -1):
        o += griff(s, lod) + hebel(s, lod) + armatur(s, lod) + geber(s, lod) + spiegel_krad(s, lod)
        # Klemmböcke auf der oberen Brücke
        c = np.array([s * 38, 1020, 410.]); u = sa(734 + 12, s * 38, 0); o.append(fest(summe(kasten(c + [0, -4, 0], (13, 17, 20), 2.4), loft(np.array([u + np.outer(p[:, 0], (1, 0, 0)) + np.outer(p[:, 1], NV) for p in [rund(13, 19, 4, 2)]] + [c + [0, -14, 0] + np.outer(p[:, 0], (1, 0, 0)) + np.outer(p[:, 1], (0, 0, 1)) for p in [rund(13, 19, 4, 2)]]))), Mt.alu)); o.append(fest(kasten(c + [0, 12.6, 0], (13, 5.6, 20), 2), Mt.alu))
        if lod == 0: o.append(fest(kasten(c + [0, 6.2, 0], (13.2, .5, 20.2), 0), Mt.gap)); o += bolz([c + [0, 18, 13], c + [0, 18, -13]], (0, 1, 0), 4.6, inbus)
    if lod == 0: # Bowdenzüge und Leitungen
        for s in (1, -1):
            p = griffpunkt(s, -46) + np.array([0, -2, 26]); o.append(schlauch(weg([p, p + [-s * 46, 4, 26], [s * 96, 1006, 470], [s * 58, 940, 492], [s * 40, 860, 486], [s * 34, 800, 470]], 26), 4.6, Mt.kabel, 8)); q = griffpunkt(s, -72) + np.array([0, 4, 32]); o.append(schlauch(weg([q, q + [-s * 40, 10, 22], [s * 120, 1012, 476], [s * 84, 930, 496], [s * 62, 850, 500], [s * 66, 800, 498]], 26), 3.4, Mt.rubber, 8))
        o.append(schlauch(weg([griffpunkt(1, -52) + [0, -24, -4], [150, 990, 420], [90, 960, 446], [44, 900, 458]], 20), 5.5, Mt.rubber, 8)); o.append(schlauch(weg([griffpunkt(-1, -52) + [0, -24, -4], [-150, 990, 420], [-90, 960, 446], [-44, 900, 458]], 20), 5.5, Mt.rubber, 8))
    return o
def vorn(lod=0):
    o = bruecke(734, 26, 0, lod, True) + bruecke(562, 34, 0, lod, False) + gabelrohr(1, lod) + gabelrohr(-1, lod) + lenker(lod)
    o.append(fest(lenk(summe(zyl(748, 760, 19, 1.5, 32), kdreh([(14, 759), (14, 766), (13, 767)], 6, facette=True)), 0), Mt.brake)); o.append(fest(lenk(zyl(580, 722, 22, 0, 24), 0), Mt.dark)) # Lenkkopfmutter, Schaft
    return netz.eins(o)
# ---------------- Vorderbau, ungefedert: Gleitrohre, Achsfäuste, Achse, Kotflügel, Bremssättel ------------------------------------------
def sattel(lod, hx=31, l=62, h=34, m=Mt.sattel): # radialer Festsattel: Länge entlang z, Scheibe in der Ebene x = 0, Kolbenseite außen
    if lod: return [fest(kasten((0, 0, 0), (hx, h, l), 7), m)]
    P = rundweg([(-l, -h + 9), (-l + 14, -h), (l - 14, -h), (l, -h + 9), (l, h - 12), (l - 20, h), (-l + 20, h), (-l, h - 12)], 8, 4); q = ohne(platte(P, -hx, hx, 3.2), kasten((0, -14, 0), (6.4, h + 4, l - 13), 1), platte(rundweg([(-26, h - 16), (26, h - 16), (22, h + 9), (-22, h + 9)], 6, 3), -13, 13, 0), *[tasche(kreis(16.5, 36) + [z, -6], s * hx, 2.2, s, .7) for z in (-26, 26) for s in (1, -1)], *[tasche(rundweg([(-8, h - 15), (8, h - 15), (6, h - 5), (-6, h - 5)], 3, 3), s * hx, 3, s, .5) for s in (1, -1)])
    o = [fest(q, m), fest(summe(*[zyl(s * (hx - 3), s * (hx - .8), 13, .6, 32, 'x', (0, -6, z)) if s > 0 else zyl(-(hx - .8), -(hx - 3), 13, .6, 32, 'x', (0, -6, z)) for z in (-26, 26) for s in (1, -1)]), Mt.alu), fest(summe(kasten((9.6, -10, 0), (2.6, h - 6, 44), .8), kasten((-9.6, -10, 0), (2.6, h - 6, 44), .8)), Mt.brake), fest(zyl(-hx + 6, hx - 6, 3, 0, 12, 'x', (0, h - 10, 0)), Mt.alu)]
    o += [fest(lege(inbus(4.6, 5), (s, 0, 0), (s * hx, h - 21, z)), Mt.brake) for z in (-46, 46) for s in (1, -1)]; return o
def bewege(L, M, c): return [q.bewegt(M, np.asarray(c) * .001) for q in L]
def kotfluegel(R0, R1, a0, a1, hb, dick, m, lod, spitz=.45, flanke=38, h=5, grat=2.5): # Schale um den Reifen: Winkel a (Grad, 0 = oben, + = nach vorn), Außenkante R1, seitlich um flanke heruntergezogen
    n, k = {0: (34, 15), 1: (12, 7), 2: (6, 5)}[lod]; R_ = []; q = np.linspace(-1, 1, k); q = np.sign(q) * np.abs(q) ** .8
    for a in np.linspace(a0, a1, n):
        t = (a - a0) / (a1 - a0); e = min(t, 1 - t); b = hb * (1 - spitz * (1 - sst(0, .2, e)) ** 1.5); f = lambda d: R1 - d - flanke * (.5 + .5 * sst(0, .25, e)) * np.abs(q) ** 3 + grat * np.maximum(1 - np.abs(q) * 3.2, 0); w = np.radians(a); y, z = np.cos(w), np.sin(w); ra, ri = f(0), f(dick); R_.append(np.vstack([np.column_stack([b * q, ra * y, ra * z]), np.column_stack([(b - dick * .7) * q, ri * y, ri * z])[::-1]]))
    return fest(loft(np.array(R_)), m, 40)
def unten(lod=0):
    o = []; n = 40 if lod == 0 else 12
    for s in (1, -1):
        h = lambda M: lege(M, A, ga(0, s * LK), NV); o.append(fest(h(zyl(48, 420, 21.5, 0, n)), Mt.chrome))
        fa = summe(h(kdreh([(20, -30), (26, -24), (28.5, -8), (28.5, 52), (26, 60), (23, 62)], n)), zyl(-24, 24, 29, 3, n, 'x', ga(0, s * LK)), h(kasten((0, 22, 6), (9, 16, 26), 2.5)))
        # Halterung für den Sattel hinter dem Holm
        fa = summe(fa, loft(np.array([lenk_e(s, t, r, w) for t, r, w in ((48, 0, 20), (62, -34, 12))])) if False else h(platte(rundweg([(20, -24), (58, -46), (128, -52), (128, -36), (72, -20), (48, 6), (20, 6)], 5, 3), -10 - 6 * 0, 10, 2, 'x')) if lod == 0 else None)
        o.append(fest(fa, GUSS))
        if lod == 0:
            o.append(fest(h(kring([(21.4, 60), (24.4, 60), (24.4, 65), (21.4, 67)], n)), Mt.rubber)); o += bolz([ga(-14, s * LK, 36), ga(22, s * LK, 36)], NV, 4.2, inbus)
        # Bremssattel hinter dem Holm: Mitte auf dem Scheibenhalbmesser 131
        c = VA + A * 92 - NV * 98 + np.array([s * 62, 0, 0]); r = norm(c - VA - [s * 62, 0, 0]); B = np.stack([np.array([1., 0, 0]), r, np.cross([1., 0, 0], r)], 1); o += bewege(sattel(lod), B, VA + r * 142 + np.array([s * 62, 0, 0]))
        if lod == 0:
            q = VA + r * 172 + np.array([s * 62, 0, 0]); o.append(schlauch(weg([q + np.array([s * 14, 0, 6]), q + [s * 22, 40, 8], ga(230, s * (LK - 2), -46), ga(330, s * (LK - 6), -44), ga(460, s * 84, -40)], 26), 4.2, Mt.rubber, 8)); o.append(fest(lege(kring([(4.4, -7), (9, -7), (9, 7), (4.4, 7)], 16), (s, 0, 0), q + np.array([s * 14, 2, 6])), Mt.alu))
            o.append(fest(lege(platte(rund(16, 26, 5, 3), 0, 5, 1, 'z'), (s, 0, 0), ga(300, s * (LK + 26), 0), A), Mt.dark)) if False else None
    o.append(fest(zyl(-134, 134, 12, 1, 24, 'x', VA), Mt.alu)); o.append(fest(summe(lege(mutter(15, 10, 10), (1, 0, 0), VA + [129, 0, 0]), lege(kdreh([(16, -2), (16, 8), (14, 10)], 24), (-1, 0, 0), VA - [129, 0, 0])), Mt.brake))
    # Kotflügel mit Haltern
    f = kotfluegel(318, 334, -62, 40, 70, 3.2, Mt.paint, lod, .5, 46, 4.5); o.append(f.bewegt(np.eye(3), VA * .001))
    if lod == 0:
        for s in (1, -1):
            P = [ga(150, s * 86, -10) + [0, 0, 0], ga(196, s * 76, 24), ga(258, s * 62, 40)]; o.append(fest(lege(platte(rundweg([(-26, -62), (24, -62), (34, 30), (60, 62), (-10, 68), (-30, 20)], 9, 4), -2.2, 2.2, .8, 'z'), (s, 0, 0), ga(232, s * 74, 6), A), NARBE)); o += bolz([ga(190, s * 78, -8), ga(190, s * 78, 18)], (s, 0, 0), 4.6, inbus); o.append(fest(lege(kring([(21.4, 178), (30, 178), (30, 210), (21.4, 210)], n), A, ga(0, s * LK)), NARBE))
    return netz.eins([q for q in o if q is not None])
# ---------------- Hinterbau: Schwinge, Kette, Federbein, Spritzschutz ----------------------------------------------------------------
def schwinge(lod=0):
    o = []; n = 32 if lod == 0 else 10
    def arm(s):
        P = bogen([[s * 104, 432, -196], [s * 116, 424, -300], [s * 128, 372, -520], [s * 128, 322, -728]], [90, 160], 9 if lod == 0 else 4); t = np.linspace(0, 1, len(P)); hh = np.interp(t, [0, .25, .6, 1], [38, 41, 33, 27]); R_ = []; T_ = norm(np.gradient(P, axis=0))
        for p, tt, h in zip(P, T_, hh): v = norm(np.array([0, 1., 0]) - tt * tt[1]); u = np.cross(v, tt); q = rund(15.5, h, 6, 3 if lod == 0 else 1); R_.append(p + np.outer(q[:, 0], u) + np.outer(q[:, 1], v))
        return loft(np.array(R_), GUSS)
    q = summe(arm(1), arm(-1), zyl(-122, 122, 40, 3, n, 'x', (0, 430, -190)), loft(np.array([np.column_stack([np.full(12, x), c[:, 1] + 418, c[:, 0] - 300]) for x in (-118, 118) for c in [rund(44, 30, 14, 2)]]))) # Arme, Lager, Quersteg
    if lod == 0:
        for s in (1, -1): # Aussparungen außen und Langloch für die Achse
            q = ohne(q, tasche(rundweg([(-330, 396), (-430, 372), (-520, 352), (-500, 376), (-420, 402), (-330, 424)], 7, 3), s * 141, 14 if s > 0 else 14, s, 1.2), platte(rund(26, 11, 10.8, 5, (-690, 310)) + [0, 8 - 8], -170, 170, 0) if s > 0 else None, tasche(rund(34, 17, 7, 4, (-690, 318)), s * 144, 4, s, .8))
    o.append(fest(q, GUSS, 40))
    for s in (1, -1): # Kettenspanner und Achsmuttern
        o.append(fest(kasten((s * 143, 310, -690), (4, 14, 24), 1.4), Mt.alu)); o.append(fest(lege(mutter(16, 13, 10) if s > 0 else kdreh([(17, -2), (17, 7), (15, 10), (9, 10.5)], 24), (s, 0, 0), (s * 146, 310, -690)), Mt.brake))
        if lod == 0:
            o.append(fest(lege(summe(zyl(-30, 34, 4, .5, 14), kdreh([(7, 8), (7, 15), (6, 16)], 6, facette=True)), (0, 0.02, -1), (s * 128, 312, -742)), Mt.brake)); o.append(fest(kasten((s * 128, 312, -737), (17, 26, 5), 2), Mt.alu)); o.append(fest(lege(kdreh([(6, 0), (6, 10), (13, 16), (13, 20), (6, 24), (13, 29), (13, 33), (10, 35)], 28), (s, 0, 0), (s * 143, 356, -626)), GOLD))
            o += [wort(k, 4, (s * 147.2, 296, -690 + z), (s, 0, 0), dick=.2, m=Mt.reverse) for k, z in (('I I I I I I I', 0),)]
    # Kette
    rk, rh = 15.875 / 2 / np.sin(np.pi / 16), 15.875 / 2 / np.sin(np.pi / 42); K1, K2 = np.array([440, -96.]), np.array([310, -690.]); d = K2 - K1; L_ = np.linalg.norm(d); u = d / L_; b = np.arcsin((rh - rk) / L_); nq = lambda s: np.array([u[1] * -s, u[0] * s]) * np.cos(b) * 1.0 - u * np.sin(b) * 1
    def tang(s): v = np.array([-u[1], u[0]]) * s * np.cos(b) - u * np.sin(b); return K1 + v * rk, K2 + v * rh
    o1, o2 = tang(1), tang(-1); ob, un = (o1, o2) if o1[0][0] > o2[0][0] else (o2, o1); w = lambda p, c: np.arctan2(p[0] - c[0], p[1] - c[1])
    def bg(c, r, a, e, n): k = np.linspace(a, e, n); return [c + r * np.array([np.sin(t), np.cos(t)]) for t in k]
    a1, a2 = w(ob[0], K1), w(un[0], K1); a2 = a2 if a2 < a1 else a2 - 2 * np.pi; vorne = bg(K1, rk, a1, a1 - (a1 - a2) if (a1 - a2) < np.pi * 1.2 else a1 + (2 * np.pi - (a1 - a2)), 24) if False else bg(K1, rk, a1, a1 - ((a1 - w(un[0], K1)) % (2 * np.pi)), 24); e1 = w(un[1], K2); hinten = bg(K2, rh, e1, e1 - ((e1 - w(ob[1], K2)) % (2 * np.pi)), 40); un_ = [un[0] * (1 - t) + un[1] * t - np.array([14 * np.sin(np.pi * t), 0]) for t in np.linspace(0, 1, 20)[1:-1]]; ob_ = [ob[1] * (1 - t) + ob[0] * t for t in np.linspace(0, 1, 12)[1:-1]]; Q = np.array(vorne + un_ + hinten + ob_); Z = np.vstack([Q, Q[:1]]); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Z, axis=0), axis=1))]); N_ = int(round(s_[-1] / 15.875)); N_ += N_ % 2
    k = np.linspace(0, s_[-1], N_ + 1)[:-1]; J = np.stack([np.interp(k, s_, Z[:, 0]), np.interp(k, s_, Z[:, 1])], 1); xk = 100.8
    if lod == 0:
        w5 = np.radians([-62, -22, 22, 62]); lasche = np.vstack([np.column_stack([15.875 + 7.1 * np.cos(w5), 7.1 * np.sin(w5)]), [[7.94, 4.9]], np.column_stack([-7.1 * np.cos(w5[::-1]) * -1 * -1, 7.1 * np.sin(w5[::-1])]), [[7.94, -4.9]]]); pl = lambda x, a: platte(lasche, x, x + 1.9, (0, .5) if a else (.5, 0), 'z'); na, nb = fest(summe(pl(5.2, 1), pl(-7.1, 0)), KETTE), fest(summe(pl(7.5, 1), pl(-9.4, 0)), KETTE); ns = fest(summe(zyl(-10.6, 10.6, 2.6, 0, 6), zyl(-4.8, 4.8, 5, 0, 6)), KETTE)
        for i in range(N_): p, q = J[i], J[(i + 1) % N_]; e = norm(q - p); B = np.array([[0, 0, 1.], [e[0], -e[1] * -1 if False else e[1] * -1, 0], [e[1], e[0], 0]]); B = np.stack([np.array([0, e[0], e[1]]), np.array([0, -e[1], e[0]]) * 1.0, np.array([1., 0, 0])], 1); c = np.array([xk, p[0], p[1]]) * .001; o.append((nb if i % 2 else na).bewegt(B, c)); o.append(ns.bewegt(B, c))
    else: Pk = np.column_stack([np.full(len(Q), xk), Q]) * .001; o.append(netz.zug(Pk, recht(.0075, .007) if False else np.array([[-.007, -.0085], [.007, -.0085], [.007, .0085], [-.007, .0085]]), KETTE, hoch=(1, 0, 0), zu=True, hart=.6))
    if lod == 0: # Kettenschutz und Schleifschiene
        P = np.column_stack([np.full(14, 106.), np.interp(np.linspace(0, 1, 14), [0, 1], [ob[0][0] - 6, ob[1][0] + 13]), np.linspace(-250, -640, 14)]); o.append(fest(kzug(P, rundweg([(-24, 4), (19, 4), (21, -12), (18, -12), (16, 1), (-24, 1)], [0, 3, 0, 0, 1, 0], 2), (0, 1, 0)), NARBE)); o.append(fest(kasten((104, 474, -218), (13, 5, 36), 2), Mt.rubber))
    # Spritzschutz über dem Hinterrad
    f = kotfluegel(318, 330, -14, 62, 92, 3, NARBE, lod, .35, 60, 5); o.append(f.bewegt(np.eye(3), HA * .001))
    if lod == 0:
        for s in (1, -1): o.append(fest(lege(platte(rundweg([(-14, -40), (14, -40), (22, 40), (-22, 40)], 5, 3), -1.6, 1.6, .6, 'z'), (s, 0, 0), (s * 100, 468, -452), (0, 1, 0)), NARBE))
        # Bremssattel hinten rechts mit Halter und Leitung
        r = norm(np.array([0, .62, .78])); B = np.stack([np.array([1., 0, 0]), r, np.cross([1., 0, 0], r)], 1); c = HA + np.array([-86, 0, 0]); o += [q.bewegt(B * .8, (c + r * 104) * .001) for q in sattel(0, 28, 50, 32)]; o.append(fest(platte(rundweg([(-716, 296), (-664, 296), (-600, 350), (-584, 402), (-612, 410), (-660, 352), (-716, 336)], 8, 3), -113, -104, 1.6), GUSS)); o.append(schlauch(weg([c + r * 122 + [-16, 0, 10], [-108, 420, -560], [-112, 436, -440], [-120, 470, -330], [-112, 520, -220]], 24), 4, Mt.rubber, 8))
    return netz.eins(o)
