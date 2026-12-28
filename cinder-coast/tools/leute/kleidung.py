# Kleidung: Stücke aus den freien Garnituren schneiden, umbauen, an den Körper binden, Texturen backen
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daten import *; from netz import *; from textur import *
AUS = os.environ.get('AUS', '/tmp/claude-0/s/957379539502/scratchpad/leute/aus/'); RES = 1024
VB = {1: koerper(MITTEL[1]), 0: koerper(MITTEL[0])}; WB, _ = gewichte()
def garnitur(name, f, teile=None):
    q = prox(name, VB[f]); q['ex'] = {'W': (WB[q['refs']] * q['w'][:, :, None]).sum(1)}; q['sex'] = f; q['name'] = name
    s, _ = stuecke(q); q['tz'] = s
    if teile is not None: w = np.isin(s, teile); q = nur(q, w); q['tz'] = s[w]
    return q
def plus(*ms):
    r = dict(ms[0]); 
    for m in ms[1:]: n, u = len(r['pos']), len(r['uv']); r = dict(r, pos=np.concatenate([r['pos'], m['pos']]), uv=np.concatenate([r['uv'], m['uv']]), tri=np.concatenate([r['tri'], m['tri'] + n]), tu=np.concatenate([r['tu'], m['tu'] + u]), ex={'W': np.concatenate([r['ex']['W'], m['ex']['W']])})
    return r
def ab(m, f):
    r = schnitt(m, f)
    if 'tz' in r and len(r['tz']) != len(r['tri']): r['tz'] = np.zeros(len(r['tri']), int)
    return r
# Arm-Koordinate: Abstand entlang Schulter→Ellbogen (1 = Ellbogen), für kurze Ärmel
def armweg(f):
    J = gelenke(VB[f]); a, b = J['upperarm01.L____head'], J['lowerarm01.L____head']; d = b - a; L = (d * d).sum()
    return lambda p: ((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - a) * d).sum(1) / L
def ist_arm(m): W = m['ex']['W']; return W[:, [KI[k] for k in ('armL', 'armR', 'foreL', 'foreR', 'foreTwL', 'foreTwR', 'handL', 'handR', 'armTwL', 'armTwR')]].sum(1)
def armschnitt(f, t): # > 0 = behalten: schneidet den Arm ab dem Anteil t des Oberarms ab, der Rumpf bleibt unberührt
    J = gelenke(VB[f]); a, b, h = J['upperarm01.L____head'], J['lowerarm01.L____head'], J['wrist.L____head']; d = b - a; e = h - b; w = armweg(f)
    def g(p):
        u = w(p); q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); r = np.linalg.norm(q - a - d * u[:, None], axis=1); v = np.clip(((q - b) @ e) / (e @ e), 0, 1.6); r2 = np.linalg.norm(q - b - e * v[:, None], axis=1); return np.maximum(t - u, (np.minimum(r, np.where(u > .7, r2, 9)) - 1.12) * 2)
    return g
def kurzarm(m, t): return ab(m, armschnitt(m['sex'], t))
def dicke(m, d, f=None): # entlang der Normalen aufblasen (dm)
    n = normalen(m['pos'], m['tri']); k = d if f is None else (d * f(m['pos']))[:, None]; return dict(m, pos=m['pos'] + n * k)
def glatt(m, it=4, l=.5, halt=None):
    t = m['tri']; n = len(m['pos']); import scipy.sparse as sp; a = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(a) * 2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; D = np.asarray(A.sum(1)).ravel(); p = m['pos'].copy(); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); rand = np.zeros(n, bool); rand[u[c == 1].ravel()] = 1; fr = ~rand if halt is None else ~rand & ~halt(p)
    for _ in range(it): q = A @ p / np.maximum(D, 1)[:, None]; p[fr] += (q - p)[fr] * l
    return dict(m, pos=p)
def saum(m, br=.16, tf=.05): # umgeschlagene Kante: offene Ränder nach innen verdicken, damit Stoff nicht papierdünn wirkt
    t = m['tri']; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); eu = np.concatenate([m['tu'][:, [0, 1]], m['tu'][:, [1, 2]], m['tu'][:, [2, 0]]]); s = np.sort(e, 1); _, inv, c = np.unique(s, axis=0, return_inverse=True, return_counts=True); b = c[inv.ravel()] == 1; e, eu = e[b], eu[b]
    if not len(e): return m
    tz = m.get('tz'); te = None if tz is None else np.concatenate([tz] * 3)[b]; n = normalen(m['pos'], t); T = nrm(m['pos'][e[:, 1]] - m['pos'][e[:, 0]]); ein = np.zeros_like(m['pos']); q = np.cross(n[e[:, 0]], T); np.add.at(ein, e[:, 0], q); np.add.at(ein, e[:, 1], q); v = np.unique(e); N0, U0 = len(m['pos']), len(m['uv']); mp = {a: i for i, a in enumerate(v)}; ein = nrm(ein[v]); P1 = m['pos'][v] - n[v] * tf; P2 = P1 + ein * br; pos = np.concatenate([m['pos'], P1, P2]); k = len(v); W = m['ex']['W']; ex = {'W': np.concatenate([W, W[v], W[v]])}
    uu, ui = np.unique(eu.ravel(), return_inverse=True); ui = ui.reshape(-1, 2); uv = np.concatenate([m['uv'], m['uv'][uu], m['uv'][uu]]); ku = len(uu); nt, nu = [], []
    for (a, c_), (ua, ub) in zip(e, ui):
        i, j = mp[a], mp[c_]; r0, r1, s0, s1 = N0 + i, N0 + j, N0 + k + i, N0 + k + j; x0, x1, y0, y1 = U0 + ua, U0 + ub, U0 + ku + ua, U0 + ku + ub
        nt += [(c_, a, r0), (c_, r0, r1), (r1, r0, s0), (r1, s0, s1)]; nu += [(uu[ub], uu[ua], x0), (uu[ub], x0, x1), (x1, x0, y0), (x1, y0, y1)]
    return dict(m, pos=pos, uv=uv, tri=np.concatenate([t, np.array(nt)]), tu=np.concatenate([m['tu'], np.array(nu)]), ex=ex, innen=len(t), **({} if tz is None else {'tz': np.concatenate([tz, np.repeat(te, 4)])}))
# ---- Fertigstellung eines Stücks ----
KB = None
def koerperdaten():
    global KB
    if KB is None: KB = dict(np.load(AUS + 'koerper.npz', allow_pickle=True)); KB['szene'] = {}; KB['VX'] = {f: VB[f][KB['gp']] for f in (0, 1)}
    return KB
def szene(f): # ganzer Körper als Strahlhindernis
    k = koerperdaten()
    if f not in k['szene']: T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); X = VB[f][:NB].copy(); X = X - normalen(X, T) * .1; k['szene'][f] = Strahl(X, T)
    return k['szene'][f]
def binden(P, f):
    k = koerperdaten(); g0 = int(k['g0']); T = k['vp'][k['L0']]; X = k['VX'][f]; T = T[(T < g0).all(1)]; bi, bw, d = naechster(P, X, T); r = T[bi]; o = np.argsort(-bw, 1); r = np.take_along_axis(r, o, 1); w = np.take_along_axis(bw, o, 1); return r, w, P - (X[r] * w[:, :, None]).sum(1)
def abdeckung(sz, f, weit, eigen=None): # je Körpereckpunkt: 0 = verdeckt, sonst Umgebungslicht 1…255
    k = koerperdaten(); X = k['VX'][f]; vp = k['vp']; Tb = np.concatenate([k['L0'], k['L4']]); N = normalen(X, vp[Tb]); D = halb(N, 26, .5).reshape(-1, 3); O = np.repeat(X + N * .005, 26, 0); Nr = np.repeat(N, 26, 0); t = np.minimum(np.minimum(sz.weit(O, D, weit), sz.weit(O - Nr * .06, D, weit)), sz.weit(O - Nr * .24, D, weit)); zu = (t < weit).reshape(-1, 26).mean(1) >= .955; zu |= sz.weit(X - N * .4, N, .42) < .42; # Stoff liegt unter der Haut: Haut würde durchstechen, also ausblenden
    if eigen is not None: zu = eigen(X)
    ao = verdeckt([sz], X, N, 40, 1.8, .01); c = np.clip(np.round(ao * 255), 1, 255); c[zu] = 0; return c[vp].astype(np.uint8)
def brustglatt(m, it=26): # Oberteile glatt über die Brust spannen, wie es echter Stoff tut
    X = VB[0][:NB]; q = (X[:, 0] > .35) & (X[:, 0] < 1.7) & (X[:, 1] > gelenke(VB[0])['spine02____head'][1]) & (X[:, 1] < gelenke(VB[0])['spine01____tail'][1] + .6); s = X[q][np.argmax(X[q][:, 2])]; t = m['tri']; n = len(m['pos']); import scipy.sparse as sp; a = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); wl = np.unique(np.round(m['pos'], 4), axis=0, return_inverse=True)[1].ravel(); ng = wl.max() + 1; a = wl[a]; A = sp.coo_matrix((np.ones(len(a) * 2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), shape=(ng, ng)).tocsr(); A.data[:] = 1; D = np.maximum(np.asarray(A.sum(1)).ravel(), 1); p = np.zeros((ng, 3)); p[wl] = m['pos']; r = np.linalg.norm((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - s) * [1, 1, .6], axis=1); mitte = np.clip((np.abs(p[:, 0]) - .12) / .4, 0, 1); w = np.clip((.85 - r) / .5, 0, 1); w = (w * w * (3 - 2 * w) * .5 * mitte)[:, None]
    p0 = p.copy(); sp_ = r.argmin()
    for _ in range(it): p += (A @ p / D[:, None] - p) * w
    n = nrm(np.stack([np.sign(p0[:, 0]) * .35, 0 * p0[:, 0], np.ones(len(p0))], 1)); hoch = max(0., ((p0 - p) * n).sum(1)[r < .3].max() + .03); wb = np.clip((1.05 - r) / .75, 0, 1); p = p + n * (hoch * wb * wb * (3 - 2 * wb) * (.35 + .65 * mitte))[:, None] * np.stack([mitte, 0 * mitte + 1, 0 * mitte + 1], 1); p[:, 2] = np.maximum(p[:, 2], np.where(p0[:, 2] > 0, p0[:, 2] - .02, -9)); w = w * .6
    for _ in range(4): p += (A @ p / D[:, None] - p) * w
    print('  Brustspitze', np.round(s, 2), 'Punkte', int((w > 0).sum())); return dict(m, pos=p[wl])
def rockgewichte(P, W, f, weit=1.): # Rockstoff folgt beiden Beinen weich statt an einem Bein zu kleben; unterhalb des Knies hängt er halb am Unterschenkel
    g = gelenke(VB[f]); yh, yk = g['upperleg01.L____head'][1], g['lowerleg01.L____head'][1]; x, y = P[:, 0], P[:, 1]
    def st(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    a = st(yh + .9, yh - 1.3, y); ue = st(yh + 1.3, yh + .5, y); h = np.array([np.abs(x[np.abs(y - q) < .35]).max() if (np.abs(y - q) < .35).any() else 1. for q in np.linspace(y.min(), yh + 1, 40)]); hb = np.interp(y, np.linspace(y.min(), yh + 1, 40), h); bx = np.maximum(.42 * hb, .7) * weit; l = st(-bx, bx, x); s = .5 * st(yk + 1., yk - 1.2, y); b = .93 * a
    N = np.zeros_like(W); N[:, KI['hips']] = 1 - b; N[:, KI['thighL']] = b * l * (1 - s); N[:, KI['thighR']] = b * (1 - l) * (1 - s); N[:, KI['shinL']] = b * l * s; N[:, KI['shinR']] = b * (1 - l) * s; return W * (1 - ue)[:, None] + N * ue[:, None]
def schrittgewichte(P, W, f, tri): # Stoff zwischen den Beinen folgt beiden Oberschenkeln gemeinsam (sonst reißt er im Sitzen auseinander)
    X = VB[f][:NB]; yh = gelenke(VB[f])['upperleg01.L____head'][1]; yc = X[(np.abs(X[:, 0]) < .12) & (X[:, 1] < yh + .5) & (X[:, 1] > yh - 2.5)][:, 1].min(); x, y = P[:, 0], P[:, 1]
    def st(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    hoch = st(yc - .75, yc - .05, y) * (1 - st(yc + .75, yc + 1.7, y)); nah = (np.abs(x) < 2.4) & (hoch > 0)
    if nah.sum() < 9: return W, yc
    W = W.copy(); L, R = KI['thighL'], KI['thighR']; b = W[:, L] + W[:, R]; m = (1 - st(.06, .8, np.abs(x))) * hoch; unten = 1 - st(yc + .1, yc + 1., y); b2 = b * (1 - m) + (.24 + .12 * unten) * m; l = st(-.55, .55, x); l0 = np.where(b > 1e-4, W[:, L] / np.maximum(b, 1e-4), l); kl = np.maximum(m, hoch * (1 - st(.45, .8, np.abs(x)))); l1 = l0 * (1 - kl) + l * kl
    rest = np.maximum(1 - b, 1e-6); f_ = (1 - b2) / rest; W *= f_[:, None]; W[:, L] = b2 * l1; W[:, R] = b2 * (1 - l1); W[:, KI['hips']] += np.maximum(0, 1 - W.sum(1))
    # weich verlaufen lassen
    import scipy.sparse as sp; a = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); wl = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel(); ng = wl.max() + 1; a = wl[a]; A = sp.coo_matrix((np.ones(len(a) * 2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), shape=(ng, ng)).tocsr(); A.data[:] = 1; D = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; g = np.zeros((ng, W.shape[1])); g[wl] = W; h = np.zeros(ng); h[wl] = hoch * (1 - st(.7, 1.3, np.abs(x))) * .5
    for _ in range(6): g += (A @ g / D - g) * h[:, None]
    g = g[wl]; return g / g.sum(1, keepdims=True), yc
def fertig(id, m, tex, ziele=(4200, 1000, 300, 100), weit=1.3, art='stoff', saumbreite=.16, saumtiefe=.05, dichte=None, res=RES, ohne_saum=False, rauh=.8, extra=None, zone=None, rock=0, anker=None, offen=False, uw=.5, eigen=None, ao_min=None):
    f = m['sex']; os.makedirs(AUS + 'roh', exist_ok=True)
    if not ohne_saum: m = saum(m, saumbreite, saumtiefe)
    uv, rot, sc = packen(m, res=res, gew=dichte); alt = m['uv']; ti, ba = raster(uv, m['tu'], res); mk = ti >= 0; N = normalen(m['pos'], m['tri']); sz = Strahl(m['pos'], m['tri'])
    U = werte(ti, ba, m['tu'], alt); P = werte(ti, ba, m['tri'], m['pos']); NN = werte(ti, ba, m['tri'], N); R = np.zeros(ti.shape, bool); R[mk] = rot[m['tu'][ti[mk], 0]]
    ctx = dict(U=U, P=P, N=NN, R=R, mk=mk, ti=ti, ba=ba, m=m, sc=sc / res); alb, nor = tex(ctx); ha = min(512, res); t2, b2 = raster(uv, m['tu'], ha); ao = ao_bild(m, t2, b2, [szene(f), sz], N, ha); ao = fuellen(ao, t2 >= 0); ao = cv2.resize(weich(ao, .8), (res, res), interpolation=cv2.INTER_CUBIC)
    if ao_min: ao = np.maximum(ao, fuellen(ao_min(P.reshape(-1, 3)).reshape(res, res).astype(np.float32) * mk, mk))
    alpha = None
    if alb.shape[2] == 4: alpha = fuellen(alb[:, :, 3], mk); alb = alb[:, :, :3]
    zo = np.ones(ti.shape, np.float32) if zone is None else np.asarray(zone(ctx, alb), np.float32); og = (np.abs(zo - .5) < 1e-4).astype(np.float32); og = np.maximum(og, ctx['or']) if 'or' in ctx else og; ln = np.where(alb <= .04045, alb / 12.92, ((np.maximum(alb, 0) + .055) / 1.055) ** 2.4) @ np.array([.3, .59, .11]); hz = [float(np.mean(ln[mk & w])) if (mk & w).any() else .5 for w in ((zo > .8) & (og < .5), (zo < .2) & (og < .5))]; alb = np.dstack([fuellen(alb, mk), fuellen((.75 * zo * (1 - og) + og).astype(np.float32), mk)]); # Alpha: 0 Zweitfarbe … 0,75 Hauptfarbe, 1 = Originalfarbe
    nor = fuellen(nor, mk); s = teilen(m['pos'], m['tri'], m['tu'], uv); src, tri = s['src'], s['tri']; pos = m['pos'][src]; g = [ordnen(stufe(tri, pos, s['uv'], z, nw=.35, uw=uw), len(src)) for z in ziele]
    u = np.unique(np.concatenate([x.ravel() for x in g])); neu = np.full(len(src), -1); neu[u] = np.arange(len(u)); g = [neu[x] for x in g]
    for i in (1, 2, 3):
        if len(g[i]) > len(g[i - 1]): g[i] = g[i - 1]
    src = src[u]; pos = pos[u]; ak = pos if anker is None else anker(pos, src, m); r, w, off = (*ak, None) if isinstance(ak, tuple) else binden(ak, f); off = off if anker is None else pos - (koerperdaten()['VX'][f][r] * w[:, :, None]).sum(1); W = m['ex']['W'][src]; W, yc = (rockgewichte(pos, W, f), None) if rock else schrittgewichte(pos, W, f, g[0]) if art == 'stoff' else (W, None); va = verdeckt([szene(f), sz], pos, N[src], 48, 1.6, .012); va = np.maximum(va, ao_min(pos)) if ao_min else va; cov = [np.full(len(koerperdaten()['vp']), 255, np.uint8) if offen else abdeckung(sz, x, weit, eigen) if x == f else None for x in (0, 1)]
    o = 1 - f; p2 = (koerperdaten()['VX'][o][r] * w[:, :, None]).sum(1) + off
    if not offen: cov[o] = abdeckung(Strahl(p2, g[0]), o, weit, eigen)
    if rock: # Beine unter dem Rock: nur nahe am Saum sichtbar, darüber nie
        k = koerperdaten(); ys = pos[:, 1].min()
        for x in (0, 1): Y = k['VX'][x][:, 1][k['vp']]; X_ = np.abs(k['VX'][x][:, 0][k['vp']]); dy = (k['VX'][x][:int(k['g0']), 1].max() - k['VX'][f][:int(k['g0']), 1].max()) * .5; q = (Y > ys + dy + rock) & (Y < gelenke(VB[x])['upperleg01.L____head'][1] + .5) & (X_ < 2.4); cov[x][q] = 0
    if yc is not None and pos[:, 1].min() < yc - .8 and not offen: # Hosen: zwischen Bund und Saum ist nie Haut zu sehen
        k = koerperdaten(); ys = pos[:, 1].min(); yt = pos[:, 1].max()
        for x in (0, 1): dy = (gelenke(VB[x])['upperleg01.L____head'][1] - gelenke(VB[f])['upperleg01.L____head'][1]); Y = k['VX'][x][:, 1][k['vp']]; X_ = np.abs(k['VX'][x][:, 0][k['vp']]); q = (Y > ys + dy + .5) & (Y < min(yt, gelenke(VB[f])['upperleg01.L____head'][1] + .55) + dy - .3) & (X_ < 2.4); cov[x][q] = 0
    extra = extra(pos, src, m) if callable(extra) else extra
    np.savez(AUS + f'roh/{id}.npz', pos=pos, r=r, w=w, off=off, uv=s['uv'][u], W=W, ao=va, cov=np.stack(cov), sex=f, art=art, rauh=rauh, sc=sc, hell=hz, **{f'L{i}': x for i, x in enumerate(g)}, **(extra or {}))
    q = np.dstack([nor[:, :, 0] * .5 + .5, nor[:, :, 1] * .5 + .5, ao]); webp(AUS + f'roh/{id}_a.webp', alb, 88 if zone is None else 90); webp(AUS + f'roh/{id}_n.webp', q, 88)
    if alpha is not None: webp(AUS + f'roh/{id}_m.webp', alpha, 80)
    print(id.ljust(16), 'hell', np.round(hz, 3), 'Punkte', len(u), 'Dreiecke', [len(x) for x in g], 'Texel/dm', round(sc), 'Bindung max', np.abs(off).max().round(2), 'verdeckt', [(c == 0).mean().round(2) for c in cov], flush=True)
# ---- Farbzonen ----
L3 = np.array([.3, .59, .11])
def teilzone(haupt, zweit=(), rest=.5): # nach Bauteilen der Vorlage: Nummern der Hauptfarbe / Zweitfarbe
    def z(c, a):
        m = c['m']; o = m['tz'][np.maximum(c['ti'], 0)]; r = np.full(o.shape, rest, np.float32); r[np.isin(o, haupt)] = 1; r[np.isin(o, zweit)] = 0; return r
    return z
def bildzone(f): return lambda c, a: np.clip(f(a, c), 0, 1).astype(np.float32)
# ---- Texturquellen ----
def drehn(n, R): x, y = n[:, :, 0].copy(), n[:, :, 1].copy(); n = n.copy(); n[:, :, 0] = np.where(R, -y, x); n[:, :, 1] = np.where(R, x, y); return n
def nmap(datei, c, k=1.0):
    n = holen(lade(TEX + datei)[:, :, :3], c['U'], c['ti']) * 2 - 1; n[:, :, :2] *= k; n = drehn(n, c['R']); return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
def quelle(datei, normal=None, k=1.0, grau=False, hell=None, aus_bild=0.0, weg=(), gain=1.0, alpha=False):
    def t(c):
        im = lade(TEX + datei); h = im.shape[0]
        for x0, y0, x1, y1 in weg: # Schriftzüge der Vorlage entfernen (Bereich in Bildanteilen, y von oben)
            a = (np.clip(im[:, :, :3], 0, 1) * 255).astype(np.uint8); mk = np.zeros(a.shape[:2], np.uint8); mk[int(y0 * h):int(y1 * h), int(x0 * h):int(x1 * h)] = 255; z = 4; sm = cv2.resize(a, None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA); r = cv2.inpaint(sm, cv2.resize(mk, (sm.shape[1], sm.shape[0])), 6, cv2.INPAINT_TELEA); r = cv2.resize(r, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC); w = weich(mk.astype(np.float32) / 255, 4)[:, :, None]; im[:, :, :3] = im[:, :, :3] * (1 - w) + r.astype(np.float32) / 255 * w
        a = holen(im, c['U'], c['ti']); al = a[:, :, 3:] if a.shape[2] == 4 else None; a = a[:, :, :3]
        if grau: g = a @ np.array([.3, .59, .11]); a = np.repeat(g[:, :, None], 3, 2)
        if hell: g = np.median((a @ np.array([.3, .59, .11]))[c['mk']]); a = a * hell / max(g, .02)
        a = np.clip(a * gain, 0, 1); n = nmap(normal, c, k) if normal else np.dstack([np.zeros(c['ti'].shape + (2,)), np.ones(c['ti'].shape)]).astype(np.float32)
        if aus_bild: g = weich(fuellen(a, c['mk']) @ np.array([.3, .59, .11], np.float32), 1.0); q = hoehe_zu_normal(g.astype(np.float32), aus_bild); n = n + [0, 0, 0] + np.dstack([q[:, :, :2], np.zeros(g.shape)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        return (np.dstack([a, al]) if alpha and al is not None else a), n
    return t
def istsocke(c): # Bauteile, die weit über den Schuh reichen, sind Strümpfe
    m = c['m']; tz = m['tz']; k = [q for q in np.unique(tz) if m['pos'][m['tri'][tz == q]][:, :, 1].max() > -6.5]; return np.isin(tz[np.maximum(c['ti'], 0)], k)
def socke(t): # Strumpf im Schuhbild: Normalen dort glätten
    def g(c): a, n = t(c); m = istsocke(c); n[m] = [0, 0, 1]; return a, n
    return g
def eben(ton=.86, normal=None, k=1.0, zusatz=None): # glatter, einfärbbarer Stoff; Struktur kommt aus Normalen und Shader
    def t(c):
        a = np.full(c['ti'].shape + (3,), ton, np.float32); n = nmap(normal, c, k) if normal else np.dstack([np.zeros(c['ti'].shape + (2,)), np.ones(c['ti'].shape)]).astype(np.float32)
        if zusatz: a, n = zusatz(c, a, n)
        return a, n
    return t
def bildinseln(c): # Bildinsel je Bildpunkt (zusammenhängende Teile der Abwicklung)
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; tu = c['m']['tu']; n = len(c['m']['uv']); a = np.concatenate([tu[:, [0, 1]], tu[:, [1, 2]]]); _, l = cc(sp.coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), shape=(n, n)), False); return np.where(c['mk'], l[tu[:, 0]][np.maximum(c['ti'], 0)], -1)
def hemdteile(t): # weißes Hemd unter der Jacke nach Bildinseln erkennen, eingebackene Schatten glätten, Krawatte in Originalfarbe lassen
    def g(c):
        a, n = t(c); I = bildinseln(c); L = a @ L3; zo = np.ones(L.shape, np.float32); og = np.zeros(L.shape, np.float32)
        for i in range(I.max() + 1):
            q = I == i
            if q.sum() < 30 or np.median(L[q]) < .45: continue
            kr = q & (weich(((a[:, :, 2] - a[:, :, 0] > .05) & q).astype(np.float32), 5) > .12) & (np.abs(c['P'][:, :, 0]) < .45); hemd = q & ~kr; m = np.median(L[hemd]); v = m * .8 + np.clip(L, m * .72, 1) * .2; a[hemd] = np.clip(np.full(3, 1.) * v[hemd][:, None], 0, 1); zo[hemd] = 0; og[kr] = 1
        c['zo'] = zo; c['or'] = og; return a, n
    return g
