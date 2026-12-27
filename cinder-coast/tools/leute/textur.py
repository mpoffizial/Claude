# Texturen: Inseln neu packen, Bilder umrechnen, Verdeckung backen, Lücken füllen
import numpy as np, cv2
from scipy import ndimage as nd
from netz import *
def lade(p, gray=False):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED); assert im is not None, p
    if im.ndim == 2: im = np.repeat(im[:, :, None], 3, 2)
    im = im[:, :, [2, 1, 0] + ([3] if im.shape[2] == 4 else [])].astype(np.float32) / 255; return im
def inseln(uv, tu):
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    n = len(uv); a = np.concatenate([tu[:, 0], tu[:, 1]]); b = np.concatenate([tu[:, 1], tu[:, 2]]); k, l = cg.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False); return k, l
# Inseln mit gewünschter Dichte (Texel je dm) in ein Quadrat packen; gewicht(insel) skaliert einzelne Inseln
def packen(m, rand=6, res=1024, gew=None, drehen=True):
    uv, tu, pos, tri = m['uv'], m['tu'], m['pos'], m['tri']; k, l = inseln(uv, tu); fi = l[tu[:, 0]]
    B = []
    for i in range(k):
        s = np.where(fi == i)[0]
        if not len(s): continue
        q = uv[np.unique(tu[s])]; lo, hi = q.min(0), q.max(0); T, U = pos[tri[s]], uv[tu[s]]; a3 = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum(); e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); d = np.sqrt(a3 / max(a2, 1e-12)); g = (gew(pos[tri[s]].reshape(-1, 3), i) if gew else 1.0)
        B.append([i, lo, hi, d * g])
    # überlappende Inseln (gespiegelte Schuhe, Knöpfe) teilen sich den Platz
    grp = []
    for b in B:
        for g in grp:
            a = g[0]
            if np.abs(a[1] - b[1]).max() < .02 and np.abs(a[2] - b[2]).max() < .02: g.append(b); break
        else: grp.append([b])
    R = []
    for g in grp: lo = np.min([b[1] for b in g], 0); hi = np.max([b[2] for b in g], 0); R.append((g, lo, hi, max(b[3] for b in g)))
    def setz(sc):
        it = sorted(range(len(R)), key=lambda i: -max((R[i][2] - R[i][1]) * R[i][3])); sky = np.zeros(res, int); out = {}
        for i in it:
            w, h = (R[i][2] - R[i][1]) * R[i][3] * sc; best = None
            for rot in ((0, 1) if drehen else (0,)):
                a, b = (h, w) if rot else (w, h); a, b = int(np.ceil(a)) + 2 * rand, int(np.ceil(b)) + 2 * rand
                if a > res or b > res: continue
                win = np.lib.stride_tricks.sliding_window_view(sky, a).max(1); x = int(np.argmin(win + np.arange(len(win)) * 1e-4)); y = win[x]
                if y + b <= res and (best is None or y + b < best[0]): best = (y + b, x, y, rot, a, b)
            if best is None: return None
            _, x, y, rot, a, b = best; sky[x:x + a] = y + b; out[i] = (x + rand, y + rand, rot)
        return out
    lo, hi = 1., 4000.
    for _ in range(22):
        mi = (lo * hi) ** .5
        if setz(mi): lo = mi
        else: hi = mi
    P = setz(lo); neu = np.zeros_like(uv); rotv = np.zeros(len(uv), bool)
    for i, (g, l0, h0, d) in enumerate(R):
        x, y, rot = P[i]
        for b in g:
            s = l == b[0]; q = (uv[s] - l0) * d * lo
            if rot: q = np.stack([(h0[1] - l0[1]) * d * lo - q[:, 1], q[:, 0]], 1); rotv[s] = 1
            neu[s] = (q + [x, y]) / res
    return neu, rotv, lo
# Dreiecke in die neue Textur zeichnen: je Bildpunkt Dreieck und Anteile (Zeile 0 = v 1)
def raster(uv, tu, res):
    ti = np.full((res, res), -1, np.int32); ba = np.zeros((res, res, 3), np.float32); P = uv[tu] * res; P[:, :, 1] = res - P[:, :, 1]
    for k, (a, b, c) in enumerate(P):
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, res), min(y1, res)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; mn = np.minimum(np.minimum(w0, w1), w2); e = 1.2 / np.sqrt(abs(d)); alt = ti[y0:y1, x0:x1]; m = (mn >= -1e-4) | ((mn > -e) & (alt < 0))
        if m.any(): W = np.stack([w0, w1, w2], 2); ti[y0:y1, x0:x1][m] = k; ba[y0:y1, x0:x1][m] = W[m]
    return ti, ba
def werte(ti, ba, idx, v): # Punktwerte v je Bildpunkt
    m = ti >= 0; o = np.zeros(ti.shape + (v.shape[1],), np.float32); t = idx[ti[m]]; o[m] = (v[t] * ba[m][:, :, None]).sum(1); return o
def fuellen(im, m):
    if m.all(): return im
    ix = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); return im[ix[0], ix[1]]
def holen(src, uvmap, ti): # Quelle an den alten Texturorten abtasten
    h, w = src.shape[:2]; x = (uvmap[:, :, 0] % 1.0001 * w - .5).astype(np.float32); y = ((1 - uvmap[:, :, 1] % 1.0001) * h - .5).astype(np.float32); return cv2.remap(src.astype(np.float32), x, y, cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def weich(im, s): return cv2.GaussianBlur(im, (0, 0), s)
def hoehe_zu_normal(h, k): gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; n = np.dstack([-gx * k, gy * k, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def ao_bild(m, ti, ba, szenen, N, res, n=40, weit=1.6):
    P = werte(ti, ba, m['tri'], m['pos']); Q = werte(ti, ba, m['tri'], N); mk = ti >= 0; o = np.ones(ti.shape, np.float32); o[mk] = verdeckt(szenen, P[mk], nrm(Q[mk]), n, weit, .012); return o
def webp(p, im, q=82):
    from PIL import Image; a = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(a).save(p, 'WEBP', quality=q, method=6, exact=True)
