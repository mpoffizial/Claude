# Ärmelfalten: eigene Stoffsimulation (XPBD auf einem Gitter) eines Schlauchs um einen Arm, der sich beugt.
# Ergebnis je Stoffart: AUS/t/falten_<art>.webp, 512² – x = entlang des Arms (0 Schulter … ½ Ellbogen … 1 Handgelenk), y = Winkel um den Arm
#   R = dh/dx (mm/mm · .4 + .5), G = dh/dWinkel (mm je 360 mm Umfang · .4 + .5), B = Höhe über der mittleren Hülle (mm · 1/40 + .4)
# Aufruf: aermel.py <leder|baumwolle|strick|glatt> [bild]
import sys, os, time, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, zoom
ART = sys.argv[1]; AUS = os.environ.get('AUS', '/tmp/claude-0/s/957379539502/scratchpad/leute/aus/')
P = dict(leder=dict(lang=1.10, weit=1.30, bieg=2e-7, bieg2=6e-7, scher=4e-7, damp=.9, dick=.0024, nu=104, nv=224, saum=.94, last=.35),
         baumwolle=dict(lang=1.17, weit=1.36, bieg=9e-6, bieg2=4e-5, scher=6e-6, damp=.965, dick=.0015, nu=128, nv=280, saum=.93, last=1.),
         strick=dict(lang=1.14, weit=1.40, bieg=2.2e-6, bieg2=9e-6, scher=5e-6, damp=.94, dick=.0030, nu=112, nv=240, saum=.90, last=1.),
         glatt=dict(lang=1.12, weit=1.32, bieg=3e-6, bieg2=1.2e-5, scher=1e-6, damp=.96, dick=.0014, nu=128, nv=280, saum=.95, last=.8))[ART]
O, U = .30, .27; BEUG = np.radians(76); nu, nv = P['nu'], P['nv']; rng = np.random.default_rng(5)
RT, RR = np.array([0, .3, .8, 1., 1.2, 1.55, 1.85, 2.0]), np.array([.050, .049, .042, .040, .043, .037, .0285, .0262])
rad = lambda t: np.interp(t, RT, RR)
z0, z1 = 0., O + U; V = np.linspace(0, 1, nv); zz = z0 + (z1 - z0) * V; tt = np.where(zz < O, zz / O, 1 + (zz - O) / U); a = 2 * np.pi * np.arange(nu) / nu
RS = np.maximum(rad(tt) * (P['weit'] - (P['weit'] - 1.13) * np.clip((V - .6) / .4, 0, 1) ** 1.5), rad(tt) + .0035)
X = np.stack([RS[:, None] * np.cos(a), RS[:, None] * np.sin(a), np.repeat(zz[:, None], nu, 1)], 2)
# Ruhelängen: Umfang wie gebaut, Länge mit Zugabe; leichte Unregelmäßigkeit gegen spiegelgleiche Falten
nz = lambda s, k: gaussian_filter(rng.standard_normal((nv, nu)), s, mode=('nearest', 'wrap')) * k
st = nz(9, 1); st /= st.std(); X[..., :2] *= (1 + st * .012)[..., None]; N0 = X.copy()
du = 2 * np.pi * RS / nu; dv = (z1 - z0) / (nv - 1) * P['lang'] * (1 + .05 * nz(14, 14)); Lu = np.repeat(du[:, None], nu, 1); Lv = np.minimum(dv[:-1], dv[1:]); Ld = np.sqrt(Lu[:-1] ** 2 + Lv ** 2)
def drehung(w): c, s = np.cos(w), np.sin(w); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
E0 = np.array([0, 0, O])
def armfrei(Q, w): # Abstand zum Arm (zwei Kegelstümpfe, weich verbunden) und Richtung
    R = drehung(w); d1 = np.array([0, 0, 1.]); d2 = R @ d1; best = None
    for o, d, l, f in ((np.zeros(3), d1, O, lambda q: q), (E0, d2, U, lambda q: 1 + q)):
        q = Q - o; s = np.clip(q @ d / l, 0, 1); c = o + s[..., None] * l * d; v = Q - c; n = np.linalg.norm(v, axis=-1) + 1e-9; e = n - rad(f(s)); best = (e, v / n[..., None], c) if best is None else tuple(np.where((e < best[0])[..., None] if x.ndim > e.ndim else e < best[0], x, y) for x, y in zip((e, v / n[..., None], c), best))
    return best
def lage(Y, w): # Punkt des geraden Arms mitbewegen (weiche Gewichte wie im Spiel)
    t = np.clip((Y[..., 2] - O + .045) / .09, 0, 1); t = (t * t * (3 - 2 * t))[..., None]; R = drehung(w); return Y * (1 - t) + ((Y - E0) @ R.T + E0) * t
# Bindungen in Farben, damit alle gleichzeitig gelöst werden können
idx = np.arange(nu * nv).reshape(nv, nu); C = []
def bind(A, B, L, al): C.append((A.ravel(), B.ravel(), L.ravel(), al))
for c in (0, 1): bind(idx[:, c::2], np.roll(idx, -1, 1)[:, c::2], Lu[:, c::2], 1e-9)
for c in (0, 1): bind(idx[:-1][c::2], idx[1:][c::2], Lv[c::2], 1e-9)
for c in (0, 1): bind(idx[:-1][c::2], np.roll(idx, -1, 1)[1:][c::2], Ld[c::2], P['scher']); bind(np.roll(idx, -1, 1)[:-1][c::2], idx[1:][c::2], Ld[c::2], P['scher'])
L2v = Lv[:-1] + Lv[1:]; L2u = 2 * Lu * np.cos(np.pi / nu)
for c in range(4): r = [i for i in range(nv - 2) if i % 4 == c]; bind(idx[r], idx[[i + 2 for i in r]], L2v[r], P['bieg'])
for c in range(4): r = [i for i in range(nu) if i % 4 == c]; bind(idx[:, r], np.roll(idx, -2, 1)[:, r], L2u[:, r], P['bieg'] * .5)
L4 = Lv[:-3] + Lv[1:-2] + Lv[2:-1] + Lv[3:]
for c in range(8): r = [i for i in range(nv - 4) if i % 8 == c]; bind(idx[r], idx[[i + 4 for i in r]], L4[r], P['bieg2'])
def gedreht(Y, k): q = np.radians(38) * k * np.clip((Y[:, 2] - O) / U, 0, 1); c, s_ = np.cos(q), np.sin(q); return np.stack([Y[:, 0] * c - Y[:, 1] * s_, Y[:, 0] * s_ + Y[:, 1] * c, Y[:, 2]], 1)
fest = np.zeros((nv, nu), bool); fest[:2] = True; fest[V > P['saum']] = True; f = fest.ravel(); w0 = np.where(f, 0., 1.); x = X.reshape(-1, 3).copy(); N0 = N0.reshape(-1, 3); v = np.zeros_like(x); SUB = 14; FR = 96; dt = 1 / 60 / SUB; g = np.array([-6.7, 2.4, 6.7]) * P['last']; t0 = time.time(); w = 0.; dm = P['damp'] ** (1 / SUB); R2 = 1.25 * float(np.median(dv)); paare = None
nachb = lambda p: (lambda d: (np.minimum(np.abs(p[:, 0] % nu - p[:, 1] % nu), nu - np.abs(p[:, 0] % nu - p[:, 1] % nu)) > 3) | (d > 3))(np.abs(p[:, 0] // nu - p[:, 1] // nu))
for fr in range(FR):
    q = min(1, max(0, (fr - 4) / 60)); wz = BEUG * q * q * (3 - 2 * q)
    # Selbstberührung: nahe Punkte, die auf dem Stoff weit auseinander liegen
    p = cKDTree(x).query_pairs(R2 * 1.5, output_type='ndarray'); p = p[nachb(p)] if len(p) else p; paare = p; zahl = np.maximum(1, np.bincount(p.ravel(), minlength=nu * nv)).astype(float) if len(p) else None
    for s in range(SUB):
        w_ = w + (wz - w) * (s + 1) / SUB; al = x.copy(); v += g * dt * w0[:, None]; x = x + v * dt; x[f] = lage(gedreht(N0[f], w_ / BEUG), w_)
        for A, B, L, c in C:
            d = x[A] - x[B]; l = np.sqrt((d * d).sum(1)) + 1e-12; wa, wb = w0[A], w0[B]; k = c / dt / dt; m = np.minimum(l - L, 0) if False else l - L; la = m / (wa + wb + k + 1e-9) / l; d *= la[:, None]; x[A] -= d * wa[:, None]; x[B] += d * wb[:, None]
        if len(paare):
            A, B = paare[:, 0], paare[:, 1]; d = x[A] - x[B]; l = np.sqrt((d * d).sum(1)) + 1e-12; m = np.minimum(l - R2, 0) * .5 / l / 2; d *= m[:, None]; y = np.stack([np.bincount(np.concatenate([A, B]), np.concatenate([-d[:, c_], d[:, c_]]), nu * nv) for c_ in range(3)], 1); x += y * (w0 / zahl)[:, None] * 1.5
        e, n, _ = armfrei(x, w_); tief = np.maximum(P['dick'] - e, 0) * w0; x += n * tief[:, None]; v = (x - al) / dt; b = tief > 0; vn = (v[b] * n[b]).sum(1, keepdims=True) * n[b]; v[b] = vn + (v[b] - vn) * .55; v *= dm; sp = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, 1.8 / (sp + 1e-9))
    w = wz
print(ART, 'Simulation', round(time.time() - t0, 1), 's, Berührpaare', len(paare), 'Restbewegung', np.linalg.norm(v, axis=1).max().round(3))
# zurück in den gestreckten Arm: Umkehrung der weichen Mitbewegung (Newton über Festpunkt)
R_ = drehung(w); Y = np.where(((x - E0) @ R_)[:, 2:] > 0, (x - E0) @ R_ + E0, x); cb = x[:, 2] < O; tw = np.clip((N0[:, 2] - O + .045) / .09, 0, 1); tw = tw * tw * (3 - 2 * tw)
for i in range(80):
    Mx = (1 - tw)[:, None, None] * np.eye(3) + tw[:, None, None] * R_; b_ = x - tw[:, None] * (E0 - R_ @ E0); Y = np.linalg.solve(Mx, b_[..., None])[..., 0]; tn = np.clip((Y[:, 2] - O + .045) / .09, 0, 1); tw += (tn * tn * (3 - 2 * tn) - tw) * .25
rest = np.linalg.norm(lage(Y, w) - x, axis=1); print('Rest', np.percentile(rest, [50, 95, 99]).round(4)); ok = rest < .002; ph = np.arctan2(Y[:, 1], Y[:, 0]) / 2 / np.pi % 1; r = np.hypot(Y[:, 0], Y[:, 1]); t = (Y[:, 2] - z0) / (z1 - z0); print('Umkehrung gut', ok.mean().round(3))
# Höhenbild: äußerste Lage je Bildpunkt; Dreiecke rastern
G = 512; H = np.full((G, G), -1.); q1 = idx[:-1]; a0, b0, c0, d0 = q1.ravel(), np.roll(idx, -1, 1)[:-1].ravel(), np.roll(idx, -1, 1)[1:].ravel(), idx[1:].ravel(); su = 7
for i in range(su + 1):
    for j in range(su + 1):
        k, l = i / su, j / su; W = ((1 - k) * (1 - l), k * (1 - l), k * l, (1 - k) * l); pp = [ph[q] - np.round(ph[q] - ph[a0]) for q in (a0, b0, c0, d0)]; PH = sum(w_ * q for w_, q in zip(W, pp)); T = sum(w_ * t[q] for w_, q in zip(W, (a0, b0, c0, d0))); R = sum(w_ * r[q] for w_, q in zip(W, (a0, b0, c0, d0))); gx, gy = np.clip((T * G).astype(int), 0, G - 1), np.floor(PH * G).astype(int) % G; np.maximum.at(H, (gy, gx), R)
leer = H < 0
if leer.any():
    from scipy.ndimage import distance_transform_edt
    ix = distance_transform_edt(leer, return_distances=False, return_indices=True); H = H[tuple(ix)]
H = gaussian_filter(H, 1.6, mode=('wrap', 'nearest')) * 1000
# gestauchte Beuge beruhigen: dort liegt der Stoff mehrfach übereinander
yy, xx = np.mgrid[0:G, 0:G] / G; yy = np.minimum(yy, 1 - yy); ruhig = np.exp(-(((xx - .526) / .05) ** 2 + (yy / .13) ** 2) ** 2); H = H * (1 - ruhig) + gaussian_filter(H, (7, 5), mode=('wrap', 'nearest')) * ruhig
huelle = gaussian_filter(H.mean(0), 26, mode='nearest'); B = gaussian_filter(H, (70, 40), mode=('wrap', 'nearest')); h = H - B; lf = gaussian_filter(h, (46, 30), mode=('wrap', 'nearest')); h = h - lf * .62; um = np.full(G, 360. / G); lx = (z1 - z0) * 1000 / G # mm je Bildpunkt
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / lx; dx[:, 0] = dx[:, -1] = 0; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / um[None]
print('Höhe', h.min().round(1), h.max().round(1), 'Streuung', h.std().round(2), 'Neigung 99 %', np.percentile(np.abs(dx), 99).round(2), np.percentile(np.abs(dy), 99).round(2), 'Hülle', huelle[::64].round(0)); np.savez(AUS + f'falten_{ART}.npz', h=h, huelle=huelle, H=H, x=x, nu=nu, nv=nv)
from PIL import Image
im = np.stack([dx * .4 + .5, dy * .4 + .5, h / 40 + .4], 2); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(AUS + f't/falten_{ART}.webp', quality=92, method=6)
if len(sys.argv) > 2: # Vorschau: gebeugter Ärmel mit einfacher Beleuchtung
    Fc = np.concatenate([np.stack([a0, b0, c0], 1), np.stack([a0, c0, d0], 1)]); n = np.zeros_like(x); fn = np.cross(x[Fc[:, 1]] - x[Fc[:, 0]], x[Fc[:, 2]] - x[Fc[:, 0]]); [np.add.at(n, Fc[:, k], fn) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True); W, Hh = 560, 560; bild = []
    for blick in ((.2, -1, .15), (.2, 1, .15), (-1, .1, .5)):
        z = -np.array(blick) / np.linalg.norm(blick); xa = np.cross(z, [1., 0, 0]); xa /= np.linalg.norm(xa); ya = np.cross(xa, z); m = np.array([.09, 0, .27]); p = np.stack([(x - m) @ xa, (x - m) @ ya, (x - m) @ z], 1); zb = np.full((Hh, W), 1e9); im = np.zeros((Hh, W)); L = np.array([.5, -.45, .3]) * np.sign([1, 1, 1]); L = xa * -.45 + ya * .75 - z * .5; L /= np.linalg.norm(L); sk = 1250
        for i in range(13):
            for j in range(13 - i):
                k, l = i / 12, j / 12; q = p[Fc[:, 0]] * (1 - k - l) + p[Fc[:, 1]] * k + p[Fc[:, 2]] * l; nn = n[Fc[:, 0]] * (1 - k - l) + n[Fc[:, 1]] * k + n[Fc[:, 2]] * l; nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn *= -np.sign((nn @ z))[:, None]; s = np.clip(nn @ L, 0, 1) * .75 + .22 + .35 * np.clip(nn @ ((L - z) / np.linalg.norm(L - z)), 0, 1) ** 24; u_, v_ = (q[:, 0] * sk + W / 2).astype(int), (Hh / 2 - q[:, 1] * sk).astype(int); g_ = (u_ >= 0) & (u_ < W) & (v_ >= 0) & (v_ < Hh); o = np.argsort(-q[g_, 2]); u_, v_, d_, s_ = u_[g_][o], v_[g_][o], q[g_, 2][o], s[g_][o]; neu = d_ < zb[v_, u_]; np.minimum.at(zb, (v_, u_), d_); g2 = d_ <= zb[v_, u_] + 1e-9; im[v_[g2], u_[g2]] = s_[g2]
        bild.append(im)
    Image.fromarray((np.clip(np.concatenate(bild, 1), 0, 1) * 255).astype(np.uint8)).save(sys.argv[2] + f'_{ART}.png')
