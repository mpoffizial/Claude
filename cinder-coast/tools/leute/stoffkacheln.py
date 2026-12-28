# Feinstruktur der Stoffe für die Ich-Sicht: kachelbare Bilder 512², R, G = Neigung (·.4 + .5), B = Höhe/Tiefe
# Kachelgrößen in mm: leder 48, denim 24, jersey 24, strick 51.2, nylon 40, webe 20
import os, numpy as np
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
from PIL import Image
AUS = os.environ.get('AUS', '/tmp/claude-0/s/957379539502/scratchpad/leute/aus/') + 't/'; G = 512; rng = np.random.default_rng(11); Y, X = np.mgrid[0:G, 0:G] / G
def rausch(s, k=1.): a = gf(rng.standard_normal((G, G)), s, mode='wrap'); return a / a.std() * k
def fbm(s, n=4): return sum(rausch(s / 2 ** i, .5 ** i) for i in range(n)) / 1.3
def zellen(n, un=.9, seed=0): # Abstand zur nächsten und zweitnächsten Zellmitte, periodisch
    r = np.random.default_rng(seed); g = int(n ** .5); P = ((np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + .5 + (r.random((g * g, 2)) - .5) * un) / g) % 1; t = cKDTree(P, boxsize=1.0); d, i = t.query(np.stack([(X + .012 * W1) % 1, (Y + .012 * W2) % 1], -1).reshape(-1, 2) % 1, k=2); return d[:, 0].reshape(G, G) * g, d[:, 1].reshape(G, G) * g, i[:, 0].reshape(G, G)
def aus(name, h, mm, hell=None, st=1.): # h in mm
    px = mm / G; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / px * st; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / px * st; b = hell if hell is not None else np.clip((h - np.percentile(h, 2)) / (np.percentile(h, 98) - np.percentile(h, 2)), 0, 1); im = (np.clip(np.stack([dx * .4 + .5, dy * .4 + .5, b], 2), 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(im).save(AUS + f'stoff_{name}.webp', quality=86, method=6); print(name, 'Neigung 95/99 %', np.percentile(np.abs(np.stack([dx, dy])), [95, 99]).round(2), os.path.getsize(AUS + f'stoff_{name}.webp') // 1024, 'KB')
W1, W2 = fbm(40), fbm(40)
# Leder: Narben in zwei Größen, Furchen unterschiedlich tief, Poren
a, b, i = zellen(1300, .95, 1); a2, b2, _ = zellen(6400, .95, 2); f1 = np.clip((b - a) / .34, 0, 1); f2 = np.clip((b2 - a2) / .4, 0, 1); tief = .55 + .45 * np.clip(fbm(50) * .5 + .5, 0, 1.4); kuppe = 1 - (1 - f1) ** 2.2; h = .085 * kuppe * tief + .022 * (1 - (1 - f2) ** 2) + .02 * rausch(9) + .05 * np.random.default_rng(3).random(1500)[i % 1500] * f1
h -= .05 * np.clip(rausch(1.5) - 2.3, 0, 1); aus('leder', gf(h, .8, mode='wrap'), 48)
# Köper (Denim): Kettfäden mit schrägem Grat, Garne ungleich dick
n = 40; kf = X * n * 1.0; sf = Y * n * 1.0; k0 = np.floor(kf).astype(int); s0 = np.floor(sf).astype(int); ph = (k0 + s0) % 4; kx, sx = kf % 1 - .5, sf % 1 - .5; dick = 1 + .12 * np.random.default_rng(4).standard_normal(n)[k0 % n]; ds = 1 + .12 * np.random.default_rng(5).standard_normal(n)[s0 % n]
kette = np.sqrt(np.clip(1 - (kx * 1.85 / dick) ** 2, 0, 1)); schuss = np.sqrt(np.clip(1 - (sx * 1.9 / ds) ** 2, 0, 1)); L = (ph + sx + .5) / 4; hoch = np.clip(np.sin(np.pi * np.clip(((ph + sx + .5) % 4) / 3, 0, 1)) * 1.6, 0, 1); hk = .20 * kette * (.35 + .65 * hoch) * (ph < 3); hs = .15 * schuss * np.sqrt(np.clip(1 - (kx * 1.6) ** 2, 0, 1)) * (ph == 3) + .05 * schuss; faser = rausch(.9) * .012; h = np.maximum(hk, hs) + faser + .015 * rausch(6); aus('denim', gf(h, .7, mode='wrap'), 24, st=.8)
# Jersey: feine rechte Maschen (V), 27 Stäbchen × 34 Reihen je 24 mm
def maschen(nx, ny, breit, unruhe=.0):
    u = X * nx + unruhe * W1 * .5; v = Y * ny + unruhe * W2 * .5; best = np.zeros((G, G))
    for reihe in (-1, 0, 1):
        for s in (-1, 1):
            vv = v - np.floor(v) - reihe; uu = (u % 1) - .5; w = vv - .5; achse = s * (.07 + .26 * np.clip(w + .62, 0, 1.24) / 1.24 * 1.25); quer = (uu - achse) / breit; laeng = np.clip(1 - (w / .82) ** 4, 0, 1); z = np.sqrt(np.clip(1 - quer ** 2, 0, 1)) * laeng * (.78 + .22 * np.cos((w + .15) * 2.6)); best = np.maximum(best, z)
    return best
h = .17 * maschen(27, 32, .21) + .012 * rausch(.9) + .02 * rausch(8); aus('jersey', gf(h, .7, mode='wrap'), 24, st=.8)
# Grobstrick: 16 Stäbchen je 51 mm, Garn mit Drall und Fasern
b = maschen(16, 20, .23, .06); u = X * 16; drall = .5 + .5 * np.sin((Y * 20 * 3.2 + np.abs((u % 1) - .5) * 7) * 2 * np.pi); h = .85 * b + .07 * drall * b + .05 * rausch(1.2) * (.4 + b) + .06 * rausch(10); aus('strick', gf(h, .9, mode='wrap'), 51.2, st=.8)
# Nylon: Leinwandbindung sehr fein, Netzrippen alle 5 mm, weiche Knitter
def leinwand(n): k0, s0 = np.floor(X * n).astype(int), np.floor(Y * n).astype(int); kx, sx = X * n % 1 - .5, Y * n % 1 - .5; g = (k0 + s0) % 2; dk = 1 + .1 * np.random.default_rng(7).standard_normal(n)[k0 % n]; dsch = 1 + .1 * np.random.default_rng(8).standard_normal(n)[s0 % n]; kk = np.sqrt(np.clip(1 - (kx * 1.9 / dk) ** 2, 0, 1)); ks = np.sqrt(np.clip(1 - (sx * 1.9 / dsch) ** 2, 0, 1)); return np.where(g == 0, kk * (.55 + .45 * np.cos(sx * np.pi)), ks * (.55 + .45 * np.cos(kx * np.pi)))
netz = lambda q: np.exp(-(((q * 8 + .5) % 1 - .5) / .045) ** 2) + .7 * np.exp(-(((q * 8 + .5) % 1 - .5 - .09) / .035) ** 2)
h = .035 * leinwand(80) + .07 * np.maximum(netz(X), netz(Y)) + .10 * fbm(22) * 1.; aus('nylon', gf(h, .8, mode='wrap'), 40)
# Hemd- und Wollstoff: Leinwandbindung mit ungleichen Garnen
h = .16 * leinwand(38) + .016 * rausch(.9) + .02 * rausch(7); aus('webe', gf(h, .7, mode='wrap'), 20, st=.8)
