# Räder: Reifen mit Rillen, Felge aus Sektoren (Formel), Muttern, Nabendeckel; dazu Bremsscheibe mit Sattel. Achse = x, außen +x, Normradius 0.335, halbe Breite 0.108
from form import *
Q = [0.335, 0.108]
def reifen(rf, lod, hoch=0.112, grob=0):
    n = {0: 72, 1: 32, 2: 18}[lod]; a, b = Q; w = hoch; L = [(rf - 0.006, 0.086), (rf + 0.008, 0.099), (rf + 0.022, w - 0.004), (rf + (a - rf) * 0.55, w), (a - 0.020, w - 0.005), (a - 0.008, w - 0.013)]
    if lod == 0: L = [(rf - 0.006, 0.086), (rf + 0.004, 0.0965), (rf + 0.012, 0.1035), (rf + 0.0125, 0.1055), (rf + 0.017, 0.1065), (rf + 0.018, 0.1055), (rf + 0.03, w - 0.002), (rf + (a - rf) * 0.55, w), (a - 0.030, w - 0.002), (a - 0.020, w - 0.0055), (a - 0.011, w - 0.011), (a - 0.0045, w - 0.018)]
    x0 = L[-1][1]; R0 = []
    if lod == 0:
        X = [x0 - 0.004]; ri = [0.064, 0.024] if not grob else [0.05]
        for g in ri: X += [g + 0.0045, g + 0.0038, g - 0.0038, g - 0.0045]
        for i, x in enumerate(X): k = (i - 1) % 4 in (1, 2) and i > 0; R0.append((a - 0.0022 * (x / x0) ** 2 - (0.0075 if k else 0), x))
    pr = L + R0; pr = pr + [(r, -x) for r, x in pr[::-1]]; pr = pr[::-1]; q = dreh(pr, n, Mt.flanke, 'x', hart=0.55); C = q.mitte(); k = np.hypot(C[:, 1], C[:, 2]) > a - 0.0125; q.m[k & (np.abs(C[:, 0]) < w - 0.012)] = Mt.lauf
    if grob and lod == 0: # Stollen: einzelne Blöcke an den Schultern
        S = []
        for i in range(26):
            for s in (-1, 1): t = (i + (0.5 if s > 0 else 0)) / 26 * 2 * np.pi; S.append(quader((0, 0, 0), (0.021, 0.0085, 0.024), 0.003, Mt.lauf).bewegt(drehung('x', t), (s * 0.080, np.cos(t) * (a - 0.0015), np.sin(t) * (a - 0.0015))))
        for i in range(30):
            for s in (-1, 1): t = (i + (0.5 if s > 0 else 0)) / 30 * 2 * np.pi; S.append(quader((0, 0, 0), (0.017, 0.007, 0.0145), 0.0025, Mt.lauf).bewegt(drehung('x', t) @ drehung('y', s * 0.35), (s * 0.026, np.cos(t) * (a - 0.0005), np.sin(t) * (a - 0.0005))))
        q = eins([q] + S)
    return q
def bett(rf, lod, m, lippe=0.0): # Felgenhorn und Innenbett
    n = {0: 72, 1: 32, 2: 18}[lod]; P = [(rf + 0.004, 0.0945), (rf + 0.006, 0.0985), (rf + 0.003, 0.1005), (rf - 0.004, 0.0985), (rf - 0.007, 0.093), (rf - 0.010 - lippe, 0.070 - lippe), (rf - 0.013 - lippe, 0.04), (rf - 0.020 - lippe, -0.09)] if lod == 0 else [(rf + 0.005, 0.098), (rf - 0.005, 0.098), (rf - 0.016, 0.03), (rf - 0.02, -0.09)]
    q = dreh([(r, x) for r, x in P], n, m, 'x', hart=0.3); d = dreh([(rf - 0.018, -0.070), (0.0, -0.070)], n // 2, Mt.dark, 'x'); 
    for k in (q, d): # Normalen nach innen/außen richten
        N = k.N; r = k.V * [0, 1, 1]; s = np.einsum('ij,ij->i', N, -r) + N[:, 0] * 0.05; 
        if s.mean() < 0: k.N = -k.N
        richtig(k)
    return eins([q, d])
def sektor(fn, n, rf, h, m): # fn(u, v, x) mit u radial, v quer (>= 0): halber Sektor, gespiegelt und n-mal gedreht
    F = lambda P: np.maximum(fn(P[:, 1], P[:, 0], P[:, 2]), np.hypot(P[:, 0], P[:, 1]) - rf + 0.0065); w = np.pi / n; q = flaeche(F, (0, 0 if n > 2 else -0.02, -0.03), (rf * np.sin(min(w, np.pi / 2)) + 0.012, rf + 0.006, 0.112), h, True, m); a = np.arctan2(q.V[:, 0], q.V[:, 1]); d = a - w; d = q.linien(d, (0,)); q.ohne(~q.zwischen(d, -9, 1e-9)); q = eins([q, q.spiegel()]); q = q.bewegt([[0, 0, 1], [0, 1, 0], [1, 0, 0]]); q = richtig(q); return eins([q.bewegt(drehung('x', i * 2 * w)) for i in range(n)])
def schau(q, rf, r0, r1, m=Mt.alu, tief=0.0024, **k): # glanzgedrehte Schauseite: alles, was näher als tief an der Außenfläche liegt
    e = np.hypot(q.V[:, 1], q.V[:, 2]); d = np.maximum(xs(e, rf, **k) - tief - q.V[:, 0], np.maximum(r0 - e, e - r1)); d = np.where(q.N[:, 0] > 0.1, d, np.maximum(d, 0.004)); d = q.linien(d, (0,)); q.m[q.zwischen(d, -9, 0)] = m; q.woelbe(q.m == m, 0.25); return q
def nabe(u, v, x, rn, xn, d=0.05, r=0.008): e = np.hypot(u, v); return R(R(e - rn, x - xn, r), xn - d - x, r)
def muttern(n, r0, x, lod, m=Mt.chrome, r=0.0085):
    if lod: return []
    return [dreh([(r * 1.25, -0.004), (r * 1.25, 0.001), (r, 0.0015), (r, 0.011), (r * 0.7, 0.014), (0, 0.0145)], 6, m, 'x', hart=0.3).bewegt(np.eye(3), (x, np.cos(t) * r0, np.sin(t) * r0)) for t in (np.arange(n) + 0.5) / n * 2 * np.pi]
def deckel(r, x, lod, m=Mt.piano, z=Mt.chrome):
    n = 24 if lod == 0 else 10; q = [dreh([(r, x - 0.012), (r, x), (r * 0.93, x + 0.0022), (r * 0.86, x + 0.0016)], n, z, 'x', hart=0.4), dreh([(r * 0.86, x + 0.0012), (r * 0.4, x + 0.003), (0, x + 0.0036)], n, m, 'x', hart=0)]
    if lod == 0: q += [quader((x + 0.0042, 0.0, s * r * 0.24), (0.001, r * (0.46 if s == 0 else 0.30), r * 0.055), 0.0006, z) for s in (-1, 0, 1)]
    return q
ART = {}
def art(f): ART[f.__name__] = f; return f
def xs(r, rf, a=0.088, t=0.03, e=2.0): return a - t * (1 - np.clip(r / rf, 0, 1)) ** e # Außenfläche der Speichen, zur Nabe hin eingezogen
def speiche(u, v, x, w, rf, d=0.03, r=0.004, **k): e = np.hypot(u, v); X = xs(e, rf, **k); return R(R(w, x - X - 0.0, r), X - d - x, r)
@art
def multi(lod): # fünf schlanke Doppelspeichen
    rf = 0.240; fn = lambda u, v, x: U(speiche(u, v, x, np.abs(np.abs(v) - (0.0135 + 0.135 * np.maximum(u - 0.03, 0))) * 0.985 - (0.0095 - 0.012 * np.clip(u - 0.05, 0, 1) + 0.03 * np.maximum(u - 0.19, 0)), rf, t=0.026, e=1.6), nabe(u, v, x, 0.052, 0.066), 0.014); return rf, sektor(fn, 5, rf, 0.0042 if lod == 0 else 0.009, Mt.rim), Mt.rim, muttern(5, 0.036, 0.055, lod) + deckel(0.0225, 0.0675, lod)
@art
def sport(lod): # fünf Y-Speichen, Schauseite glanzgedreht, Taschen dunkel
    rf = 0.250
    def fn(u, v, x): w = U(np.maximum(np.abs(v) - 0.0175 + 0.02 * np.maximum(u - 0.05, 0), (u - 0.118) * 0.8), np.maximum(np.abs(np.abs(v) - 0.36 * np.maximum(u - 0.088, 0)) * 0.94 - 0.0088, (0.095 - u) * 0.8), 0.008); return U(speiche(u, v, x, w, rf, d=0.034, r=0.003, a=0.090, t=0.04, e=1.5), nabe(u, v, x, 0.050, 0.060), 0.012)
    q = sektor(fn, 5, rf, 0.0042 if lod == 0 else 0.009, Mt.felge2); schau(q, rf, 0.058, 9, a=0.090, t=0.04, e=1.5); return rf, q, Mt.felge2, muttern(5, 0.035, 0.049, lod, Mt.felge2) + deckel(0.021, 0.0615, lod)
@art
def steel(lod): # Radzierblende mit neun breiten Flügeln
    rf = 0.222; fn = lambda u, v, x: U(speiche(u, v, x, np.abs(v + 0.0) - (0.010 + 0.125 * u), rf, d=0.010, r=0.0045, a=0.091, t=0.012, e=1.2) + 0.0, nabe(u, v, x, 0.075, 0.084, 0.02, 0.014), 0.016); return rf, sektor(fn, 9, rf, 0.0045 if lod == 0 else 0.01, Mt.rim), Mt.dark, deckel(0.028, 0.0845, lod)
@art
def offroad(lod): # sechs kräftige Speichen, verschraubter Ring
    rf = 0.192; fn = lambda u, v, x: U(speiche(u, v, x, np.abs(v) - (0.031 - 0.055 * np.clip(u - 0.03, 0, 0.1) + 0.35 * np.maximum(u - 0.145, 0)), rf, d=0.036, r=0.006, a=0.080, t=-0.006, e=1), nabe(u, v, x, 0.060, 0.088, 0.06, 0.012), 0.012); q = sektor(fn, 6, rf, 0.0045 if lod == 0 else 0.01, Mt.felge2); z = [q]
    if lod == 0:
        z += [dreh([(rf + 0.002, 0.096), (rf + 0.001, 0.102), (rf - 0.014, 0.102), (rf - 0.016, 0.092)], 64, Mt.felge2, 'x', hart=0.4)]; z += [dreh([(0.0042, 0), (0.0042, 0.003), (0, 0.0036)], 6, Mt.alu, 'x', hart=0.3).bewegt(np.eye(3), (0.102, np.cos(t) * (rf - 0.0065), np.sin(t) * (rf - 0.0065))) for t in np.arange(24) / 24 * 2 * np.pi]
    return rf, eins(z), Mt.felge2, muttern(6, 0.045, 0.080, lod) + deckel(0.026, 0.092, lod, Mt.felge2, Mt.felge2)
@art
def mag(lod): # klassische Gussfelge, polierter Rand
    rf = 0.198; fn = lambda u, v, x: U(speiche(u, v, x, np.abs(v) - (0.017 + 0.42 * np.maximum(u - 0.03, 0) ** 1.7), rf - 0.0, d=0.030, r=0.005, a=0.060, t=-0.006, e=1), nabe(u, v, x, 0.050, 0.074, 0.05, 0.012), 0.014); q = sektor(fn, 5, rf - 0.012, 0.0042 if lod == 0 else 0.009, Mt.felge2); schau(q, rf, 0.056, 9, a=0.060, t=-0.006, e=1); return rf, q, Mt.chrome, muttern(5, 0.034, 0.066, lod) + deckel(0.02, 0.0765, lod, Mt.chrome, Mt.chrome)
@art
def truck(lod): # Stahlscheibe mit Löchern und Radnabe
    rf = 0.205
    def fn(u, v, x): e = np.hypot(u, v); X = 0.030 + 0.050 * sst(0.115, 0.15, e) - 0.012 * sst(0.17, 0.2, e); f = R(e - rf + 0.004, np.abs(x - X) * 0.8 - 0.006, 0.003); f = R(f, 0.0155 - np.hypot((u - 0.158) * 0.9, v), 0.003); return U(f, R(R(e - 0.066, x - 0.094, 0.012), 0.02 - x, 0.004), 0.006)
    return rf, sektor(fn, 10, rf, 0.0045 if lod == 0 else 0.01, Mt.rim), Mt.rim, muttern(10, 0.094, 0.034, lod, Mt.chrome, 0.0095) + deckel(0.03, 0.0945, lod, Mt.chrome, Mt.chrome)
def rad(name, lod=0):
    rf, f, m, z = ART[name](lod); T = [reifen(rf, lod, 0.112 if name not in ('sport',) else 0.110, name == 'offroad'), bett(rf, lod, m if name != 'steel' else Mt.dark, 0.012 if name == 'mag' else 0), f] + z; return eins(T)
def bremse(lod=0): # Scheibe (steht), Topf, Sattel mit Kolben; dreht nicht mit
    n = 56 if lod == 0 else 18; S = [dreh([(0.092, -0.028), (0.176, -0.028), (0.176, -0.006), (0.092, -0.006)], n, Mt.scheibe, 'x', hart=0.4), dreh([(0.092, -0.006), (0.090, 0.018), (0.070, 0.022), (0.0, 0.022)], n, Mt.dark, 'x', hart=0.4)]; w = 0.55
    def F(P): x, y, z = P.T; r = np.hypot(y, z); a = np.abs(np.arctan2(y, -z)); f = R(R(np.abs(r - 0.148) - 0.044, (a - w) * r, 0.014), np.abs(x + 0.017) - 0.040, 0.012); g = R(np.abs(r - 0.146) - 0.022, np.abs(a - w * 0.45) * r - 0.016, 0.006); return np.maximum(f, -np.maximum(g, 0.0175 - x) + 0.0)
    if lod == 0: S.append(flaeche(F, (-0.07, -0.12, -0.21), (0.035, 0.12, -0.05), 0.0055, False, Mt.sattel))
    else: S.append(quader((-0.017, 0, -0.148), (0.038, 0.075, 0.04), 0.01, Mt.sattel))
    return eins(S)
RAEDER = list(ART)
