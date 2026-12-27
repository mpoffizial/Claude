# Netz-Werkzeuge: Nahtpunkte teilen, vereinfachen, an den Körper binden, Verdeckung, Schneiden
import numpy as np, meshoptimizer as mo, ctypes
from scipy.spatial import cKDTree
from meshoptimizer.simplifier import lib as _lib
_u, _f, _z, _b = ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte)
_SWA = _lib.meshopt_simplifyWithAttributes; _SWA.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, _b, _z, ctypes.c_float, ctypes.c_uint, _f]; _SWA.restype = _z
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def normalen(p, t):
    n = np.zeros_like(p); a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; f = np.cross(b - a, c - a)
    for k in range(3): np.add.at(n, t[:, k], f)
    return nrm(n)
# (Punkt, Texturpunkt) → eigene Eckpunkte; gibt Netz mit src (alter Punkt) zurück
def teilen(pos, tri, tu, uv):
    k = tri.reshape(-1).astype(np.int64) * (len(uv) + 1) + tu.reshape(-1); u, ix, inv = np.unique(k, return_index=True, return_inverse=True)
    src = tri.reshape(-1)[ix]; return dict(src=src, uv=uv[tu.reshape(-1)[ix]], tri=inv.reshape(-1, 3))
def simp(tri, pos, uv, ziel, lock=None, err=1.0, nw=.25, uw=.4, rand=False):
    if len(tri) <= ziel: return tri
    n = normalen(pos, tri); at = np.concatenate([n, uv], 1).astype(np.float32).copy(order='C'); out = np.zeros(tri.size, np.uint32); ix = tri.reshape(-1).astype(np.uint32).copy(); P = pos.astype(np.float32).copy(order='C'); G = np.array([nw] * 3 + [uw] * 2, np.float32); L = None if lock is None else lock.astype(np.uint8).copy()
    p = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); c = _SWA(p(out, ctypes.c_uint), p(ix, ctypes.c_uint), ix.size, p(P, ctypes.c_float), len(P), 12, p(at, ctypes.c_float), 20, p(G, ctypes.c_float), 5, None if L is None else p(L, ctypes.c_ubyte), int(ziel) * 3, err, mo.SIMPLIFY_LOCK_BORDER if rand else 0, None)
    return out[:c].reshape(-1, 3).astype(int)
def grob(tri, pos, ziel):
    out = np.zeros(tri.size, np.uint32); c = mo.simplify_sloppy(out, tri.reshape(-1).astype(np.uint32).copy(), pos.astype(np.float32).copy(order='C'), target_index_count=int(ziel) * 3, target_error=1.0); return out[:c].reshape(-1, 3).astype(int)
def stufe(tri, pos, uv, ziel, **k): # vereinfacht notfalls gröber, wenn Nähte das Zusammenlegen verhindern
    t = simp(tri, pos, uv, ziel, None, 1e3, **k)
    if len(t) <= ziel * 1.35: return t
    _, ix, inv = np.unique(np.round(pos, 4), axis=0, return_index=True, return_inverse=True); w = ix[inv.ravel()][tri]; w = w[(w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 0] != w[:, 2])]; t = simp(w, pos, uv, ziel, None, 1e3, nw=.05, uw=.02)
    if len(t) <= ziel * 1.35: return t
    g = grob(w, pos, ziel); return g if len(g) > ziel * .3 else t
def ordnen(tri, n):
    d = np.zeros(tri.size, np.uint32); mo.optimize_vertex_cache(d, tri.reshape(-1).astype(np.uint32).copy(), vertex_count=n); return d.reshape(-1, 3).astype(int)
# nächster Punkt auf einem Dreiecksnetz: Dreieck, Anteile
def naechster(P, V, T, k=40):
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; tr = cKDTree((A + B + C) / 3); k = min(k, len(T)); _, ix = tr.query(P, k); best = np.full(len(P), 1e9); bi = np.zeros(len(P), int); bw = np.zeros((len(P), 3))
    for j in range(k):
        t = ix[:, j]; a, b, c = A[t], B[t], C[t]; ab, ac, ap = b - a, c - a, P - a; d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1); bp = P - b; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1); cp = P - c; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
        va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2; den = va + vb + vc; den = np.where(np.abs(den) < 1e-20, 1, den); w = np.stack([va, vb, vc], 1) / den[:, None]
        def setw(m, x): w[m] = x[m]
        s = lambda n, d: np.clip(n / np.where(np.abs(d) < 1e-20, 1, d), 0, 1); z = np.zeros(len(P)); o = np.ones(len(P))
        e = s(d4 - d3, (d4 - d3) + (d5 - d6)); setw((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0), np.stack([z, 1 - e, e], 1)); e = s(d2, d2 - d6); setw((vb <= 0) & (d2 >= 0) & (d6 <= 0), np.stack([1 - e, z, e], 1)); e = s(d1, d1 - d3); setw((vc <= 0) & (d1 >= 0) & (d3 <= 0), np.stack([1 - e, e, z], 1))
        setw((d6 >= 0) & (d5 <= d6), np.stack([z, z, o], 1)); setw((d3 >= 0) & (d4 <= d3), np.stack([z, o, z], 1)); setw((d1 <= 0) & (d2 <= 0), np.stack([o, z, z], 1))
        q = a * w[:, :1] + b * w[:, 1:2] + c * w[:, 2:]; d = ((P - q) ** 2).sum(1); m = d < best; best[m] = d[m]; bi[m] = t[m]; bw[m] = w[m]
    return bi, bw, np.sqrt(best)
# Strahlen: Treffer ja/nein innerhalb der Reichweite
class Strahl:
    def __init__(s, V, T):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        s.sc = rs.EmbreeScene(); s.n = len(T)
        if s.n: s.m = TriangleMesh(s.sc, V[T].astype(np.float32))
    def weit(s, o, d, mx):
        if not s.n: return np.full(len(o), 1e9)
        r = s.sc.run(o.astype(np.float32), d.astype(np.float32), query='DISTANCE'); r = np.asarray(r, float); return np.where((r > 0) & (r < mx), r, 1e9)
def kugel(n):
    i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * np.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z); return np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)
def halb(N, n, cosg=0.0): # n Richtungen um jede Normale, cosg = Öffnung
    u = np.arange(n) + .5; ct = np.sqrt(1 - u / n * (1 - cosg * cosg)); st = np.sqrt(1 - ct * ct); a = u * 2.399963; up = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]]); x = nrm(np.cross(up, N)); y = np.cross(N, x)
    return x[:, None] * (np.cos(a) * st)[None, :, None] + y[:, None] * (np.sin(a) * st)[None, :, None] + N[:, None] * ct[None, :, None]
def verdeckt(szenen, P, N, n=32, weit=3.0, eps=.02, cosg=0.0): # Anteil freier Strahlen
    D = halb(N, n, cosg).reshape(-1, 3); O = np.repeat(P + N * eps, n, 0); f = np.ones(len(O))
    for s in szenen: t = s.weit(O, D, weit); f = np.minimum(f, np.where(t < weit, (t / weit) ** 1.0 * .6, 1))
    return f.reshape(-1, n).mean(1)
# mit einer Ebene schneiden: behält die Seite f(p) > 0, Punkte auf der Schnittkante werden gemischt. extra: weitere Punktwerte
def schnitt(m, f):
    d = f(m['pos']); T, TU = m['tri'], m['tu']; pos = list(m['pos']); uv = list(m['uv']); mix = {}; umix = {}; ex = {k: list(v) for k, v in m['ex'].items()} if m.get('ex') else {}
    nT, nU = [], []
    def e(a, b, ua, ub):
        k = (min(a, b), max(a, b)); t = d[a] / (d[a] - d[b])
        if k not in mix:
            mix[k] = len(pos); pos.append(m['pos'][a] * (1 - t) + m['pos'][b] * t)
            for q in ex: ex[q].append(m['ex'][q][a] * (1 - t) + m['ex'][q][b] * t)
        ku = (min(ua, ub), max(ua, ub), k)
        if ku not in umix: umix[ku] = len(uv); uv.append(m['uv'][ua] * (1 - t) + m['uv'][ub] * t)
        return mix[k], umix[ku]
    for t, u in zip(T, TU):
        s = [d[i] > 0 for i in t]; c = sum(s)
        if c == 3: nT.append(t); nU.append(u); continue
        if c == 0: continue
        P, Q = [], []
        for i in range(3):
            j = (i + 1) % 3
            if s[i]: P.append(t[i]); Q.append(u[i])
            if s[i] != s[j]: a, b = e(t[i], t[j], u[i], u[j]); P.append(a); Q.append(b)
        for i in range(1, len(P) - 1): nT.append((P[0], P[i], P[i + 1])); nU.append((Q[0], Q[i], Q[i + 1]))
    r = dict(m, pos=np.array(pos), uv=np.array(uv), tri=np.array(nT, int), tu=np.array(nU, int)); r['ex'] = {k: np.array(v) for k, v in ex.items()}; return kompakt(r)
def kompakt(m):
    u, inv = np.unique(m['tri'].reshape(-1), return_inverse=True); q, iu = np.unique(m['tu'].reshape(-1), return_inverse=True); r = dict(m, pos=m['pos'][u], tri=inv.reshape(-1, 3), uv=m['uv'][q], tu=iu.reshape(-1, 3)); r['ex'] = {k: v[u] for k, v in (m.get('ex') or {}).items()}; return r
def nur(m, sel): return kompakt(dict(m, tri=m['tri'][sel], tu=m['tu'][sel]))
def stuecke(m):
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    t = m['tri']; n = len(m['pos']); a = np.concatenate([t[:, 0], t[:, 1]]); b = np.concatenate([t[:, 1], t[:, 2]]); _, l = cg.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False); return l[t[:, 0]], l
