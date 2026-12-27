# Naturflächen: Rasen, trockene Wiese (Halme einzeln gezeichnet) und gemeinfreie Fotoscans (Poly Haven / ambientCG, CC0)
import sys, os, numpy as np, cv2
from kachel import *
from boden import misch
QUELLE = os.environ.get('QUELLE', '')   # Ordner package/asset aus aframe-enviropacks
QUELLE2 = os.environ.get('QUELLE2', '') # ausgepackte Bilder aus fitout-assets
def halme(name, m, s, sorten, erde, q=(64, 46), z=1024):
    """sorten: Liste (Anzahl, Länge von/bis m, Breite m, Farben, Neigung)"""
    r = rnd(s); C = np.zeros((G, G, 3), np.float32); C[:] = lin(erde[0]); C *= (1 + .3 * rauschen(s + 1, 1.4, 10, 700))[..., None]; H = rauschen(s + 2, 1.8, 6, 200) * .002; N = normale(H, m); H = H.astype(np.float32); A = []
    for (n, l0, l1, b, farben, nei) in sorten:
        F = np.stack([lin(h) for h in farben])
        for _ in range(n): A.append((r.random() * m, r.random() * m, r.uniform(l0, l1), b * r.uniform(.7, 1.35), F[r.integers(len(F))] * r.normal(1, .16) * np.array([r.normal(1, .06), 1, r.normal(1, .10)]), r.random() * 6.2832, r.uniform(*nei), r.normal(0, .9)))
    A.sort(key=lambda a: a[2] * np.cos(a[6])); px = G / m; K = 6; sh = 4; f = 1 << sh
    for (x, y, l, b, c, w, ne, kr) in A:
        t = np.linspace(0, 1, K + 1); an = ne * (.35 + .9 * t); ds = l / K; rh = np.concatenate([[0], np.cumsum(np.sin(an[1:]) * ds)]); hh = np.concatenate([[0], np.cumsum(np.cos(an[1:]) * ds)]); ww = w + kr * t; dx = np.cos(ww); dy = np.sin(ww); X = x + rh * dx; Y = y + rh * dy; br = b * (1 - t ** 2.2) * .5 + .0001; nx, ny = -dy, dx
        off = [(ox, oy) for ox in (-G, 0, G) for oy in (-G, 0, G) if -90 < X.min() * px + ox < G + 90 and -90 < Y.min() * px + oy < G + 90]; tw = r.uniform(-.8, .8)
        for k in range(K):
            P = np.array([[X[k] + nx[k] * br[k], Y[k] + ny[k] * br[k]], [X[k + 1] + nx[k + 1] * br[k + 1], Y[k + 1] + ny[k + 1] * br[k + 1]], [X[k + 1] - nx[k + 1] * br[k + 1], Y[k + 1] - ny[k + 1] * br[k + 1]], [X[k] - nx[k] * br[k], Y[k] - ny[k] * br[k]]]) * px; hel = .22 + .86 * min(1, hh[k + 1] / (l1 * .75 + 1e-6)) ** .8; col = c * hel; a = an[k + 1]; no = np.array([-np.cos(a) * dx[k] * .9 + nx[k] * tw, np.cos(a) * dy[k] * .9 - ny[k] * tw, np.sin(a) + .35]); no /= np.linalg.norm(no)
            for ox, oy in off:
                Q = np.round((P + (ox, oy)) * f).astype(np.int32); cv2.fillConvexPoly(C, Q, tuple(map(float, col)), cv2.LINE_8, sh); cv2.fillConvexPoly(N, Q, tuple(map(float, no)), cv2.LINE_8, sh); cv2.fillConvexPoly(H, Q, float(hh[k + 1]), cv2.LINE_8, sh)
    tief = st(.0, 1.0, H / (np.percentile(H, 92) + 1e-6)); ao = .30 + .70 * tief; sichere(name, C, H, m, .82, ao=ao, n=N, q=q, z=z, alpha=None, flach=True)
def rasen(): halme('rasen', 1.2, 401, [(16000, .014, .045, .0030, (0x5d7a2e, 0x6b8636, 0x4f6c28, 0x7c9142, 0x587231), (.25, 1.25)), (2600, .02, .05, .0026, (0xa79a5c, 0x8f8a4c, 0xb5a873), (.6, 1.45)), (500, .008, .016, .009, (0x58762f, 0x6a8a3c), (.9, 1.5))], (0x4a3d2c,))
def wiese(): halme('wiese', 1.8, 421, [(13000, .03, .11, .0034, (0xb09a5e, 0x9d8950, 0xc4b07a, 0x8a7a48, 0xa7935c), (.5, 1.45)), (7000, .03, .09, .0036, (0x7d8a45, 0x6b7a3a, 0x8d9650), (.35, 1.3)), (900, .01, .03, .012, (0x6d7b3c, 0x7d7a45), (.9, 1.5))], (0x5b4a35,))
def scan(name, f, nf, rf, aof, m, ton=(1, 1, 1), mittel=None, q=(76, 72), grau=0.0, disp=None, z=1024, rk=1.0, n=1):
    L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255; C = L(f); C = np.where(C <= .04045, C / 12.92, ((C + .055) / 1.055) ** 2.4); C = C[:, :, :]; N = L(nf) * 2 - 1
    if disp: # Richtung der grünen Achse aus der Höhenkarte prüfen
        D = weich(np.asarray(Image.open(disp).convert('L').resize((C.shape[1], C.shape[0]))).astype(np.float32), 2); gy = np.roll(D, -1, 0) - np.roll(D, 1, 0); gx = np.roll(D, -1, 1) - np.roll(D, 1, 1); print(name, 'x', round(float(np.corrcoef(gx.ravel(), N[..., 0].ravel())[0, 1]), 2), 'y', round(float(np.corrcoef(gy.ravel(), N[..., 1].ravel())[0, 1]), 2), '(OpenGL: x < 0, y > 0)')
    N[..., 1] *= n; R = L(rf)[..., 1 if rf == nf else 0] if rf else np.full(C.shape[:2], .85, np.float32); O = L(aof)[..., 0] if aof else np.ones(C.shape[:2], np.float32); g = C @ np.array([.21, .72, .07], np.float32); C = C + (g[..., None] - C) * grau; C = C * np.array(ton, np.float32)
    if mittel: C *= mittel / C.mean()
    if C.shape[0] < z: C = cv2.resize(C, (z, z), interpolation=cv2.INTER_CUBIC); N = cv2.resize(N, (z, z), interpolation=cv2.INTER_CUBIC); R = cv2.resize(R, (z, z)); O = cv2.resize(O, (z, z))
    sichere(name, C, np.zeros(C.shape[:2], np.float32), m, np.clip(R * rk, 0, 1), ao=O, n=N, q=q, z=z, flach=True)
def scans():
    p = lambda d, n: QUELLE + f'/{d}_2k_jpg/{n}_2k.jpg'
    scan('waldboden', p('forrest_ground_03', 'forrest_ground_03_diff'), p('forrest_ground_03', 'forrest_ground_03_nor'), p('forrest_ground_03', 'forrest_ground_03_rough'), p('forrest_ground_03', 'forrest_ground_03_AO'), 2.4, q=(68, 48))
    scan('hang', p('aerial_grass_rock', 'aerial_grass_rock_diff'), p('aerial_grass_rock', 'aerial_grass_rock_nor'), p('aerial_grass_rock', 'aerial_grass_rock_rough'), p('aerial_grass_rock', 'aerial_grass_rock_ao'), 12, q=(68, 48))
    scan('fels', p('rock_05', 'rock_05_diff'), p('rock_05', 'rock_05_nor'), p('rock_05', 'rock_05_rough'), p('rock_05', 'rock_05_ao'), 3, disp=p('rock_05', 'rock_05_disp'), q=(72, 56))
    scan('moosfels', p('mossy_rock', 'mossy_rock_diff'), p('mossy_rock', 'mossy_rock_nor'), p('mossy_rock', 'mossy_rock_rough'), p('mossy_rock', 'mossy_rock_ao'), 4, disp=p('mossy_rock', 'mossy_rock_disp'), q=(68, 48))
    scan('rinde', p('bark_brown_02', 'bark_brown_02_diff'), p('bark_brown_02', 'bark_brown_02_nor'), p('bark_brown_02', 'bark_brown_02_rough'), p('bark_brown_02', 'bark_brown_02_ao'), 1.2, disp=p('bark_brown_02', 'bark_brown_02_disp'), q=(72, 56))
    scan('dielen', p('brown_planks_04', 'brown_planks_04_diff'), p('brown_planks_04', 'brown_planks_04_nor'), p('brown_planks_04', 'brown_planks_04_rough'), p('brown_planks_04', 'brown_planks_04_ao'), 2, q=(74, 62))
    a = lambda d, t: QUELLE + f'/{d}_2K-JPG/{d}_2K_{t}.jpg'; scan('holz', a('Wood027', 'Color'), a('Wood027', 'Normal'), a('Wood027', 'Roughness'), None, 1.6, q=(74, 62), grau=.86, mittel=.5)
if __name__ == '__main__':
    A = sys.argv[1:] or ['rasen', 'wiese', 'scans']
    for a in A: globals()[a]()
