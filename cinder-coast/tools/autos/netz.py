# Netzwerkzeuge der Autowerkstatt: Flächen aus Formeln, exakte Schnitte entlang beliebiger Linien, Fugen, Vertiefungen, Vereinfachung, Verpackung
import numpy as np, base64, ctypes, meshoptimizer as mo
from scipy import ndimage
from skimage.measure import marching_cubes
EPS = 1.5e-4
from meshoptimizer.simplifier import lib as _l
_z, _f, _i = ctypes.c_size_t, ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint)
_l.meshopt_simplifyWithAttributes.argtypes = [_i, _i, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]; _l.meshopt_simplifyWithAttributes.restype = _z
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gauss(x, s): return np.exp(-(x / s) ** 2)
# runde Schnittmenge (konvexe Kante mit Radius r) und runde Vereinigung (Kehle mit Radius r); a, b sind Abstände
def R(a, b, r): return np.minimum(np.maximum(a, b), -r) + np.hypot(np.maximum(a + r, 0), np.maximum(b + r, 0))
def U(a, b, r): return np.maximum(np.minimum(a, b), r) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))
# weiche Kurve durch Stützpunkte, als Nachschlagetafel
def K(pts, glatt=0.05, h=0.004):
    from scipy.interpolate import PchipInterpolator
    p = np.array(sorted(pts), float); a, b = p[0, 0] - 0.6, p[-1, 0] + 0.6; t = np.arange(a, b, h); f = PchipInterpolator(p[:, 0], p[:, 1], extrapolate=False); w = f(np.clip(t, p[0, 0], p[-1, 0])); s0 = (p[1, 1] - p[0, 1]) / (p[1, 0] - p[0, 0]); s1 = (p[-1, 1] - p[-2, 1]) / (p[-1, 0] - p[-2, 0]); w = w + np.minimum(t - p[0, 0], 0) * s0 + np.maximum(t - p[-1, 0], 0) * s1
    if glatt: w = ndimage.gaussian_filter1d(w, glatt / h, mode='nearest')
    return lambda x: np.interp(x, t, w)
# Höhenfeld w(a, b) auf einem Raster, kubisch abgetastet; norm = Faktor auf echten Abstand
class Tafel:
    def __init__(s, a0, a1, b0, b1, fn, h=0.006, glatt=(0, 0)):
        s.h = h; s.a0 = a0; s.b0 = b0; A, B = np.meshgrid(np.arange(a0, a1 + h, h), np.arange(b0, b1 + h, h), indexing='ij'); W = fn(A, B); W = np.broadcast_to(W, A.shape).astype(float)
        if any(glatt): W = ndimage.gaussian_filter(W, (glatt[0] / h, glatt[1] / h), mode='nearest')
        s.k = ndimage.spline_filter(W, order=3, mode='nearest'); ga, gb = np.gradient(W, h); s.n = 1 / np.sqrt(1 + ga ** 2 + gb ** 2)
    def __call__(s, a, b): return ndimage.map_coordinates(s.k, [(a - s.a0) / s.h, (b - s.b0) / s.h], order=3, mode='nearest', prefilter=False)
    def norm(s, a, b): return ndimage.map_coordinates(s.n, [(a - s.a0) / s.h, (b - s.b0) / s.h], order=1, mode='nearest')
def grad(F, P, e=6e-4):
    g = np.empty_like(P)
    for i in range(3): d = np.zeros(3); d[i] = e; g[:, i] = (F(P + d) - F(P - d)) / (2 * e)
    return g
class Netz:
    def __init__(s, V, N, T, m=0, G=None, b=None): # m Material, b Gruppe je Dreieck (Gruppen behalten beim Vereinfachen eigene Kanten und Normalen)
        s.V = np.asarray(V, float).reshape(-1, 3); s.N = np.asarray(N, float).reshape(-1, 3); s.T = np.asarray(T, np.int64).reshape(-1, 3); s.m = np.full(len(s.T), m, np.int16) if np.isscalar(m) else np.asarray(m, np.int16); s.G = np.zeros((len(s.V), 2)) if G is None else np.asarray(G, float).reshape(-1, 2); s.b = np.zeros(len(s.T), np.int16) if b is None else np.asarray(b, np.int16)
    def kopie(s): return Netz(s.V.copy(), s.N.copy(), s.T.copy(), s.m.copy(), s.G.copy(), s.b.copy())
    def mitte(s): return s.V[s.T].mean(1)
    def neu(s, V, N, G=None): i = len(s.V); s.V = np.vstack([s.V, V]); s.N = np.vstack([s.N, N]); s.G = np.vstack([s.G, np.zeros((len(V), 2)) if G is None else G]); return np.arange(i, i + len(V))
    def dazu(s, T, m): s.b = np.concatenate([s.b, np.zeros(len(np.asarray(T).reshape(-1, 3)), np.int16)]); s.T = np.vstack([s.T, np.asarray(T, np.int64).reshape(-1, 3)]); s.m = np.concatenate([s.m, np.full(len(np.asarray(T).reshape(-1, 3)), m, np.int16) if np.isscalar(m) else m])
    # Dreiecke entlang f = 0 zerschneiden; f je Punkt (weit draußen: groß). Rückgabe: Maske der Dreiecke mit f < 0
    def teile(s, f):
        f = np.where(np.abs(f) < EPS, 0.0, f); T = s.T; Q = f[T]; k = (Q.min(1) < 0) & (Q.max(1) > 0)
        if k.any():
            Tk, mk, bk = T[k], s.m[k], s.b[k]; n = len(s.V); E = np.stack([Tk[:, [0, 1]], Tk[:, [1, 2]], Tk[:, [2, 0]]], 1); x = f[E[..., 0]] * f[E[..., 1]] < 0; key = E.min(2) * n + E.max(2); u, inv = np.unique(key[x], return_inverse=True); a, b = u // n, u % n; t = (f[a] / (f[a] - f[b]))[:, None]
            s.neu(s.V[a] * (1 - t) + s.V[b] * t, norm(s.N[a] * (1 - t) + s.N[b] * t), s.G[a] * (1 - t) + s.G[b] * t); f = np.concatenate([f, np.zeros(len(u))]); I = np.full(x.shape, -1); I[x] = n + inv; c = x.sum(1); out, om, ob = [T[~k]], [s.m[~k]], [s.b[~k]]
            q = np.where(c == 2)[0]
            if len(q): l = (np.argmin(x[q], 1) + 2) % 3; r = q; v0, v1, v2 = Tk[r, l], Tk[r, (l + 1) % 3], Tk[r, (l + 2) % 3]; p, w = I[r, l], I[r, (l + 2) % 3]; d1 = np.linalg.norm(s.V[p] - s.V[v2], axis=1); d2 = np.linalg.norm(s.V[v1] - s.V[w], axis=1); g = d1 < d2; out += [np.stack([v0, p, w], 1), np.where(g[:, None], np.stack([p, v1, v2], 1), np.stack([p, v1, w], 1)), np.where(g[:, None], np.stack([p, v2, w], 1), np.stack([v1, v2, w], 1))]; om += [mk[q]] * 3; ob += [bk[q]] * 3
            q = np.where(c == 1)[0]
            if len(q): e = np.argmax(x[q], 1); p = I[q, e]; o = Tk[q, (e + 2) % 3]; out += [np.stack([o, Tk[q, e], p], 1), np.stack([o, p, Tk[q, (e + 1) % 3]], 1)]; om += [mk[q]] * 2; ob += [bk[q]] * 2
            s.T = np.vstack(out); s.m = np.concatenate(om); s.b = np.concatenate(ob)
        s.f = f; return f[s.T].sum(1) < 0
    # mehrere Höhenlinien nacheinander; d = Abstand je Punkt. Rückgabe: d für alle (auch neue) Punkte
    def linien(s, d, L):
        for l in L: s.teile(d - l); d = s.f + l; 
        return d
    def zwischen(s, d, a, b): q = d[s.T]; m = q.mean(1); return (m > a) & (m < b) & (q.min(1) > a - 2 * EPS) & (q.max(1) < b + 2 * EPS)
    # Wand entlang gerichteter Randkanten in Richtung dir (Vektor je Punkt oder fest)
    def kragen(s, E, dir, m, kipp=0.0, um=False):
        r = np.unique(E); D = np.broadcast_to(np.asarray(dir, float), s.V.shape) if np.ndim(dir) == 1 else dir; a, b = E[:, 0], E[:, 1]; w = np.cross(D[a] + D[b], s.V[b] - s.V[a]) * (-1 if um else 1); nw = np.zeros((len(s.V), 3)); np.add.at(nw, a, w); np.add.at(nw, b, w); nr = norm(nw[r]); o = s.neu(s.V[r], nr, s.G[r]); u = s.neu(s.V[r] + D[r], nr, s.G[r]); ma = np.full(len(s.V), -1); mb = ma.copy(); ma[r] = o; mb[r] = u; T = np.vstack([np.stack([ma[a], ma[b], mb[b]], 1), np.stack([ma[a], mb[b], mb[a]], 1)]); X = np.cross(s.V[T[:, 1]] - s.V[T[:, 0]], s.V[T[:, 2]] - s.V[T[:, 0]]); f = np.einsum('ij,ij->i', X, s.N[T].sum(1)) < 0; T[f] = T[f][:, ::-1]; s.dazu(T, m)
        if kipp: s.N[r] = norm(s.N[r] + nr * kipp)
        return mb
    def ohne(s, weg): s.T = s.T[~weg]; s.m = s.m[~weg]; s.b = s.b[~weg]; return s
    # Bereich von seinen Nachbarn lösen (eigene Punkte) und seine Ränder im Licht nach außen runden
    def woelbe(s, sel, kipp=0.6):
        if not sel.any(): return
        ids = np.unique(s.T[sel]); E = s.rand(sel); mp = np.full(len(s.V), -1); mp[ids] = s.neu(s.V[ids], s.N[ids], s.G[ids]); s.T[sel] = mp[s.T[sel]]; E = mp[E]; a, b = E[:, 0], E[:, 1]; w = np.cross(s.V[b] - s.V[a], norm(s.N[a] + s.N[b])); nw = np.zeros((len(s.V), 3)); np.add.at(nw, a, w); np.add.at(nw, b, w); r = np.unique(E); s.N[r] = norm(s.N[r] + norm(nw[r]) * kipp)
    # gerichtete Randkanten eines Bereichs (Bereich liegt links); die Mittelnaht x = 0 zählt nicht
    def rand(s, sel, naht=True):
        T = s.T[sel]; E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = len(s.V); key = E.min(1) * n + E.max(1); _, i, c = np.unique(key, return_index=True, return_counts=True); E = E[i[c == 1]]
        return E[~((np.abs(s.V[E[:, 0], 0]) < 1e-6) & (np.abs(s.V[E[:, 1], 0]) < 1e-6))] if naht else E
    # Bereich versenken: Boden wandert um tiefe nach innen, an den Rändern entstehen Wände; kipp rundet die Außenkante im Licht
    def senke(s, sel, tiefe, wand, boden=None, kipp=0.7, rand=None, dir=None):
        E = s.rand(sel) if rand is None else rand; ids = np.unique(s.T[sel]); t = np.broadcast_to(np.asarray(tiefe, float), (len(s.V),)) if np.ndim(tiefe) == 0 else tiefe; D = -s.N * t[:, None] if dir is None else np.broadcast_to(np.asarray(dir, float), s.V.shape); mp = np.full(len(s.V), -1); neu = s.neu(s.V[ids] + D[ids], s.N[ids], s.G[ids]); mp[ids] = neu
        nw = np.zeros((len(s.V), 3)); a, b = E[:, 0], E[:, 1]; w = np.cross(norm(s.N[a] + s.N[b]), s.V[b] - s.V[a]); np.add.at(nw, a, w); np.add.at(nw, b, w); r = np.unique(E); nr = norm(nw[r]); T = s.T.copy(); T[sel] = mp[T[sel]]; s.T = T
        if boden is not None: s.m[sel] = boden
        if wand is not None: o = s.neu(s.V[r], norm(nr + s.N[r] * 0.5), s.G[r]); u = s.neu(s.V[mp[r]], nr, s.G[r]); ma = np.full(len(s.V), -1); mb = ma.copy(); ma[r] = o; mb[r] = u; s.dazu(np.vstack([np.stack([ma[a], ma[b], mb[b]], 1), np.stack([ma[a], mb[b], mb[a]], 1)]), wand)
        if kipp: s.N[r] = norm(s.N[r] + nr * kipp)
        return mp
    def spiegel(s): return Netz(s.V * [-1, 1, 1], s.N * [-1, 1, 1], s.T[:, ::-1], s.m, s.G, s.b)
    def bewegt(s, M, t=(0, 0, 0)): M = np.asarray(M, float); return Netz(s.V @ M.T + np.asarray(t), norm(s.N @ np.linalg.inv(M)), s.T if np.linalg.det(M) > 0 else s.T[:, ::-1], s.m, s.G, s.b)
def eins(L):
    V, N, T, m, G, B, k = [], [], [], [], [], [], 0
    for q in L:
        if q is None or not len(q.T): continue
        V.append(q.V); N.append(q.N); G.append(q.G); T.append(q.T + k); m.append(q.m); B.append(q.b); k += len(q.V)
    return Netz(np.vstack(V), np.vstack(N), np.vstack(T), np.concatenate(m), np.vstack(G), np.concatenate(B))
# Fläche F = 0 als Netz; grob abgetastet, fein nur nahe der Fläche; halb = nur x >= 0 mit sauberer Mittelnaht
def flaeche(F, lo, hi, h, halb=True, m=0, it=6):
    lo, hi = np.array(lo, float), np.array(hi, float)
    if halb: lo[0] = 0
    n = np.ceil((hi - lo) / h).astype(int) + 1; q = 4; ng = np.ceil(n / q).astype(int) + 1; ax = [lo[i] + np.arange(ng[i]) * h * q for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); W = F(P).reshape(ng); nah = ndimage.binary_dilation(np.abs(W) < h * q * 1.9, iterations=1)
    B = np.repeat(np.repeat(np.repeat(np.where(W < 0, -1.0, 1.0).astype(np.float32), q, 0), q, 1), q, 2)[:n[0], :n[1], :n[2]] * h * 3; M = np.zeros(ng, bool); M[:] = nah
    # ein Feinblock (i..i+q) braucht alle Punkte, deren Grobzelle nah ist
    Mf = np.repeat(np.repeat(np.repeat(M, q, 0), q, 1), q, 2)[:n[0], :n[1], :n[2]]; I = np.argwhere(Mf); w = np.empty(len(I), np.float32); st = 1500000
    for a in range(0, len(I), st): w[a:a + st] = F(lo + I[a:a + st] * h)
    B[Mf] = w; V, T, _, _ = marching_cubes(B, 0.0, spacing=(h, h, h)); V = V + lo; T = T[:, ::-1] if True else T
    fest = V[:, 0] < 1e-9 if halb else np.zeros(len(V), bool)
    f = F(V)
    for _ in range(it):
        g = grad(F, V); l2 = np.maximum((g ** 2).sum(1), 1e-3); s = np.clip(f / l2, -h, h); V = V - g * s[:, None]
        if halb: V[fest, 0] = 0
        f = F(V)
        if np.abs(f).max() < 2e-5: break
    N = norm(grad(F, V))
    if halb: N[fest, 0] = 0; N = norm(N)
    T = T.astype(np.int64); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; X = np.cross(b - a, c - a); fl = np.linalg.norm(X, axis=1); g = fl > 1e-9; T = T[g]; X = X[g]
    if (np.einsum('ij,ij->i', X, N[T].sum(1)) < 0).mean() > 0.5: T = T[:, ::-1]
    return Netz(V, N, T, m)
# ---------------- 2D-Umrisse ----------------------------------------------------------------------------------------------------
def rundweg(P, r, n=6): # Vieleck mit gerundeten Ecken; r Zahl oder Liste
    P = np.array(P, float); k = len(P); r = [r] * k if np.isscalar(r) else r; out = []
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; co = np.clip(u @ v, -1, 1); w = np.arccos(co); d = min(r[i] / max(np.tan(w / 2), 1e-3), lu * 0.48, lv * 0.48); rr = d * np.tan(w / 2)
        if r[i] < 1e-5 or w > 3.1: out.append(b); continue
        p, q = b + u * d, b + v * d; m = b + norm(u + v) * (rr / np.sin(w / 2)); a0 = np.arctan2(*(p - m)[::-1]); a1 = np.arctan2(*(q - m)[::-1]); da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        out += [m + rr * np.array([np.cos(a0 + da * t), np.sin(a0 + da * t)]) for t in np.linspace(0, 1, n + 1)]
    return np.array(out)
def abstand(P, L, zu=True): # vorzeichenbehafteter Abstand (innen negativ) bzw. Abstand zur offenen Linie
    A = L; B = np.roll(L, -1, 0) if zu else L[1:]; A = A if zu else L[:-1]; best = np.full(len(P), 1e9); inn = np.zeros(len(P), bool)
    for a, b in zip(A, B):
        d = b - a; t = np.clip(((P - a) @ d) / max(d @ d, 1e-12), 0, 1); q = P - a - t[:, None] * d; best = np.minimum(best, (q ** 2).sum(1))
        if zu: k = (a[1] > P[:, 1]) != (b[1] > P[:, 1]); xs = a[0] + (P[:, 1] - a[1]) * (d[0] / (d[1] if abs(d[1]) > 1e-12 else 1e-12)); inn ^= k & (P[:, 0] < xs)
    best = np.sqrt(best); return np.where(inn, -best, best) if zu else best
# ---------------- Grundkörper ------------------------------------------------------------------------------------------------
def dreh(prof, n=24, m=0, achse='z', a0=0, a1=2 * np.pi, hart=None): # Drehkörper: prof = [(r, h)] ; hart: Knickwinkel, ab dem die Kante scharf bleibt
    p = np.array(prof, float); d = np.diff(p, axis=0); sn = norm(np.stack([d[:, 1], -d[:, 0]], 1)); V, N, T = [], [], []; zu = abs(a1 - a0 - 2 * np.pi) < 1e-6; W = np.linspace(a0, a1, n + 1)
    c, s = np.cos(W), np.sin(W); k = 0
    for i in range(len(d)):
        na = sn[i] if i == 0 or sn[i] @ sn[i - 1] < (0.75 if hart is None else hart) else norm(sn[i] + sn[i - 1]); nb = sn[i] if i == len(d) - 1 or sn[i] @ sn[i + 1] < (0.75 if hart is None else hart) else norm(sn[i] + sn[i + 1])
        for q, nn in ((p[i], na), (p[i + 1], nb)): V.append(np.stack([q[0] * c, q[0] * s, np.full(n + 1, q[1])], 1)); N.append(np.stack([nn[0] * c, nn[0] * s, np.full(n + 1, nn[1])], 1))
        j = np.arange(n); a, b = k + j, k + n + 1 + j
        if p[i, 0] > 1e-6: T.append(np.stack([a, a + 1, b], 1)[:, ::1])
        if p[i + 1, 0] > 1e-6: T.append(np.stack([a + 1, b + 1, b], 1))
        k += 2 * (n + 1)
    q = Netz(np.vstack(V), np.vstack(N), np.vstack(T), m)
    if achse == 'x': q = q.bewegt([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
    if achse == 'y': q = q.bewegt([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    return richtig(q)
def richtig(q): # Umlaufsinn an die Normalen angleichen
    a, b, c = (q.V[q.T[:, i]] for i in range(3)); k = np.einsum('ij,ij->i', np.cross(b - a, c - a), q.N[q.T].sum(1)) < 0; q.T[k] = q.T[k][:, ::-1]; return q
def zug(P, prof, m=0, hoch=(0, 1, 0), zu=False, kappen=True, skala=None, hart=0.6, hochs=None): # Profil (2D, geschlossen) entlang einer Bahn ziehen; Profilachse 1 = seitlich, 2 = hoch
    P = np.asarray(P, float); n = len(P); t = np.gradient(P, axis=0) if not zu else np.roll(P, -1, 0) - np.roll(P, 1, 0); t = norm(t); h = np.broadcast_to(np.asarray(hoch, float), P.shape) if hochs is None else np.asarray(hochs, float); s = norm(np.cross(h, t)); h = norm(np.cross(t, s)); p = np.array(prof, float); k = len(p); d = np.roll(p, -1, 0) - p; sn = norm(np.stack([d[:, 1], -d[:, 0]], 1)); fl = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); sn = sn if fl > 0 else -sn; sk = np.ones(n) if skala is None else np.asarray(skala, float); V, N, T = [], [], []; c = 0
    for i in range(k):
        j = (i + 1) % k; na = sn[i] if sn[i] @ sn[i - 1] < hart else norm(sn[i] + sn[i - 1]); nb = sn[i] if sn[i] @ sn[j] < hart else norm(sn[i] + sn[j])
        for q, nn in ((p[i], na), (p[j], nb)): V.append(P + (s * q[0] + h * q[1]) * sk[:, None]); N.append(s * nn[0] + h * nn[1])
        r = np.arange(n if zu else n - 1); r2 = (r + 1) % n; T += [np.stack([c + r, c + r2, c + n + r], 1), np.stack([c + r2, c + n + r2, c + n + r], 1)]; c += 2 * n
    if kappen and not zu:
        for e, sg in ((0, -1), (n - 1, 1)): V.append(P[e] + (s[e] * p[:, :1] + h[e] * p[:, 1:]) * sk[e]); N.append(np.tile(t[e] * sg, (k, 1))); T.append(np.stack([np.zeros(k - 2, int) + c, c + np.arange(1, k - 1), c + np.arange(2, k)], 1)); c += k
    return richtig(Netz(np.vstack(V), np.vstack(N), np.vstack(T), m))
def kreis(r, n=8, a=0): w = a + np.arange(n) / n * 2 * np.pi; return np.stack([np.cos(w) * r, np.sin(w) * r], 1)
def rohr(P, r, m=0, n=8, **k): return zug(P, kreis(r, n), m, hart=0.2, **k)
def recht(bx, by, r=0.0, n=3): return rundweg([[-bx, -by], [bx, -by], [bx, by], [-bx, by]], r, n) if r else np.array([[-bx, -by], [bx, -by], [bx, by], [-bx, by]])
def quader(c, h, r=0.004, m=0, M=None): # Kasten mit gefasten Kanten
    h = np.asarray(h, float); r = min(r, h.min() * 0.95); V, N, T = [], [], []; k = 0
    for a in range(3):
        b, c2 = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1): # Flächen
            q = np.zeros((4, 3)); q[:, a] = s * h[a]; q[:, b] = np.array([-1, 1, 1, -1]) * (h[b] - r); q[:, c2] = np.array([-1, -1, 1, 1]) * (h[c2] - r); n = np.zeros((4, 3)); n[:, a] = s; V.append(q); N.append(n); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + k); k += 4
        for s in (-1, 1): # Fasen entlang a
            for u in (-1, 1): q = np.zeros((4, 3)); n = np.zeros((4, 3)); q[:, a] = np.array([-1, 1, 1, -1]) * (h[a] - r); q[:2, b] = s * h[b]; q[:2, c2] = u * (h[c2] - r); q[2:, b] = s * (h[b] - r); q[2:, c2] = u * h[c2]; n[:2, b] = s; n[2:, c2] = u; V.append(q); N.append(n); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + k); k += 4
    for s in np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).reshape(3, -1).T: V.append(np.stack([s * (h - r * (np.arange(3) != i)) for i in range(3)])); N.append(np.diag(s).astype(float)); T.append(np.array([[0, 1, 2]]) + k); k += 3
    q = richtig(Netz(np.vstack(V), np.vstack(N), np.vstack(T), m)); return q.bewegt(np.eye(3) if M is None else M, c)
def kugel(c, r, m=0, n=12, k=8, sk=(1, 1, 1)): q = dreh([(max(np.sin(t) * r, 0), -np.cos(t) * r) for t in np.linspace(0, np.pi, k + 1)], n, m, hart=0); return q.bewegt(np.diag(np.asarray(sk, float)), c)
def drehung(a, w): c, s = np.cos(w), np.sin(w); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[a]
# ---------------- Abschluss -------------------------------------------------------------------------------------------------------
def sauber(q, tol=1e-5): # Punkte je Material trennen, gleiche verschmelzen
    T = q.T; key = np.column_stack([np.round(q.V[T.ravel()] / tol).astype(np.int64), np.round(q.N[T.ravel()] * 200).astype(np.int64), np.round(q.G[T.ravel()] * 512).astype(np.int64), np.repeat(q.m, 3), np.repeat(q.b, 3)]); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = T.ravel()[i]; T2 = inv.reshape(-1, 3); g = (T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2]); r = Netz(q.V[v], q.N[v], T2[g], q.m[g], q.G[v], q.b[g]); r.vm = np.repeat(q.m, 3)[i]; r.vb = np.repeat(q.b, 3)[i]; return r
GEWICHT = np.ones(64); GEWICHT[[2, 7, 9, 12, 16, 22, 25, 27, 28, 33, 34, 35, 37, 39]] = [0.35, 0.12, 0.05, 0.3, 0.25, 0.15, 0.4, 0.5, 0.2, 0.35, 0.35, 0.2, 0.3, 0.2]; GEWICHT[[3, 4, 5, 6, 10, 11, 14, 26, 31, 36]] = 0.5
def einfach(q, ziel, fehler=0.001, wn=0.05, wg=0.02, rw=0.22, zelle=None, L=4.6): # vereinfachen mit Rücksicht auf Normalen, Materialgrenzen und Gruppen; Lackflächen genau, Verstecktes grob
    # Der Vereinfacher rechnet mit 32 Bit und auf die Größe des Netzes bezogen: bei langen Wagen bliebe die Grenze sonst schon bei 1-2 mm hängen. Darum in kleinen Zellen (Ränder gesperrt, Raster je Runde versetzt).
    q = sauber(q); g = GEWICHT[np.minimum(q.vm, 63)] * np.where(q.vb > 0, rw, 1.0); A = np.column_stack([q.N * g[:, None], q.G]).astype(np.float32); T = q.T.astype(np.int64); _, ort = np.unique(np.round(q.V * 1e5).astype(np.int64), axis=0, return_inverse=True); ort = ort.ravel(); no = ort.max() + 1
    def teil(T, zu, ziel, fehler):
        v, inv = np.unique(T, return_inverse=True); I = inv.ravel().astype(np.uint32); V = q.V[v]; m = V.mean(0); e = float(np.ptp(V, axis=0).max()); W = np.array([wn * L / max(e, 0.05)] * 3 + [wg * L / max(e, 0.05)] * 2, np.float32); D = np.zeros_like(I); er = np.zeros(1, np.float32)
        k = mo.simplify_with_attributes(D, I, (V - m).astype(np.float32).copy(), A[v].copy(), W, vertex_lock=None if zu is None else zu[v].astype(np.uint8), target_index_count=int(ziel) * 3, target_error=float(fehler), options=mo.SIMPLIFY_ERROR_ABSOLUTE, result_error=er); return v[D[:k].reshape(-1, 3).astype(np.int64)], float(er[0])
    sp = np.ptp(q.V, axis=0).max(); z = zelle or 0.85; err = 0; fu = np.zeros(no, bool); fu[ort[q.vb == 2]] = True; mi = np.full(no, 99); ma = np.full(no, -1); np.minimum.at(mi, ort, q.vm); np.maximum.at(ma, ort, q.vm); fu |= mi != ma; runden = [((0, 0, 0), fehler, 1), ((0.5, 0.5, 0.5), fehler, 1), ((0.25, 0.75, 0.3), fehler, 1)] + ([((0, 0.5, 0.2), fehler * 0.35, 0), ((0.6, 0, 0.7), fehler * 0.35, 0)] if fu.any() else [])
    if sp > 1.6 * z:
        for off, f, sperr in runden:
            C = q.V[T].mean(1); c = np.floor((C - q.V.min(0)) / z + off).astype(np.int64); key = c[:, 0] * 4096 + c[:, 1] * 64 + c[:, 2] * 262144; _, c = np.unique(key, return_inverse=True); c = c.ravel(); lo = np.full(no, 1 << 30); hi = np.full(no, -1); o = ort[T]
            for a in range(3): np.minimum.at(lo, o[:, a], c); np.maximum.at(hi, o[:, a], c)
            zu = ((lo != hi) | (fu if sperr else False))[ort]; od = np.argsort(c, kind='stable'); gr = np.split(od, np.where(np.diff(c[od]))[0] + 1); R = [teil(T[k], zu, 1, f) for k in gr]; T = np.vstack([r[0] for r in R]); err = max(err, max(r[1] for r in R))
    if len(T) > ziel or sp <= 1.6 * z:
        f = fehler
        for _ in range(6): # Obergrenze einhalten, notfalls mit etwas gröberer Grenze
            T2, e = teil(T, None, ziel, f); err = max(err, e)
            if len(T2) <= ziel * 1.05 or sp <= 1.6 * z: break
            f *= 1.35
        T = T2
    vm, vb = q.vm, q.vb; r = Netz(q.V, q.N, T, vm[T[:, 0]], q.G, vb[T[:, 0]]); o = sauber(r); o.fehler = err; return o
def verdeckung(q, extra=None, n=48, weit=0.9, boden=True, seed=1, fein=False, mitte=False, klar=(1, 26, 38), hell=(4, 5, 6, 10, 15, 35, 39), fuge=9): # Umgebungsverdeckung je Punkt mit Embree
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    licht = lambda k: ~np.isin(k.m, klar); B = [q.V[q.T[licht(q)]]] + ([extra.V[extra.T[licht(extra)]]] if extra is not None else []) # Glas lässt Licht durch
    if boden: B.append(np.array([[[-9, 0, -9], [9, 0, 9], [9, 0, -9]], [[-9, 0, -9], [-9, 0, 9], [9, 0, 9]]], float))
    sc = rs.EmbreeScene(); TriangleMesh(sc, np.vstack(B).astype(np.float32)); rg = np.random.default_rng(seed); k = np.arange(n) + 0.5; ph = np.pi * (1 + 5 ** 0.5) * k; cz = np.sqrt(1 - k / n); L = np.stack([np.cos(ph) * np.sqrt(k / n), np.sin(ph) * np.sqrt(k / n), cz], 1)
    def rechne(O, N):
        h = np.where(np.abs(N[:, :1]) < 0.7, [[1., 0, 0]], [[0, 1., 0]]); t = norm(np.cross(N, h)); b = np.cross(N, t); ao = np.zeros(len(N)); nah = np.zeros(len(N)); O = (O + N * 0.004).astype(np.float32)
        for d in L: D = (t * d[0] + b * d[1] + N * d[2]).astype(np.float32); r = sc.run(O, D, query='DISTANCE'); ao += np.clip(r / weit, 0, 1) ** 0.7; nah += r < 0.012
        return ao / n, nah / n
    N = q.N; C = q.V[q.T].mean(1); of = np.zeros((len(N), 3)); za = np.zeros(len(N)) # Messpunkt leicht ins Innere der angrenzenden Dreiecke rücken, sonst verdunkeln Kanten ganze Flächen
    for j in range(3): e = C - q.V[q.T[:, j]]; e *= np.minimum(1, 0.03 / np.maximum(np.linalg.norm(e, axis=1), 1e-9))[:, None]; np.add.at(of, q.T[:, j], e); np.add.at(za, q.T[:, j], 1)
    ao, nah = rechne(q.V + of / np.maximum(za, 1)[:, None], N); zu = (nah > 0.5) & (q.vb != 2) & (q.vm != fuge)
    if mitte and zu.any(): # große Tafeln, deren Ecken unter Rahmen liegen: Mittelpunkte der angrenzenden Dreiecke zählen
        f = np.where(zu[q.T].any(1))[0]; aoF, zF = rechne(C[f], norm(N[q.T[f]].sum(1))); g = zF < 0.5; w = np.linalg.norm(np.cross(q.V[q.T[f, 1]] - q.V[q.T[f, 0]], q.V[q.T[f, 2]] - q.V[q.T[f, 0]]), axis=1) * g; su = np.zeros(len(N)); an = np.zeros(len(N))
        for j in range(3): np.add.at(su, q.T[f, j], aoF * w); np.add.at(an, q.T[f, j], w)
        j = zu & (an > 1e-9); ao[j] = su[j] / an[j]; zu &= ~j
    if zu.any(): # unter anderen Teilen verborgene Punkte bekommen den Wert ihrer sichtbaren Nachbarn, sonst laufen dunkle Streifen in die Fläche
        E = np.vstack([q.T[:, [0, 1]], q.T[:, [1, 2]], q.T[:, [2, 0]]]); E = np.vstack([E, E[:, ::-1]]); gut = ~zu
        for _ in range(10):
            k = gut[E[:, 0]] & ~gut[E[:, 1]]
            if not k.any(): break
            su = np.bincount(E[k, 1], ao[E[k, 0]], len(ao)); an = np.bincount(E[k, 1], minlength=len(ao)); j = an > 0; ao[j] = su[j] / an[j]; gut |= j
    if fein: q, ao = feiner(q, ao, rechne, **(fein if isinstance(fein, dict) else {}))
    ao = np.where(np.isin(q.vm, hell), np.maximum(ao, 0.62), ao); return (q, ao) if fein else ao
def feiner(q, ao, rechne, runden=4, lang=0.05, stufe=0.08): # lange Kanten teilen, deren Mitte anders verschattet ist als das Mittel der Enden
    for ru in range(runden):
        T = q.T; E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = len(q.V); lo, hi = E.min(1), E.max(1); key, inv = np.unique(lo * n + hi, return_inverse=True); a, b = key // n, key % n; L = np.linalg.norm(q.V[a] - q.V[b], axis=1); M = (q.V[a] + q.V[b]) / 2; N = norm(q.N[a] + q.N[b]); k = np.where(L > lang)[0]
        if not len(k): break
        aoM, zM = rechne(M[k], N[k]); mi = (ao[a[k]] + ao[b[k]]) / 2; aoM = np.where(zM > 0.5, mi, aoM); teil = np.zeros(len(key), bool); teil[k] = (np.abs(aoM - mi) > stufe) | ((ru < 2) & (L[k] > 0.35) & (np.minimum(ao[a[k]], ao[b[k]]) < 0.85))
        # gleiche Kante mit anderen Punkten (Materialgrenze, Naht) gemeinsam teilen
        kp = np.round(M * 2e4).astype(np.int64); _, g = np.unique(kp, axis=0, return_inverse=True); g = g.ravel(); w = np.zeros(g.max() + 1, bool); w[g[teil]] = True; teil = w[g]; i = np.where(teil)[0]
        if not len(i): break
        am = np.empty(len(key)); am[k] = aoM; f = teil.copy(); f[k] = False; r = np.where(f)[0]
        if len(r): am[r] = (ao[a[r]] + ao[b[r]]) / 2
        neu = np.full(len(key), -1); neu[i] = n + np.arange(len(i)); V = np.vstack([q.V, M[i]]); NN = np.vstack([q.N, N[i]]); G = np.vstack([q.G, (q.G[a[i]] + q.G[b[i]]) / 2]); vm = np.concatenate([q.vm, q.vm[a[i]]]); vb = np.concatenate([q.vb, q.vb[a[i]]]); ao = np.concatenate([ao, am[i]]); e = neu[inv.reshape(3, -1).T]; o, om, ob = [], [], []; z = (e >= 0).sum(1)
        k0 = z == 0; o.append(T[k0]); om.append(q.m[k0]); ob.append(q.b[k0])
        for j in range(3): # eine Kante geteilt: j
            s = (z == 1) & (e[:, j] >= 0); t = T[s]; x, y, w_ = t[:, j], t[:, (j + 1) % 3], t[:, (j + 2) % 3]; m = e[s, j]; o += [np.stack([x, m, w_], 1), np.stack([m, y, w_], 1)]; om += [q.m[s]] * 2; ob += [q.b[s]] * 2
        for j in range(3): # zwei Kanten geteilt: j und j + 1, gemeinsame Ecke y
            s = (z == 2) & (e[:, (j + 2) % 3] < 0); t = T[s]; x, y, w_ = t[:, j], t[:, (j + 1) % 3], t[:, (j + 2) % 3]; m, p = e[s, j], e[s, (j + 1) % 3]; o += [np.stack([m, y, p], 1), np.stack([x, m, p], 1), np.stack([x, p, w_], 1)]; om += [q.m[s]] * 3; ob += [q.b[s]] * 3
        s = z == 3; t = T[s]; m = e[s]; o += [np.stack([t[:, 0], m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], t[:, 1], m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], t[:, 2]], 1), m]; om += [q.m[s]] * 4; ob += [q.b[s]] * 4
        r = Netz(V, NN, np.vstack(o), np.concatenate(om), G, np.concatenate(ob)); r.vm, r.vb = vm, vb; q = r
    return q, ao
def packe(q, ao): # gleiches Format wie tools/mesher.mjs: pack
    V = q.V; lo, hi = V.min(0), V.max(0); n = len(V); P = np.round((V - lo) / np.where(hi > lo, hi - lo, 1) * 65535).astype('<u2'); N = q.N / np.maximum(np.abs(q.N).sum(1, keepdims=True), 1e-9); x, y, z = N.T; o = np.where((z < 0)[:, None], np.stack([(1 - np.abs(y)) * np.where(x >= 0, 1, -1), (1 - np.abs(x)) * np.where(y >= 0, 1, -1)], 1), np.stack([x, y], 1)); O = np.round(o * 32767).astype('<i2'); wide = n > 65535
    b = P.tobytes() + O.tobytes() + q.vm.astype('u1').tobytes() + np.round(np.clip(ao, 0, 1) * 255).astype('u1').tobytes() + np.round(np.clip(q.G, 0, 1) * 255).astype('u1').tobytes() + q.T.astype('<u4' if wide else '<u2').tobytes()
    return dict(n=n, t=len(q.T), lo=[round(float(v), 5) for v in lo], hi=[round(float(v), 5) for v in hi], wide=int(wide), skin=0, gl=1, bytes=base64.b64encode(b).decode())
