# Innenraum: Schale (Türverkleidung, Himmel, Boden), Armaturenbrett, Sitze, Rückbank, Lenkrad, Innenspiegel
from teile import *
def bx(P, c, h, r=0.02): q = np.abs(P - c) - np.asarray(h, float) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def dreh2(P, c, w): c = np.asarray(c, float); co, si = np.cos(w), np.sin(w); q = P - c; return np.stack([q[:, 0], q[:, 1] * co + q[:, 2] * si, -q[:, 1] * si + q[:, 2] * co], 1) # um x kippen
def kaps(P, a, b, r): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - r
def naht(q, f, k, b=0.0022, t=0.0035): # eingezogene Naht entlang f = 0
    d = np.where(k, f, 9.0); d = q.linien(d, (-b * 3, -b, b, b * 3)); s = q.zwischen(d, -b, b); i = np.unique(q.T[s]); q.V[i] -= q.N[i] * t * (np.abs(d[i]) < b * 0.9)[:, None]; e = np.unique(q.T[q.zwischen(d, -b * 3, b * 3)]); q.b[q.zwischen(d, -b * 3, b * 3)] = 1; q.b[s] = 2; q.m[s] = Mt.dark; return d
def sitz(lod=0, art='normal', m=Mt.leder, m2=Mt.leder): # Ursprung: Hüftpunkt des Insassen; Sitzfläche 9,5 cm darunter
    h = {0: 0.012, 1: 0.03}[lod]; sp = art == 'sport'; n = 0.36 if not sp else 0.44; wb = 0.25; hb = 0.66 if not sp else 0.72
    def F(P):
        x, y, z = P.T; ax = np.abs(x); top = -0.095 - 0.05 * sst(0.0, 0.32, z) * 0 + 0.05 * sst(0.05, 0.36, z) - 0.02 * gauss(z + 0.02, 0.14); top = top + (0.055 if sp else 0.035) * sst(0.13, 0.215, ax); f = R(R(R(ax - wb - 0.015, y - top, 0.035), np.abs(z - 0.12) - 0.30, 0.06), top - 0.15 - y, 0.03)
        q = dreh2(P, (0, -0.10, -0.115), -n); v = q[:, 1]; vb = wb + 0.012 - 0.05 * sst(0.30, 0.62, v) - 0.03 * sst(0.15, 0, v); d = -0.012 + (0.075 if sp else 0.045) * sst(0.12, 0.215, ax) * sst(0.62, 0.4, v) + 0.018 * gauss(v - 0.16, 0.12); g = R(R(R(ax - vb, q[:, 2] - d, 0.04), v - (hb - 0.12 * sst(0.10, 0.25, ax) ** 2), 0.05), -0.13 + 0.03 * sst(0.2, 0.6, v) - q[:, 2], 0.045); g = np.maximum(g, -0.02 - v); f = U(f, g, 0.02)
        if not sp: k = bx(q, (0, hb + 0.115, -0.055 + 0.0), (0.135 - 0.0, 0.085, 0.048), 0.045) + 0.0; f = np.minimum(f, k)
        else: k = bx(q, (0, hb + 0.02, -0.06), (0.125, 0.13, 0.045), 0.04); f = U(f, k, 0.05)
        return f
    q = flaeche(F, (0, -0.30, -0.75), (0.31, 0.90, 0.46), h, True, m)
    if lod == 0:
        V = q.V; w = dreh2(V, (0, -0.10, -0.115), -n); lehne = w[:, 2] > -0.10; k = (q.N[:, 1] > 0.2) | (dreh2(q.N, (0, 0, 0), -n)[:, 2] > 0.3); naht(q, np.where(V[:, 1] < -0.02, V[:, 0], w[:, 0]) - 0.128, k & (V[:, 2] < 0.40))
        for v0 in (0.14, 0.27, 0.40): V = q.V; w = dreh2(V, (0, -0.10, -0.115), -n); k = (dreh2(q.N, (0, 0, 0), -n)[:, 2] > 0.3) & (w[:, 0] < 0.128) & (w[:, 1] > 0.03); naht(q, w[:, 1] - v0, k)
        for z0 in (0.05, 0.17): V = q.V; k = (q.N[:, 1] > 0.3) & (V[:, 0] < 0.128) & (V[:, 1] < 0.0); naht(q, V[:, 2] - z0, k)
    q = eins([q, q.spiegel()]); T = [q]; c, s_ = np.cos(n), np.sin(n); pos = lambda x, v, d: np.array([x, -0.10 + v * c + d * s_, -0.115 - v * s_ + d * c])
    if lod == 0:
        if not sp: T += [rohr(np.array([pos(x, hb - 0.03, -0.06), pos(x, hb + 0.06, -0.06)]), 0.006, Mt.chrome, 10) for x in (-0.055, 0.055)]
        T += [quader((sx * 0.21, -0.285, 0.10), (0.018, 0.018, 0.24), 0.004, Mt.dark) for sx in (-1, 1)] + [quader((0.285, -0.18, 0.05), (0.012, 0.035, 0.16), 0.01, Mt.innen), quader((-0.285, -0.18, 0.05), (0.012, 0.035, 0.16), 0.01, Mt.innen)]
    return eins(T)
def bank(b, lod=0, m=Mt.leder, n=0.42, hb=0.60, kopf=True): # Rückbank, halbe Breite b; Ursprung Hüftpunkt Mitte
    h = 0.014 if lod == 0 else 0.035
    def F(P):
        x, y, z = P.T; e = np.abs(np.abs(x) - 0.36); top = -0.10 + 0.05 * sst(0.0, 0.34, z) + 0.022 * sst(0.10, 0.24, e); f = R(R(R(np.abs(x) - b, y - top, 0.03), np.abs(z - 0.14) - 0.32, 0.06), top - 0.2 - y, 0.03); q = dreh2(P, (0, -0.10, -0.11), -n); v = q[:, 1]; d = -0.01 + 0.03 * sst(0.10, 0.24, e) + 0.012 * gauss(v - 0.16, 0.1); g = R(R(R(np.abs(x) - b, q[:, 2] - d, 0.03), v - hb, 0.05), -0.14 - q[:, 2], 0.03); f = U(f, np.maximum(g, -0.02 - v), 0.02)
        if kopf:
            k = bx(np.stack([e, q[:, 1], q[:, 2]], 1), (0, hb + 0.045, -0.06), (0.12, 0.065, 0.042), 0.035); f = U(f, k, 0.01)
        return f
    q = flaeche(F, (0, -0.32, -0.62), (b + 0.02, 0.72, 0.50), h, True, m)
    if lod == 0:
        for x0 in (0.12, 0.60): naht(q, q.V[:, 0] - x0, (q.N[:, 1] > 0.2) | (q.N[:, 2] > 0.2))
        for v0 in (0.2, 0.36): w = dreh2(q.V, (0, -0.10, -0.11), -n); naht(q, w[:, 1] - v0, (q.N[:, 2] > 0.4) & (w[:, 1] > 0.05) & (w[:, 0] < 0.60))
    return eins([q, q.spiegel()])
# Armaturenbrett; Ursprung: Lenkradmitte auf der Mittelebene (x = 0), z nach vorn; bw halbe Breite, lx Lenkerposition
def brett(lod, bw, lx=0.37, stil='modern', zv=0.52, hoch=0.10, tief=0.0, grenze=None):
    h = 0.0085 if lod == 0 else 0.035; sp = stil == 'sport'; kl = stil == 'klassik'; hz = 0.155
    def F(P):
        x, y, z = P.T; yt = hoch - 0.012 * (x / 0.7) ** 2 - 0.03 * sst(0.25, 0.5, z); zf = hz + 0.045 * (x / 0.7) ** 2 + 0.0; vorn = zf + 0.55 * np.maximum(-0.02 - y, 0) + (0.02 if kl else 0.055) * sst(0.045, 0.03, y) * sst(-0.08, -0.03, y); f = R(y - yt, vorn - z, 0.035 if not kl else 0.05); f = R(f, np.abs(x) - bw, 0.03); f = R(f, z - zv, 0.02); f = R(f, -0.30 - y + 0.10 * sst(0.2, 0.4, z), 0.04)
        hu = R(R(np.abs(x - lx) - 0.185, y - hoch - 0.050 + 0.9 * (x - lx) ** 2, 0.03), np.abs(z - hz - 0.12) - 0.15 + 0.05 * (np.abs(x - lx) / 0.18) ** 2, 0.02); f = U(f, np.maximum(hu, -0.05 - y), 0.03); f = R(f, -bx(P, (lx, hoch - 0.026, hz + 0.005), (0.158, 0.056, 0.088), 0.02), 0.011 if lod == 0 else 0.004) # Höhle der Instrumente, Rand gerundet
        ko = R(R(np.abs(x) - 0.115 - 0.02 * sst(-0.2, 0.1, z), y + 0.24 - 0.26 * sst(-0.05, 0.20, z) - 0.035 * sst(-0.28, -0.40, z), 0.03), -0.66 - z, 0.05); ko = np.maximum(R(ko, -0.62 - y, 0.02), z - 0.4); f = U(f, ko, 0.04); return R(f, grenze(P), 0.02) if grenze else f
    q = flaeche(F, (-bw - 0.02, -0.66, -0.70), (bw + 0.02, hoch + 0.085, zv + 0.03), h, False, Mt.innen); T = []
    if lod == 0:
        class S_: pass
        S_.F = staticmethod(F); vorne = lambda x, y: strahl(S_, np.stack([np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(x, float)) * 0 + y, np.atleast_1d(np.asarray(x, float)) * 0 - 0.12], 1), (0, 0, 1))
        def zier(x0, x1, y, h, prof, m, n=16): # nur dort, wo das Brett wirklich steht
            if x1 - x0 < 0.06: return
            P, N = vorne(np.linspace(x0, x1, 2 * n), y); k = np.where((np.abs(F(P)) < 0.004) & (N[:, 2] < -0.8) & (np.abs(np.gradient(P[:, 2], P[:, 0])) < 0.45))[0]
            if len(k) > 3: g = np.split(k, np.where(np.diff(k) > 1)[0] + 1); k = max(g, key=len) # nur das längste glatte Stück, keine Haken an den Enden
            if len(k) > 5 and np.ptp(P[k, 0]) > 0.22: P, N = P[k[0]:k[-1] + 1], N[k[0]:k[-1] + 1]; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; T.append(leiste(P + N * h, N, prof, m))
        for x0, x1 in ((-bw + 0.012, -0.142), (lx + 0.21, bw - 0.012)): zier(x0, x1, 0.006, 0.0015, recht(0.017, 0.004, 0.003, 2), Mt.wood if stil == 'edel' else Mt.alu)
        for y in (-0.055, -0.185): zier(-bw + 0.05, -0.16, y, -0.0012, recht(0.0016, 0.002), Mt.gap)
        V = q.V; d = np.where((q.N[:, 1] > 0.5) & (V[:, 1] > hoch - 0.06), np.abs(V[:, 2] - hz - 0.045) - 0.0, 9.0); d = np.where(np.abs(V[:, 0] - lx) > 0.2, V[:, 2] - hz - 0.05, 9.0); d = np.where(q.N[:, 1] > 0.5, d, 9.0); d = np.where(V[:, 1] > hoch - 0.1, d, 9.0); naht(q, d, d < 8, 0.0016, 0.0025)
        for sx in (1, -1): # Lüftungsdüsen außen
            x = sx * (bw - 0.115); c = vorne(x, 0.056)[0][0]; T += [] if abs(F(c[None])[0]) > 0.004 else duese(c + [0, 0, -0.004], 0.062, 0.019)
        for sx in (1, -1): T += duese(vorne(sx * 0.066, 0.056)[0][0] + [0, 0, -0.004], 0.056, 0.019)
        # Kombiinstrument und Mittelbildschirm
        sc = lambda c, hx, hy, k, u: [quader((0, 0, 0), (hx + 0.006, hy + 0.006, 0.007), 0.004, Mt.piano).bewegt(drehung('y', np.pi) @ drehung('x', k), c), Netz(np.array([[-hx, -hy, 0.0076], [hx, -hy, 0.0076], [hx, hy, 0.0076], [-hx, hy, 0.0076]]), np.tile([0, 0, 1.0], (4, 1)), [[0, 1, 2], [0, 2, 3]], Mt.schirm, [[u, 0], [u + 0.499, 0], [u + 0.499, 1], [u, 1]]).bewegt(drehung('y', np.pi) @ drehung('x', k), c)]
        T += sc(np.array([lx, hoch - 0.018, hz + 0.072]), 0.140, 0.043, -0.30, 0.0); T += sc(np.array([0.0, hoch + 0.052, hz - 0.004]), 0.125, 0.066, -0.18, 0.5) if not kl else sc(np.array([0.0, -0.075, hz + 0.052]), 0.085, 0.030, -0.35, 0.5)
        # Bedienfeld, Schalthebel, Becherhalter, Armlehne
        T += [quader(vorne(x, -0.040)[0][0], (0.0125, 0.0075, 0.005), 0.0025, Mt.piano) for x in np.linspace(-0.078, 0.078, 6)]; T += [dreh([(0.017, -0.01), (0.017, 0.014), (0.013, 0.017), (0, 0.017)], 18, Mt.alu, 'z').bewegt(np.diag([1, 1, -1.0]), vorne(x, -0.078)[0][0]) for x in (-0.075, 0.075)]; T += [quader(vorne(0.0, -0.078)[0][0], (0.040, 0.011, 0.004), 0.003, Mt.piano)]
        ky = -0.24 + 0.012; T += [rohr(np.array([[0.0, ky - 0.02, -0.12], [0.0, ky + 0.06, -0.135]]), 0.008, Mt.chrome, 10), kugel((0, ky + 0.085, -0.14), 0.024, Mt.leder, 14, 9, (0.9, 1.25, 1.1)), quader((0, ky - 0.008, -0.14), (0.045, 0.004, 0.075), 0.003, Mt.piano)]
        T += [dreh([(0.036, 0.004), (0.040, 0.004), (0.040, 0.0), (0.036, 0.0), (0.036, -0.0)], 20, Mt.alu, 'y').bewegt(np.eye(3), (0, ky - 0.008, z)) for z in (-0.27, -0.36)] + [dreh([(0.036, -0.0035), (0, -0.0035)], 20, Mt.dark, 'y').bewegt(np.eye(3), (0, ky, z)) for z in (-0.27, -0.36)]
        T += [quader((0, ky + 0.03, -0.56), (0.075, 0.028, 0.14), 0.02, Mt.leder)]
        # Pedale
        T += [quader((lx + x, -0.47, zv - 0.03 + 0.0), (w, 0.045, 0.006), 0.003, Mt.alu, drehung('x', -0.5)) for x, w in ((0.075, 0.035), (-0.05, 0.022))]
        # Lenksäule
        T += [rohr(np.array([[lx, -0.09, hz + 0.18], [lx, -0.012, 0.05]]), 0.032, Mt.innen, 14), kaps_hebel(lx, 1), kaps_hebel(lx, -1)]
    return eins([q] + T)
def kaps_hebel(lx, s): return rohr(np.array([[lx + s * 0.03, -0.012, 0.065], [lx + s * 0.10, 0.004, 0.055], [lx + s * 0.155, 0.008, 0.045]]), 0.0065, Mt.innen, 8)
def duese(c, hx, hy): return [quader(c + [0, 0, 0.012], (hx, hy, 0.006), 0.003, Mt.dark)] + [quader(c + [0, y, 0.0], (hx, 0.0016, 0.009), 0.0008, Mt.innen, drehung('x', 0.35)) for y in np.linspace(-hy * 0.7, hy * 0.7, 4)] + [quader(c + [0, s * hy, -0.004], (hx + 0.003, 0.0022, 0.008), 0.001, Mt.alu) for s in (-1, 1)] + [quader(c + [s * hx, 0, -0.004], (0.0022, hy, 0.008), 0.001, Mt.alu) for s in (-1, 1)] + [quader(c + [0, 0, -0.008], (0.004, 0.006, 0.005), 0.002, Mt.alu)]
def lenkrad(lod=0, stil='modern'): # Mitte im Ursprung, Fahrer blickt nach +z (Kranz in der x-y-Ebene)
    n = 48 if lod == 0 else 20; w = np.arange(n) / n * 2 * np.pi; r = 0.182 - (0.012 * np.clip((-np.sin(w) - 0.86) / 0.14, 0, 1) if stil != 'klassik' else 0); P = np.stack([np.cos(w) * r, np.sin(w) * r, w * 0], 1); T = [zug(P, kreis(0.0155 if stil != 'klassik' else 0.0125, 12 if lod == 0 else 6) * [1, 1.12], Mt.leder if stil != 'klassik' else Mt.wood, hoch=(0, 0, 1), zu=True, hart=0.2)]
    def F(P):
        x, y, z = P.T; f = R(R(np.abs(x) - 0.062 - 0.10 * y, np.abs(y) - 0.050, 0.03), np.abs(z - 0.022 + 0.0) - 0.024, 0.014); sp = R(R(np.abs(y + 0.004) - 0.020 + 0.03 * np.abs(x), np.abs(z - 0.022 + 0.10 * np.abs(x)) - 0.008, 0.005), np.abs(x) - 0.176, 0.004); un = R(R(np.abs(np.abs(x) - 0.020) - 0.010, np.abs(z - 0.022 - 0.08 * y) - 0.007, 0.004), np.abs(y + 0.09) - 0.085, 0.004); return U(np.minimum(sp, un), f, 0.012)
    q = flaeche(F, (-0.19, -0.19, -0.03), (0.19, 0.08, 0.07), 0.006 if lod == 0 else 0.016, False, Mt.innen); V = q.V; k = np.hypot(V[:, 0], V[:, 1]); un = q.mitte(); q.m[(np.abs(un[:, 0]) < 0.04) & (un[:, 1] < -0.06)] = Mt.alu; T.append(q)
    if lod == 0:
        T += [quader((sx * 0.098, -0.002, 0.004), (0.022, 0.012, 0.006), 0.003, Mt.piano) for sx in (-1, 1)] + [quader((sx * (0.098 + dx), -0.002 + dy, -0.003), (0.0045, 0.0032, 0.002), 0.001, Mt.alu) for sx in (-1, 1) for dx in (-0.012, 0, 0.012) for dy in (-0.005, 0.005)]; T += [quader((s * 0.010, 0, -0.0035), (0.0022, 0.011 if s == 0 else 0.007, 0.002), 0.001, Mt.chrome) for s in (-1, 0, 1)]; T += [quader((sx * 0.105, 0.022, 0.040), (0.040, 0.020, 0.003), 0.0025, Mt.alu, drehung('z', sx * 0.15)) for sx in (-1, 1)]
    return eins(T)
def lenkrad_alt(lod=0, gross=False): # Oldtimer: dünner Holzkranz, drei gelochte Metallspeichen; Bus und Lkw: großer Kranz, vier kräftige Speichen
    n = 60 if lod == 0 else 22; w = np.arange(n) / n * 2 * np.pi; r = 0.215 if gross else 0.186; P = np.stack([np.cos(w) * r, np.sin(w) * r, w * 0], 1); T = [zug(P, kreis(0.0150 if gross else 0.0118, 12 if lod == 0 else 6) * [1, 1.1], Mt.leder if gross else Mt.wood, hoch=(0, 0, 1), zu=True, hart=0.2)]
    if gross:
        def F(P): x, y, z = P.T; h = R(np.hypot(x / 1.15, y) - 0.062, np.abs(z - 0.034) - 0.020, 0.014); t = np.hypot(x, y); q = np.abs(np.abs(y) - 0.10 * t / r - 0.018); return U(h, R(R(q - 0.017 + 0.03 * np.maximum(t - 0.08, 0), np.abs(z - 0.034 + 0.034 * sst(0.06, 0.20, t)) - 0.007, 0.005), t - 0.212, 0.004), 0.010)
        q = flaeche(F, (-0.23, -0.12, -0.02), (0.23, 0.12, 0.07), 0.0036 if lod == 0 else 0.016, False, Mt.innen); T.append(q)
        if lod == 0: T += [quader((s * 0.012, 0, 0.0132), (0.0026, 0.013 if s == 0 else 0.008, 0.002), 0.001, Mt.chrome) for s in (-1, 0, 1)]
    else:
        # gelochte Speiche als Blech: Ringe um die Löcher, dazwischen glatte Felder; zum Kranz hin gebogen und breiter
        br = lambda u: 0.0150 + 0.007 * sst(0.11, 0.18, u); bog = lambda u: 0.040 - 0.040 * sst(0.03, 0.182, u); loch = [(0.072, 0.0062), (0.098, 0.0070), (0.125, 0.0078)] if lod == 0 else []; d = 0.0125; F2 = []
        u0 = 0.030
        for c, rh in loch + [(0.186 + d, 0)]:
            u1 = c - d; ns = max(1, int((u1 - u0) / 0.008)); us = np.linspace(u0, u1, ns + 1); F2 += [[(us[k], -br(us[k])), (us[k + 1], -br(us[k + 1])), (us[k + 1], br(us[k + 1])), (us[k], br(us[k]))] for k in range(ns)]
            if rh:
                e = np.arctan2(br(c), d); w = np.unique(np.concatenate([np.linspace(0, 2 * np.pi, 25)[:-1], [e, np.pi - e, np.pi + e, 2 * np.pi - e]])); I_ = [(c + rh * np.cos(a), rh * np.sin(a)) for a in w]; A_ = []
                for a in w: t = min(d / max(abs(np.cos(a)), 1e-9), br(c) / max(abs(np.sin(a)), 1e-9)); x, y = c + t * np.cos(a), t * np.sin(a); A_.append((x, y * br(x) / br(c)))
                F2 += [[I_[k], A_[k], A_[(k + 1) % len(w)], I_[(k + 1) % len(w)]] for k in range(len(w))]
            u0 = c + d
        F2 = np.array(F2); h = 0.0011; V, N, TT = [], [], []; ab = lambda u: (bog(u + 1e-3) - bog(u - 1e-3)) / 2e-3
        def seite(Q, sg):
            for q in Q: k = len(V); [V.append((x, y, bog(x) + sg * h)) for x, y in q]; [N.append(norm(np.array([[-ab(x), 0, 1.0]]))[0] * sg) for x, y in q]; TT.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if sg > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
        seite(F2, 1); seite(F2, -1)
        def wand(a, b, n): k = len(V); V.extend([(a[0], a[1], bog(a[0]) - h), (b[0], b[1], bog(b[0]) - h), (b[0], b[1], bog(b[0]) + h), (a[0], a[1], bog(a[0]) + h)]); N.extend([(*n, 0.0)] * 4); g = np.cross(np.subtract(V[k + 1], V[k]), np.subtract(V[k + 2], V[k])) @ np.array((*n, 0.0)) > 0; TT.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if g else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
        us = np.linspace(0.030, 0.186, 22)
        for a, b in zip(us[:-1], us[1:]): wand((a, br(a)), (b, br(b)), (0, 1.0)); wand((a, -br(a)), (b, -br(b)), (0, -1.0))
        for c, rh in loch:
            w = np.linspace(0, 2 * np.pi, 25)
            for a, b in zip(w[:-1], w[1:]): m = (a + b) / 2; wand((c + rh * np.cos(a), rh * np.sin(a)), (c + rh * np.cos(b), rh * np.sin(b)), (-np.cos(m), -np.sin(m)))
        q = Netz(np.array(V), np.array(N), np.array(TT), Mt.alu); T += [q.bewegt(drehung('z', a), (0, 0, 0)) for a in (0.0, np.pi, -np.pi / 2)]; T += [dreh([(0.0, 0.020), (0.020, 0.020), (0.034, 0.024), (0.040, 0.032), (0.040, 0.052)], 36 if lod == 0 else 14, Mt.piano, 'z'), dreh([(0.0415, 0.034), (0.0435, 0.034), (0.0435, 0.050)], 36 if lod == 0 else 14, Mt.chrome, 'z')]
        if lod == 0: T += [quader((s * 0.007, 0, 0.0192), (0.0016, 0.008 if s == 0 else 0.005, 0.0012), 0.0007, Mt.chrome) for s in (-1, 0, 1)]
    return eins(T)
# Innere Schale der Kabine; tuer: (z vorn, z hinten) der Türbereiche
def schale(w, zv, zh, yf=0.27, tuer=((0.95, -0.2),), dlo=None, ws=None, hs=None, tunnel=0.15, himmel=Mt.himmel, arm=0.70, belt=None):
    F = w.F; belt = belt or F.belt; h = 0.014
    def dick(P):
        y, z = P[:, 1], P[:, 2]; t = 0.030 + 0.045 * sst(belt(z) + 0.01, belt(z) - 0.03, y)
        for a, b in tuer: k = sst(a, a - 0.08, z) * sst(b, b + 0.08, z); ya = arm + 0.05 * (z - (a + b) / 2) / (a - b); t = t + k * (0.055 * sst(ya + 0.012, ya - 0.004, y) * sst(ya - 0.09, ya - 0.045, y) + 0.030 * sst(yf + 0.22, yf + 0.17, y))
        return t
    I = lambda P: R(R(R(F.F(P) + dick(P), P[:, 2] - zv(P[:, 1]), 0.02), zh(P[:, 1]) - P[:, 2], 0.02), yf + tunnel * np.exp(-(P[:, 0] / 0.13) ** 4) - P[:, 1], 0.03); q = flaeche(I, (0, yf - 0.06, zh(0.6) - 0.35), (F.B, F.H, zv(0.4) + 0.3), h, True, Mt.innen); q.N = -q.N; q.T = q.T[:, ::-1]
    for fn, b in ((dlo, 0.012), (ws, 0.02), (hs, 0.02)):
        if fn is None: continue
        k = q.V[:, 1] > belt(q.V[:, 2]) - 0.10; f = (w.fS if fn is dlo else w.fA if fn is ws else w.fC)(q.V); k &= f > -0.115 # nahe an der jeweiligen Scheibe
        d = np.full(len(q.V), 9.0); d[k] = fn(q.V[k]) + b; d = q.linien(d, (0,)); weg = q.zwischen(d, -9, 0); E = q.rand(weg)[:, ::-1]; E = E[(np.abs(d[E]) < 1e-6).all(1)]; q.ohne(weg)
        if len(E): q.kragen(E, -q.N * 0.019, Mt.innen, 0)
    d = q.linien(belt(q.V[:, 2]) + 0.02 - q.V[:, 1], (0,)); q.m[q.zwischen(d, -9, 0)] = himmel; C = q.mitte(); n = q.N[q.T].mean(1); q.m[(C[:, 1] < yf + 0.35) & (n[:, 1] > 0.6)] = Mt.teppich
    for a, b in tuer: # Einsatz in der Türverkleidung
        V = q.V; ya = arm; L = rundweg([(b + 0.09, ya + 0.045), (a - 0.12, ya + 0.075), (a - 0.12, belt(0.4) - 0.055), (b + 0.09, belt(b) - 0.045)], 0.03); k = (q.N[:, 0] < -0.5) & (V[:, 1] > ya + 0.02) & (V[:, 0] > 0.4); d = np.full(len(V), 9.0); d[k] = abstand(V[k][:, [2, 1]], L); d = q.linien(d, (-0.004, 0)); q.m[q.zwischen(d, -9, -0.004)] = Mt.leder; q.m[q.zwischen(d, -0.004, 0)] = Mt.alu
    w.innenh.append(q); w.schale = I
# Kleinteile der Kabine: Sonnenblenden, Leseleuchte, Haltegriffe, Gurte, Türöffner, Fensterschalter, Lautsprecher
def ausbau(w, ws, tuer, sx, yf, arm, belt, klassik=False, blende=True):
    F = w.F; T = []
    class S_: pass
    S_.F = staticmethod(w.schale); auf_ = lambda M, c, h, r, m, c2=None: quader((0, 0, 0) if c2 is None else c2, h, r, m).bewegt(M, c)
    def rahmen(N, X=(1, 0, 0)): N = norm(np.asarray(N, float)); X = np.asarray(X, float) - N * np.dot(X, N); X = X / np.linalg.norm(X); return np.stack([X, N, np.cross(X, N)], 1) # Spalten: quer, Normale, längs
    if ws is not None and blende:
        for x in (sx, 0.0):
            z = np.linspace(F.zf - 0.2, -1.2, 260); P, N = strahl(F, np.stack([z * 0 + x, z * 0 + F.H + 0.6, z], 1), (0, -1, 0)); d = ws(P) + 0.02; k = np.where((d[:-1] < 0) & (d[1:] >= 0))[0]
            if not len(k): continue
            k = k[-1]; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[k:], axis=0), axis=1))]); an = lambda t: (np.array([np.interp(t, l, P[k:, a]) for a in range(3)]), norm(np.array([[np.interp(t, l, N[k:, a]) for a in range(3)]]))[0])
            if x: # Blende mit Achse und kleinem Spiegelfach
                C, n = an(0.18)
                for s in (1, -1):
                    g = np.array([s, 1, 1.0]); M = rahmen(n * g); c = (C - n * 0.047) * g; T += [auf_(M, c, (0.150, 0.0075, 0.060), 0.0065, Mt.himmel), auf_(M, c, (0.055, 0.0012, 0.030), 0.001, Mt.innen, (0, -0.0078, 0)), rohr(np.array([c + M @ np.array(q) for q in ([-0.143, 0.004, 0.058 if (M @ [0, 0, 1])[2] > 0 else -0.058], [0.143, 0.004, 0.058 if (M @ [0, 0, 1])[2] > 0 else -0.058])]), 0.0058, Mt.innen, 10)]
            else:
                C, n = an(0.25); M = rahmen(n); c = C - n * 0.038; T += [auf_(M, c, (0.082, 0.011, 0.050), 0.009, Mt.himmel), auf_(M, c, (0.028, 0.002, 0.020), 0.0018, Mt.spiegelweiss, (0.038, -0.0105, 0.012)), auf_(M, c, (0.028, 0.002, 0.020), 0.0018, Mt.spiegelweiss, (-0.038, -0.0105, 0.012))] + [auf_(M, c, (0.010, 0.0022, 0.005), 0.0015, Mt.piano, (q, -0.0105, -0.026)) for q in (-0.045, -0.015, 0.015, 0.045)]
    aussen = lambda G, s, y, z, dy=0.0: (lambda P, N: (P * [s, 1, 1], N * [s, 1, 1]))(*strahl(G, np.stack(np.broadcast_arrays(1.7, np.asarray(y, float), np.asarray(z, float)), -1).reshape(-1, 3), (-1, dy, 0)))
    for i, (a, b) in enumerate(tuer):
        zg = (a + b) / 2 - 0.12
        for s in ((-1,) if i == 0 else (1, -1)): # Haltegriff über der Tür
            z = np.array([zg - 0.085, zg - 0.07, zg - 0.04, zg + 0.04, zg + 0.07, zg + 0.085]); yd = strahl(F, [[0.2, F.H + 0.5, zg]], (0, -1, 0))[0][0, 1]; xd = aussen(F, 1, yd - 0.10, zg)[0][0, 0] - 0.075; P, N = strahl(F, np.stack([z * 0 + s * xd, z * 0 + F.H + 0.5, z], 1), (0, -1, 0)); h = np.array([0.036, 0.062, 0.074, 0.074, 0.062, 0.036]); N[:, 1].min() > 0.75 and T.append(rohr(P - N * h[:, None], 0.0078, Mt.himmel, 12))
        for s in (1, -1):
            ya = arm; Pi, Ni = aussen(S_, s, ya + 0.105, a - 0.26); c = Pi[0]
            T += [quader(c - Ni[0] * 0.001, (0.003, 0.019, 0.060), 0.0028, Mt.innen if klassik else Mt.piano), rohr(np.array([c - Ni[0] * 0.004 + [0, -0.002, 0.045], c - Ni[0] * 0.018 + [0, 0.0, 0.030], c - Ni[0] * 0.020 + [0, 0.001, -0.030]]), 0.0065, Mt.chrome if klassik else Mt.alu, 10)]
            if klassik: # Fensterkurbel
                P0 = aussen(S_, s, ya - 0.14, (a + b) / 2 + 0.05)[0][0]; T += [rohr(np.array([P0, P0 - [s * 0.03, 0, 0]]), 0.011, Mt.chrome, 12), rohr(np.array([P0 - [s * 0.028, 0, 0], P0 - [s * 0.034, 0.05, -0.07]]), 0.006, Mt.chrome, 10), kugel(P0 - np.array([s * 0.050, 0.052, -0.072]), 0.015, Mt.innen, 12, 8)]
            else:
                P0 = aussen(S_, s, ya + 0.045, a - 0.36)[0][0]; c = np.array([P0[0] - s * 0.030, ya + 0.0045, a - 0.36]); T.append(quader(c, (0.019, 0.004, 0.056 if i == 0 and s > 0 else 0.030), 0.003, Mt.piano)); T += [quader(c + [dx, 0.005, dz], (0.0055, 0.0032, 0.010), 0.0018, Mt.innen) for dx in ((-0.008, 0.008) if i == 0 and s > 0 else (0,)) for dz in ((-0.026, 0.004) if i == 0 and s > 0 else (0,))]
            yl = yf + 0.155; P0, N0 = aussen(S_, s, yl, a - 0.23); n = -N0[0]; X = norm(np.array([[0, 1.0, 0]]) - n * n[1])[0]; M = np.stack([X, n, np.cross(X, n)], 1); T += [dreh([(0.074, 0.0), (0.074, 0.005), (0.069, 0.007), (0.066, 0.003)], 30, Mt.innen if klassik else Mt.alu, 'y').bewegt(M, P0[0]), dreh([(0.0665, 0.003), (0.03, 0.006), (0, 0.007)], 30, Mt.grille, 'y').bewegt(M, P0[0])]
    b = tuer[0][1]
    for s in (1, -1): # Gurt an der B-Säule
        yo = belt(b) + 0.27
        while yo > belt(b) + 0.04 and abs(aussen(S_, s, yo + 0.03, b - 0.045)[0][0][0]) > 1.3: yo -= 0.02 # flache Dächer: Umlenkung unter die Dachkante
        y = np.array([yo, yo - 0.10, (yo + yf) / 2 + 0.1, yf + 0.36, yf + 0.20]); z = b - np.array([0.045, 0.04, 0.03, 0.02, 0.02]); P, N = aussen(S_, s, y, z); P = P - N * np.array([0.012, 0.016, 0.020, 0.016, 0.010])[:, None]; T += [zug(P, recht(0.0011, 0.0235), Mt.trim, hoch=(0, 0, 1)), quader(P[0] + [0, 0.012, 0], (0.012, 0.030, 0.026), 0.008, Mt.innen), quader(P[2] - N[2] * 0.002, (0.0025, 0.021, 0.027), 0.002, Mt.alu)]
    w.innen += T
def innenspiegel(P, lod=0): # am Scheibenrand oben
    q = [quader((0, 0, 0), (0.115, 0.032, 0.012), 0.010, Mt.piano), Netz(np.array([[-0.105, -0.025, 0.0125], [0.105, -0.025, 0.0125], [0.105, 0.025, 0.0125], [-0.105, 0.025, 0.0125]]), np.tile([0, 0, 1.0], (4, 1)), [[0, 1, 2], [0, 2, 3]], Mt.mirror)]; D = drehung('y', np.pi - 0.25) @ drehung('x', 0.12); return eins([k.bewegt(D, P) for k in q] + [rohr(np.array([np.array(P) + [0, 0.0, 0.012], np.array(P) + [0, 0.03, 0.05], np.array(P) + [0, 0.055, 0.085]]), 0.009, Mt.innen, 8)])

# Große Kabinen (Bus, Lkw): innere Schale mit Boden auf yf, Ausschnitte aus Umrissen: ('s', L (z,y)), ('v', L (x,y)), ('h', L (x,y))
def schale2(w, yf, off, zv, zh, loch, h=0.03, zus=None, bodenm=Mt.teppich, wand=Mt.innen, himmel=Mt.himmel, yh=1.5):
    F = w.F; I = lambda P: (lambda f: zus(P, f) if zus else f)(R(R(R(F.F(P) + off, P[:, 2] - zv, 0.02), zh - P[:, 2], 0.02), yf - P[:, 1], 0.03)); q = flaeche(I, (0, yf - 0.06, zh - 0.05), (F.B, F.H + 0.02, zv + 0.05), h, True, wand); q.N = -q.N; q.T = q.T[:, ::-1]
    for t, L in loch:
        V = q.V; L = np.asarray(L, float); A, k = (V[:, [2, 1]], V[:, 0] > F.B - off - 0.22) if t == 's' else (V[:, [0, 1]], V[:, 2] > zv - 0.35 - off) if t == 'v' else (V[:, [0, 1]], V[:, 2] < zh + 0.25 + off); d = np.full(len(V), 9.0); d[k] = abstand(A[k], L) + 0.012; d = q.linien(d, (0,)); weg = q.zwischen(d, -9, 0); E = q.rand(weg)[:, ::-1]; E = E[(np.abs(d[E]) < 1e-6).all(1)]; q.ohne(weg)
        if len(E): q.kragen(E, -q.N * (off - 0.012), wand, 0)
    d = q.linien(yh - q.V[:, 1], (0,)); q.m[q.zwischen(d, -9, 0)] = himmel; n = q.N[q.T].mean(1); C = q.mitte(); q.m[(n[:, 1] > 0.6) & (C[:, 1] < yh)] = bodenm; return q
def bussitz(lod=0): # Schalensitz mit Polster und Haltegriff; Ursprung Hüftpunkt
    n = 0.24
    def F(P): x, y, z = P.T; f = R(R(np.abs(x) - 0.215, np.abs(y + 0.115 - 0.02 * sst(0, 0.3, z)) - 0.030, 0.025), np.abs(z - 0.13) - 0.235, 0.05); q = dreh2(P, (0, -0.10, -0.12), -n); g = R(R(np.abs(x) - 0.215 + 0.05 * sst(0.45, 0.66, q[:, 1]), np.abs(q[:, 2] + 0.035 - 0.012 * gauss(q[:, 1] - 0.16, 0.12)) - 0.032, 0.025), np.abs(q[:, 1] - 0.31) - 0.34, 0.06); return U(f, g, 0.03)
    q = flaeche(F, (-0.24, -0.2, -0.45), (0.24, 0.62, 0.4), 0.02 if lod == 0 else 0.04, False, Mt.leder); return eins([q, rohr(np.array([[0, -0.14, 0.1], [0, -0.47, 0.02]]), 0.022, Mt.trim, 8)] + ([zug(np.array([[-0.16, 0.50, -0.30], [-0.13, 0.575, -0.315], [0.13, 0.575, -0.315], [0.16, 0.50, -0.30]]), kreis(0.011, 8), Mt.sattel)] if lod == 0 else []))
