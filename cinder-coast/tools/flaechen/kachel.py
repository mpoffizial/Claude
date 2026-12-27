# Werkzeuge für kachelbare Oberflächen: Rauschen, Zellen, Höhe -> Normale und Verdeckung, Speichern
# Bild _a: Farbe (sRGB) + Alpha (Höhe oder Maske). Bild _n: Normale x, y, Rauheit + Alpha (Verdeckung).
import os, sys, numpy as np, cv2
from scipy.spatial import cKDTree
from PIL import Image
AUS = os.environ.get('AUS_FL', '/tmp/flaechen/')
G = 2048   # Rechenauflösung
def rnd(s): return np.random.default_rng(s)
def rauschen(s, beta=2.0, lo=1, hi=1e9, g=G, streck=(1, 1)):
    """kachelbares Rauschen mit Spektrum 1/f^beta zwischen lo und hi Wellen je Kachel, normiert auf Mittel 0, Streuung 1"""
    r = rnd(s); f = np.fft.rfft2(r.standard_normal((g, g)).astype(np.float32)); y = np.fft.fftfreq(g) * g * streck[1]; x = np.fft.rfftfreq(g) * g * streck[0]
    k = np.hypot(*np.meshgrid(x, y)); a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-6) ** (-beta / 2), 0) * np.exp(-(k / (hi * 1.0)) ** 8 if hi < 1e8 else 0); a[0, 0] = 0
    n = np.fft.irfft2(f * a, s=(g, g)).astype(np.float32); return (n - n.mean()) / (n.std() + 1e-9)
def weich(a, s): # Gauß mit Umlauf
    if s <= 0: return a
    g = a.shape[0]; p = int(min(g, np.ceil(s * 3) + 1)); b = np.pad(a, [(p, p), (p, p)] + [(0, 0)] * (a.ndim - 2), mode='wrap'); return cv2.GaussianBlur(b, (0, 0), s)[p:-p, p:-p]
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lin(h): # Hexfarbe -> linear
    c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def gitter(g=G): # Pixelmitten 0..1
    v = (np.arange(g, dtype=np.float32) + .5) / g; return np.meshgrid(v, v)
def biege(x, y, s, amp, lo=2, hi=24): # Koordinaten verziehen (Kachel bleibt)
    return x + rauschen(s, 2.4, lo, hi) * amp, y + rauschen(s + 1, 2.4, lo, hi) * amp
def zellen(P, x, y, k=2, W=None):
    """nächste Punkte mit Umlauf; P in 0..1. Rückgabe Abstände und Nummern"""
    Q = np.mod(P, 1.0); T = cKDTree(Q, boxsize=1.0); q = np.stack([np.mod(x, 1.0).ravel(), np.mod(y, 1.0).ravel()], 1); q[q >= 1] = 0; d, i = T.query(q, k=k, workers=4); s = x.shape + ((k,) if k > 1 else ()); return d.reshape(s).astype(np.float32), i.reshape(s)
def kante(P, x, y, d, i): # Abstand zur Zellgrenze zwischen den zwei nächsten Punkten
    a = P[i[..., 0]]; b = P[i[..., 1]]; dab = b - a; dab -= np.round(dab); q = np.stack([x, y], -1) - a; q -= np.round(q); L = np.linalg.norm(dab, axis=-1) + 1e-9; return (L * .5 - (q * dab).sum(-1) / L).astype(np.float32)
def lockere(n, s, runden=6): # gleichmäßig verteilte Punkte (Lloyd-artig)
    r = rnd(s); P = r.random((n, 2)); 
    for _ in range(runden):
        T = cKDTree(P, boxsize=1.0); d, i = T.query(P, k=min(7, n)); D = P[:, None] - P[i[:, 1:]]; D -= np.round(D); w = np.maximum(0, 1.15 / np.sqrt(n) - d[:, 1:]); P = np.mod(P + (D / (d[:, 1:, None] + 1e-9) * w[..., None]).sum(1) * .35, 1.0); P[P >= 1] = 0
    return P
def normale(h, meter, g=None): # h in Metern, Kachelgröße in Metern
    n = h.shape[0]; d = meter / n; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * d); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * d); l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, gy * l, l], -1).astype(np.float32)  # y zeigt im Bild nach oben
def verdeckung(h, meter, r=(1, 2, 4, 8, 16, 32), k=1.0): # grobe Himmelsabdeckung aus der Höhe
    n = h.shape[0]; d = meter / n; o = np.zeros_like(h)
    for s in r: o += np.clip((weich(h, s) - h) / (s * d * 1.6), 0, 1.2) * k
    return np.clip(1 / (1 + o * 1.6), 0, 1)
def klein(a, z): # auf Zielgröße mitteln
    return cv2.resize(a, (z, z), interpolation=cv2.INTER_AREA) if a.shape[0] != z else a
def sichere(name, farbe, h, meter, rau, z=1024, alpha=None, ao=None, nk=1.0, q=(78, 62), aok=1.0, verlustfrei=False, n=None, flach=False):
    """farbe linear (H,W,3), h Höhe in Metern; alpha 0..1 (Vorgabe: deckend)"""
    os.makedirs(AUS, exist_ok=True); n = normale(h * nk, meter) if n is None else n; ao = verdeckung(h, meter, k=aok) if ao is None else ao
    if flach: farbe = farbe * (ao ** .55)[..., None]; ao = np.ones_like(ao)   # Verdeckung steckt dann in der Farbe
    F = klein(np.clip(farbe, 0, 1).astype(np.float32), z); N = klein(n, z); N /= np.linalg.norm(N, axis=-1, keepdims=True); R = klein(np.broadcast_to(np.asarray(rau, np.float32), h.shape).copy(), z); O = klein(ao.astype(np.float32), z)
    if alpha is None: alpha = np.ones_like(h)
    A = klein(alpha.astype(np.float32), z)
    f = np.dstack([np.round(srgb(F) * 255), np.round(A * 255)]).astype(np.uint8); m = np.dstack([np.round((N[..., 0] * .5 + .5) * 255), np.round((N[..., 1] * .5 + .5) * 255), np.round(np.clip(R, 0, 1) * 255), np.round(np.clip(O, 0, 1) * 255)]).astype(np.uint8)
    Image.fromarray(f, 'RGBA').save(AUS + name + '_a.webp', quality=q[0], method=6, exact=True, lossless=verlustfrei, alpha_quality=80); Image.fromarray(m, 'RGBA').save(AUS + name + '_n.webp', quality=q[1], method=6, exact=True, alpha_quality=40)
    s = [os.path.getsize(AUS + name + e) // 1024 for e in ('_a.webp', '_n.webp')]; print(f'{name:14s} {meter} m  Farbe {s[0]} KB  Normale {s[1]} KB  Mittel {F.reshape(-1, 3).mean(0).round(3)}', flush=True)
