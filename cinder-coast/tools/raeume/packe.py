# Packt die gerechneten Räume in Bildlagen 1024 x 512: r_<Lage>_t.webp (Tageslicht) und r_<Lage>_l.webp (Lampenlicht); Helligkeit x steht als Wurzel(x / (x + 1)) im Bild
# Lage 0-23 = Hauptbild (Läden füllen eine Lage, Zimmer eine halbe), 24-29 = hintere Lagen ohne freie Möbel, je vier Lagen in halber Größe
# Deckkraft: Hauptbild Tag = Bildtiefe (obere Stellen), Lampe = freier Kegel (4 Bit) und untere Stellen der Tiefe (3 Bit); hinten Tag = Tiefe, Lampe = Dicke der freien Möbel
# Bildtiefe t = z / (1 + z) mit z = Tiefe / Raumtiefe: darin läuft jeder Blickstrahl gerade. Aufruf: packe.py <Ziel>
import os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
AUS = os.environ['AUS_RA']
LAEDEN = ['mode', 'cafe', 'baeck', 'bar', 'imbiss', 'buch', 'technik', 'markt', 'apo', 'friseur', 'werk', 'blumen', 'halle', 'spiel', 'sport', 'antik']
ZIMMER = ['wohn1', 'wohn2', 'kueche', 'schlaf', 'essen', 'arbeit', 'loft', 'jugend', 'hotel', 'treppe', 'atelier', 'umbau', 'buero1', 'buero2', 'buero3', 'lager'] # 0-11 Wohnen, 12-14 Büro, 15 Halle
# mittlere Helligkeit des Lampenlichts
HELL = dict(mode=.27, cafe=.26, baeck=.27, bar=.13, imbiss=.40, buch=.21, technik=.40, markt=.46, apo=.48, friseur=.28, werk=.32, blumen=.25, halle=.24, spiel=.22, sport=.36, antik=.18, wohn1=.15, wohn2=.14, kueche=.17, schlaf=.10, essen=.14, arbeit=.18, loft=.12, jugend=.20, hotel=.12, treppe=.22, atelier=.14, umbau=.17, buero1=.44, buero2=.34, buero3=.18, lager=.26)
bt = lambda z: z / (1 + z)
def kegel(f, stufen=40): # freier Kegel über jedem Bildpunkt: so weit darf ein Strahl springen, ohne etwas zu verpassen
    from scipy.ndimage import distance_transform_edt as edt
    H, W = f.shape; q = np.unique(np.quantile(f, np.linspace(0, 1, stufen + 1))); c = np.full(f.shape, 2.0, np.float32)
    for a, b in zip(q[:-1], q[1:]):
        m = f < b
        if not m.any() or m.all(): continue
        D = np.maximum(edt(~m, sampling=(1 / H, 1 / W)).astype(np.float32) - .75 / max(H, W), 0); h = f - a; g = h > 1e-4; c[g] = np.minimum(c[g], np.where(D[g] > 0, D[g] / h[g], c[g]))
    return c
def lies(n): # Hauptbild: Tag, Lampe, Bildtiefe; k = Angleich des Lampenlichts
    from cv2 import resize, INTER_CUBIC, INTER_NEAREST
    p = f'{AUS}{n}.npz'; w = 1024 if n in LAEDEN else 512; v = not os.path.exists(p)
    if v: p = f'{AUS}{n}_v.npz'; print('nur Vorschau:', n, flush=True)
    q = np.load(p); t, l, d = (q[k].astype(np.float32) for k in ('tag', 'lampe', 'tiefe')); k = HELL[n] / max(l.mean(), 1e-4)
    if t.shape[:2] != (512, w): t, l = (resize(x, (w, 512), interpolation=INTER_CUBIC) for x in (t, l)); d = resize(d, (w, 512), interpolation=INTER_NEAREST)
    return np.maximum(t, 0), np.maximum(l, 0) * k, bt(np.clip(d, 0, 1)), k
def haupt(n): t, l, f, k = lies(n); return t, l, f, kegel(f)
def hinten(n): # Lage ohne freie Möbel: Tag, Lampe, Bildtiefe, Dicke der freien Möbel
    from cv2 import resize, dilate, INTER_AREA
    h = f'{AUS}{n}_h.npz'; t, l, f, k = lies(n); w = f.shape[1]
    if not os.path.exists(h): print('hintere Lage fehlt:', n, flush=True); T, L = (resize(v, (w // 2, 256), interpolation=INTER_AREA) for v in (t, l)); return T, L, f[::2, ::2], np.full((256, w // 2), .5, np.float32)
    q = np.load(h); T, L, D, di, vo = (q[x].astype(np.float32) for x in ('tag', 'lampe', 'tiefe', 'dicke', 'vorn')); e = dilate(np.clip(bt(vo + di) - bt(vo), 0, 1), np.ones((3, 3))); return np.maximum(T, 0), np.maximum(L, 0) * k, bt(np.clip(D, 0, 1)), e.reshape(256, 2, w // 2, 2).max((1, 3))
k8 = lambda x: np.round(np.sqrt(x / (x + 1)) * 255).astype(np.uint8)
def sichere(ziel, i, T, L, at, al):
    g = 0
    for k, F, a in (('t', T, at), ('l', L, al)): p = f'{ziel}r_{i:02d}_{k}.webp'; Image.fromarray(np.dstack([k8(F), a.astype(np.uint8)]), 'RGBA').save(p, quality=80, method=6, exact=True, alpha_quality=100); g += os.path.getsize(p)
    return g
namen = lambda i: [LAEDEN[i]] if i < 16 else ZIMMER[(i - 16) * 2:(i - 16) * 2 + 2]
def lage(a): # eine Lage packen, wenn eine ihrer Quellen neuer ist als das Bild
    i, ziel = a; N = namen(i) if i < 24 else sum((namen((i - 24) * 4 + j) for j in range(4)), []); p = f'{ziel}r_{i:02d}_l.webp'; Q = [f'{AUS}{n}{e}.npz' for n in N for e in ('', '_v', '_h')[0 if i > 23 else 0:]]
    if os.path.exists(p) and os.path.getmtime(p) > max([os.path.getmtime(q) for q in Q if os.path.exists(q)] + [os.path.getmtime(__file__)]): return os.path.getsize(p) + os.path.getsize(p[:-6] + 't.webp')
    zeile = lambda j, f: tuple(np.concatenate(v, 1) for v in zip(*(f(n) for n in namen(j))))
    if i < 24: T, L, f, c = zeile(i, haupt); q = np.round(f / .5 * 1423).clip(0, 1423).astype(int); kg = np.floor(np.clip(np.log2(c / .003) / .62535, 0, 15)).astype(int); return sichere(ziel, i, T, L, 77 + (q >> 3), 128 + kg * 8 + (q & 7))
    B = [zeile((i - 24) * 4 + j, hinten) for j in range(4)]; T, L, G, e = (np.concatenate([np.concatenate([B[0][k], B[1][k]], 1), np.concatenate([B[2][k], B[3][k]], 1)], 0) for k in range(4)); return sichere(ziel, i, T, L, 77 + np.round(G / .5 * 177).clip(0, 177), 128 + np.round(np.clip(e / .12, 0, 1) * 127))
if __name__ == '__main__':
    with ProcessPoolExecutor(int(os.environ.get('KERNE', '3'))) as P: print('Lagen 30, zusammen', round(sum(P.map(lage, [(i, sys.argv[1] + '/') for i in range(30)])) / 1e6, 2), 'MB')
