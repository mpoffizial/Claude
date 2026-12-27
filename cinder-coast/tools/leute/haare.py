# Haare: Strähnen wachsen auf der Kopfhaut, folgen Kämmrichtung und Schwerkraft, stoßen an Kopf und Schultern an und werden zu schmalen Karten
import math
from kleidung import *
R = 1024
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# ---- Strähnenblatt: 8 Streifen nebeneinander, Wurzel oben. R Helligkeit, G Tiefe, B Zufall je Haar, A Deckung ----
def blatt():
    Z = 2; W = R * Z // 8; H = R * Z; C = np.zeros((H, R * Z, 3), np.uint8); A = np.zeros((H, R * Z), np.uint8); rg = np.random.default_rng(7)
    art = [('dicht', 210, .47, 4), ('dicht', 190, .45, 4), ('mittel', 100, .44, 4), ('mittel', 84, .46, 4), ('fein', 30, .4, 3), ('fein', 18, .44, 3), ('locke', 58, .3, 3), ('kurz', 150, .42, 4)]
    for s, (a, n, br, di) in enumerate(art):
        x0 = s * W; T = np.linspace(0, 1, 60); stk = []
        for i in range(n):
            tief = (i + 1) / n; q = np.clip(rg.normal(0, .5), -1, 1); u = .5 + q * br; ende = rg.uniform(.72, 1.0) if a != 'kurz' else rg.uniform(.5, 1.0); ende *= 1 - .16 * abs(q); an = rg.random() ** 1.6 * (.05 if a != 'kurz' else .12); ph = rg.random(4) * 6.28; am = {'dicht': .03, 'mittel': .05, 'fein': .09, 'locke': .05, 'kurz': .05}[a]
            sp = {'dicht': .72, 'mittel': .8, 'fein': 1.05, 'locke': .8, 'kurz': 1.0}[a]; t = an + T * (ende - an); x = .5 + (u - .5) * (1 + (sp - 1) * t ** 1.6) * (.86 + .14 * np.sin(t * 3.1)) + am * (np.sin(t * 5 + ph[0]) * .5 + np.sin(t * 11 + ph[1]) * .22) * t; hell = np.clip(.44 + .46 * tief + rg.normal(0, .11), .14, 1); gd = np.clip(.2 + .8 * tief ** .8, 0, 1); bz = rg.random(); vorn = np.ones(60)
            if a == 'locke': w = t * 6.283 * 6.2 + rg.normal(0, .5); x = .5 + (.3 + rg.normal(0, .045)) * np.sin(w) * ss(0, .06, t) * (1 - .35 * t) + (u - .5) * .42; vorn = np.cos(w) * .5 + .5; hell = .24 + .5 * vorn + rg.normal(0, .15); gd = .15 + .85 * vorn
            if a == 'kurz': x = .5 + (u - .5) * (.55 + .75 * t) + .06 * np.sin(ph[2]) * t * t
            X = x0 + np.clip(x, .012, .988) * W; Y = t * (H - 6) + 3; p = np.stack([X, Y], 1); hell = np.clip(np.broadcast_to(hell, 60) * (.92 + .12 * np.sin(np.arange(60) * .5 + ph[3])), .06, 1); gd = np.clip(np.broadcast_to(gd, 60), 0, 1)
            for k in range(59): stk.append((vorn[k] if a == 'locke' else i, p[k], p[k + 1], hell[k], gd[k], bz, max(1, int(round(di * Z * .5 * (1 - .72 * (k / 59) ** 1.5))))))
        if a == 'locke': stk.sort(key=lambda e: e[0])
        for _, p0, p1, h, g, bz, d in stk: a0 = tuple((p0 * 16).astype(int)); a1 = tuple((p1 * 16).astype(int)); cv2.line(C, a0, a1, (int(h * 255), int(g * 255), int(bz * 255)), d, cv2.LINE_AA, 4); cv2.line(A, a0, a1, 255, d, cv2.LINE_AA, 4)
    c = C.astype(np.float32) / 255; al = A.astype(np.float32) / 255; ix = nd.distance_transform_edt(A < 128, return_distances=False, return_indices=True); c = c[ix[0], ix[1]]; c = cv2.resize(c, (R, R), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (R, R), interpolation=cv2.INTER_AREA); webp(AUS + 't/haar.webp', np.dstack([c, al]), 90)
# ---- Kopf und Oberkörper als Anstoßfläche ----
KP = {}
def kopf(f):
    if f in KP: return KP[f]
    k = koerperdaten(); X = k['VX'][f]; g0 = int(k['g0']); uv = np.load(AUS + 'hautuv.npz')['uv']; m = lade(AUS + 't/hautmaske1.webp'); h, w = m.shape[:2]; s = m[np.clip(((1 - uv[:, 1]) * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)] * (k['reg'] <= 1)[:, None]
    L = k['L0']; T = k['vp'][L]; q = (T < g0).all(1) & ~k['inn'][L].any(1); L, T = L[q], T[q]; oben = X[T][:, :, 1].mean(1) > X[:g0, 1].max() - 6.2; L, T = L[oben], T[oben]; N = normalen(X, T); auge = k['reg'][L].max(1) <= 1; O = X[:g0, 1].max(); g = 1. if f else .915; m = k['reg'] <= 1; q = X[k['vp'][m]]; q = q[q[:, 1] > O - 1.95 * g]; q = np.unique(np.round(q, 4), axis=0); from scipy.spatial import ConvexHull; h = ConvexHull(q); HT = h.simplices.copy(); fl = (np.cross(q[HT[:, 1]] - q[HT[:, 0]], q[HT[:, 2]] - q[HT[:, 0]]) * h.equations[:, :3]).sum(1) < 0; HT[fl] = HT[fl][:, ::-1]; HN = normalen(q, HT); HN = norm(HN * .5 + norm(q - [0, O - .95 * g, .4 * g]) * .5)
    t2 = T[X[T][:, :, 1].max(1) < O - 1.75 * g]; n0 = len(X); KP[f] = dict(X=X, T=T, L=L, N=N, m=s, kopf=auge, O=O, g=g, CX=np.concatenate([X, q]), CT=np.concatenate([HT + n0, t2]), CN=np.concatenate([N, HN])); return KP[f]
def naeher(K, P): # nächster Punkt, Normale, Abstand mit Vorzeichen
    bi, bw, _ = naechster(P, K['CX'], K['CT'], 24); t = K['CT'][bi]; q = (K['CX'][t] * bw[:, :, None]).sum(1); n = norm((K['CN'][t] * bw[:, :, None]).sum(1)); return q, n, ((P - q) * n).sum(1)
def wurzeln(K, n, kanal=0, schwelle=.42, rg=None, wahl=None): # gleichmäßig verteilte Punkte in der Maske
    T, L = K['T'], K['L']; w = K['m'][L][:, :, kanal].mean(1) * K['kopf']; P = K['X'][T]; A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); A = A * (w > .15); M = n * 14; ti = rg.choice(len(T), M, p=A / A.sum()); u = rg.random((M, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); b = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1); p = (P[ti] * b[:, :, None]).sum(1); nn = norm((K['N'][T[ti]] * b[:, :, None]).sum(1)); mk = (K['m'][L[ti]][:, :, kanal] * b).sum(1); ok = mk > schwelle + rg.random(M) * .12
    if wahl is not None: ok &= wahl(p - [0, K['O'], 0])
    p, nn = p[ok], nn[ok]
    # Auswahl mit größtem Abstand
    if len(p) <= n: return p, nn
    ix = [int(rg.integers(len(p)))]; d = np.linalg.norm(p - p[ix[0]], axis=1)
    for _ in range(n - 1): i = int(np.argmax(d)); ix.append(i); d = np.minimum(d, np.linalg.norm(p - p[i], axis=1))
    return p[ix], nn[ix]
def wachse(K, p, n, L, ziel, steps=8, halt=.55, schwer=0., ab=None, start=.6, tang=True, an=.55, tief=.03):
    # ziel(q, n, t, i0) → Richtung; ab(t) → gewünschter Abstand zur Haut
    P = [p - n * tief]; d = norm(n * start + ziel(p - [0, K['O'], 0], n, 0.)); N = [n]
    for s in range(1, steps + 1):
        t = s / steps; q = P[-1]; _, nn, _ = naeher(K, q); z = ziel(q - [0, K['O'], 0], nn, t)
        if tang: z = z - nn * np.minimum((z * nn).sum(1, keepdims=True), 0)
        d = norm(d * (1 - halt) + norm(z) * halt + np.array([0, -1, 0]) * schwer * t); q2 = q + d * (L / steps)[:, None]; c, n2, a = naeher(K, q2); o = ab(t) if ab else np.full(len(q2), .03); e = np.maximum(o - a, 0) - np.maximum(a - o, 0) * an * ss(-1.75 * K['g'], -1.2 * K['g'], q2[:, 1] - K['O']); q2 = q2 + n2 * e[:, None]; d = norm(q2 - q); P.append(q2); N.append(n2)
    return np.stack(P, 1), np.stack(N, 1)
def karten(P, N, br, streifen, rg, roll=.35, spitze=.55, seg=None, wurzel=.8, v0=.004): # Kurven → Streifen aus je zwei Dreiecken
    m, s, _ = P.shape
    if seg and seg < s - 1: ix = np.linspace(0, s - 1, seg + 1); i0 = np.floor(ix).astype(int); i1 = np.minimum(i0 + 1, s - 1); w = (ix - i0)[None, :, None]; P = P[:, i0] * (1 - w) + P[:, i1] * w; N = N[:, i0] * (1 - w) + N[:, i1] * w; s = seg + 1
    D = norm(np.gradient(P, axis=1)); S = norm(np.cross(D, N)); a = rg.normal(0, roll, m)[:, None, None]; S = norm(S * np.cos(a) + np.cross(D, S) * np.sin(a)); t = np.linspace(0, 1, s); wb = (wurzel + (1 - wurzel) * ss(0, .25, t)) * (1 - (1 - spitze) * t ** 1.8); h = (br[:, None] * wb[None])[:, :, None] * .5; A, B = P - S * h, P + S * h; V = np.stack([A, B], 2).reshape(m, s * 2, 3); tf = np.clip(br / .27, .08, 1); so = rg.random(m) * (1 - tf); u0 = (streifen + .03 + .94 * so) / 8; u1 = (streifen + .03 + .94 * (so + tf)) / 8; fl = rg.random(m) < .5; u0, u1 = np.where(fl, u1, u0), np.where(fl, u0, u1); v = 1 - (v0 + t * (.996 - v0)); U = np.stack([np.repeat(u0[:, None], s, 1), np.repeat(v[None], m, 0), np.repeat(u1[:, None], s, 1), np.repeat(v[None], m, 0)], 2).reshape(m, s * 2, 2)
    q = np.array([[(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)] for i in range(s - 1)]).reshape(-1, 3); T = (q[None] + (np.arange(m) * s * 2)[:, None, None]).reshape(-1, 3); return V.reshape(-1, 3), U.reshape(-1, 2), T, np.repeat(np.repeat(t[None], m, 0)[:, :, None], 2, 2).reshape(-1), np.repeat(rg.random(m), s * 2), np.repeat(P[:, 0], s * 2, 0)
def stil(id, f, lagen, dichten=((1., 1., None), (.36, 1.65, .6), (.14, 2.7, .34), (.06, 4.0, .2)), rauh=.5, art='haar', wfest=False):
    # lagen: Liste (P, N, Breite, Streifen, Helligkeit-Wurzel, Spitze, Rolle, wichtig)
    K = kopf(f); rg = np.random.default_rng(5); V, U, A, Zf, Wz, Ls, o = [], [], [], [], [], [], 0
    for l, (an, bf, sf) in enumerate(dichten):
        T = []
        for P, N, br, st, hw, sp, ro, wi, *mehr in lagen:
            m = len(P); k = m if l == 0 else (0 if not wi else max(1, int(round(m * an))))
            if k == 0: continue
            ix = np.arange(m) if l == 0 else np.linspace(0, m - 1, k).astype(int); sg = None if l == 0 else max(2 if P.shape[1] > 4 else 1, int(round((P.shape[1] - 1) * sf))); v, u, t, tt, z, wz = karten(P[ix], N[ix], (br if np.ndim(br) else np.full(m, br))[ix] * bf, (st if np.ndim(st) else np.full(m, st))[ix] if l == 0 else np.where(np.isin((st if np.ndim(st) else np.full(m, st))[ix], [4, 5]), 2, (st if np.ndim(st) else np.full(m, st))[ix]), rg, ro if l == 0 else ro * .5, sp, sg, v0=mehr[0] if mehr else .004); T.append(t + o); o += len(v); V.append(v); U.append(u); A.append(np.clip(hw + (1 - hw) * ss(0, .45, tt), 0, 1)); Zf.append(z); Wz.append(wz)
        Ls.append(np.concatenate(T))
    V, U, A, Zf = np.concatenate(V), np.concatenate(U), np.concatenate(A), np.concatenate(Zf); r, w, off = binden(V, f); y = V[:, 1] - K['O']; wu = np.concatenate(Wz); am = y > -2.0 * K['g']; r2, w2, _ = binden(wu, f); X = K['X']; off2 = V - (X[r2] * w2[:, :, None]).sum(1); r = np.where(am[:, None], r2, r); w = np.where(am[:, None], w2, w); off = np.where(am[:, None], off2, off); W = np.zeros((len(V), len(KN))); y = V[:, 1] - K['O']; h = 1 - ss(-2.3 * K['g'], -4.0 * K['g'], y) * .8 if not wfest else np.ones(len(V)); W[:, KI['head']] = h; W[:, KI['chest']] = (1 - h) * .6; W[:, KI['neck']] = (1 - h) * .4
    # Strähnen am Hals und tiefer liegen auf: an die nächste Hautstelle gebunden; am Kopf ebenfalls. Weit weg: starr am Kopf
    np.savez(AUS + f'roh/haar_{id}.npz', pos=V, r=r, w=w, off=off, uv=U, W=W, ao=A, cov=np.full((2, 10042), 255, np.uint8), sex=f, art=art, rauh=rauh, sc=1, zus=Zf, blatt='haar', **{f'L{i}': x for i, x in enumerate(Ls)}); print('haar_' + id, 'Punkte', len(V), 'Dreiecke', [len(x) for x in Ls], 'Abstand max', np.abs(off).max().round(2), flush=True)
def dreh(v, n, a): c, s = np.cos(a)[:, None], np.sin(a)[:, None]; return v * c + np.cross(n, v) * s + n * (n * v).sum(1, keepdims=True) * (1 - c)
def konst(v): return lambda q, n, t: np.tile(np.array(v, float), (len(q), 1))
# ---- Frisuren ----
def rand_fein(K, rg, n=150, lang=(.16, .34), richtung=None, wahl=None): # feine Härchen am Haaransatz: weicher Übergang zur Stirn
    p, nn = wurzeln(K, n * 5, 0, .1, rg, wahl); T, L = K['T'], K['L']; bi, bw, _ = naechster(p, K['X'], K['T'], 12); m = (K['m'][L[bi]][:, :, 0] * bw).sum(1); i = np.where((m > .12) & (m < .75))[0][:n]; p, nn = p[i], nn[i]; Le = rg.uniform(*lang, len(p)); a = rg.normal(0, .25, len(p)); z = richtung; P, N = wachse(K, p, nn, Le, lambda q, n, t: dreh(norm(z(q, n, t)), n, a), 3, .6, 0., lambda t: np.full(len(p), .012 + .02 * t), .3); return P, N, .1 * rg.uniform(.7, 1.3, len(p)), rg.choice([3, 4, 4, 2], len(p)), .7, .5, .2, False
def linie(K, x0, sg, n, rg, schraeg=0., ver=(.002, .018), tief=0., a0=-48., a1=72.): # Wurzeln entlang der Scheitellinie: über den ganzen Kopf bis zum Haaransatz
    from scipy.spatial import cKDTree
    g = K['g']; a = np.radians(np.linspace(a0, a1, n * 3)); y = -.95 * g + 1.7 * np.cos(a) * g; z = .4 * g + 1.9 * np.sin(a) * g; p = np.stack([np.full(len(a), x0), K['O'] + y, z], 1); c, nn, _ = naeher(K, p); z1 = c[:, 2]; c[:, 0] = x0 - schraeg * z1; c, nn, _ = naeher(K, c + nn * .3); T = K['X'][K['T']].reshape(-1, 3); M = K['m'][K['L']][:, :, 0].reshape(-1); d, i = cKDTree(T).query(c, k=3); m = (M[i] / np.maximum(d, 1e-3)).sum(1) / (1 / np.maximum(d, 1e-3)).sum(1); ok = np.nonzero(m > .3)[0]; c, nn = c[ok], nn[ok]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.sort(np.clip(np.linspace(0, s[-1], n) + rg.normal(0, s[-1] / n * .3, n), 0, s[-1])); c = np.stack([np.interp(t, s, c[:, k]) for k in range(3)], 1); c[:, 0] += sg * (rg.uniform(*ver, n) + tief); c, nn, _ = naeher(K, c + nn[0] * 0 + np.array([0, .05, .0])); return c, nn
def tanv(v, n): return norm(v - n * (v * n).sum(1, keepdims=True))
def kurz(nur_rand=False):
    f = 1; K = kopf(f); rg = np.random.default_rng(1); o = []
    def feld(q, n, t):
        s = np.sign(q[:, 0:1]); e = np.ones_like(s); oben = ss(-.72, -.3, q[:, 1:2]); wi = np.exp(-((q[:, 0:1] - .08) ** 2 + (q[:, 2:3] + .02) ** 2) / .05); v = oben * np.concatenate([s * .16 + .22, e * .1, e * .95], 1) + (1 - oben) * np.concatenate([s * .05, -e, -e * (.3 + .3 * ss(.4, 0., q[:, 2:3]))], 1); return tanv(v + wi * np.concatenate([-(q[:, 2:3] + .02), 0 * e, q[:, 0:1] - .08], 1) * 6, n)
    for lage, (n, lg, br, ab) in enumerate(((520, 1., .16, .02), (560, 1.12, .12, .045), (300, 1.25, .07, .07))):
        w = (lambda q: (q[:, 1] < -.6) & (q[:, 2] < .8)) if nur_rand else None; p, nn = wurzeln(K, n if not nur_rand else n * 2 // 3, schwelle=.3, rg=rg, wahl=w); q = p - [0, K['O'], 0]; top = ss(-1.0, -.3, q[:, 1]); vorn = ss(.75, 1.15, q[:, 2]) * top; L = lg * (.1 + .3 * top + .06 * vorn) * rg.uniform(.8, 1.2, len(p)); a = rg.normal(0, .26, len(p))
        ziel = lambda q, n, t: dreh(feld(q, n, t), n, a) + n * (.12 + (.5 + .35 * ss(.8, 1.2, q[:, 2:3])) * ss(-.7, -.25, q[:, 1:2]) * (1 - .55 * t))
        P, N = wachse(K, p, nn, L, ziel, 4, .5, .0, lambda t, ab=ab: np.full(len(p), ab * (1 + t)), .45, an=.0); o.append((P, N, br * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 7], len(p)) if lage < 2 else rg.choice([2, 3, 4], len(p)), .5, .55, .25, lage < 2))
    o.append(rand_fein(K, rg, 190, (.1, .24), feld, (lambda q: q[:, 1] < -.6) if nur_rand else None)); stil('rand' if nur_rand else 'kurz', f, o)
def scheitel():
    f = 1; K = kopf(f); rg = np.random.default_rng(2); o = []; px = .36
    def feld(q, n, t): li = (q[:, 0] > px - .05 * q[:, 2])[:, None]; oben = ss(-.92, -.42, q[:, 1:2]); s = np.sign(q[:, 0:1]); e = np.ones_like(s); vo = ss(.7, 1.15, q[:, 2:3]); v0 = np.where(li, np.concatenate([e * .75, -e * .6, -e * .6], 1), np.concatenate([-e * .9, e * 0, -e * (.55 - .15 * vo)], 1)); v = oben * v0 + (1 - oben) * np.concatenate([s * .03, -e, -e * .55], 1); return tanv(v, n)
    for lage, (n, br, ab, lf) in enumerate(((330, .24, .03, .0), (330, .22, .085, .1), (110, .13, .13, .16))):
        p, nn = wurzeln(K, n, schwelle=.3, rg=rg); q = p - [0, K['O'], 0]; top = ss(-.95, -.45, q[:, 1]); vorn = ss(.7, 1.2, q[:, 2:3]); L = (.14 + (.74 + .28 * vorn[:, 0]) * top) * rg.uniform(.86, 1.12, len(p)); a = rg.normal(0, .1, len(p))
        ziel = lambda q, n, t: dreh(feld(q, n, t), n, a) + n * (.06 + lf * (1 - t) + .55 * ss(.75, 1.2, q[:, 2:3]) * ss(-.7, -.4, q[:, 1:2]) * max(0., 1 - 1.6 * t))
        P, N = wachse(K, p, nn, L, ziel, 7, .5, .0, lambda t, ab=ab: ab * (.6 + .7 * math.sin(t * 2.4)) * (1 + 1.3 * ss(.7, 1.2, q[:, 2]) * math.sin(min(1, t * 1.4) * 3.1)), .7, an=.45); o.append((P, N, br * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2], len(p)) if lage < 2 else rg.choice([3, 4, 5], len(p)), .5, .6, .16, lage < 2))
    for sg in (1., -1.): # Deckhaar dicht an der Scheitellinie, damit kein Streifen Kopfhaut frei bleibt
        for tief, nn_ in ((0., 84), (.05, 52)):
            p, nn = linie(K, px, sg, nn_, rg, .05, (.004, .022), tief); q = p - [0, K['O'], 0]; vorn = ss(.7, 1.2, q[:, 2:3]); L = (.5 + .3 * vorn[:, 0]) * rg.uniform(.85, 1.1, len(p)); a = rg.normal(0, .09, len(p))
            ziel = lambda q, n, t: dreh(tanv(np.where(sg > 0, np.array([[.75, -.6, -.55]]), np.array([[-.9, 0., -.45]])) * np.ones((len(q), 1)), n), n, a) + n * (.08 + .3 * vorn * max(0., 1 - 1.6 * t))
            P, N = wachse(K, p, nn, L, ziel, 7, .5, .0, lambda t: .02 + .1 * math.sin(min(1.57, t * 2.6)) * np.ones(len(p)), .12, an=.45, tief=-.008); o.append((P, N, .2 * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2], len(p)), .5, .6, .08, True, .11))
    o.append(rand_fein(K, rg, 170, (.12, .3), feld)); stil('scheitel', f, o)
def locken():
    f = 1; K = kopf(f); rg = np.random.default_rng(3); o = []
    for lage, (n, lg, br, ab) in enumerate(((460, .5, .21, .03), (640, .74, .17, .08), (420, .92, .14, .12))):
        p, nn = wurzeln(K, n, schwelle=.28, rg=rg); q = p - [0, K['O'], 0]; top = ss(-1.1, -.35, q[:, 1]); L = lg * (.42 + .62 * top) * rg.uniform(.75, 1.2, len(p)) * (1 - .5 * ss(.62, 1.05, q[:, 2]) * ss(-1.1, -.7, q[:, 1])); jit = rg.normal(0, .36, (len(p), 3)); s = np.sign(q[:, 0:1])
        ziel = lambda q, n, t: n * (.95 - .9 * t) + jit * .8 + np.concatenate([s * .15, np.full_like(s, -.75 * t), np.full_like(s, .15 * t)], 1)
        P, N = wachse(K, p, nn, L, ziel, 5, .5, .3, lambda t, ab=ab: np.full(len(p), ab * (1 + t)), .9, an=.0); o.append((P, N, br * rg.uniform(.8, 1.25, len(p)), np.full(len(p), 6), .35 + .12 * lage, .85, .9, True))
    o.append(rand_fein(K, rg, 90, (.12, .22), lambda q, n, t: tanv(np.tile([0., .2, -.5], (len(q), 1)), n) + n * .3)); stil('locken', f, o)
def haengend(id, ende, f=0, pony=False, px=.1, welle=.05, innen=0., n1=200, n2=190, n3=60, seed=4, st=12, vorne=.42, hinter=0.):
    K = kopf(f); g = K['g']; rg = np.random.default_rng(seed); o = []
    for lage, (n, br, ab, lf) in enumerate(((n1, .34, .035, .02), (n2, .3, .1, .08), (n3, .17, .15, .1))):
        p, nn = wurzeln(K, n, schwelle=.3, rg=rg, wahl=(lambda q: q[:, 1] > -1.05 * g) if lage else None); q = p - [0, K['O'], 0]; li = np.where(q[:, 0] > px, 1., -1.)[:, None]; zi = ende * g + rg.normal(0, .13, len(p)) + .5 * ss(.5, 1.1, q[:, 2]) * (ende < -3); L = np.maximum(.5, (q[:, 1] - zi) + .3 + .4 * ss(-.7, 0, q[:, 1])) * rg.uniform(.95, 1.04, len(p)); a = rg.normal(0, .07, len(p)); wx = rg.random(len(p)) * 6.28; vo = np.where(q[:, 2] < vorne, -1., 1.)[:, None]; fr = ss(.8, 1.15, q[:, 2:3]); z0 = q[:, 2:3]
        def ziel(q, n, t):
            e = np.ones((len(q), 1)); auf = ss(-1.5 * g, -.7 * g, q[:, 1:2]); s = li; hk = ss(-.62, .05, z0) ; v = tanv(np.concatenate([s * (.25 + .65 * hk), -e * .8, -e * (.3 + .35 * fr + .55 * (1 - hk) + hinter)], 1), n); h = np.concatenate([-q[:, 0:1] * .1, -e, vo * .06 - .02], 1); r = v * auf + h * (1 - auf) + n * lf * max(0., .45 - t)
            if innen: r = r - np.concatenate([q[:, 0:1], 0 * e, q[:, 2:3] - .2], 1) * innen * ss(.62, 1., np.full_like(e, t))
            return dreh(r, n, a)
        P, N = wachse(K, p, nn, L, ziel, st, .45, .1, lambda t, ab=ab: np.full(len(p), ab * (.6 + .7 * math.sin(min(1., t * 1.5) * 1.57))), .45, an=.7); s = P.shape[1]; t = np.linspace(0, 1, s)[None, :, None]; D = norm(np.gradient(P, axis=1)); S = norm(np.cross(D, N)); P = P + (S * np.sin(t * L[:, None, None] * 2.3 + wx[:, None, None] * .5 + P[:, :1, :1] * 3) + N * .5 * np.cos(t * L[:, None, None] * 2.3 + wx[:, None, None] * .5)) * welle * ss(.25, .8, t)
        o.append((P, N, br * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2], len(p)) if lage < 2 else rg.choice([4, 5, 3], len(p)), .45 if lage else .32, .62, .12, lage < 2))
    if True: # Deckhaar dicht am Scheitel
        for sg in (1., -1.):
            nn_ = 120; p, nn = linie(K, px, sg, nn_, rg); q = p - [0, K['O'], 0]; z0 = q[:, 2:3]; hk = ss(-.62, .05, z0); fr = ss(.8, 1.15, z0); L = np.maximum(.6, np.minimum(1.5, .9 - ende * .2)) * g * rg.uniform(.85, 1.1, len(p)); a = rg.normal(0, .09, len(p))
            z = lambda q, n, t: dreh(tanv(np.concatenate([np.full((len(q), 1), sg) * (.35 + .6 * hk), -np.ones((len(q), 1)) * .8, -(.28 + .35 * fr + .5 * (1 - hk))], 1), n) * ss(-1.6 * g, -.7 * g, q[:, 1:2]) + np.array([[0., -1., 0.]]) * (1 - ss(-1.6 * g, -.7 * g, q[:, 1:2])), n, a)
            P, N = wachse(K, p, nn, L, z, 9, .5, .05, lambda t: np.full(len(p), .02 + .12 * math.sin(min(1.57, t * 3.2))), .1, an=.7, tief=-.008); o.append((P, N, .22 * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2], len(p)), .45, .6, .07, True, .11))
    if pony: # Fransen in die Stirn
        for n, br, l2 in ((60, .22, 0.), (40, .13, .03)): p, nn = wurzeln(K, n, schwelle=.2, rg=rg, wahl=lambda q: (q[:, 2] > .72 * g) & (np.abs(q[:, 0]) < .5)); q = p - [0, K['O'], 0]; L = (.5 + .08 * rg.random(len(p)) + np.maximum(0, q[:, 1] + .42) * 1.) * g; z = lambda q, n, t: np.concatenate([q[:, 0:1] * .25 + .1, np.full((len(q), 1), -1. * t - .05), np.full((len(q), 1), .7 * (1 - t))], 1); P, N = wachse(K, p, nn, L, z, 6, .55, .1, lambda t: np.full(len(p), .05 + l2 + .05 * t), .4, an=.3); o.append((P, N, br * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2, 7], len(p)), .5, .7, .1, br > .2))
    else: o.append(rand_fein(K, rg, 120, (.2, .5), lambda q, n, t: tanv(np.concatenate([np.where(q[:, 0:1] > px, .8, -.8), -np.ones((len(q), 1)) * .7, -np.ones((len(q), 1)) * .5], 1), n)))
    stil(id, f, o)
def binde(id, f, B, schweif, lose=9, seed=6): # straff zum Haargummi gekämmt; schweif(rg, B) liefert weitere Lagen
    K = kopf(f); g = K['g']; rg = np.random.default_rng(seed); o = []; B = np.array(B) * g
    for lage, (n, br, ab) in enumerate(((300, .26, .02), (280, .22, .045))):
        p, nn = wurzeln(K, n, rg=rg, schwelle=.26); q = p - [0, K['O'], 0]; d = np.linalg.norm(B - q, axis=1); L = d * 1.12 + .02
        def ziel(q, n, t): v = norm(B - q); w = v - n * (v * n).sum(1, keepdims=True); return norm(w) * (1 - ss(.7, 1., t)) + v * ss(.7, 1., t) * 2 + n * .02
        P, N = wachse(K, p, nn, L, ziel, 8, .75, 0., lambda t, ab=ab: np.full(len(p), ab * (.5 + t)), .15, an=.75); z = ss(.8, 1., np.linspace(0, 1, 9))[None, :, None]; P = P * (1 - z) + (B + [0, K['O'], 0] + rg.normal(0, .035, (len(p), 1, 3))) * z; o.append((P, N, br * rg.uniform(.8, 1.2, len(p)), rg.choice([0, 1, 2], len(p)), .5, .5, .12, True))
    p, nn = wurzeln(K, 420, rg=rg, schwelle=.08, wahl=lambda q: q[:, 2] > .3 * g); q = p - [0, K['O'], 0]; d = np.linalg.norm(B - q, axis=1); L = np.minimum(d * 1.05, 1.3) * rg.uniform(.6, 1., len(p)); P, N = wachse(K, p, nn, L, lambda q, n, t: tanv(norm(B - q), n) + n * .02, 6, .75, 0., lambda t: np.full(len(p), .012 + .03 * t), .12, an=.75, tief=.0); o.append((P, N, .075 * rg.uniform(.7, 1.3, len(p)), rg.choice([3, 4, 5], len(p)), .6, .5, .15, False))
    p, nn = wurzeln(K, lose, rg=rg, schwelle=.2, wahl=lambda q: (np.abs(q[:, 0]) > .5 * g) & (q[:, 2] > .55) & (q[:, 2] < .95) & (q[:, 1] < -.72)); L = rg.uniform(.4, 1.15, len(p)) * g; P, N = wachse(K, p, nn, L, lambda q, n, t: np.concatenate([np.sign(q[:, 0:1]) * .25, -np.ones((len(q), 1)), np.full((len(q), 1), .3 - .5 * t)], 1), 7, .4, .3, lambda t: np.full(len(p), .06 + .1 * t), .7); o.append((P, N, .045, rg.choice([4, 5], len(p)), .6, .3, .2, False)); o.append(rand_fein(K, rg, 170, (.2, .45), lambda q, n, t: tanv(norm(B - q), n))); o += schweif(rg, B + [0, K['O'], 0], K); stil(id, f, o)
def schweif_lang(rg, B, K):
    o = []; g = K['g']
    for n, br, ra, L0 in ((40, .3, .1, 3.0), (36, .24, .17, 3.2), (14, .16, .2, 3.1)):
        a = rg.random(n) * 6.283; r = np.sqrt(rg.random(n)) * ra; w = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r], 1); p = B + w * .4; L = L0 * g * rg.uniform(.86, 1.04, n); P = [p]; d = norm(np.tile([0, .1, -1.], (n, 1)) + w * 1.2); s = 11
        for i in range(1, s + 1): t = i / s; d = norm(d + np.array([0, -1., 0]) * .5 + w * .35 * (1 - t) - w * .5 * t); q = P[-1] + d * (L / s)[:, None]; c, nn, ab = naeher(K, q); q = q + nn * np.maximum(.16 + r - ab, 0)[:, None]; P.append(q)
        P = np.stack(P, 1); m = P.mean(0, keepdims=True); N = norm(P - m + [0, 0, -.12]); wx = rg.random(n) * 6.28; t = np.linspace(0, 1, s + 1)[None, :, None]; P = P + np.array([1., 0, 0]) * np.sin(t * 5 + 1.) * .05 * t; o.append((P, N, br * rg.uniform(.8, 1.2, n), rg.choice([0, 1, 2], n) if br > .2 else rg.choice([4, 5], n), .5, .55, .5, br > .2))
    return o
def knoten(rg, B, K): # Dutt: Strähnen auf Kreisbahnen um eine Kugel
    n = 92; c = B + np.array([0, .13, -.27]) * K['g']; ach = norm(np.array([0, .45, -1.]) + rg.normal(0, .55, (n, 3))); u = norm(np.cross(ach, rg.normal(0, 1, (n, 3)))); v = np.cross(ach, u); r = rg.uniform(.3, .42, n) * K['g']; s = 9; w = (np.linspace(0, 1, s) * 2.7)[None, :, None]; N = u[:, None] * np.cos(w) + v[:, None] * np.sin(w); P = c + N * r[:, None, None] * np.array([1.06, .95, .85]) + ach[:, None] * (rg.uniform(-.1, .12, n) * K['g'])[:, None, None]; return [(P, N, rg.uniform(.18, .3, n), rg.choice([0, 1, 2], n), .62, .7, .2, True)]
def bart(id='bart', n=4200, lang=(.06, .13)):
    f = 1; K = kopf(f); rg = np.random.default_rng(9); p, nn = wurzeln(K, n, 1, .34, rg); q = p - [0, K['O'], 0]; L = rg.uniform(*lang, len(p)) * (.6 + .8 * ss(-1.75, -2.15, q[:, 1])); a = rg.normal(0, .5, len(p)); z = lambda q, n, t: dreh(norm(np.concatenate([np.sign(q[:, 0:1]) * .12, -np.ones((len(q), 1)), np.full((len(q), 1), .18)], 1)), n, a) + n * .34
    P, N = wachse(K, p, nn, L, z, 1, .7, .1, lambda t: np.full(len(p), .006 + .035 * t), .4, an=0.); stil(id, f, [(P, N, .017 * rg.uniform(.7, 1.5, len(p)), rg.choice([4, 5], len(p)), .75, .3, .7, True)], ((1., 1., None), (.25, 2.2, .5), (.05, 4.2, .5), (.008, 8., .5)), .6, wfest=False)
ALLE = {'kurz': kurz, 'rand': lambda: kurz(True), 'scheitel': scheitel, 'locken': locken, 'lang': lambda: haengend('lang', -4.3), 'bob': lambda: haengend('bob', -2.35, pony=False, innen=.55, welle=.02, n1=170, n2=150, n3=34, st=9, px=-.14, seed=8), 'pony': lambda: haengend('pony', -3.0, pony=True, innen=.2, welle=.03, st=10, seed=11), 'zopf': lambda: binde('zopf', 0, (0, -.66, -.62), schweif_lang), 'dutt': lambda: binde('dutt', 0, (0, -.2, -.5), knoten, seed=12), 'bart': bart}
if __name__ == '__main__':
    w = sys.argv[1:] or ['blatt', *ALLE]
    for x in w: blatt() if x == 'blatt' else ALLE[x]()
