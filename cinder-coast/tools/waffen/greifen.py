# Griffe: legt die Hand der jeweiligen Figur so an die Waffe, dass Ballen und Fingerkuppen aufliegen und nichts eindringt.
# python greifen.py <haende.json> <ziel.json> [figur,figur…] [waffe…]     (haende.json von hand_export.mjs)
import sys, os, json, time, numpy as np, multiprocessing as mp
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H_ = .001                                                                       # Rasterweite 1 mm
class Feld: # vorzeichenbehafteter Abstand zu geschlossenen Körpern (Einheiten: m)
    def __init__(s, lo, hi): s.lo = np.asarray(lo, float); s.n = np.ceil((np.asarray(hi) - s.lo) / H_).astype(int); s.d = np.zeros((s.n[0] + 1, s.n[1], s.n[2]), np.int16)
    def dazu(s, V, T): # Windungszahl je Säule entlang x
        V = (V - s.lo) / H_ + np.array([.0, .137, .213]); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; a, b = np.minimum(np.minimum(A, B), C), np.maximum(np.maximum(A, B), C); de = (B[:, 1] - A[:, 1]) * (C[:, 2] - A[:, 2]) - (B[:, 2] - A[:, 2]) * (C[:, 1] - A[:, 1]); ok = (np.abs(de) > 1e-9) & (b[:, 1] > 0) & (b[:, 2] > 0) & (a[:, 1] < s.n[1] - 1) & (a[:, 2] < s.n[2] - 1)
        for i in np.where(ok)[0]:
            y = np.arange(max(0, int(np.ceil(a[i, 1]))), min(s.n[1] - 1, int(np.floor(b[i, 1]))) + 1); z = np.arange(max(0, int(np.ceil(a[i, 2]))), min(s.n[2] - 1, int(np.floor(b[i, 2]))) + 1)
            if not len(y) or not len(z): continue
            Y, Z = np.meshgrid(y, z, indexing='ij'); u = ((Y - A[i, 1]) * (C[i, 2] - A[i, 2]) - (Z - A[i, 2]) * (C[i, 1] - A[i, 1])) / de[i]; v = ((B[i, 1] - A[i, 1]) * (Z - A[i, 2]) - (B[i, 2] - A[i, 2]) * (Y - A[i, 1])) / de[i]; m = (u >= 0) & (v >= 0) & (u + v <= 1)
            if not m.any(): continue
            x = A[i, 0] + u[m] * (B[i, 0] - A[i, 0]) + v[m] * (C[i, 0] - A[i, 0]); np.add.at(s.d, (np.clip(np.ceil(x), 0, s.n[0]).astype(int), Y[m], Z[m]), -1 if de[i] > 0 else 1)
        return s
    def fertig(s): inn = np.cumsum(s.d, 0)[:-1] > 0; s.inn = inn; s.f = (np.where(inn, -(edt(inn) - .5), edt(~inn) - .5) * H_).astype(np.float32); return s
    def __call__(s, P): return map_coordinates(s.f, ((P - s.lo) / H_ + np.array([-.5, .137, .213])).T, order=1, mode='nearest')
def dreh(J, a, w): # 4x4-Drehung um Punkt J, Achse a
    c, s = np.cos(w), np.sin(w); x, y, z = a; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); R = np.eye(3) + s * K + (1 - c) * K @ K; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = J - R @ J; return M
def rvec(r): w = np.linalg.norm(r); return dreh(np.zeros(3), r / w, w)[:3, :3] if w > 1e-9 else np.eye(3)
class Hand:
    def __init__(s, d, seite, dichte=.0042):
        s.s = seite; h = d['L' if seite > 0 else 'R']; s.P = np.array(h['P']); s.N = np.array(h['N']); s.X = np.array(h['X']); s.W = np.array(h['W']); s.A = np.array(h['A']); s.T = np.array(h['idx']); s.f = np.array(h['f']); s.q = np.array(h['q']); s.tip = np.array(h['tip']); s.pal = s.A[:, 0] / 255.; s.ge = s.A[:, 1]
        s.D = np.zeros((len(s.P), 16)); np.add.at(s.D, (np.arange(len(s.P))[:, None], s.X), s.W); fw = s.D[:, :15].reshape(-1, 5, 3); s.fing = np.where(fw.sum((1, 2)) > .5, fw.sum(2).argmax(1), -1); s.glied = np.where(s.fing >= 0, fw[np.arange(len(fw)), np.maximum(s.fing, 0)].argmax(1), -1)
        # ausgedünnte Punkte für die Rechnung, ohne Unterarm
        hand = s.P[:, 1] > .012; k = np.floor(s.P / dichte).astype(int); _, i = np.unique(k, axis=0, return_index=True); s.i = np.array([j for j in i if hand[j]]); s.p4 = np.column_stack([s.P, np.ones(len(s.P))])
        # Auflageflächen: Kuppen je Fingerglied, Ballen, Daumengabel
        s.pad = {}; innen = s.pal > .62; e = np.arange(len(s.P))
        for f in range(5):
            for g in range(3): q = e[(s.fing == f) & (s.glied == g) & innen]; s.pad[(f, g)] = q[::max(1, len(q) // 40)]
        ha = (s.fing < 0) & innen & (s.P[:, 1] > .012) & (s.P[:, 1] < .115); zd = s.P[:, 2]; s.ballen = {'daumen': e[ha & (zd > .012)][::4], 'klein': e[ha & (zd < -.008) & (s.P[:, 1] < .075)][::4], 'mitte': e[ha & (s.P[:, 1] > .06)][::4]}; zg = s.f[3, :3] * .55 + s.f[1, :3] * .45; s.ballen['gabel'] = e[(np.linalg.norm(s.P - zg - np.array([-.004 * s.s * -1, 0, .004]), axis=1) < .017)][::2]
        hf = e[ha]; s.flae = s.P[hf[::max(1, len(hf) // 70)]]
        J = s.f[:, :3]; s.J = [np.vstack([J[f * 3:f * 3 + 3], s.P[(s.fing == f) & (s.glied == 2)][np.argmax(s.P[(s.fing == f) & (s.glied == 2)] @ (J[f * 3 + 2] - J[f * 3 + 1]))]]) for f in range(5)]; s.r = np.array([[.0112, .0098, .0085], [.0092, .0086, .0074], [.0092, .0086, .0074], [.0088, .0079, .0069], [.0076, .0068, .006]])
    def knochen(s, fi):
        M = np.zeros((16, 4, 4)); M[15] = np.eye(4)
        for f in range(5):
            B = dreh(s.q[f, :3], s.q[f, 3:], fi[15 + f]); B = B @ dreh(s.q[5, :3], s.q[5, 3:], fi[20]) if f == 0 else B
            for g in range(3): B = B @ dreh(s.f[f * 3 + g, :3], s.f[f * 3 + g, 3:], fi[f * 3 + g]); M[f * 3 + g] = B
        return M
    def haut(s, M, i=None): D, p = (s.D, s.p4) if i is None else (s.D[i], s.p4[i]); return np.einsum('nb,bij,nj->ni', D, M[:, :3], p, optimize=True)
    def flach(s, M, i): D, p = s.D[i], s.p4[i]; return ((D @ M[:, :3].reshape(16, 12)).reshape(-1, 3, 4) @ p[:, :, None])[:, :, 0]
FI0 = lambda c, z, d: np.array([.12 + d * .2, d * .32, d * .45] + sum([[k * .86 - .06 * np.clip(1.4 - k, 0, 1), k * 1.02, k * .62] for k in (z, c, c, c)], []) + [0.] * 6)
UG = np.array([-.5, -.35, -.25] + [-.25, 0., 0.] * 4 + [-.75, -.28, -.16, -.16, -.24] + [-.7]); OG = np.array([.95, .95, 1.2] + [1.62, 1.85, 1.25] * 4 + [.75, .22, .14, .18, .3] + [.7])
def basis(F, u): F = np.asarray(F, float); u = np.asarray(u, float); F = F - u * (F @ u) / (u @ u); F /= np.linalg.norm(F); u = u / np.linalg.norm(u); return np.column_stack([np.cross(F, u), F, u])
def loese(hand, feld, start, ziel, runden=(2, 1)): # start: (T, u, F, r, fi0); ziel: Gewichte und Zielpunkte
    T, u, F, r, fi0 = start; s = hand.s; B0 = basis(F, u); n = B0[:, 0] * s; w0 = np.asarray(T, float) - B0[:, 1] * .078 - n * (r + .012); fi0 = np.clip(np.asarray(fi0, float), UG + 1e-3, OG - 1e-3); alle = hand.i; pads = list(hand.pad.items()); bal = ziel.get('ballen', dict(daumen=.5, klein=.6, mitte=.6)); paare = [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4)]; wf = ziel.get('kuppen', np.ones((5, 3)))
    ix = [alle] + [p for _, p in pads] + [hand.ballen[k] for k in bal]; gr = np.cumsum([0] + [len(x) for x in ix]); I = np.concatenate(ix); sg = np.array([[0, 1], [1, 2], [2, 3]]); tt = np.linspace(0, 1, 5)
    kf = ziel.get('kontakt'); ru = ziel.get('ruhe', 1.); pz = ziel.get('punkte', []); wfest = np.array(ziel.get('fest', (220., 220., 220.))); wdreh = np.array(ziel.get('drehfest', (3.2, 3.2, 3.2)))
    def welt(x): R = rvec(x[:3]) @ B0; return R, w0 + x[3:6] / 100, hand.knochen(x[6:])
    def rest(x, voll=False):
        R, w, M = welt(x); P = hand.flach(M, I) @ R.T + w; d = feld(P) * 1000; o = []; a = d[:gr[1]]; d = d if kf is None else np.concatenate([a, kf(P[gr[1]:]) * 1000]); o.append(np.minimum(a + ziel.get('weich', .6), 0) * ziel.get('hart', 1.3))
        k = 1; ko = []
        for (f, g), p in pads:
            if len(p): q = np.sort(d[gr[k]:gr[k + 1]])[:max(3, len(p) // 3)].mean(); ko.append(wf[f][g] * .55 * min(max(q - .2, 0), 22))
            k += 1
        for name in bal: q = np.sort(d[gr[k]:gr[k + 1]])[:max(6, int(len(ix[k]) * .45))].mean(); ko.append(bal[name] * 1.5 * min(max(q - .2, 0), 30)); k += 1
        o.append(np.array(ko) * 1.6); fi = x[6:]; o.append((fi - fi0) * ru * np.array([1.2, 1.1, 1.0] + [.55, .5, .9] * 4 + [2.2, 3, 5, 5, 3.4] + [2.4])); G = fi[3:15].reshape(4, 3); o.append(((G[:, 2] - .66 * G[:, 1]) * 2.2)); o.append(((G[1:, :2] - G[:-1, :2]) * ziel.get('gleich', 1.1) * (np.array([.2 if ziel.get('abzug') else 1, 1, 1])[:, None])).ravel()); o.append(x[:3] * wdreh); o.append(x[3:6] / 100 * wfest)
        # Finger gegen Finger
        S = [np.einsum('gij,gj->gi', M[[f * 3, f * 3, f * 3 + 1, f * 3 + 2]][:, :3], np.column_stack([hand.J[f], np.ones(4)])) for f in range(5)]; Q = [(S[f][:-1, None] * (1 - tt[None, :, None]) + S[f][1:, None] * tt[None, :, None]) for f in range(5)]; kk = []
        for a_, b_ in paare: dd = np.linalg.norm(Q[a_][:, :, None, None] - Q[b_][None, None], axis=-1).min((1, 3)) - (hand.r[a_][:, None] + hand.r[b_][None]) * .93; kk.append(np.minimum(dd, 0).ravel() * 900)
        for f in range(1, 5): dd = np.linalg.norm(Q[f][1:, :, None] - hand.flae[None, None], axis=-1).min((1, 2)) - hand.r[f][1:]; kk.append(np.minimum(dd + .0015, 0) * 500)
        o.append(np.concatenate(kk))
        for f, g, zp, gw in pz: p = hand.pad[(f, g)]; o.append((hand.flach(M, p).mean(0) @ R.T + w - zp) * 1000 * gw)
        if voll: j = int(a.argmin()); return dict(tief=max(0, -a.min()), wo=(int(hand.fing[alle[j]]), int(hand.glied[alle[j]]), np.round(P[j] * 1000).astype(int).tolist()), sum=float(np.maximum(-a - 1, 0).mean()), kontakt=np.array(ko), R=R, w=w, M=M)
        return np.concatenate(o)
    lo = np.concatenate([[-1.1] * 3, [-5.] * 3, UG]); hi = np.concatenate([[1.1] * 3, [5.] * 3, OG]); sk = np.array([.2] * 3 + [1.] * 3 + [.3] * 21); best = None; al = alle; starts = ziel.get('starts', [(0, 0, 0, 0, 0, 0)]); lang = []
    beug = np.array([0] * 3 + [1.] * 12 + [0] * 6)
    for d_, b_ in [(d_, b_) for d_ in starts for b_ in (ziel.get('beugen', (1.,)) if len(starts) > 1 else (1.,))]: x0 = np.clip(np.concatenate([np.asarray(d_, float), fi0 * (1 + beug * (b_ - 1))]), lo + 1e-4, hi - 1e-4); q = least_squares(rest, x0, bounds=(lo, hi), x_scale=sk, diff_step=2e-3, max_nfev=12 if len(starts) > 1 else 40); lang.append(q)
    lang.sort(key=lambda q: q.cost); best = lang[0]
    if len(starts) > 1:
        for q in lang[:2]: q = least_squares(rest, q.x, bounds=(lo, hi), x_scale=sk, diff_step=2e-3, max_nfev=30); best = q if q.cost < best.cost else best
    # Finger einzeln nachfassen: aus mehreren Beugungen heraus schließen, dann alles zusammen glätten
    xb, kb = best.x.copy(), best.cost
    for lauf in range(ziel.get('nach', 1)):
        for f in range(5):
            ix_ = np.array([6 + f * 3, 7 + f * 3, 8 + f * 3, 21 + f] + ([26] if f == 0 else [])); nur = lambda y: rest(np.concatenate([xb[:0], np.where(np.isin(np.arange(27), ix_), np.bincount(ix_, y, 27), xb)]))
            for da in [(0, 0, 0), (-.35, -.3, -.2), (.35, .3, .2), (-.3, .45, .3)] + ([tuple(xb[6 + g * 3:9 + g * 3] - xb[6 + f * 3:9 + f * 3]) for g in (f - 1, f + 1) if 0 < g < 5 and not (ziel.get('abzug') and 1 in (f, g))] if f else []):
                y0 = np.clip(xb[ix_] + np.array([*da, 0, 0][:len(ix_)]), lo[ix_] + 1e-4, hi[ix_] - 1e-4); q = least_squares(nur, y0, bounds=(lo[ix_], hi[ix_]), x_scale=.3, diff_step=2e-3, max_nfev=9)
                if q.cost < kb - 1e-3: kb = q.cost; xb = xb.copy(); xb[ix_] = q.x
        q = least_squares(rest, np.clip(xb, lo + 1e-4, hi - 1e-4), bounds=(lo, hi), x_scale=sk, diff_step=2e-3, max_nfev=14)
        if q.cost < kb: xb, kb = q.x, q.cost
    best.x, best.cost = xb, kb
    e = rest(best.x, True); e['x'] = best.x; e['kosten'] = best.cost; e['fi'] = best.x[6:]; R, w = e['R'], e['w']; n = R[:, 0] * s; e['griff'] = [*(w + R[:, 1] * .078 + n * .0285), *R[:, 2], *R[:, 1], .0165]; return e
def netz(e, hand): return hand.haut(e['M']) @ e['R'].T + e['w']
def bild(teile, datei, blicke, px=420, mm=.24, mitte=(0, 0, .03)): # einfache Ansicht mit Embree
    import trimesh; from PIL import Image
    V = np.vstack([v for v, _, _ in teile]); o = np.cumsum([0] + [len(v) for v, _, _ in teile]); T = np.vstack([t + o[i] for i, (_, t, _) in enumerate(teile)]); C = np.vstack([np.tile(c, (len(t), 1)) for _, t, c in teile]); m = trimesh.Trimesh(V, T, process=False); from trimesh.ray.ray_pyembree import RayMeshIntersector; ri = RayMeshIntersector(m); FN = m.face_normals; VN = np.zeros_like(V); [np.add.at(VN, T[:, k], np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])) for k in range(3)]; VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-12; out = []
    for b in blicke:
        z = -np.asarray(b, float) / np.linalg.norm(b); up = np.array([0, 1., 0]) if abs(z[1]) < .9 else np.array([0, 0, 1.]); x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(x, z); g = (np.arange(px) / px - .5) * mm; X, Y = np.meshgrid(g, -g); O = np.asarray(mitte) + X[..., None] * x + Y[..., None] * y - z * .6; O = O.reshape(-1, 3); D = np.tile(z, (len(O), 1)); loc, ir, it = ri.intersects_location(O, D, multiple_hits=False); im = np.full((px * px, 3), .06)
        if len(ir): ba = trimesh.triangles.points_to_barycentric(V[T[it]], loc); n = (VN[T[it]] * ba[..., None]).sum(1); n *= -np.sign((n @ z))[:, None]; L = -z * .5 + y * .75 - x * .5; L /= np.linalg.norm(L); im[ir] = C[it] * (np.clip(n @ L, 0, 1) * .8 + .22)[:, None]
        out.append(im.reshape(px, px, 3))
    Image.fromarray((np.clip(np.concatenate(out, 1), 0, 1) ** .7 * 255).astype(np.uint8)).save(datei)
# ---- Waffen ----
def teile(name, L=1, nur=None):
    import bau; T = bau.ART[name](L); V, F, o = [], [], 0
    for k, b in T.items():
        if k in ('.geschoss',) or (nur and k != nur): continue
        q = b.fertig(); V.append(q.V * .001); F.append(q.T + o); o += len(q.V)
    return np.vstack(V), np.vstack(F)
# Lage der rechten Hand zum Start: wie griffe.js
def rechts0(ra, k=.55, p=(.001, .014, .004), f=(-.2, 0, 1), c=1.36, d=.75): a = np.radians(ra) * k; C, S = np.cos(a), np.sin(a); return (p, (0, C, S), (f[0], -S, C), .0165, FI0(c, .9, d))
RA = dict(zitter=15, korv=17, basalt=21, wespe=15, brandung=30, falke=22, habicht=20, nebel=14, krater=14)
AB = dict(korv=(.0445, .031), basalt=(.043, .027), zitter=(.0405, .032), wespe=(.045, .028), brandung=(.039, .024), falke=(.046, .0215), habicht=(.045, .0215), nebel=(.045, .0215), krater=(.045, .0215)) # Vorderseite des Abzugs (z, y)
DAUM = dict(korv=(.0135, .0475, .040), basalt=(.0125, .046, .030), zitter=(.016, .043, .030), wespe=(.017, .026, .016), brandung=(.017, .012, .030), falke=(.0165, .022, .014), habicht=(.017, .022, .014), nebel=(.017, .024, .016), krater=(.017, .022, .014)) # Daumenkuppe links am Rahmen oder um den Griff
def linear(*x): return np.array(x, float)
def voll_feld(F1, *netze): # Waffe und schon gesetzte Hände zusammen
    F = Feld.__new__(Feld); F.lo, F.n = F1.lo, F1.n; F.d = np.diff(np.pad(F1.inn, ((1, 1), (0, 0), (0, 0))).astype(np.int8), axis=0).astype(np.int16)
    for V, T in netze: F.dazu(V, T)
    return F.fertig()
def text(k, e): return f" {k} tief {e['tief']:.1f} {e['wo']} Kontakt {np.array2string(np.round(e['kontakt']), precision=0, suppress_small=True, max_line_width=300)} w {np.round(e['x'][:6], 2)}"
def zeige(hand, F, e, y, z, hx): # gestreckter Zeigefinger seitlich am Rahmen, Rest der Hand bleibt
    fi = np.array(e['fi']); ix = [3, 4, 5, 16]; R, w = e['R'], e['w']; al = np.where(hand.fing == 1)[0][::7]; pads = [hand.pad[(1, g)] for g in range(3)]
    def rest(x, voll=0):
        f = fi.copy(); f[ix] = x; M = hand.knochen(f); d = F(hand.flach(M, al) @ R.T + w) * 1000; o = [np.minimum(d + .5, 0) * 1.3]; t = (hand.flach(M, pads[2]).mean(0) @ R.T + w) * 1000
        o.append(np.array([np.clip(np.sort(F(hand.flach(M, p) @ R.T + w) * 1000)[:8].mean() - .2, 0, 25) * .9 for p in pads])); o.append(np.array([(t[1] - y) * .35, min(t[2] - z, 0) * .3, max(t[0] + hx - 2, 0) * 1.2])); o.append((x - np.array([.2, .22, .12, 0])) * np.array([.8, 1.6, 2, 2])); return np.concatenate(o) if not voll else (max(0, -d.min()), t)
    best = None
    for x0 in ([.3, .25, .15, .1], [.05, .2, .15, .2], [.5, .3, .2, 0]): q = least_squares(rest, x0, bounds=([-.4, 0, -.05, -.3], [1.2, 1.2, .9, .24]), diff_step=2e-3, max_nfev=40); best = q if best is None or q.cost < best.cost else best
    return best.x, rest(best.x, 1)
def links0(name, sup, ra):
    a = np.radians(ra); C, S = np.cos(a), np.sin(a)
    if name in ('korv', 'basalt', 'zitter'): B = rvec(np.array([-.2, -.06, -.29])) @ basis((-.3, -S - .12, C), (.1, C, S)); return ((.0128, -.024, .006), B[:, 2], B[:, 1], .026, FI0(1.12, 1.05, .25))
    if name == 'krater': return ((0, sup[0], sup[1]), (0, 1, 0), (-.2, 0, 1), .0165, FI0(1.35, 1.35, .9))
    u = np.array([.5, .22, .84]); u /= np.linalg.norm(u); f = np.array([-.84, .1, .53]); f -= u * (f @ u); f /= np.linalg.norm(f); n = np.cross(f, u); r = .0235; q = np.array([.07, sup[0] - r - .0215, sup[1] - .045]); return (q + f * .078 + n * (r + .012), u, f, r, FI0(1.2, 1.15, .7))
MG = dict(korv=(-.066, -.018, 17), wespe=(-.075, .128, 0), falke=(-.055, .132, 6), habicht=(-.02, .12, 0), nebel=(-.016, .1, 0))
def magazin0(name): y, z, w = MG[name]; a = np.radians(w); C, S = np.cos(a), np.sin(a); return ((.002, y, z), (.25, C, S), (-.55, -S, C), .021, FI0(1.0, .95, .8)) if name == 'korv' else ((0, y, z), (.12, C, S), (-.3, -S, C), .02, FI0(1.1, 1.05, .9))
SUP = dict(wespe=(.032, .172), brandung=(.051, .315), falke=(.0685, .25), habicht=(.0635, .275), nebel=(.0535, .255), krater=(.002, .24))
LDAUM = dict(korv=(.0145, .0545, .066), basalt=(.0135, .050, .058), zitter=(.022, .046, .060))
SEIT = dict(korv=14.2, basalt=9.5, zitter=17, wespe=15, brandung=16, falke=16, habicht=15, nebel=19.5, krater=16) # halbe Breite des Rahmens über dem Abzug
NAH = dict(messer=(.0115, 0), schlaeger=(.0135, 1), brecheisen=(.010, 1)); WURF = dict(granate=.026, rauch=.026, blend=.026, flasche=.029)
def aufgabe(a):
    name, wer, vor = a; t0 = time.time(); HD = json.load(open(sys.argv[1]))[wer]; V, T = teile(name); r = {}; R_, L_ = Hand(HD, -1), Hand(HD, 1); txt = f'{wer:6s} {name:8s}'; bilder = [(V, T, (.35, .38, .42))]; x0 = lambda k, st: [tuple(vor[k + 'x'][:6])] if vor else st; f0 = lambda k, f: np.array(vor[k][10:31]) if vor else f; schon = lambda k, st: (*st[:4], f0(k, st[4]))
    if name in RA:
        pist = name in ('korv', 'basalt', 'zitter'); F1 = Feld([-.075, -.135, -.13], [.075, .10, .17]).dazu(V, T).fertig(); zi = linear(0, AB[name][1], AB[name][0] + .003)
        ku = np.ones((5, 3)); ku[1] = (.3, 0, 0); ku[0] = (0, .3, .7); st = schon('r', rechts0(RA[name], p=(.001, .016, .001) if pist else (.001, .017, .0), d=.45 if pist else 1.0))
        z = dict(abzug=1, kuppen=ku, punkte=[(1, 2, zi, .9), (0, 2, linear(*DAUM[name]), .25), (0, 1, linear(*DAUM[name]) + (linear(.003, -.006, -.030) if pist else linear(.003, .008, -.024)), .16)], ballen=dict(daumen=.5, klein=.9, mitte=.8, gabel=1.5), starts=x0('r', [(0, 0, a_, 0, y_, z_) for a_ in (0, -.25) for y_ in (-3.2, -2., -.8) for z_ in (-1.2, 0)])); e = loese(R_, F1, st, z); r['r'] = e['griff'] + list(e['fi']); r['rx'] = list(e['x'][:6]); txt += '\n   ' + text('r', e); X1 = netz(e, R_)
        zf, (zt, zp) = zeige(R_, F1, e, AB[name][1] * 1000 + (17 if pist else 19), AB[name][0] * 1000 + 30, SEIT[name]); r['z'] = list(zf); txt += f"\n    z tief {zt:.1f} Kuppe {np.round(zp)}"; e2 = dict(e); f_ = e['fi'].copy(); f_[[3, 4, 5, 16]] = zf; e2['M'] = R_.knochen(f_); X1z = netz(e2, R_); bilder.append((X1z if ZEIG else X1, R_.T, (.85, .6, .48)))
        # linke Hand: bei Pistolen über die rechte gelegt, sonst unter dem Vorderschaft
        sup = SUP.get(name, (0, 0)); st = schon('l', links0(name, sup, RA[name]))
        if pist: F2 = voll_feld(F1, (X1, R_.T)); ku = np.ones((5, 3)); ku[0] = (0, .3, .7); z = dict(kuppen=ku * .8, gleich=2.0, punkte=[(0, 2, linear(*LDAUM[name]), .25), (0, 1, linear(*LDAUM[name]) + linear(.004, -.008, -.034), .15)], ballen=dict(daumen=1., klein=.7, mitte=.6), starts=x0('l', [(0, a_, 0, x_, y_, z_) for a_ in (0, .25) for x_ in (0, 1.2) for y_ in (-.8, .6) for z_ in (-.6, .8)]), fest=(150, 170, 150), drehfest=(3.4, 3, 3.4))
        elif name == 'krater': F2 = Feld([-.075, sup[0] - .11, sup[1] - .13], [.075, sup[0] + .1, sup[1] + .12]).dazu(V, T).fertig(); ku = np.ones((5, 3)); z = dict(kuppen=ku, starts=x0('l', [(0, 0, a_, 0, y_, z_) for a_ in (0, .25) for y_ in (-1.5, 0) for z_ in (-1, 0)]))
        else: F2 = Feld([-.09, sup[0] - .12, sup[1] - .15], [.10, sup[0] + .08, sup[1] + .12]).dazu(V, T).fertig(); ku = np.ones((5, 3)); ku[:, 0] = .6; z = dict(kuppen=ku, gleich=3.4, beugen=(.55, .95), ballen=dict(daumen=.6, klein=.7, mitte=1.), starts=x0('l', [(.12, 0, b_, x_, y_, 0) for b_ in (0, .3) for x_ in (0, 1.4) for y_ in (-.3, .8)]), fest=(70, 80, 260), drehfest=(2, 2.4, 2.4))
        e = loese(L_, F2, st, z); r['l'] = e['griff'] + list(e['fi']); r['lx'] = list(e['x'][:6]); txt += '\n   ' + text('l', e); bilder.append((netz(e, L_), L_.T, (.62, .72, .85)))
        if name in MG:
            y, z_, _ = MG[name]; lo, hi = np.array([-.085, y - .13, z_ - .15]), np.array([.085, y + .11, z_ + .11]); F3 = Feld(lo, hi).dazu(V, T).fertig(); F4 = Feld(lo, hi).dazu(*teile(name, nur='.mag')).fertig(); ku = np.ones((5, 3)); ku[:, 0] = .5; z = dict(kontakt=F4, gleich=1.8, kuppen=ku, ballen=dict(daumen=.6, klein=.3, mitte=.9), starts=x0('m', [(0, a_, 0, x_, y_, 0) for a_ in (0, .35) for x_ in (0, .8) for y_ in (-1.6, 0)]), fest=(110, 110, 110), drehfest=(6, 4, 6)); e = loese(L_, F3, schon('m', magazin0(name)), z); r['m'] = e['griff'] + list(e['fi']); r['mx'] = list(e['x'][:6]); txt += '\n   ' + text('m', e); bilder.append((netz(e, L_), L_.T, (.55, .8, .6)))
            if ZEIG == 2: bilder = [bilder[0], bilder[-1]]
    elif name in NAH:
        gr, zwei = NAH[name]; F1 = Feld([-.08, -.09, -.20], [.08, .09, .12]).dazu(V, T).fertig(); ku = np.ones((5, 3)); ku[:, 0] = .7; z = dict(kuppen=ku, ballen=dict(daumen=.8, klein=.9, mitte=1.), starts=x0('r', [(0, 0, b_, x_, y_, 0) for b_ in (0, .3) for x_ in (-.55, 0) for y_ in (0, .7)]), fest=(120, 120, 300)); e = loese(R_, F1, schon('r', ((0, 0, 0), (0, 0, 1), (.12, -1, 0), gr, FI0(1.42, 1.42, 1.1))), z); r['r'] = e['griff'] + list(e['fi']); r['rx'] = list(e['x'][:6]); txt += '\n   ' + text('r', e); X1 = netz(e, R_); bilder.append((X1, R_.T, (.85, .6, .48)))
        if zwei: F2 = voll_feld(F1, (X1, R_.T)); z['starts'] = x0('l', [(0, 0, b_, 0, y_, z_) for b_ in (0, -.3) for y_ in (0, .7) for z_ in (0, -.6)]); e = loese(L_, F2, schon('l', ((0, 0, -.092), (0, 0, 1), (-.12, -1, 0), gr, FI0(1.42, 1.42, 1.1))), z); r['l'] = e['griff'] + list(e['fi']); r['lx'] = list(e['x'][:6]); txt += '\n   ' + text('l', e); bilder.append((netz(e, L_), L_.T, (.62, .72, .85)))
    else:
        rr = WURF[name]; F1 = Feld([-.08, -.10, -.09], [.08, .12, .09]).dazu(V, T).fertig(); ku = np.ones((5, 3)); z = dict(kuppen=ku, ballen=dict(daumen=.8, klein=.6, mitte=1.), starts=x0('r', [(0, 0, b_, 0, 0, z_) for b_ in (0, .3) for z_ in (0, .8)]), fest=(120, 260, 120)); e = loese(R_, F1, schon('r', ((0, 0, 0), (0, 1, 0), (0, 0, 1), rr, FI0(1.0, .95, .62))), z); r['r'] = e['griff'] + list(e['fi']); r['rx'] = list(e['x'][:6]); txt += '\n   ' + text('r', e); bilder.append((netz(e, R_), R_.T, (.85, .6, .48)))
    return name, wer, r, bilder, txt, time.time() - t0
ZEIG = int(os.environ.get('ZEIG', 0)); ALLE = list(RA) + list(NAH) + list(WURF)
if __name__ == '__main__':
    if os.environ.get('BILD'): # nur ansehen: greifen.py haende.json bild.png figur waffe
        name, wer, r, B, txt, t = aufgabe((sys.argv[4], sys.argv[3], None)); print(txt, f'{t:.1f} s'); sup = SUP.get(name); bl = [(-1, .1, .1), (1, .1, .1), (.35, .2, 1), (0, -1, .05)]
        if sup: # oben rechte, unten linke Hand
            from PIL import Image; bild(B, sys.argv[2], bl, px=440, mm=.21, mitte=(0, 0, .02)); a_ = Image.open(sys.argv[2]).copy(); bild(B, sys.argv[2], bl, px=440, mm=.24, mitte=(0, *sup)); Image.fromarray(np.concatenate([np.asarray(a_), np.asarray(Image.open(sys.argv[2]))], 0)).save(sys.argv[2])
        else: bild(B, sys.argv[2], bl, px=440, mm=.2, mitte=(0, *MG[name][:2]) if ZEIG == 2 else (0, 0, .02))
        sys.exit()
    HD = list(json.load(open(sys.argv[1]))); wer = (sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != 'alle' else HD); waf = sys.argv[4:] or ALLE; ziel = sys.argv[2]; alt = json.load(open(ziel)) if os.path.exists(ziel) else {}; t = time.time(); erst = 'mann'
    with mp.Pool(int(os.environ.get('KERNE', 4))) as p:
        A = {}
        for n, w, r, B, txt, dt in p.imap_unordered(aufgabe, [(n, erst, None) for n in waf], chunksize=1): A[n] = r; print(txt, f'{dt:.1f} s', flush=True); alt.setdefault(erst, {})[n] = r
        for n, w, r, B, txt, dt in p.imap_unordered(aufgabe, [(n, w, A[n]) for w in wer if w != erst for n in waf], chunksize=1): print(txt, f'{dt:.1f} s', flush=True); alt.setdefault(w, {})[n] = r
    rund = lambda o: {k: rund(v) for k, v in o.items() if not k.endswith('x')} if isinstance(o, dict) else [round(float(x), 4) for x in o]; json.dump(alt, open(ziel + '.voll', 'w')); json.dump(rund(alt), open(ziel, 'w'), separators=(',', ':')); print(f'{time.time() - t:.0f} s, {os.path.getsize(ziel) // 1024} KB')
