# Hände für die Ich-Sicht: eigenes Käfignetz (Hand bis Oberarm) mit neuer, verzerrungsarmer Abwicklung und selbst modelliertem Feinrelief
# (Gelenkfalten, Knöchel, Sehnen, Adern, Nägel, Handlinien). Ergebnis: AUS/hand.npz (Käfig) und AUS/t/hand_n.webp, hand_m.webp.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textur import *; from daten import *; from collections import defaultdict
AUS = os.environ.get('AUS', '/tmp/claude-0/s/957379539502/scratchpad/leute/aus/'); RES = int(os.environ.get('HRES', 2048)); SEITE = 440.0   # Kantenlänge der Textur in mm (unverzerrter Bereich)
VM = (koerper(MITTEL[1]) + koerper(MITTEL[0])) / 2; J = gelenke(VM); W, _ = gewichte(); mm = 100.0
def g(n, e='head'): return J[f'{n}.L____{e}']
FJ = {f: np.array([g(f'finger{f}-1'), g(f'finger{f}-2'), g(f'finger{f}-3'), g(f'finger{f}-3', 'tail')]) for f in range(1, 6)}
HG, EL, SC = g('wrist'), g('lowerarm01'), g('upperarm01')
HR = nrm(FJ[3][0] - HG); HD = nrm(np.cross(FJ[2][0] - FJ[5][0], HR))              # Hand entlang, Handrücken
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def kaefig():
    arm = W[:, [KI[k] for k in ('armL', 'foreL', 'handL', 'fingL', 'foreTwL', 'armTwL')] + [KI[f'f{f}{s}L'] for f in range(1, 6) for s in range(1, 4)]].sum(1); t = (V0 - SC) @ nrm(EL - SC) / np.linalg.norm(EL - SC)
    ok = (arm > .5) & (V0[:, 0] > 0) & (np.arange(len(V0)) < NB) & (t > .3); q = ok[F].all(1); L = F[q]
    from scipy.spatial import cKDTree
    d, sp = cKDTree(V0[:NB]).query(V0[:NB] * [-1, 1, 1]); u = np.unique(L); print('Spiegelfehler', d[u].max()); return L, sp[L][:, ::-1], q
# ---- Unterteilung nach Catmull-Clark (gleicher Ablauf wie in koerperbau.js); u: Texturpunkte je Flächenecke ----
def feiner(P, Q, U, ex=()):
    n = len(P); E = {}; ef = []; fe = np.zeros(Q.shape, int)
    for i, f in enumerate(Q):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]; e = E.setdefault((min(a, b), max(a, b)), len(E))
            if e == len(ef): ef.append([])
            ef[e].append(i); fe[i, k] = e
    ed = np.array(list(E.keys())); m = len(ed); A = [P] + list(ex); out = []
    zwei = np.array([len(x) == 2 for x in ef]); f2 = np.array([(x + x)[:2] for x in ef])
    val = np.bincount(Q.ravel(), minlength=n); rk = ~zwei; rv = np.zeros(n, bool); rv[ed[rk].ravel()] = 1
    for X in A:
        X = X.reshape(n, -1); fp = X[Q].mean(1); mid = X[ed].mean(1); ep = np.where(zwei[:, None], (mid + fp[f2].mean(1)) / 2, mid)
        Fs = np.zeros_like(X); np.add.at(Fs, Q.ravel(), np.repeat(fp, 4, 0)); Rs = np.zeros_like(X); ne = np.bincount(ed.ravel(), minlength=n); np.add.at(Rs, ed.ravel(), np.repeat(mid, 2, 0)); v = np.maximum(val, 1)[:, None]; vp = (Fs / v + 2 * Rs / np.maximum(ne, 1)[:, None] + (v - 3) * X) / v
        Rb = np.zeros_like(X); np.add.at(Rb, ed[rk].ravel(), np.repeat(mid[rk], 2, 0)); nb = np.bincount(ed[rk].ravel(), minlength=n)[:, None]; vr = np.where(nb == 2, (Rb / 2 + X) / 2, X); vp = np.where(rv[:, None], vr, vp); out.append(np.concatenate([vp, ep, fp]))
    c = n + m + np.arange(len(Q)); e = n + fe; Qn = np.stack([np.stack([Q[:, k], e[:, k], c, e[:, (k + 3) % 4]], 1) for k in range(4)], 1).reshape(-1, 4)
    um = (U + np.roll(U, -1, 1)) / 2; uc = U.mean(1); Un = np.stack([np.stack([U[:, k], um[:, k], uc, um[:, (k + 3) % 4]], 1) for k in range(4)], 1).reshape(-1, 4, 2)
    return out[0], Qn, Un, out[1:]
# ---- Handfläche oder Handrücken (−1 … +1) je Punkt ----
def innenseite(P, N, w):
    d = np.zeros((len(P), 3)); d += np.outer(w[:, [KI['handL']]].sum(1), HD); fa = nrm(HG - EL); hf = nrm(HD - fa * (HD @ fa)); d += np.outer(w[:, [KI['foreL'], KI['foreTwL']]].sum(1), hf); oa = nrm(EL - SC); ho = nrm(hf - oa * (hf @ oa)); d += np.outer(w[:, [KI['armL'], KI['armTwL']]].sum(1), ho)
    for f in range(1, 6):
        for k in range(3): d += np.outer(w[:, KI[f'f{f}{k + 1}L']], FD[f][k])
    return -(N * nrm(d)).sum(1)
def fingerachsen(): # je Glied: Richtung, Beugeachse, Rückenrichtung
    A = {}
    for f in range(1, 6):
        j = FJ[f]; a = nrm(np.cross(j[1] - j[0], j[3] - j[1])); r = []
        for k in range(3): d = nrm(j[k + 1] - j[k]); a2 = nrm(a - d * (a @ d)); D = np.cross(d, a2); r.append((d, a2, D))
        if f == 1: # Daumen: Nagelseite aus der Netzform (schräg zur Beugeebene)
            r = [(d, nrm(a2 - D), nrm(D + a2)) for d, a2, D in r]
        s = 1 if (f == 1 or r[0][2] @ HD > 0) else -1; A[f] = [(d, a2 * s, D * s) for d, a2, D in r]
    return A
FA = fingerachsen(); FD = {f: [x[2] for x in FA[f]] for f in FA}
def abwickeln(P, Q, pal):
    import bpy
    # Flächen in Rücken und Innenseite teilen, Ränder glätten
    n = len(Q); E = defaultdict(list)
    for i, f in enumerate(Q):
        for k in range(4): E[tuple(sorted((f[k], f[(k + 1) % 4])))].append(i)
    nb = [[] for _ in range(n)]
    for a in E.values():
        if len(a) == 2: nb[a[0]].append(a[1]); nb[a[1]].append(a[0])
    s = pal[Q].mean(1).copy(); kl = s > 0
    for _ in range(6):
        for i in range(n):
            k = sum(kl[j] for j in nb[i]); m = len(nb[i])
            if m and (k >= 3 and not kl[i] or m - k >= 3 and kl[i]): kl[i] = not kl[i]
    # kleine Inseln der jeweils anderen Seite zuschlagen
    for wert in (True, False):
        lab = -np.ones(n, int); gr = []
        for i in range(n):
            if lab[i] < 0 and kl[i] == wert:
                st = [i]; lab[i] = len(gr); c = 0
                while st:
                    x = st.pop(); c += 1
                    for y in nb[x]:
                        if lab[y] < 0 and kl[y] == wert: lab[y] = len(gr); st.append(y)
                gr.append(c)
        gut = int(np.argmax(gr)); kl[(lab >= 0) & (lab != gut)] = not wert
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('h'); u, inv = np.unique(Q, return_inverse=True); f = inv.reshape(-1, 4); me.from_pydata((P[u]).tolist(), [], f.tolist()); me.update(); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); me.uv_layers.new(name='u')
    nah = {tuple(sorted((inv.reshape(-1, 4)[a[0]].tolist()))): 0 for a in []}; del nah; eu = {u_: i for i, u_ in enumerate(u)}; S = {tuple(sorted((eu[k[0]], eu[k[1]]))) for k, a in E.items() if len(a) == 2 and kl[a[0]] != kl[a[1]]}
    for e in me.edges: e.use_seam = tuple(sorted(e.vertices)) in S
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', margin=.01, iterations=60, use_subsurf_data=False); bpy.ops.object.mode_set(mode='OBJECT')
    U = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', U); return U.reshape(-1, 4, 2), kl
def anordnen(P, Q, U, kl): # Inseln drehen (Finger oben), Unter- und Oberarm der Länge nach stauchen, auf mm bringen und nebeneinander legen
    U = U.copy(); ax = []
    for s in (False, True):
        m = kl == s; X = P[Q[m]].reshape(-1, 3); Y = U[m].reshape(-1, 2); a3 = np.linalg.norm(np.cross(P[Q[m]][:, 2] - P[Q[m]][:, 0], P[Q[m]][:, 3] - P[Q[m]][:, 1]), axis=1).sum() / 2; q = U[m]; a2 = np.abs((q[:, 2, 0] - q[:, 0, 0]) * (q[:, 3, 1] - q[:, 1, 1]) - (q[:, 2, 1] - q[:, 0, 1]) * (q[:, 3, 0] - q[:, 1, 0])).sum() / 2; k = np.sqrt(a3 / a2) * mm
        t = (X - HG) @ HR * mm; hand = (t > -30) & (t < 90); A = np.concatenate([X[hand] * mm, np.ones((hand.sum(), 1))], 1); lin = np.linalg.lstsq(A, Y[hand] * k, rcond=None)[0]; r = nrm(HR @ lin[:3]); R2 = np.array([[r[1], -r[0]], [r[0], r[1]]]); Z = (Y * k) @ R2.T
        quer = nrm(np.cross(HR, HD)) @ lin[:3] @ R2.T; hw = np.abs(t) < 8; o = Z[hw].mean(0); Z = Z - o
        if np.linalg.det(np.stack([(Q_ := U[m])[:, 1, :] - Q_[:, 0, :], Q_[:, 2, :] - Q_[:, 0, :]], 1)).mean() < 0: Z[:, 0] *= -1
        ax.append([m, Z, quer])
    def stauch(y): y0, y1 = -25., -215.; a = np.where(y > y0, y, np.where(y > y1, y0 + (y - y0) * .62, y0 + (y1 - y0) * .62 + (y - y1) * .4)); return a
    x0 = 5.
    for m, Z, _ in ax: Z[:, 1] = stauch(Z[:, 1]); lo, hi = Z.min(0), Z.max(0); print('Insel mm', (hi - lo).round(1)); Z[:, 0] += x0 - lo[0]; x0 += hi[0] - lo[0] + 6; Z[:, 1] -= lo[1] - 5; U[m] = (Z / SEITE).reshape(-1, 4, 2)
    print('Breite gesamt', round(x0, 1), 'von', SEITE); return U
# ---- Feinrelief in mm auf der Abwicklung ----
def rauschen(res, f, seed=1):
    r = np.random.default_rng(seed); o = np.zeros((res, res), np.float32); w = 0
    for k in range(4): n = r.random((min(f * 2 ** k, res), min(f * 2 ** k, res))).astype(np.float32); o += cv2.resize(n, (res, res), interpolation=cv2.INTER_CUBIC) * .5 ** k; w += .5 ** k
    return o / w
NAGEL = {1: (15.6, 28.3, -5.9, 5.6), 2: (11.2, 25.0, -5.2, 4.3), 3: (11.0, 24.6, -5.7, 3.5), 4: (12.7, 25.8, -4.6, 4.6), 5: (12.0, 19.4, -3.9, 3.2)}   # t0 t1 x0 x1 ab dem Endgelenk
def rille(d, t, b): return -t * np.exp(-(d / b) ** 2) + .38 * t * np.exp(-((np.abs(d) - 2.1 * b) / (1.2 * b)) ** 2)
def relief(P, N, w, mk, res):
    X = P[mk] * mm; n = len(X); W3 = w[mk]; px = SEITE / res; h = np.zeros(n, np.float32); hw = np.zeros(n, np.float32); blut = np.full(n, .42, np.float32); nag = np.zeros(n, np.float32); ader = np.zeros(n, np.float32); r = np.random.default_rng(5)
    yy, xx = np.where(mk); Rq = [rauschen(res // 2, f, k) for k, f in enumerate((10, 26, 70, 160))]; rq = [np.asarray(q)[yy // 2, xx // 2] - .5 for q in Rq]
    hg, L = HG * mm, np.linalg.norm(FJ[3][0] - HG) * mm; ex = nrm(FJ[2][0] - FJ[5][0]); ex = nrm(ex - HR * (ex @ HR)); mitte = (FJ[2][0] + FJ[5][0]) / 2 * mm; x0 = (mitte - hg) @ ex; hx = (X - hg) @ ex; hy = (X - hg) @ HR; hd = (X - hg) @ HD; pal = -(N[mk] @ HD); fing = np.zeros(n)
    info = {}
    for f in range(1, 6):
        wf = W3[:, [KI[f'f{f}{k}L'] for k in (1, 2, 3)]]; m = np.where(wf.sum(1) > .28)[0]; j = FJ[f] * mm; l = np.linalg.norm(np.diff(j, axis=0), axis=1); so = np.concatenate([[0], np.cumsum(l)]); Y = X[m]; fing[m] = np.maximum(fing[m], wf[m].sum(1))
        # Lage längs s, quer x und nach oben y am nächsten Glied
        best = np.full(len(m), 1e9); s = np.zeros(len(m)); x = np.zeros(len(m)); y = np.zeros(len(m))
        for k in range(3):
            d, a, D = FA[f][k]; q = Y - j[k]; t = q @ d; tc = np.clip(t, -40 if k == 0 else 0, l[k] if k < 2 else 40); e = np.linalg.norm(q - tc[:, None] * d, axis=1); b = e < best; best[b] = e[b]; s[b] = (so[k] + tc)[b]; x[b] = (q @ a)[b]; y[b] = (q @ D)[b]
        bi = np.clip(((s - s.min()) / 1.5).astype(int), 0, 200); nb = bi.max() + 1; lo = lambda v: nd.minimum(v, bi, np.arange(nb)); hi = lambda v: nd.maximum(v, bi, np.arange(nb)); gl = lambda v: nd.gaussian_filter1d(np.asarray(v, float), 2.2, mode='nearest'); cx, qx, cy, qy = gl((lo(x) + hi(x)) / 2), gl((hi(x) - lo(x)) / 2), gl((lo(y) + hi(y)) / 2), gl((hi(y) - lo(y)) / 2); I = (s - s.min()) / 1.5 - .5; at = lambda v: np.interp(I, np.arange(nb), v)
        xn, yn = (x - at(cx)) / np.maximum(at(qx), 1), (y - at(cy)) / np.maximum(at(qy), 1); phi = np.arctan2(xn, yn); ap = np.abs(phi); inn = ss(1.45, 1.95, ap); aus = 1 - ss(.75, 1.35, ap); k = float(np.median(qx)) / 8.; H = np.zeros(len(m)); B = np.zeros(len(m)); rn = [q[m] for q in rq]; fw = ss(.35, .75, wf[m].sum(1))
        s1, s2, s3 = so[1], so[2], so[3]; g1, g2 = (s1, s2) if f > 1 else (s1, s2)
        # Streckseite: gebogene Querfalten über Mittel- und Endgelenk
        for (sg, Z, st) in ((g1, [(-6.2, .08), (-4.3, .13), (-2.9, .17), (-1.7, .2), (-.5, .23), (.8, .2), (2.0, .2), (3.4, .13), (5.2, .08)], .34 if f == 1 else 1.), (g2, [(-3.1, .06), (-1.8, .11), (-.5, .17), (.8, .14), (2.2, .08)], 1.)):
            for i, (c, t) in enumerate(Z):
                c *= k; q = r.uniform(0, 6.28, 4); wo = .34 * np.sin(phi * 2.3 + q[0]) + .22 * np.sin(phi * 5.1 + q[1]); br = np.clip(.62 + .55 * np.sin(phi * 2.9 + q[2]) + .35 * np.sin(phi * 6.3 + q[3]), 0, 1.15); li = sg + c * (1 - .3 * (phi / 1.05) ** 2) + wo + rn[2] * 1.9 + rn[1] * 1.6; H += rille(s - li, t * st * br, .33 + .08 * np.sin(q[0])) * aus * fw
            for i in range(14): c, a0, sl, l2 = r.uniform(-5.5, 5.5) * k, r.uniform(-.8, .8), r.uniform(-2.2, 2.2), r.uniform(.16, .4); H += rille(s - sg - c - sl * (phi - a0) + rn[2] * 1.2, .09 * st, .26) * np.exp(-((phi - a0) / l2) ** 2) * aus * fw
            B += .46 * np.exp(-((s - sg) / (5.5 * k)) ** 2) * aus
        # Beugeseite: tiefe Gelenkfurchen, dazwischen Polster
        gr = .47 * s1; F3 = [(g1, -1.2, .55), (g1, 1.6, .45), (g2, 0., .5), (g2, 1.7, .16), (gr, -1.0, .5), (gr, 1.5, .36)] if f > 1 else [(g2, -1.0, .5), (g2, 1.4, .4), (g1, -1.6, .4), (g1, 2.2, .3)]
        for sg, c, t in F3: li = sg + c * k + rn[1] * 1.7 + .7 * np.cos(phi); H += rille(s - li, t, .5) * inn * fw
        for a, b, t in ((gr, g1, .5), (g1, g2, .45), (g2, s3 - 1, .5)): u = np.clip((s - a) / (b - a), 0, 1); H += t * np.sin(np.pi * u) * inn * ss(1.8, 2.9, ap) * fw; B += .3 * np.sin(np.pi * u) ** 2 * inn
        # Längsfältchen an der Fingerkuppe und an den Seiten
        H += .022 * np.sin(phi * 15 + rn[1] * 14 + s * .25) * inn * ss(g2 + 3, g2 + 9, s) * fw
        kup = ss(g2 + 4, s3 - 4, s); B += .42 * kup
        # Nagel: abgerundetes Schild mit Nagelwall, Möndchen und freiem Rand
        t0, t1, xa, xb = NAGEL[f]; t = s - s2; mx, hwx = (xa + xb) / 2, (xb - xa) / 2; ty = (t0 + t1) / 2; hh = (t1 - t0) / 2; oben = yn > -.15
        def sdf(ra, rb): r_ = np.where(t < ty, ra, rb); qx_ = np.abs(x - mx) - hwx + r_; qy_ = np.abs(t - ty) - hh + r_; return np.hypot(np.maximum(qx_, 0), np.maximum(qy_, 0)) + np.minimum(np.maximum(qx_, qy_), 0) - r_
        dn = np.where(oben, sdf(hwx * .82, hwx * .45), 9.); pl = ss(.12, -.12, dn); hinten = ss(t1 - 1.5, t1 - 3.5, t); H = H * (1 - ss(2.2, .2, dn)) + (-.24 * np.exp(-((dn - .02) / .2) ** 2) + .2 * np.exp(-((dn - .75) / .62) ** 2)) * hinten; H += pl * .004 * np.sin(x * 8.5 + rn[0] * 3)
        H -= .16 * np.exp(-((dn - .1) / .25) ** 2) * (1 - hinten)
        mond = np.hypot((x - mx) / (hwx * .62), (t - t0 + .4) / (2.6 if f == 1 else 1.7 if f < 5 else 1.1)) < 1; fr = t1 - 1.9 + .5 * ((x - mx) / hwx) ** 2; frei = ss(fr - .18, fr + .12, t); weiss = np.maximum(frei, .38 * mond); nag[m] = np.maximum(nag[m], pl * (.4 + .6 * weiss)); B = B * (1 - pl) + pl * .5; B += .28 * np.exp(-((dn - 1.0) / 1.1) ** 2) * hinten
        h[m] += H.astype(np.float32); blut[m] += (B * fw).astype(np.float32); info[f] = (round(float(np.median(qx)), 1), round(float(np.median(qy)), 1))
        # Knöchel am Grundgelenk
        c = j[0] + FD[f][0] * 9; rr = np.linalg.norm(X - c, axis=1); e = np.exp(-(rr / 10.) ** 2) * ss(.1, -.35, pal); h += (.7 * e).astype(np.float32); blut += (.42 * np.exp(-(rr / 8.5) ** 2) * ss(.1, -.35, pal)).astype(np.float32); ls = (X - j[0]) @ FA[f][0][0]
        lq = (X - c) @ ex
        for i in range(11): c2, w2, a0, l2 = r.uniform(-7, 7), r.uniform(-.35, .35), r.uniform(-5, 5), r.uniform(2.5, 6); h += (rille(ls - c2 - w2 * lq - rq[1] * 5 - rq[2] * 2., r.uniform(.05, .11), .36) * np.exp(-((lq - a0) / l2) ** 2) * np.exp(-(rr / 9.5) ** 4) * ss(.0, -.4, pal)).astype(np.float32)
    print('Halbmesser je Finger', info); hand = 1 - np.clip(fing, 0, 1); rue = ss(.05, -.45, pal) * hand; inn = ss(-.05, .4, pal) * hand; u, v_ = hx - x0 * np.clip(hy / L, 0, 1), hy
    def weg(Z): # Abstand zu einem Linienzug in Handebene, dazu Fortschritt
        Z = np.array(Z, float); d = np.full(n, 1e9); q = np.zeros(n); ges = np.linalg.norm(np.diff(Z, axis=0), axis=1); so = np.concatenate([[0], np.cumsum(ges)]) / ges.sum()
        for i in range(len(Z) - 1): a, b = Z[i], Z[i + 1]; e = b - a; t = np.clip(((u - a[0]) * e[0] + (v_ - a[1]) * e[1]) / (e @ e), 0, 1); k = np.hypot(u - a[0] - t * e[0], v_ - a[1] - t * e[1]); m = k < d; d[m] = k[m]; q[m] = so[i] + t[m] * (so[i + 1] - so[i])
        return d, q
    def kurve(Z, k=8): # weiche Kurve durch die Punkte
        from scipy.interpolate import splprep, splev
        Z = np.array(Z, float); t, _ = splprep(Z.T, s=0, k=min(3, len(Z) - 1)); return np.stack(splev(np.linspace(0, 1, k * (len(Z) - 1) + 1), t), 1)
    # Strecksehnen: vom Handgelenk fächerförmig zu den Knöcheln
    sehne = np.zeros(n)
    for f in range(2, 6):
        k = (FJ[f][0] * mm - hg) @ np.stack([ex, HR]).T; k[0] -= x0; d, q = weg([(k[0] * .22, 6), (k[0] * .62, L * .45), (k[0], k[1] - 6)]); e = ss(.1, .42, q) * (1 - ss(.9, 1., q)); sehne = np.maximum(sehne, np.exp(-((d + rq[1] * .8) / 1.9) ** 2) * e); h += (.55 * np.exp(-(d / 6.) ** 2) * ss(.3, .8, q) * rue).astype(np.float32)
    # Adern auf dem Handrücken
    V = [([(-20, 101), (-17, 84), (-19, 64), (-23, 40), (-25, 15), (-23, -18), (-19, -55)], 1.), ([(-6, 103), (-5, 88), (-9, 73), (-19, 62)], .85), ([(12, 104), (12, 90), (8, 76), (10, 58), (16, 38), (23, 16), (24, -14), (17, -55)], 1.), ([(-5, 88), (2, 80), (8, 76)], .6), ([(31, 92), (28, 72), (22, 52), (17, 37)], .75), ([(-9, 73), (-4, 56), (-2, 38), (-8, 18), (-11, -10), (-6, -50)], .7), ([(-23, 40), (-14, 28), (-6, 20)], .5), ([(10, 58), (4, 47), (-2, 38)], .45)]
    for Z, st in V: d, q = weg(kurve(Z)); ader = np.maximum(ader, st * np.exp(-((d + rq[2] * .9) / 1.35) ** 2) * ss(0, .1, q) * (1 - .5 * ss(.75, 1, q)))
    ader *= ss(.15, -.3, pal) * (1 - ss(.3, .7, fing))
    # Unterarm: Adern in Längsrichtung um den Arm
    fa = nrm(HG - EL); LF = np.linalg.norm(HG - EL) * mm; q = X - EL * mm; la = q @ fa / LF; e1 = nrm(HD - fa * (HD @ fa)); e2 = np.cross(fa, e1); th = np.arctan2(q @ e2, q @ e1); arm = ss(.02, .2, la) * (1 - ss(.82, .98, la)) * (W3[:, [KI['foreL'], KI['foreTwL'], KI['handL']]].sum(1) > .5)
    for c, a1, f1, ph, st in ((2.5, .22, 5.1, .3, .9), (-2.75, .2, 4.2, 1.9, 1.), (3.05, .1, 7.3, .8, .6), (1.75, .16, 3.7, 2.6, .7), (-1.6, .2, 4.6, .2, .6), (-.7, .25, 3.1, 1.2, .5)):
        li = c + a1 * np.sin(la * f1 + ph) + rq[0] * .5; d = np.abs((th - li + np.pi) % (2 * np.pi) - np.pi) * 38; ader = np.maximum(ader, st * np.exp(-(d / 1.5) ** 2) * arm * ss(.05, .3, la + rq[0] * .3))
    # Handgelenk: Beugefurchen innen, feine Querfalten außen
    hin = W3[:, [KI['handL'], KI['foreTwL'], KI['foreL']]].sum(1)
    for c, t in ((-2, .42), (5, .3), (-11, .16)): h += (rille(hy - c - .004 * u * u + rq[0] * 4 + rq[2] * 1.2, t, .55) * ss(.15, .6, pal) * hin * ss(34, 24, np.abs(hx))).astype(np.float32)
    for i in range(16): c, w2, a0, l2 = r.uniform(-12, 7), r.uniform(-.12, .12), r.uniform(-22, 22), r.uniform(6, 15); h += (rille(hy - c - w2 * hx + rq[0] * 7 + rq[1] * 4 + rq[2] * 1.2, r.uniform(.04, .1), .45) * np.exp(-((hx - a0) / l2) ** 2) * ss(-.1, -.5, pal) * hin).astype(np.float32)
    # Handlinien (x −30 Kleinfingerseite … 30 Zeigefingerseite, y 0 Handgelenk … 1 Knöchel)
    B_ = 36.
    for Z, t, b in (([(-1.05, .78), (-.55, .79), (-.05, .83), (.3, .92), (.42, 1.02)], .55, .75), ([(1.05, .73), (.5, .67), (-.1, .57), (-.62, .44)], .5, .7), ([(1.05, .75), (.68, .68), (.34, .5), (.2, .3), (.24, .08)], .6, .8), ([(.02, .16), (-.03, .45), (.04, .76)], .2, .55), ([(-.6, .3), (-.3, .5), (-.18, .7)], .14, .5), ([(.6, .55), (.2, .72), (-.2, .74)], .12, .45), ([(.75, .4), (.5, .3), (.44, .12)], .14, .5), ([(-.95, .62), (-.6, .6), (-.3, .66)], .13, .45)):
        d, q = weg(kurve([(a * B_, c * L) for a, c in Z])); h += (rille(d + rq[2] * 1.2, t * .85 * (.75 + .25 * np.sin(q * 23 + a * 9)), b * .82) * inn * ss(0, .08, q) * (1 - ss(.85, 1, q)) * (.8 + 1.2 * rq[1])).astype(np.float32)
    for _ in range(46): # kleine Zufallslinien im Handteller
        a = r.uniform(-1, 1) * B_ * .9, r.uniform(.08, .95) * L; w_ = r.uniform(0, np.pi); l2 = r.uniform(4, 13); d, q = weg([a, (a[0] + np.cos(w_) * l2, a[1] + np.sin(w_) * l2)]); h += (rille(d + rq[2] * 1.1, r.uniform(.05, .13), .38) * inn * np.sin(np.pi * np.clip(q, 0, 1))).astype(np.float32)
    ball = np.exp(-(((u - 22) / 13) ** 2 + ((v_ - 38) / 24) ** 2)) + np.exp(-(((u + 24) / 10) ** 2 + ((v_ - 36) / 26) ** 2)) + .8 * np.exp(-((v_ - L * .93) / 9) ** 2); blut += (.36 * ball * inn + .1 * inn).astype(np.float32); blut += (.55 * rq[0] + .5 * rq[1] + .25 * rq[2]).astype(np.float32); h += (.22 * rq[1] + .08 * rq[2]).astype(np.float32)
    aus = lambda v, z=0.: (lambda o: (o.__setitem__(mk, v), o)[1])(np.full(mk.shape, z, np.float32)); return aus(h), aus(np.clip(blut, 0, 1), .45), aus(nag), aus(ader), aus((sehne * rue).astype(np.float32)), aus(fing.astype(np.float32))
# Käfig für die Laufzeit: Punkte links und rechts, Flächen, Texturpunkte, Innenseite, nächstes Gelenk mit Stärke der Knöchelwölbung
def kaefigdaten(D):
    L, Rr, U, pal, N = D['L'], D['R'], D['U'], D['pal'], D['N']; u, inv = np.unique(L, return_inverse=True); Q = inv.reshape(-1, 4); r = np.zeros(len(u), int); r[Q.ravel()] = Rr[:, ::-1].ravel(); X = VM[u] * mm; ge = np.full(len(u), 15, int); st = np.zeros(len(u)); fw = np.stack([W[u][:, [KI[f'f{f}{k}L'] for k in (1, 2, 3)]].sum(1) for f in range(1, 6)], 1)
    for i in range(len(u)):
        f = int(fw[i].argmax()) + 1; j = FJ[f] * mm
        if fw[i].max() < .02: # Handrücken: Grundgelenk in der Nähe
            d = [np.linalg.norm(X[i] - FJ[q][0] * mm) for q in range(1, 6)]; f = int(np.argmin(d)) + 1; j = FJ[f] * mm
            if d[f - 1] > 26: continue
        d = np.linalg.norm(X[i] - j[:3], axis=1); k = int(d.argmin()); ge[i] = (f - 1) * 3 + k; D_ = FD[f][k]; r_ = (X[i] - j[k]) - FA[f][k][0] * ((X[i] - j[k]) @ FA[f][k][0]); c = r_ @ D_ / max(np.linalg.norm(r_), 1e-6); la = (X[i] - j[k]) @ FA[f][k][0]; st[i] = max(0, c) ** 1.5 * np.exp(-(la / (9 if k == 0 else 5.5)) ** 2) * (1. if k == 0 else .62 if k == 1 else .3) * (.4 if f == 1 and k == 0 else 1)
    np.savez(AUS + 'hand.npz', L=u, R=r, Q=Q, U=U, pal=np.clip(pal[u] * .5 + .5, 0, 1), ge=ge, st=np.clip(st, 0, 1)); print('Käfig', len(u), 'Punkte', len(Q), 'Flächen, Gelenkpunkte', (ge < 15).sum(), 'stark', (st > .3).sum())
    # Hautfarben (linear) je Hauttyp: Handrücken, Handfläche, Unterarm
    C = V0[L].mean(1); pm = pal[L].mean(1); hw = W[L][:, :, [KI['handL']] + [KI[f'f{f}{k}L'] for f in range(1, 6) for k in (1, 2)]].sum(2).mean(1) > .8; aw = W[L][:, :, [KI['foreL'], KI['foreTwL']]].sum(2).mean(1) > .8; fu = np.where((np.sort(F, 1)[:, None] == np.sort(F, 1)[:1, None]).all(2).any(1))[0]; del fu, C
    ix = {tuple(x): i for i, x in enumerate(F.tolist())}; uvq = UV[FU[[ix[tuple(x)] for x in L.tolist()]]].mean(1); aus = {}
    for g_ in ('male', 'female'):
        for e in ('caucasian', 'african', 'asian'):
            for a in ('young', 'middleage', 'old'):
                t = f'{a}_{e}_{g_}'; im = lade(TEX + f'skin_{t}_bare.jpg')[:, :, :3]; im = weich(im, 3); h_, b_ = im.shape[:2]; q = im[np.clip(((1 - uvq[:, 1]) * h_).astype(int), 0, h_ - 1), np.clip((uvq[:, 0] * b_).astype(int), 0, b_ - 1)]; li = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); aus[t] = [[round(float(x), 4) for x in np.median(li[m], 0)] for m in (hw & (pm < -.3), hw & (pm > .4), aw & (pm < .2))]
    json.dump(aus, open(AUS + 'handfarben.json', 'w')); print(aus['young_caucasian_female'], aus['young_african_male'])
def kacheln(res=512): # Handrücken: Rautenmuster mit Poren (30 mm); Handfläche: Papillarleisten (20 mm)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(11); gx = (np.arange(res) + .5) / res; X, Y = np.meshgrid(gx, gx); nn = 34; I, K = np.meshgrid(np.arange(nn), np.arange(nn)); pt = np.stack([(I + .5 * (K % 2) + r.uniform(-.34, .34, I.shape)) / nn, (K + r.uniform(-.34, .34, I.shape)) / nn], 2).reshape(-1, 2); al = np.concatenate([pt + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); d, _ = cKDTree(al * [1, 1.25]).query(np.stack([X.ravel(), Y.ravel() * 1.25], 1), 2); f = ((d[:, 1] - d[:, 0]) * nn).reshape(res, res); h = -.05 * np.exp(-(f / .16) ** 2) + .018 * np.clip(f, 0, .7)
    n2 = 90; pt = r.random((n2 * n2 // 2, 2)); al = np.concatenate([pt + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); d, _ = cKDTree(al).query(np.stack([X.ravel(), Y.ravel()], 1), 2); h += -.016 * np.exp(-(((d[:, 1] - d[:, 0]) * n2).reshape(res, res) / .3) ** 2)
    po = r.random((520, 2)); al = np.concatenate([po + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); d, _ = cKDTree(al).query(np.stack([X.ravel(), Y.ravel()], 1), 1); h += -.05 * np.exp(-(d.reshape(res, res) * 30 / .16) ** 2)
    wv = lambda k, a, p: a * np.sin(2 * np.pi * (k[0] * X + k[1] * Y) + p); w = wv((1, 1), .7, .3) + wv((2, -1), .45, 1.2) + wv((1, 3), .3, 2.) + wv((3, 2), .2, 4.); ph = 2 * np.pi * (38 * Y + 0 * X) + w * 6; k = np.sin(ph); lu = np.sin(2 * np.pi * 60 * X + 3 * np.sin(ph / 2)) ; h2 = .03 * np.tanh(k * 1.6) - .012 * np.exp(-((lu - 1) / .25) ** 2) * (k > .2)
    def st(h, s): g = lambda a: (np.roll(h, -1, a) - np.roll(h, 1, a)) / 2 / (s / res); return g(1), -g(0)
    a, b = st(h, 30.), st(h2, 20.); print('Kachel Steigung', np.percentile(np.abs(a[0]), 98).round(2), np.percentile(np.abs(b[1]), 98).round(2)); q = lambda g, h, t: np.dstack([g[0] * .8 + .5, g[1] * .8 + .5, np.clip(1 + h / t, 0, 1)]); webp(AUS + 't/haut_fein.webp', q(a, h - np.percentile(h, 90), .12), 84); webp(AUS + 't/haut_leisten.webp', q(b, h2 - .03, .1), 84)
if __name__ == '__main__':
    kacheln()
    if not os.path.exists(AUS + 'hand_uv.npz') or 'NEU' in os.environ:
        L, Rr, q = kaefig(); T = np.concatenate([L[:, [0, 1, 2]], L[:, [0, 2, 3]]]); N = normalen(VM, T); w = W[:len(VM)]; pal = innenseite(VM, N, w); U, kl = abwickeln(VM, L, pal); print('Flächen', len(L), 'innen', kl.sum()); U = anordnen(VM, L, U, kl); np.savez(AUS + 'hand_uv.npz', L=L, R=Rr, U=U, kl=kl, pal=pal, N=N)
    D = np.load(AUS + 'hand_uv.npz'); kaefigdaten(D); L, U, kl = D['L'], D['U'], D['kl']; u, inv = np.unique(L, return_inverse=True); Q = inv.reshape(-1, 4); P, w = VM[u], W[u]; Uk = U.astype(float)
    for _ in range(2): P, Q, Uk, (w,) = feiner(P, Q, Uk, (w,))
    T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); TU = np.concatenate([Uk[:, [0, 1, 2]], Uk[:, [0, 2, 3]]]); N = normalen(P, T); uv = TU.reshape(-1, 2); tu = np.arange(len(uv)).reshape(-1, 3); ti, ba = raster(uv, tu, RES); mk = ti >= 0; wt = lambda v: werte(ti, ba, T, v); print('belegt', mk.mean().round(2), 'Dreiecke', len(T))
    PT, NT, WT = wt(P), nrm(wt(N)), np.zeros(ti.shape + (w.shape[1],), np.float32); m = ti >= 0; t = T[ti[m]]; WT[m] = (w[t] * ba[m][:, :, None]).sum(1)
    h, blut, nag, ader, sehne, fing = relief(PT, NT, WT, mk, RES); fu = lambda a: fuellen(a, mk); h, blut, nag, ader, sehne = map(fu, (h, blut, nag, ader, sehne)); px = SEITE / RES
    h = weich(h, .7); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / px; gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / px; cav = np.exp(-np.maximum(0, weich(h, 1.1 / px) - h) / .3); print('Steigung 99 %', np.percentile(np.abs(gx[mk]), 99).round(2), np.percentile(np.abs(gy[mk]), 99).round(2), 'Höhe', h[mk].min().round(2), h[mk].max().round(2))
    webp(AUS + 't/hand_n.webp', np.dstack([gx * .6 + .5, gy * .6 + .5, cav]), 90); kl2 = lambda a: cv2.resize(a, (RES // 2, RES // 2), interpolation=cv2.INTER_AREA); webp(AUS + 't/hand_m.webp', np.dstack([kl2(blut), kl2(nag), np.clip(.62 * kl2(ader) + .38 * kl2(sehne), 0, 1)]), 88); os.system(f'ls -la {AUS}t/hand_*'); np.savez_compressed(AUS + 'hand_probe.npz', h=h.astype(np.float16), blut=blut.astype(np.float16), nag=nag.astype(np.float16), ader=ader.astype(np.float16), sehne=sehne.astype(np.float16), mk=mk)
    sh = np.clip(.62 - gx * .55 - gy * .45, 0, 1) * cav; B = np.dstack([.35 + .1 * (1 - blut), .42 + .25 * (1 - blut), np.full_like(h, .8)]) * (.35 + .8 * sh)[:, :, None]; B = B * (1 - ader * .18)[:, :, None]; B[nag > .2] *= [1.05, 1.0, 1.0]; B[~mk] = 1; cv2.imwrite('/tmp/claude-0/s/957379539502/scratchpad/o/hand_rel.png', (np.clip(B, 0, 1) * 255).astype(np.uint8))
