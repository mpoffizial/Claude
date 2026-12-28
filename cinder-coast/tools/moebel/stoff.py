# Werkzeug für Straßenmöbel: Materialnummern, Sammler mit Detailstufe, Kleinteile (Schrauben, Schellen, Schilder)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'autos'))
import numpy as np, netz
from netz import Netz, eins, dreh, zug, rohr, recht, kreis, kugel, drehung, rundweg, norm, richtig, einfach, packe, verdeckung
netz.GEWICHT[:] = 1.0
# lack/lack2: gestrichenes Blech in den Farben der Instanz; G = (Kante abgestoßen, Zufall). holz: G = (Faserrichtung x/y/z = 0/.5/1, Zufall). schild/plakat/papier: G = Bildkoordinate
NAMEN = 'lack lack2 guss zink edel alu holz holzlack beton stein gummi kunst kunst2 schwarz glas milch led chrom schild plakat stoff geflecht seil erde schirm rot gelb gruen reflex karton obst papier dose weiss eis kreide basalt lochblech tafel flasche solar schild2 plakat2 well inselblau plan aufschrift ton haust putz gitter wtuch streif lamelle mauer glasm scheibe pv uhr messing mosaik blaulicht anzeige fels'.split()
class Mo: pass
for i, k in enumerate(NAMEN): setattr(Mo, k, i)
X, Y, Z = 0.0, 0.5, 1.0
# haust: Werkstein in Farbe 1; putz: Wandputz in Farbe 1; mauer: Ziegel; gitter: Stäbe als Muster (fern); wtuch/streif: Wäsche und Markisenstoff mit G.x = Beweglichkeit im Wind; lamelle: Klappladenfeld (fern); glasm: getönte Scheibe
class Bau: # sammelt Teile; L = Detailstufe 0 (nah), 1 (mittel), 2 (fern)
    def __init__(s, L=0, saat=1): s.L = L; s.t = []; s.R = np.random.default_rng(saat); s.M = np.eye(3); s.o = np.zeros(3); s.boden = True; s.wand = False; s.s = None
    # Hausteil an der Wand z = 0, im Spiel dehnbar: halbe Nennbreite hx (dehnt innen bis ax; negativ: bis zur doppelten Breite), Höhe H (zwischen y0 und y1), Tiefe D (zwischen z0 und z1)
    def bauteil(s, hx, ax, H=1., y0=0., y1=1., D=1., z0=0., z1=1., wand=True): s.s = [hx, ax, H, y0, y1, D, z0, z1]; s.boden = False; s.wand = wand; return s
    # Lage für folgende Teile
    def lage(s, o=(0, 0, 0), M=None): s.o = np.asarray(o, float); s.M = np.eye(3) if M is None else np.asarray(M, float); return s
    def dazu(s, q, g=None):
        if g is not None: q.G[:] = g
        s.t.append(q.bewegt(s.M, s.o) if (s.M is not np.eye(3)) else q); return q
    def z(s): return float(s.R.random())
    def n(s, k): return max([k, int(k * 0.55), int(k * 0.32)][s.L], 3)
    # Kasten mit Fase; Metallkanten bekommen Abrieb
    def q(s, c, h, r=0.004, m=0, g=None, M=None):
        h = np.asarray(h, float)
        q = netz.quader((0, 0, 0), h, r, m) if s.L == 0 or (s.L == 1 and r > 0.012) else kasten(h, m)
        if g is None: q.G[:, 1] = s.z(); q.G[:, 0] = kante(q, h, r) if s.L == 0 else 0
        else: q.G[:] = g
        return s.dazu(q.bewegt(np.eye(3) if M is None else M, c))
    # Holzlatte: Faser entlang der längsten Achse
    def latte(s, c, h, r=0.004, m=Mo.holz, M=None): a = int(np.argmax(h)); return s.q(c, h, r, m, (a / 2, s.z()), M)
    def dr(s, prof, n=24, m=0, achse='y', c=(0, 0, 0), g=None, hart=None, M=None):
        q = dreh(prof, s.n(n), m, achse, hart=hart); q.G[:] = (0, s.z()) if g is None else g
        if M is not None: q = q.bewegt(M)
        return s.dazu(q.bewegt(np.eye(3), c))
    # Säule: dreh um y mit Profil (Radius, Höhe) von unten nach oben (Normalen nach außen)
    def saule(s, prof, n=20, m=0, c=(0, 0, 0), g=None, hart=0.75): return s.dr(prof, n, m, 'y', c, g, hart)
    def rohr(s, P, r, m=0, n=10, g=None, **k): q = rohr(np.asarray(P, float), r, m, s.n(n), **k); q.G[:] = (0, s.z()) if g is None else g; return s.dazu(q)
    def zug(s, P, prof, m=0, g=None, **k): q = zug(np.asarray(P, float), prof, m, **k); q.G[:] = (0, s.z()) if g is None else g; return s.dazu(q)
    def stab(s, a, b, r, m=0, n=8, g=None): return s.rohr(np.array([a, b], float), r, m, n, g, hoch=(0, 0, 1) if abs(b[1] - a[1]) > 0.7 * np.linalg.norm(np.subtract(b, a)) else (0, 1, 0))
    def flach(s, a, b, bx, by, m=0, r=0.002, hoch=(0, 1, 0), g=None): return s.zug(np.array([a, b], float), recht(bx, by, r if s.L == 0 else 0, 2), m, g, hoch=hoch)
    def kugel(s, c, r, m=0, n=12, k=8, sk=(1, 1, 1), g=None): q = kugel(c, r, m, s.n(n), max(s.n(k), 3), sk); q.G[:] = (0, s.z()) if g is None else g; return s.dazu(q)
    # Bildfläche: Rechteck in Richtung M·z mit Bildkoordinaten 0..1
    def bild(s, c, hx, hy, m=Mo.schild, uv=(0, 0, 1, 1), M=None, zwei=False):
        V = np.array([[-hx, -hy, 0], [hx, -hy, 0], [hx, hy, 0], [-hx, hy, 0]], float); q = Netz(V, np.tile([0., 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]], m, np.array([[uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]], [uv[0], uv[3]]], float)); return s.dazu(q.bewegt(np.eye(3) if M is None else M, c))
    # Bildfläche mit runden Ecken
    def tafel(s, c, hx, hy, r, m=Mo.schild, uv=(0, 0, 1, 1), M=None):
        P = rundweg([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]], r, [6, 3, 1][s.L]); k = len(P); G = np.column_stack([uv[0] + (P[:, 0] / hx * .5 + .5) * (uv[2] - uv[0]), uv[1] + (P[:, 1] / hy * .5 + .5) * (uv[3] - uv[1])]); T = np.stack([np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)], 1); q = Netz(np.column_stack([P, np.zeros(k)]), np.tile([0., 0, 1], (k, 1)), T, m, G); return s.dazu(q.bewegt(np.eye(3) if M is None else M, c))
    # Platte mit Umriss P (x, y), Dicke d nach -z, gefast
    def platte(s, P, d, m=0, c=(0, 0, 0), M=None, r=0.003, g=None):
        P = np.asarray(P, float); k = 1 - r / np.abs(P).max(); q = zug(np.array([[0, 0, -d], [0, 0, -d + r], [0, 0, -r], [0, 0, 0]], float), P, m, hart=0.6, skala=np.array([k, 1, 1, k])) if s.L == 0 and r else zug(np.array([[0, 0, -d], [0, 0, 0]], float), P, m, hart=0.6)
        q.G[:] = (0, s.z()) if g is None else g; return s.dazu(q.bewegt(np.eye(3) if M is None else M, c))
    # Schraube: Scheibe und Sechskant bzw. Rundkopf, Achse n
    def schraube(s, c, n=(0, 0, 1), r=0.008, art='kopf', m=Mo.zink):
        if s.L > 0: return
        M = achse(n)
        if art == 'kopf': q = dreh([(r, 0), (r * .92, r * .35), (r * .55, r * .62), (0, r * .7)], 7, m, 'z', hart=0.2)
        else: q = eins([dreh([(r * 1.55, 0), (r * 1.55, r * .22), (0, r * .22)], 9, m, 'z'), dreh([(r, 0), (r, r * 1.0), (r * .82, r * 1.18), (0, r * 1.18)], 6, m, 'z')])
        q.G[:] = (.5, s.z()); s.dazu(q.bewegt(M, c))
    # Netz aus Querschnitten (jeder k x 3 Punkte, gleicher Umlauf), Kanten über w Grad bleiben scharf
    def loft(s, S, m=0, zu=True, kappen=True, w=38, g=None):
        S = np.asarray(S, float); n, k = S.shape[:2]; I = np.arange(n * k).reshape(n, k); J = np.roll(I, -1, 1) if zu else I[:, 1:]; A = I if zu else I[:, :-1]; T = [np.stack([A[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([A[:-1], J[1:], A[1:]], -1).reshape(-1, 3)]
        if kappen and zu:
            for e, d in ((0, -1), (n - 1, 1)): r = I[e]; t = np.stack([np.full(k - 2, r[0]), r[1:-1], r[2:]], 1); T.append(t if d > 0 else t[:, ::-1])
        q = glatt(S.reshape(-1, 3), np.vstack(T), m, w); q.G[:] = (0, s.z()) if g is None else g
        if kappen and zu: # Umlauf nach außen
            a, c, d = (q.V[q.T[:, i]] for i in range(3)); o = q.V.mean(0)
            if np.einsum('ij,ij->i', np.cross(c - a, d - a), a - o).sum() < 0: q.T = q.T[:, ::-1]; q.N = -q.N
        return s.dazu(q)
    def fertig(s): return eins(s.t)
def glatt(V, T, m=0, w=38): # Normalen je Ecke: benachbarte Flächen unter w Grad werden gemittelt
    from scipy import sparse
    V = np.asarray(V, float); T = np.asarray(T); _, o = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); o = o.ravel(); X_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fl = np.linalg.norm(X_, axis=1); gut = fl > 1e-12; T, X_ = T[gut], X_[gut]; N = norm(X_); c = np.cos(np.radians(w)); ecke = o[T]; F = [[] for _ in range(o.max() + 1)]
    for i, t in enumerate(ecke):
        for j in t: F[j].append(i)
    NN = np.empty((len(T), 3, 3))
    for i, t in enumerate(ecke):
        for a, j in enumerate(t): f = np.array(F[j]); f = f[N[f] @ N[i] > c]; NN[i, a] = X_[f].sum(0)
    return Netz(V[T.ravel()], norm(NN.reshape(-1, 3)), np.arange(len(T) * 3).reshape(-1, 3), m)
def kasten(h, m): # einfacher Quader mit 12 Dreiecken
    V, N, T = [], [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for sg in (-1, 1): q = np.zeros((4, 3)); q[:, a] = sg * h[a]; q[:, b] = np.array([-1, 1, 1, -1]) * h[b]; q[:, c] = np.array([-1, -1, 1, 1]) * h[c]; n = np.zeros((4, 3)); n[:, a] = sg; T.append(np.array([[0, 1, 2], [0, 2, 3]]) + 4 * len(V)); V.append(q); N.append(n)
    return richtig(Netz(np.vstack(V), np.vstack(N), np.vstack(T), m))
def kante(q, h, r): # 1 auf den Fasen, 0 auf den Flächen: Fasen liegen je Ecke an verschobenen Punkten zweier Achsen
    r = min(r, h.min() * 0.95); d = h - np.abs(q.V); an = (d < 1e-7).sum(1); g = np.zeros(len(q.V)); T = q.T; X_ = np.cross(q.V[T[:, 1]] - q.V[T[:, 0]], q.V[T[:, 2]] - q.V[T[:, 0]]); X_ = norm(X_); schraeg = np.abs(X_).max(1) < 0.99; g[np.unique(T[schraeg])] = 1; return g
def achse(n): # Drehung, die z auf n legt
    n = norm(np.asarray(n, float)); h = np.array([0, 1., 0]) if abs(n[1]) < 0.9 else np.array([1., 0, 0]); x = norm(np.cross(h, n)); y = np.cross(n, x); return np.stack([x, y, n], 1)
def bogen(P, n=8, r=None): # Linienzug mit gerundeten Ecken (3D); r = Radius je Innenpunkt
    P = [np.asarray(p, float) for p in P]; out = [P[0]]; r = r if r is not None else 0.05
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = norm(a - b), norm(c - b); w = np.arccos(np.clip(u @ v, -1, 1)); ri = r[i - 1] if hasattr(r, '__len__') else r
        if w > 3.1: out.append(b); continue
        d = min(ri / np.tan(w / 2), np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49); p, q = b + u * d, b + v * d
        for t in np.linspace(0, 1, n + 1): out.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
    return np.array(out + [P[-1]])
def spline(P, n=6): # weiche Kurve durch die Punkte (Catmull-Rom)
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def dx(w): return drehung('x', w)
def dy(w): return drehung('y', w)
def dz(w): return drehung('z', w)
def torus(b, c, R, r, m=0, ach='x', n=28, k=8, a0=0, a1=2 * np.pi, prof=None, g=None): # Ring; ach = Drehachse
    zu = abs(a1 - a0 - 2 * np.pi) < 1e-6; n = max([n, int(n * .6), int(n * .4)][b.L], 5); w = np.linspace(a0, a1, n + (0 if zu else 1), endpoint=not zu); A = {'x': np.stack([np.zeros(len(w)), np.cos(w), np.sin(w)], 1), 'y': np.stack([np.sin(w), np.zeros(len(w)), np.cos(w)], 1), 'z': np.stack([np.cos(w), np.sin(w), np.zeros(len(w))], 1)}[ach]
    q = zug(A * R + np.asarray(c, float), kreis(r, max([k, int(k * .6), 3][b.L], 3)) if prof is None else np.asarray(prof, float), m, hoch=dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[ach], zu=zu, hart=.2 if prof is None else .6); q.G[:] = (0, b.z()) if g is None else g; return b.dazu(q)
