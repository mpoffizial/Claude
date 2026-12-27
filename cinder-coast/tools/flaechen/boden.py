# Bodenoberflächen: Asphalt, Gehwegplatten, Mosaikpflaster, Basaltpflaster, Beton, Kies, Sand, Bitumen
import sys, numpy as np
from kachel import *
def misch(a, b, t): return a + (b - a) * t[..., None]
def asphalt(name='asphalt', m=2.0, s=11, alt=0.0):
    X, Y = gitter(); n = int((m / .0078) ** 2); P = lockere(n, s, 3); r = rnd(s + 1); x, y = biege(X, Y, s + 5, .0006, 60, 500)
    d, i = zellen(P, x, y); e = kante(P, x, y, d, i) * m; k = i[..., 0]; gr = r.random(n) ** 1.6; hoch = r.random(n)
    korn = st(.0002, .0011, e - .0007 * (1 - gr[k])); fein = rauschen(s + 7, .4, 150, 900); mid = rauschen(s + 8, 1.6, 6, 60); gross = rauschen(s + 9, 2.4, 1, 6)
    da = st(.25, .75, hoch[k] + .10 * mid + .22 * alt)  # wie weit das Korn freiliegt
    pal = np.stack([lin(h) for h in (0x6c6b69, 0x7d7a75, 0x5a5a5b, 0x8f8a82, 0x9a8f80, 0xb5afa4, 0x4a4b4d, 0x77706a)]); pk = r.choice(8, n, p=[.24, .2, .2, .11, .07, .04, .09, .05]); hell = r.normal(1, .16, n)
    F = pal[pk][k] * hell[k][..., None] * (1 + .10 * fein)[..., None]; binder = misch(np.broadcast_to(lin(0x3c3b3a), F.shape), np.broadcast_to(lin(0x6a645b), F.shape), st(-.6, 1.6, mid + .4 * gross + .5 * fein) * (.45 + .4 * alt))
    C = misch(binder, F, korn * da); C *= (1 + .05 * gross + .035 * mid)[..., None]; h = korn * (.35 + .65 * da) * .0011 * (.6 + .8 * gr[k]) + fein * .00007 + mid * .00012
    C = C * .80; sichere(name, C, h, m, np.clip(.93 - .10 * korn * da + .03 * fein, 0, 1), nk=.9, ao=np.ones_like(h), q=(56, 52))
def altasphalt(m=4.0, s=151):
    """gealterter Asphalt: Netzrisse, lange Risse, vergossene Risse, Ausbrüche"""
    X, Y = gitter(); r = rnd(s); fein = rauschen(s + 7, .4, 150, 900); mid = rauschen(s + 8, 1.6, 10, 110); gross = rauschen(s + 9, 2.4, 1, 7)
    n = int((m / .0105) ** 2); P = lockere(n, s, 2); d, i = zellen(P, X, Y); e = kante(P, X, Y, d, i) * m; k = i[..., 0]; gr = r.random(n) ** 1.6; korn = st(.0002, .0014, e - .0009 * (1 - gr[k])); pal = np.stack([lin(h) for h in (0x73716e, 0x86827c, 0x626160, 0x98928a, 0xa29685, 0x525254)])[r.choice(6, n, p=[.26, .22, .2, .12, .08, .12])][k]
    F = pal * (r.normal(1, .16, n)[k] * (1 + .1 * fein))[..., None]; binder = misch(np.broadcast_to(lin(0x494744), F.shape), np.broadcast_to(lin(0x6f6a62), F.shape), st(-.6, 1.6, mid + .4 * gross + .5 * fein)); C = misch(binder, F, korn * .72); h = korn * .0010 * (.6 + .8 * gr[k]) + fein * .00007 + mid * .00022
    def netz(N, q, amp, b, lo=10, hi=260):  # Rissnetz mit wechselnder Breite
        Q = lockere(N, s + q, 1); x, y = biege(X, Y, s + q + 1, amp, lo, hi); dd, ii = zellen(Q, x, y); a = kante(Q, x, y, dd, ii) * m; w = b * (.35 + 1.1 * st(-1, 1.4, rauschen(s + q + 3, 1.8, 6, 90))); return st(w, w * .25, a), ii[..., 0], a
    zone = st(.35, .95, rauschen(s + 20, 2.6, 1, 9) + .25 * rauschen(s + 21, 1.8, 8, 60)); n1, i1, a1 = netz(900, 30, .0018, .0036); n2, i2, a2 = netz(14, 40, .008, .0050, 3, 200); riss = np.maximum(n1 * zone, n2 * st(-.9, .1, rauschen(s + 22, 2.2, 1, 12))); kante1 = np.maximum(st(.016, .0, a1) * zone, st(.02, 0, a2)) * .5
    kipp = (r.random((900, 2)) - .5)[i1] * .006 * zone[..., None]; stk = r.normal(1, .05, 900)[i1]; C = C * (1 + (stk - 1) * zone)[..., None]; C = misch(C, C * 1.22, kante1); aus = st(.60, .66, rauschen(s + 23, 1.9, 10, 120) * .22 + zone * .62 + n1 * .12) * zone; h -= aus * .0075; grund = np.broadcast_to(lin(0x5b564c), C.shape) * (1 + .35 * fein + .2 * mid)[..., None]; C = misch(C, grund, aus * .8)
    C = misch(C, np.broadcast_to(lin(0x1d1b19), C.shape) * (1 + .3 * fein)[..., None], riss * .93); h -= riss * .0062; h += (kipp * np.stack([fein, mid], -1)).sum(-1) * .02
    n3, i3, a3 = netz(3, 50, .012, .001, 2, 60); wo = st(-.2, .25, rauschen(s + 24, 2.4, 1, 6)); br = .021 + .006 * rauschen(s + 25, 1.8, 6, 60); tar = st(br, br * .82, a3) * wo; C = misch(C, np.broadcast_to(lin(0x232221), C.shape) * (1 + .10 * fein + .12 * mid)[..., None], tar * .92); h = h * (1 - tar * .85) + tar * .0012
    C = C * .80; rau = np.clip(.93 - .08 * korn + .03 * fein - .42 * tar, 0, 1); ao = np.clip(1 - .55 * riss - .25 * aus, 0, 1); sichere('altasphalt', C, h, m, rau, ao=ao, nk=.9, q=(58, 52), flach=True)
def platten(m=3.2, s=31, N=4):
    X, Y = gitter(); r = rnd(s); gz = m / N; u = X * N; v = Y * N; ro = np.floor(v).astype(int) % N; off = np.array([0, .5, 0, .5])[ro]; u = u + off; c = np.floor(u).astype(int) % N; fx = (u % 1 - .5) * gz; fy = (v % 1 - .5) * gz; nr = ro * N + c
    kn = rauschen(s + 1, 1.3, 40, 700) * .0011 + rauschen(s + 2, 2.0, 12, 80) * .0010; ab = st(.35, 2.2, rauschen(s + 3, 1.8, 10, 90)) * .010  # abgestoßene Kanten
    q = np.stack([np.abs(fx), np.abs(fy)], -1) - (gz / 2 - .0042 - .006); e = -(np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .006) + kn - ab * st(.05, .0, np.minimum(gz / 2 - np.abs(fx), gz / 2 - np.abs(fy)))
    pl = st(0, .0022, e); fase = st(0, .0085, e); fein = rauschen(s + 4, .5, 120, 900); mid = rauschen(s + 5, 1.7, 8, 70); gross = rauschen(s + 6, 2.4, 1, 7); kip = (r.random((N * N, 2)) - .5) * .006; hoe = r.random(N * N) * .0016
    P = lockere(26000, s + 7, 2); d, i = zellen(P, X, Y); ed = kante(P, X, Y, d, i) * m; stein = st(.0004, .0018, ed - .004 * (rnd(s + 8).random(26000)[i[..., 0]] ** 2)); wo = st(.2, 1.4, rauschen(s + 9, 1.8, 6, 60)) * .55  # freigelegter Zuschlag
    ton = r.normal(1, .075, N * N)[nr]; warm = r.random(N * N)[nr]; C = misch(np.broadcast_to(lin(0x989590), X.shape + (3,)), np.broadcast_to(lin(0xa59e92), X.shape + (3,)), warm) * ton[..., None]
    korn = np.stack([lin(h) for h in (0x7a7672, 0x8d877f, 0x66625f, 0xa8a196, 0x5a5552)])[rnd(s + 10).integers(0, 5, 26000)][i[..., 0]]; C = misch(C, korn, stein * wo * .8); C *= (1 + .055 * fein + .06 * mid + .05 * gross)[..., None]
    L = lockere(900, s + 11, 1); d1, i1 = zellen(L, X, Y, 1); rr = (rnd(s + 12).random(900) ** 3 * .0042 + .0007)[i1]; pore = st(rr, rr * .55, d1 * m); C *= (1 - .6 * pore)[..., None]
    fl = st(.9, 2.2, rauschen(s + 13, 2.1, 3, 30)) ; C = misch(C, C * np.array([.62, .60, .56]), fl * .55); rand = st(.05, .0, np.minimum(gz / 2 - np.abs(fx), gz / 2 - np.abs(fy))) * st(-.6, 1.2, rauschen(s + 14, 1.7, 5, 60)); C = misch(C, C * np.array([.66, .62, .55]), rand * .65)
    K = lockere(60, s + 15, 1); d2, i2 = zellen(K, *biege(X, Y, s + 16, .004, 20, 90), 1); kr = (rnd(s + 17).random(60) * .009 + .007)[i2]; kau = st(kr, kr * .75, d2 * m) * (rnd(s + 18).random(60) < .55)[i2]; C = misch(C, np.broadcast_to(lin(0x55524e), C.shape), kau * .72)
    fuge = np.broadcast_to(lin(0x4b453c), C.shape) * (1 + .25 * fein + .2 * mid)[..., None]; moos = st(.55, 1.5, rauschen(s + 19, 1.9, 3, 40)) * (1 - pl); fuge = misch(fuge, np.broadcast_to(lin(0x4e5530), C.shape) * (1 + .3 * fein)[..., None], moos)
    C = misch(fuge, C, pl); h = pl * (.0045 + hoe[nr] + kip[nr, 0] * fx / gz + kip[nr, 1] * fy / gz) + fase * .0016 + fein * .00010 * pl + mid * .00018 + stein * wo * .00055 * pl - pore * .0008 + (1 - pl) * fein * .0005 + moos * .0012 + kau * .0004
    sichere('platten', C, h, m, np.clip(.86 - .10 * wo * stein + .05 * (1 - pl) - .16 * kau - .05 * mid, 0, 1), alpha=pl, aok=.9)
def mosaik(m=1.28, s=51, N=22):
    X, Y = gitter(); r = rnd(s); g = np.stack(np.meshgrid(np.arange(N), np.arange(N)), -1).reshape(-1, 2).astype(float); g[:, 0] += (g[:, 1] % 2) * .5 * .35; P = np.mod((g + .5 + (r.random((N * N, 2)) - .5) * .42) / N, 1.0); n = N * N; x, y = biege(X, Y, s + 1, .0016, 20, 160)
    d, i = zellen(P, x, y); e = kante(P, x, y, d, i) * m; k = i[..., 0]; f = .0022 + r.random(n)[k] * .0016; st1 = st(0, .0024, e - f); kup = st(0, .015, e - f) ; fein = rauschen(s + 2, .5, 120, 900); mid = rauschen(s + 3, 1.8, 8, 80); gross = rauschen(s + 4, 2.4, 1, 6)
    kip = (r.random((n, 2)) - .5) * .10; D = np.stack([X, Y], -1) - P[k]; D -= np.round(D); hoe = r.random(n)[k] * .0026; bruch = rauschen(s + 5, 1.5, 25, 200)
    h = st1 * (.0045 + hoe + (kip[k] * D).sum(-1) * m) + kup * .0022 + bruch * .00035 * st1 + fein * .00010 + (1 - st1) * mid * .0005; lum = np.clip(r.normal(1, .13, n)[k] * (1 + .07 * fein + .09 * bruch * .6 + .04 * gross), .4, 1.5) * .62
    lum = np.where(st1 > .5, lum, .40 * (1 + .22 * fein + .1 * mid)); mit = np.mod(P, 1.0)[k]; ao = verdeckung(h, m)
    # Sonderlage: Rot/Grün = Steinmitte in der Kachel, Blau = Helligkeit, Alpha = Stein (nicht Fuge)
    z = 1024; ix = (np.arange(z) * (G // z) + G // z // 2); B = np.dstack([mit[ix][:, ix, 0], mit[ix][:, ix, 1], klein(lum.astype(np.float32), z), klein(st1.astype(np.float32), z)]); B = np.uint8(np.round(np.clip(B, 0, 1) * 255)); B[..., 2] = (B[..., 2] // 4) * 4 + 2; B[..., 3] = (B[..., 3] // 8) * 8 + 7
    os.makedirs(AUS, exist_ok=True); Image.fromarray(B, 'RGBA').save(AUS + 'mosaik_a.webp', lossless=True, method=6, exact=True, quality=90)
    n1 = normale(h, m); N1 = klein(n1, z); N1 /= np.linalg.norm(N1, axis=-1, keepdims=True); R1 = klein(np.clip(.62 + .28 * (1 - st1) + .06 * bruch * st1, 0, 1).astype(np.float32), z); O1 = klein(ao.astype(np.float32), z); Image.fromarray(np.uint8(np.round(np.clip(np.dstack([N1[..., 0] * .5 + .5, N1[..., 1] * .5 + .5, R1, O1]), 0, 1) * 255)), 'RGBA').save(AUS + 'mosaik_n.webp', quality=60, method=6, exact=True, alpha_quality=40)
    print('mosaik', m, [os.path.getsize(AUS + 'mosaik' + e) // 1024 for e in ('_a.webp', '_n.webp')], flush=True)
def basalt(m=1.6, s=71, R=12, S=9):
    X, Y = gitter(); r = rnd(s); P = []
    for j in range(R):
        w = r.uniform(.8, 1.25, S); w /= w.sum(); c = np.cumsum(w) - w / 2 + r.random(); P += [((cx) % 1, (j + .5 + r.uniform(-.07, .07)) / R) for cx in c]
    P = np.array(P); n = len(P); x, y = biege(X, Y, s + 1, .0022, 8, 90); sk = np.array([.62, 1.0]); d, i = zellen(P, x, y, 3)
    # Reihenverband: Rechteck-Abstand statt runder Zellen
    j = np.floor((y % 1) * R).astype(int) % R; best = np.full(X.shape, 9e9, np.float32); zwei = best.copy(); nr = np.zeros(X.shape, int)
    for q in range(n):
        jq = int(P[q, 1] * R) % R; ma = j == jq
        dx = x - P[q, 0]; dx = np.abs(dx - np.round(dx)); v = np.where(ma, dx, 9e9); u = v < best; zwei = np.where(u, best, np.minimum(zwei, v)); best = np.where(u, v, best); nr = np.where(u, q, nr)
    ex = (zwei - best) / 2; ey = .5 / R - np.abs((y % 1) * R % 1 - .5) / R * 1.0; ey = (.5 - np.abs((y % 1) * R % 1 - .5)) / R; ab = rauschen(s + 2, 1.7, 14, 160) * .0016; c = .010 / m
    qx = np.maximum(c - ex, 0); qy = np.maximum(c - ey, 0); e = (c - np.hypot(qx, qy)) * m + np.minimum(np.minimum(ex, ey) - c, 0) * 0 + ab - .0035; tief = np.minimum(ex, ey) * m; st1 = st(0, .004, e); kup = st(0, .034, tief - .004)
    fein = rauschen(s + 3, .6, 120, 900); mid = rauschen(s + 4, 1.7, 10, 90); gross = rauschen(s + 5, 2.4, 1, 6); hoe = r.random(n)[nr] * .004; ton = r.normal(1, .2, n)[nr]; pal = np.stack([lin(q) for q in (0x55555a, 0x5f5d5c, 0x4a4b50, 0x6a6560, 0x57524e)])[r.integers(0, 5, n)][nr]
    C = pal * (ton * (1 + .09 * fein + .10 * mid) * (.86 + .22 * kup))[..., None]; fu = np.broadcast_to(lin(0x4d463b), C.shape) * (1 + .3 * fein + .2 * mid)[..., None]; moos = st(.7, 1.7, rauschen(s + 6, 1.9, 3, 30)) * (1 - st1); fu = misch(fu, np.broadcast_to(lin(0x48512c), C.shape) * (1 + .35 * fein)[..., None], moos); C = misch(fu, C, st1)
    h = st1 * (.007 + hoe) + kup * .0065 + mid * .0005 * st1 + fein * .00012 + (1 - st1) * mid * .0006; sichere('basalt', C, h, m, np.clip(.78 - .22 * kup * st1 + .04 * mid, 0, 1), alpha=st1)
def beton(m=3.0, s=91):
    X, Y = gitter(); fein = rauschen(s, .5, 120, 900); mid = rauschen(s + 1, 1.7, 6, 80); gross = rauschen(s + 2, 2.6, 1, 8); C = misch(np.broadcast_to(lin(0xa7a39b), X.shape + (3,)), np.broadcast_to(lin(0x8f8b84), X.shape + (3,)), st(-1.4, 1.4, gross + .5 * mid)); C *= (1 + .04 * fein + .035 * mid)[..., None]
    L = lockere(5200, s + 3, 1); d, i = zellen(L, X, Y, 1); rr = (rnd(s + 4).random(5200) ** 4 * .0045 + .0005)[i]; pore = st(rr, rr * .6, d * m); C *= (1 - .55 * pore)[..., None]; W = rauschen(s + 5, 2.0, 1, 40); riss = st(.035, .008, np.abs(rauschen(s + 6, 2.6, 1, 60) + .15 * mid)) * st(.5, 1.3, W); C *= (1 - .5 * riss)[..., None]
    fl = st(.8, 2.4, rauschen(s + 7, 2.3, 2, 20)); C = misch(C, C * np.array([.60, .57, .52]), fl * .6); hell = st(1.0, 2.4, rauschen(s + 8, 2.0, 2, 30)); C = misch(C, np.broadcast_to(lin(0xc4c0b8), C.shape), hell * .3); h = fein * .00010 + mid * .00022 - pore * .0013 - riss * .0014; sichere('beton', C, h, m, np.clip(.85 + .05 * mid * .5 - .05 * fl, 0, 1), ao=np.ones_like(h), q=(74, 70))
def kies(m=1.5, s=111):
    X, Y = gitter(); H = np.zeros_like(X); C = np.broadcast_to(lin(0x7a6a55), X.shape + (3,)).copy() * (1 + .2 * rauschen(s, 1.2, 20, 900))[..., None]; H += rauschen(s + 1, 2.0, 2, 60) * .0012
    for q, (n, gr) in enumerate([(9000, .0065), (3800, .0105), (1100, .017), (260, .027)]):
        r = rnd(s + 10 + q); P = r.random((n, 2)); x, y = biege(X, Y, s + 20 + q, .0011, 20, 260); d, i = zellen(P, x, y, 1); D = np.stack([x, y], -1) - P[i]; D -= np.round(D); w = r.random(n) * 6.28; a = r.uniform(.6, 1, n); c1, s1 = np.cos(w)[i], np.sin(w)[i]; u = D[..., 0] * c1 + D[..., 1] * s1; v = (-D[..., 0] * s1 + D[..., 1] * c1) / a[i]; R = gr * r.uniform(.55, 1.15, n)[i] / m; t = np.sqrt(np.clip(1 - (u * u + v * v) / (R * R), 0, 1)); hs = t * R * m * .62 + r.uniform(-.004, .002, n)[i]; an = r.random(n)[i] < .85; hs = np.where((t > 0) & an, hs, -1)
        pal = np.stack([lin(q1) for q1 in (0x9c8f7d, 0x7d736a, 0xb3a794, 0x6a625c, 0x8a7a68, 0xc2b8a8, 0x575250)])[r.integers(0, 7, n)][i] * r.normal(1, .13, n)[i][..., None]; o = st(-.0004, .0006, hs - H)[..., None]; C = C * (1 - o) + pal * o; H = np.maximum(H, hs)
    C *= (1 + .05 * rauschen(s + 40, .4, 200, 900))[..., None]; sichere('kies', C, H, m, .9, nk=.8, q=(66, 50), flach=True)
def sand(m=2.4, s=131):
    X, Y = gitter(); w = rauschen(s, 2.6, 1, 8); ph = (Y * 17 + .55 * w + .16 * rauschen(s + 1, 2.2, 3, 24)) * 6.2832; rip = (1 - np.abs(np.sin(ph / 2))) ** 1.3; ampl = st(-1.0, 1.2, rauschen(s + 2, 2.4, 1, 6)); fein = rauschen(s + 3, .1, 200, 1000); mid = rauschen(s + 4, 1.8, 6, 90)
    C = misch(np.broadcast_to(lin(0xcbb48f), X.shape + (3,)), np.broadcast_to(lin(0xdcc9a7), X.shape + (3,)), np.clip(rip * ampl + .2 * mid, 0, 1)) * (1 + .055 * fein + .03 * mid)[..., None]; P = lockere(2600, s + 5, 1); d, i = zellen(P, X, Y, 1); r = (rnd(s + 6).random(2600) ** 4 * .008 + .001)[i]; t = st(r, r * .7, d * m); C = misch(C, np.stack([lin(q) for q in (0x8d7c66, 0xe9dfcc, 0x5d5148, 0xb99f7e)])[rnd(s + 7).integers(0, 4, 2600)][i], t * .8)
    L = lockere(70, s + 8, 2); d2, i2 = zellen(L, X, Y, 1); tritt = st(.115, .02, d2 * m) * (rnd(s + 9).random(70) < .75)[i2]; h = rip * ampl * .0075 + mid * .0011 + fein * .00015 + t * r * .5 - tritt * .012 + st(.17, .11, d2 * m) * st(.07, .115, d2 * m) * .004; sichere('sand', C, h, m, .95, nk=.9, q=(68, 52), flach=True)
def bitumen(m=2.0, s=151):
    X, Y = gitter(); n = 60000; P = lockere(n, s, 2); r = rnd(s + 1); d, i = zellen(P, X, Y); e = kante(P, X, Y, d, i) * m; k = i[..., 0]; korn = st(.0003, .0016, e); mid = rauschen(s + 2, 1.7, 4, 60); gross = rauschen(s + 3, 2.4, 1, 6); fein = rauschen(s + 4, .4, 150, 900); pal = np.stack([lin(q) for q in (0x8a8781, 0x9a958d, 0x77736d, 0xaaa49a, 0x6a6661)])[r.integers(0, 5, n)][k]
    C = misch(np.broadcast_to(lin(0x4c4946), pal.shape), pal * r.normal(1, .12, n)[k][..., None], korn * .85) * (1 + .06 * gross + .05 * mid + .05 * fein)[..., None]; fl = st(.9, 2.2, rauschen(s + 5, 2.2, 2, 24)); C = misch(C, C * np.array([.6, .57, .52]), fl * .7); sichere('bitumen', C, korn * .0012 + mid * .0006, m, .93, nk=.8, ao=np.ones_like(korn), q=(54, 48))
if __name__ == '__main__':
    A = sys.argv[1:] or ['asphalt', 'platten', 'mosaik', 'basalt', 'beton', 'kies', 'sand', 'bitumen']
    for a in A: globals()[a]()
