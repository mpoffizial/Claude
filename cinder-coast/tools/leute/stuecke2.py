# Eigene Stücke: aus den Grundschnitten abgeleitet oder frei als Gitter modelliert (Kapuze, Kragen, Kappen, Helm, Brillen, Westen, Schuhe)
from stuecke1 import *
from PIL import Image, ImageDraw, ImageFont
import glob
# ---- Gitter und Hilfen ----
def gitter(Q, zu=False, aussen=None, kappe=False): # Q (a, b, 3) → Netz mit längentreuer Abwicklung; zu: in a geschlossen
    a, b = Q.shape[:2]; A = a + 1 if zu else a; R = np.concatenate([Q, Q[:1]], 0) if zu else Q; la = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]; lb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2).mean(0))]; uv = np.stack(np.meshgrid(la, lb, indexing='ij'), 2).reshape(-1, 2); T, U = [], []
    for i in range(A - 1):
        for j in range(b - 1): p = lambda x, y: (x % a) * b + y; u = lambda x, y: x * b + y; T += [(p(i, j), p(i + 1, j), p(i + 1, j + 1)), (p(i, j), p(i + 1, j + 1), p(i, j + 1))]; U += [(u(i, j), u(i + 1, j), u(i + 1, j + 1)), (u(i, j), u(i + 1, j + 1), u(i, j + 1))]
    P, T, U = Q.reshape(-1, 3), np.array(T), np.array(U); ok = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-7; T, U = T[ok], U[ok]
    if aussen is not None: n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = P[T].mean(1); s = (n * (c - aussen)).sum() if np.ndim(aussen[0]) == 0 else (n * aussen).sum(); T, U = (T[:, ::-1], U[:, ::-1]) if s < 0 else (T, U)
    return dict(pos=P.copy(), uv=uv, tri=T, tu=U)
def gewichtet(g, f, fest=None): # Knochengewichte: fest an einem Knochen oder von der Haut darunter
    n = len(g['pos']); W = np.zeros((n, len(KN)))
    if fest: W[:, KI[fest]] = 1
    else: r, w, _ = binden(g['pos'], f); W = (koerperdaten()['W'][r] * w[:, :, None]).sum(1)
    return dict(g, ex={'W': W}, sex=f, tz=np.zeros(len(g['tri']), int))
def dazu(m, *gs): # Teile anfügen, jedes mit eigener Nummer
    m = dict(m); m['tz'] = np.zeros(len(m['tri']), int)
    for k, g in enumerate(gs): n, u = len(m['pos']), len(m['uv']); m = dict(m, pos=np.concatenate([m['pos'], g['pos']]), uv=np.concatenate([m['uv'], g['uv'] + [m['uv'][:, 0].max() + 2, 0]]), tri=np.concatenate([m['tri'], g['tri'] + n]), tu=np.concatenate([m['tu'], g['tu'] + u]), ex={'W': np.concatenate([m['ex']['W'], g['ex']['W']])}, tz=np.concatenate([m['tz'], np.full(len(g['tri']), k + 1)]))
    m.pop('innen', None); return m
def schleifen(m): # offene Ränder als geordnete Punktlisten
    t = m['tri']; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); s = np.sort(e, 1); _, inv, c = np.unique(s, axis=0, return_inverse=True, return_counts=True); e = e[c[inv.ravel()] == 1]; nx = {}; [nx.setdefault(a, []).append(b) for a, b in e]; out = []
    while nx:
        a = next(iter(nx)); L = [a]
        while L[-1] in nx: q = nx[L[-1]]; b = q.pop(); (nx.pop(L[-1]) if not q else 0); L.append(b)
        out.append(L[:-1])
    return out
def halsrand(m, n=64): # Halsausschnitt als geschlossene Kurve, gleichmäßig nach Winkel (0 = vorn, Hälfte = hinten)
    P = m['pos']; L = [l for l in schleifen(m) if len(l) > 8 and np.abs(P[l][:, 0].mean()) < .4]; l = max(L, key=lambda l: P[l][:, 1].mean()); q = P[l]; c = q.mean(0); a = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]); o = np.argsort(a); a, q = a[o], q[o]; w = np.arange(n) / n * 2 * np.pi - np.pi; r = np.stack([np.interp(w, np.r_[a - 2 * np.pi, a, a + 2 * np.pi], np.tile(q[:, k], 3)) for k in range(3)], 1)
    for _ in range(3): r = r * .5 + (np.roll(r, 1, 0) + np.roll(r, -1, 0)) * .25
    return w, r, c
def kurve(S, n): # Catmull-Rom durch Stützpunkte S (m, …) → n Punkte
    m = len(S); t = np.linspace(0, m - 1, n); i = np.minimum(np.floor(t).astype(int), m - 2); u = (t - i).reshape((-1,) + (1,) * (S.ndim - 1)); P = lambda k: S[np.clip(i + k, 0, m - 1)]; a, b, c, d = P(-1), P(0), P(1), P(2); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - 3 * c + d - a) * u ** 3)
def rohr(K, r, n=8, zu=False): # Schlauch entlang einer Kurve
    D = np.roll(K, -1, 0) - np.roll(K, 1, 0) if zu else np.gradient(K, axis=0); D = nrm(D); h = np.array([0, 1., 0]) if abs(D[:, 1]).mean() < .8 else np.array([0, 0, 1.]); A = nrm(np.cross(D, h)); B = np.cross(D, A); w = np.arange(n) / n * 2 * np.pi; r = np.broadcast_to(np.asarray(r, float), (len(K),)) if np.ndim(r) < 2 else r; Q = K[:, None] + (A[:, None] * np.cos(w)[None, :, None] + B[:, None] * np.sin(w)[None, :, None]) * r[:, None, None]; g = gitter(np.swapaxes(Q, 0, 1), True) if not zu else gitter(np.concatenate([np.swapaxes(Q, 0, 1), np.swapaxes(Q, 0, 1)[:, :1]], 1), True); n0 = np.cross(g['pos'][g['tri'][:, 1]] - g['pos'][g['tri'][:, 0]], g['pos'][g['tri'][:, 2]] - g['pos'][g['tri'][:, 0]]); c = g['pos'][g['tri']].mean(1); q = K[np.argmin(((c[:, None] - K[None]) ** 2).sum(2), 1)]
    if (n0 * (c - q)).sum() < 0: g['tri'], g['tu'] = g['tri'][:, ::-1], g['tu'][:, ::-1]
    return g
def malen(f, normal=None, k=1., ton=.86): # f(c, P, N, a) → Höhe in dm; malt über den Raumort jedes Bildpunkts, schreibt Zone nach c['zo'] und Ton nach a
    def t(c):
        a = np.full(c['ti'].shape + (3,), ton, np.float32); n = nmap(normal, c, k) if normal else np.dstack([np.zeros(c['ti'].shape + (2,)), np.ones(c['ti'].shape)]).astype(np.float32); c['zo'] = np.ones(c['ti'].shape, np.float32); c['teil'] = c['m']['tz'][np.maximum(c['ti'], 0)] if 'tz' in c['m'] else np.zeros(c['ti'].shape, int); h = np.broadcast_to(np.asarray(f(c, c['P'], c['N'], a), np.float32), c['ti'].shape).astype(np.float32); h = fuellen(h, c['mk']); q = hoehe_zu_normal(h, c['sc'] * h.shape[0]); n = n + np.dstack([q[:, :, :2] / np.maximum(q[:, :, 2:], .2), np.zeros(h.shape)]); return a, n / np.linalg.norm(n, axis=2, keepdims=True)
    return t
ZO = lambda c, a: c['zo']
def linie(d, b, tief=.012): return -tief * np.exp(-(d / b) ** 2) # Naht als feine Rille
def rippe(u, n): return .5 + .5 * np.cos(u * n)
def wink(P, c=(0, 0)): return np.arctan2(P[:, :, 0] - c[0], P[:, :, 2] - c[1])
G = {f: gelenke(VB[f]) for f in (0, 1)}
def y_(f, n): return G[f][n][1]
def schrift(txt, h=180, fett=True): # Text als Graubild
    F = sorted(glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True)) or sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True)); F = [x for x in F if 'Sans' in x and 'Mono' not in x and 'Oblique' not in x and 'Italic' not in x] or F; ft = ImageFont.truetype(F[0], h) if F else ImageFont.load_default(h); b = ft.getbbox(txt); im = Image.new('L', (b[2] - b[0] + 40, b[3] - b[1] + 40)); ImageDraw.Draw(im).text((20 - b[0], 20 - b[1]), txt, 255, ft); return np.asarray(im).astype(np.float32) / 255
def druck(P, bild, mitte, breite, vorn=True): # Bild von vorn/hinten auf den Stoff werfen → Deckung 0…1
    h, w = bild.shape; x = (P[:, :, 0] - mitte[0]) / breite * (1 if vorn else -1) + .5; y = (mitte[1] - P[:, :, 1]) / (breite * h / w) + .5; m = cv2.remap(bild, (x * w).astype(np.float32), (y * h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); return m
def raus(m, d): # Stoff liegt überall mindestens d über der Haut
    f = m['sex']; r, w, off = binden(m['pos'], f); k = koerperdaten(); T = k['vp'][k['L0']]; T = T[(T < int(k['g0'])).all(1)]; N = normalen(k['VX'][f], T); n = nrm((N[r] * w[:, :, None]).sum(1)); q = (off * n).sum(1); nah = np.linalg.norm(off, axis=1) < .6; return dict(m, pos=m['pos'] + n * np.where(nah, np.maximum(d - q, 0), 0)[:, None])
# ---- Oberteile ----
def basis(d, it=5, f=1): m = garnitur('outfit_male_casualsuit02', 1, [1]); m = glatt(m, it, .5); return glatt(raus(dicke(m, d), d * .8 + .02), 1, .4)
def buendchen(c, P, f=1, unten=.55, arm=.5): # gerippte Bündchen: Maske und Rippenwert
    aw = armweg(f); q = P.reshape(-1, 3); w = aw(q).reshape(P.shape[:2]); ar = (np.abs(P[:, :, 0]) > 1.9) & (w > 1.0); hw = G[f]['wrist.L____head']; el = G[f]['lowerarm01.L____head']; d = hw - el; L = np.linalg.norm(d); X = np.stack([np.abs(P[:, :, 0]), P[:, :, 1], P[:, :, 2]], 2); s = ((X - el) @ (d / L)); ymin = c['ymin']; um = ar & (s > L - arm - .02); sa = (~ar) & (P[:, :, 1] < ymin + unten); ra = X - el - s[:, :, None] * (d / L); u = np.where(ar, np.arctan2(ra[:, :, 2], ra[:, :, 1]) * 26, wink(P) * 74); return um | sa, rippe(u, 1), s, L
def stoffpulli(c, P, N, a):
    c['ymin'] = P[:, :, 1][c['mk']].min(); m, r, s, L = buendchen(c, P); t = c['teil']; kr = t == 1; h = np.where(m, r * .022, 0) + np.where(kr, rippe(wink(P, (0, 0)), 60) * .02, 0); a[m] *= (.9 + .1 * r[m])[:, None]; return h
def bund(m, hoch=.28, aus=.05, n=72): # angesetzter Halsbund
    w, r, c = halsrand(m, n); o = nrm(np.stack([np.sin(w), 0 * w, np.cos(w)], 1)); S = np.stack([r + o * .05 - [0, .1, 0], r + o * (.05 + aus) + [0, hoch * .4, 0], r + o * .03 + [0, hoch, 0], r - o * .03 + [0, hoch * .95, 0], r - o * .05 - [0, .05, 0]]); Q = np.swapaxes(kurve(S, 9), 0, 1); return gewichtet(gitter(Q, True, c), m['sex'])
def kragen(m, hoch=.42, aus=.12, um=.55, offen=.35, n=72, spitz=.25): # umgelegter Kragen, vorn offen
    w, r, c = halsrand(m, n); o = nrm(np.stack([np.sin(w), 0 * w, np.cos(w)], 1)); v = ss(offen + .5, offen, np.abs(w))[:, None]; k = 1 - v * .0; ho = hoch * (1 - .35 * v[:, 0]); S = np.stack([r - o * .04 - [0, .08, 0], r + o * .0 + np.stack([0 * w, ho * .7, 0 * w], 1), r + o * .06 + np.stack([0 * w, ho, 0 * w], 1), r + o * (aus + .06) + np.stack([0 * w, ho * .7, 0 * w], 1), r + o * (aus + .22 + spitz * v) + np.stack([0 * w, ho - um * (1 + .35 * v[:, 0]), 0 * w], 1)]); Q = np.swapaxes(kurve(S, 12), 0, 1); i = np.where(np.abs(w) > offen)[0]; i = np.r_[i[w[i] > 0], i[w[i] < 0]]; return gewichtet(gitter(Q[i], False, c), m['sex'])
def kapuze(m, n=72): # Kapuze liegt als weicher Wulst im Nacken
    w, r, c = halsrand(m, n); o = nrm(np.stack([np.sin(w), 0 * w, np.cos(w)], 1)); h = ss(.7, 2.75, np.abs(w)) ** 1.35; H = h[:, None]; sz = Strahl(m['pos'], m['tri']); Y = lambda q: np.stack([0 * w, q, 0 * w], 1); L = .22 + 1.75 * h ** 1.5
    def auf(q, d): z = sz.weit(q + o * 3, -o, 5.); return q + o * (np.where(z < 4.9, 3 - z, .1)[:, None] + d)
    b1, b2 = r - Y(L * .55), r - Y(L); S = np.stack([r - o * .06 - Y(.12 + 0 * w), r - o * .02 + Y(.12 + .16 * h), r + o * (.08 + .1 * H) + Y(.2 + .3 * h), auf(r - Y(.04 + .0 * w), .1 + .46 * H) + Y(.02 + .2 * h), auf(b1, .07 + .56 * H), auf(b2, .04 + .3 * H), auf(b2 + Y(.12 * h), .015)]); Q = np.swapaxes(kurve(S, 22), 0, 1); q = (np.arange(n) / n)[:, None]
    for k in range(Q.shape[1]): # Falten
        t = k / (Q.shape[1] - 1); Q[:, k] += o * (np.sin(w * 5 + t * 6) * .03 + np.sin(w * 11 - t * 4) * .014)[:, None] * H * np.sin(np.pi * t)
    return gewichtet(gitter(Q, True, c - [0, .6, 0]), m['sex'])
def hoodie():
    m = basis(.1, 7); k = kapuze(m); w, r, c = halsrand(m); f = 1; ko = []
    for s in (1, -1): # Kordeln
        i = np.argmin(np.abs(w - s * .3)); p = r[i] + [0, -.02, .1]; sz = Strahl(m['pos'], m['tri']); K = np.stack([p + [s * .02 * j, -.17 * j, 0] for j in range(8)]); z = sz.weit(K + [0, 0, 3], np.tile([0, 0, -1.], (8, 1)), 5.); K[:, 2] = np.where(z < 4.9, K[:, 2] + 3 - z + .035, K[:, 2]); g = rohr(K, np.array([.028] * 7 + [.04])); ko.append(gewichtet(g, f))
    M = dazu(m, k, *ko); yt = y_(1, 'spine03____head')
    def f_(c, P, N, a):
        h = stoffpulli(c, P, N, a) * (c['teil'] == 0); t = c['teil']; x, y = np.abs(P[:, :, 0]), P[:, :, 1]; v = (P[:, :, 2] > 0) & (t == 0); y0 = c['ymin'] + .62; y1 = y0 + 1.25; rand = np.maximum(np.maximum(y0 - y, y - y1), x - (1.45 - .5 * ss(y0 + .35, y1, y))); h += np.where(v, .05 * ss(.03, -.03, rand) + linie(rand + .07, .012, .012), 0); c['zo'][t >= 2] = 0; a[t == 1] *= .97; return h
    fertig('hoodie', M, malen(f_, 'outfit_male_casualsuit02_normal.jpg', 1.0), (5600, 1500, 420, 130), zone=ZO)
def pulli(): m = basis(.055, 5); fertig('pulli', dazu(m, bund(m, .2, .05)), malen(stoffpulli, 'outfit_male_casualsuit02_normal.jpg', .9), (3600, 1000, 300, 100), zone=ZO)
def reissv(c, P, y0, y1, x0=0., schraeg=0., b=.035): # Reißverschluss vorn: Zähnchen und Band
    d = P[:, :, 0] - x0 - schraeg * (P[:, :, 1] - y0); v = (P[:, :, 2] > 0) & (P[:, :, 1] > y0) & (P[:, :, 1] < y1); z = v & (np.abs(d) < b); return v, d, z, np.where(z, .02 + .012 * np.sign(np.sin(P[:, :, 1] * 90)), 0) + np.where(v, linie(np.abs(d) - b * 2.6, .012), 0)
def sportjacke():
    m = basis(.085, 6); k = bund(m, .46, .06)
    def f_(c, P, N, a):
        c['ymin'] = P[:, :, 1][c['mk']].min(); b, r, s, L = buendchen(c, P, 1, .35, .3); t = c['teil']; h = np.where(b & (t == 0), r * .016, 0); v, d, z, hz = reissv(c, P, c['ymin'], 99); h += hz; ys = y_(1, 'spine02____head') + .75; pa = P[:, :, 1] - ys - np.abs(P[:, :, 0]) * .32; aw = armweg(1)(P.reshape(-1, 3)).reshape(P.shape[:2]); arm = np.abs(P[:, :, 0]) > 1.75; c['zo'] = np.where((pa > 0) & ~(arm & (aw > .2)), 0, 1).astype(np.float32); c['zo'][t == 1] = 0; h += linie(pa, .016) * (~arm); a[z] = .12; c['zo'][z] = .5
        for sg in (1, -1): q = (P[:, :, 1] - c['ymin'] - 1.0) - sg * (P[:, :, 0] - sg * 1.0) * 1.4; h += np.where((P[:, :, 2] > 0) & (np.abs(P[:, :, 0] - sg * .95) < .4) & (np.abs(P[:, :, 1] - c['ymin'] - .95) < .6), linie(q, .02, .03), 0)
        return h
    fertig('sportjacke', dazu(m, k), malen(f_, 'outfit_male_casualsuit02_normal.jpg', 1.3), (4200, 1100, 320, 110), zone=ZO)
def lederjacke():
    m = basis(.075, 5); k = kragen(m, .36, .1, .5, .28)
    def f_(c, P, N, a):
        P0 = P; c['ymin'] = P[:, :, 1][c['mk']].min(); t = c['teil']; y = P[:, :, 1] - c['ymin']; v, d, z, h = reissv(c, P, c['ymin'], 99, .12, .09); h = h * (t == 0); h += linie(y - .42, .014, .02) * (t == 0) * (np.abs(P[:, :, 0]) < 1.9); sch = y_(1, 'spine01____tail'); h += linie(P[:, :, 1] - sch - .1 - .1 * np.abs(P[:, :, 0]), .013, .016) * (np.abs(P[:, :, 0]) < 1.9); arm = np.abs(P[:, :, 0]) > 1.95; aw = armweg(1)(P.reshape(-1, 3)).reshape(P.shape[:2])
        h += np.where(arm, linie(aw - .04, .012, .018) + linie(aw - 1.92, .012, .014), 0); po = np.where(arm & (np.abs(aw - 1.0) < .22), .012 * rippe(aw * 95, 1), 0); h += po
        for sg in (1, -1): q = (y - 1.25) - sg * (P[:, :, 0] - sg * .95) * .8; w = (P[:, :, 2] > 0) & (np.abs(P[:, :, 0] - sg * .95) < .42) & ~arm; zz = w & (np.abs(q) < .03); h += np.where(w, linie(np.abs(q) - .07, .012, .015), 0) + np.where(zz, .015, 0); a[zz] = [.55, .55, .57]; c['zo'][zz] = .5
        z &= t == 0; a[z] = [.62, .62, .64]; c['zo'][z] = .5; r = np.random.default_rng(4); g = cv2.resize(r.random((128, 128)).astype(np.float32), h.shape[::-1], interpolation=cv2.INTER_CUBIC); g2 = cv2.resize(r.random((40, 40)).astype(np.float32), h.shape[::-1], interpolation=cv2.INTER_CUBIC); a *= (.86 + .2 * g2 + .06 * g)[:, :, None]; return h + g * .006
    fertig('lederjacke', dazu(m, k), malen(f_, 'outfit_male_casualsuit02_normal.jpg', 1.5), (4600, 1200, 340, 120), zone=ZO)
def blattmuster(P, N, f=1.): # großes Blätter- und Blütenmuster für Sommerhemden
    w = np.where(np.abs(P[:, :, 0]) > 2.0, P[:, :, 1] * .7 + np.abs(P[:, :, 0]), np.arctan2(P[:, :, 0], P[:, :, 2]) * 1.6); u, v = w * .82 * f, P[:, :, 1] * .82 * f + np.where(P[:, :, 2] > 0, 0, 5.3); r = np.random.default_rng(11); Z = r.random((32, 32, 6)); d = np.zeros(u.shape, np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            iu, iv = np.floor(u).astype(int) + dx, np.floor(v).astype(int) + dy; z = Z[iv % 32, iu % 32]; x, y = u - iu - .5 - (z[:, :, 0] - .5) * .5, v - iv - .5 - (z[:, :, 1] - .5) * .5
            for q in range(3): t = z[:, :, 2] * 6.28 + q * 2.1 + z[:, :, 3]; lx, ly = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t); L = .62 + .2 * z[:, :, 4]; s = np.clip(lx / L, 0, 1); b = .17 * np.sin(np.pi * s ** .75) * (1 - .3 * s); fi = np.abs(((lx * 9 - np.abs(ly) * 7) % 1) - .5) < .36; m = (lx > 0) & (lx < L) & (np.abs(ly) < b * np.where(fi, 1, .62)) & (np.abs(ly) > .008); d = np.maximum(d, m * 1.)
    return cv2.GaussianBlur(d.astype(np.float32), (0, 0), .7)
def hemd_kurz():
    m = kurzarm(garnitur('outfit_male_casualsuit03', 1, [0]), .62)
    def f_(c, P, N, a):
        aw = armweg(1)(P.reshape(-1, 3)).reshape(P.shape[:2]); arm = np.abs(P[:, :, 0]) > 1.8; c['zo'] = 1 - blattmuster(P, N, 1.45) * .85; h = np.where(arm, linie(aw - .5, .016, .014), 0); v = P[:, :, 2] > 0; h += np.where(v & ~arm, linie(P[:, :, 0] + .13, .012, .012), 0); y0 = y_(1, 'spine02____head') + .35; h += np.where(v, linie(np.maximum(np.abs(P[:, :, 0] - .82) - .42, np.abs(P[:, :, 1] - y0) - .48), .014, .012), 0); return h
    fertig('hemd_kurz', m, malen(f_, 'outfit_male_casualsuit03_normal.jpg', 1.), (3600, 1000, 300, 100), zone=ZO)
def seite(y, zu=.13): # halbe Rumpfbreite über der Höhe, ohne Arme
    X = VB[1][:NB]; w = WB[:NB][:, [KI[k] for k in ('armL', 'armR', 'armTwL', 'armTwR', 'foreL', 'foreR')]].sum(1) < .25; X = X[w & (X[:, 1] > y_(1, 'upperleg01.L____head') - .5)]; yy = np.linspace(X[:, 1].min(), y_(1, 'upperarm01.L____head') + .2, 40); b = np.array([np.abs(X[np.abs(X[:, 1] - q) < .2, 0]).max() for q in yy]); return np.interp(y, yy, b) + zu
def weste(id, d, arm, unten, hals): # ärmellose Grundform aus dem T-Shirt
    m = glatt(garnitur('outfit_male_casualsuit06', 1, [0]), 8, .5); sh = G[1]['upperarm01.L____head']; m = ab(m, lambda p: np.maximum(np.hypot((p[:, 1] - sh[1] + .32) / 1.02, (p[:, 2] - sh[2]) / .92) - 1, (sh[0] + arm - np.abs(p[:, 0])) / .5)); m = ab(m, lambda p: np.where(p[:, 1] < sh[1] - .6, seite(p[:, 1]) - np.abs(p[:, 0]), 1.)); m = ab(m, lambda p: p[:, 1] - unten); m = ab(m, hals) if hals else m; return raus(dicke(m, d), d * .9 + .03)
def warnweste():
    m = weste('warnweste', .1, -.12, y_(1, 'upperleg01.L____head') - .1, None)
    def f_(c, P, N, a):
        y = P[:, :, 1]; y1 = y_(1, 'spine04____head') + .35; h = 0 * y; z = np.zeros(y.shape, bool)
        for q in (y1, y1 + 1.35): z |= np.abs(y - q) < .25
        xs = np.abs(np.abs(P[:, :, 0]) - 1.05) < .25; z |= xs & (y > y1 + 1.35); c['zo'] = np.where(z, 0, 1).astype(np.float32); a[z] = .9; g = rippe(P[:, :, 0] * 50, 1) * rippe(y * 50, 1); h = np.where(z, .02 + .006 * g, .004 * g); v, d, zz, hz = reissv(c, P, 0, 99); a[zz] = .2; c['zo'][zz] = .5; return h + hz
    fertig('warnweste', m, malen(f_), (2600, 800, 240, 80), zone=ZO)
def kasten(p, g, sz, f, tief=.16, r=.05, n=(9, 9)): # Tasche: abgerundeter Quader, vorn auf den Stoff gesetzt; g = (halbe Breite, halbe Höhe)
    u, v = np.meshgrid(np.linspace(-1.25, 1.25, 15), np.linspace(-1.25, 1.25, 15), indexing='ij'); x, y = np.clip(u, -1, 1) * g[0], np.clip(v, -1, 1) * g[1]; m = np.maximum(np.abs(u), np.abs(v)); h = np.where(m <= 1, tief - .03 * m ** 4, np.maximum(tief - (m - 1) / .25 * (tief + .06) - .03, -.06)); x, y = x * np.where(m > 1, 1.03, .97 + .03 * m), y * np.where(m > 1, 1.03, .97 + .03 * m); vo = np.sign(p[2]); q = np.stack([p[0] + x, p[1] + y, np.zeros_like(x)], 2).reshape(-1, 3); z = sz.weit(q + [0, 0, 4 * vo], np.tile([0, 0, -vo * 1.], (len(q), 1)), 6.); zz = np.where(z < 5.9, 4 - z, 0); zz = np.maximum(zz, np.median(zz) - .12); Q = q.copy(); Q[:, 2] = vo * (zz + h.ravel()); return gewichtet(gitter(Q.reshape(15, 15, 3), False, np.array([p[0], p[1], 0.])), f)
def schutzweste():
    yb = y_(1, 'spine04____head') - .1; yh = y_(1, 'neck01____head'); m = weste('schutzweste', .17, -.3, yb, lambda p: yh - .35 - p[:, 1] + .55 * np.clip(np.abs(p[:, 0]) - .5, 0, 1) - np.where(p[:, 2] < 0, -.3, 0)); sz = Strahl(m['pos'], m['tri']); T = [kasten((x, yb + .5, 1), (.24, .36), sz, 1) for x in (-.98, -.4, .4)] + [kasten((1.0, yb + .48, 1), (.2, .32), sz, 1, .2), kasten((.92, yb + 1.75, 1), (.17, .3), sz, 1, .19)]; an = rohr(np.array([[1.03, yb + 2.0, 1.45], [1.05, yb + 2.35, 1.4], [1.06, yb + 2.7, 1.33]]), .025, 6); z0 = T[-1]['pos'][:, 2].max(); an['pos'][:, 2] += z0 - 1.45 - .06; M = dazu(m, *T, gewichtet(an, 1)); tx = schrift('INSELPOLIZEI')
    def f_(c, P, N, a):
        t = c['teil']; y = P[:, :, 1]; x = P[:, :, 0]; vo = P[:, :, 2] > 0; k = t == 0; h = np.where(k & (np.abs((y - yb) % .5 - .25) < .07), .012, 0) * (np.abs(x) < 1.35); h = h * np.where(vo, (y < yb + 1.5), (y < yb + .9)); d = np.where(vo, druck(P, tx, (-.5, yb + 1.8), .95, True), druck(P, tx, (0, yb + 1.95), 1.95, False)) * k; c['zo'] = (1 - d).astype(np.float32); h = np.where(np.abs(d) > .02, 0, h); g = rippe(x * 40, 1) * rippe(y * 40, 1); ta = t > 0; h += .004 * g; q = T; h += np.where(ta & (t < 5), linie(y - (yb + .62), .012, .02), 0); a *= .92; a[t == 5] = .3; a[t == 6] = .1; c['zo'][t >= 5] = .5; return h
    fertig('schutzweste', M, malen(f_, None, 1., .8), (5200, 1200, 320, 90), zone=ZO, uw=6., dichte=lambda p, i: 1.25 if len(p) > 900 else .7)
# ---- Hosen ----
def hose(d, it=6): return glatt(raus(dicke(glatt(garnitur('outfit_male_casualsuit02', 1, [0]), it, .5), d), d * .7 + .035), 1, .4)
def jogger():
    m = hose(.06, 10); yk = y_(1, 'foot.L____head')
    def f_(c, P, N, a): y = P[:, :, 1]; y0 = y[c['mk']].min(); b = y < y0 + .45; o = y > y[c['mk']].max() - .35; bx = np.interp(y, [yk, y_(1, 'lowerleg01.L____head'), y_(1, 'upperleg01.L____head')], [G[1]['foot.L____head'][0], G[1]['lowerleg01.L____head'][0], G[1]['upperleg01.L____head'][0]]); w = np.arctan2(P[:, :, 2] - .0, np.abs(P[:, :, 0]) - bx); u = np.where(o, wink(P) * 70, w * 24); h = np.where(b | o, .02 * rippe(u, 1), 0); s = (np.abs(w) < .16) & (np.abs(P[:, :, 0]) > bx) & ~b & ~o; c['zo'][s] = 0; h += linie(np.abs(np.abs(w) - .16) * .7, .012, .008) * (np.abs(P[:, :, 0]) > bx); return h
    fertig('jogger', m, malen(f_, 'outfit_male_casualsuit02_normal.jpg', .5), (2200, 800, 240, 80), zone=ZO)
def chino():
    m = hose(.03, 5)
    def f_(c, P, N, a): y = P[:, :, 1]; o = y > y[c['mk']].max() - .32; h = linie(y - (y[c['mk']].max() - .33), .013, .016); bx = np.interp(y, [y_(1, 'foot.L____head'), y_(1, 'upperleg01.L____head')], [G[1]['foot.L____head'][0], G[1]['upperleg01.L____head'][0]]); h += .012 * np.exp(-((np.abs(P[:, :, 0]) - bx) / .03) ** 2) * (np.abs(P[:, :, 2]) > .3) * ss(y_(1, 'upperleg01.L____head') + .2, y_(1, 'upperleg01.L____head') - 1, y); yt = y_(1, 'upperleg01.L____head') + .75; q = (y - yt) - (np.abs(P[:, :, 0]) - 1.2) * -1.3; h += np.where((P[:, :, 2] > 0) & (np.abs(np.abs(P[:, :, 0]) - 1.15) < .35) & (np.abs(y - yt) < .55), linie(q, .014, .02), 0); h += np.where((P[:, :, 2] < 0) & (np.abs(np.abs(P[:, :, 0]) - .75) < .42), linie(y - yt + .1, .014, .02), 0); return h
    fertig('chino', m, malen(f_, 'outfit_male_casualsuit02_normal.jpg', .55), (2000, 750, 240, 80), zone=ZO)
def shorts():
    yk = y_(1, 'lowerleg01.L____head'); m = ab(hose(.09, 8), lambda p: p[:, 1] - yk - .55)
    def f_(c, P, N, a): y = P[:, :, 1]; h = linie(y - (yk + .78), .014, .014) + linie(y - (y[c['mk']].max() - .33), .013, .016); yt = y_(1, 'upperleg01.L____head') + .7; q = (y - yt) - (np.abs(P[:, :, 0]) - 1.2) * -1.3; h += np.where((P[:, :, 2] > 0) & (np.abs(np.abs(P[:, :, 0]) - 1.15) < .35) & (np.abs(y - yt) < .55), linie(q, .014, .02), 0); return h
    fertig('shorts', m, malen(f_, 'outfit_male_casualsuit02_normal.jpg', .6), (1600, 600, 200, 70), zone=ZO)
# ---- Schuhe ----
def turn():
    m = garnitur('shoes_shoes02', 1); y0 = m['pos'][:, 1].min(); q0 = quelle('outfit_shoes02.jpg', None, aus_bild=1.2)
    def t(c):
        a0, n0 = q0(c); P, N, U = c['P'], c['N'], c['U']; so = istsocke(c); y = P[:, :, 1] - y0; z = P[:, :, 2]; zv = z[c['mk'] & ~so].max(); zh = z[c['mk'] & ~so].min(); L = zv - zh; s = (z - zh) / L; g = weich(fuellen(a0, c['mk']) @ L3.astype(np.float32), 1.5); a = np.full(a0.shape, .84, np.float32); zo = np.ones(y.shape, np.float32); h = np.zeros(y.shape, np.float32); rand = .26 + .1 * ss(.8, 1., s) + .06 * ss(.25, 0, s); sohle = (y < rand) & ~so; zo[sohle] = 0; a[sohle] = .93; h += np.where(sohle, .03, 0) + np.where(sohle & (np.abs(y - rand + .07) < .012), -.02, 0) + np.where(sohle & (y < .13), .012 * np.sign(np.sin(z * 34)), 0); un = sohle & (N[:, :, 1] < -.6); a[un] = .62
        kap = (s > .8 + .05 * np.abs(P[:, :, 0] - np.sign(P[:, :, 0]) * .95)) & ~sohle & ~so; h += np.where(kap, .02, 0); fe = (s < .16 + .1 * (y - .3)) & ~sohle & ~so; h += np.where(fe, .02, 0); zo[fe] = .0; a[fe] *= .98
        kante = s - (.33 + .2 * (y - .25)); st = (ss(.012, -.012, kante) * ~sohle * ~so).astype(np.float32); h += st * .014 + linie(kante + .012, .006, .012) * ~so * ~sohle; zo = zo * (1 - st); gx, gy = (s - .4) / .034, (y - .3 - .25 * (s - .4)) / .085; lo = (gx > 0) & (gx < 5) & (gy > 0) & (gy < 3) & (N[:, :, 1] < .6) & ~so; pk = lo & (np.hypot((gx % 1 - .5) * .034 * L, (gy % 1 - .5) * .085) < .017); h -= np.where(pk, .02, 0); a[pk] *= .35; bx = np.sign(P[:, :, 0]) * np.median(np.abs(P[:, :, 0][c['mk'] & ~so & (s > .45) & (s < .7)])); dx = P[:, :, 0] - bx; vt = (N[:, :, 1] > .3) & (s > .43) & (s < .76) & ~so; zu = vt & (np.abs(dx) < .3); h += np.where(zu, .008, 0); a[zu] *= .93; f = (s - .455) / .052; k = np.floor(f); lat = np.abs((f - k) - .5 - dx * .35 * np.where(k % 2 == 0, 1, -1)); sn = ss(.27, .2, lat) * ss(.27, .25, np.abs(dx)) * vt * (k >= 0) * (k < 5); h += sn * .035 * np.sqrt(np.maximum(1 - (lat / .28) ** 2, 0)); zo = zo * (1 - sn); a = a * (1 - sn[:, :, None]) + .93 * sn[:, :, None]; oe = vt & (np.hypot((np.abs(dx) - .3) , ((f - k) - .5) * .13) < .03) & (k >= 0) & (k < 5); h -= np.where(oe, .03, 0); a[oe] *= .4; h[so] = 0; a[so] = .9; zo[so] = 0; c['zo'] = cv2.GaussianBlur(zo, (0, 0), .8); n = hoehe_zu_normal(cv2.GaussianBlur(fuellen(h, c['mk']), (0, 0), .8), c['sc'] * h.shape[0]); rn = np.random.default_rng(2).random(h.shape).astype(np.float32); a *= (.97 + .05 * cv2.GaussianBlur(rn, (0, 0), 1.2))[:, :, None]; return a, n
    fertig('schuh_turn', m, t, (3200, 760, 170, 50), art='schuh', ohne_saum=True, res=512, zone=ZO)
def leisten(f=1, spiel=.05, n=64, reihen=18): # Schuhform über dem echten Fuß: Umriss von unten, Höhe über dem Rist; gibt Gitter und Maße des linken Schuhs
    from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter1d as gf
    X = VB[f][:NB]; an = G[f]['foot.L____head']; q = X[(X[:, 0] > 0) & (X[:, 1] < an[1] + .25)]; y0 = q[:, 1].min(); u = q[q[:, 1] < y0 + .45]; za, ze = u[:, 2].min(), u[:, 2].max(); A = u[u[:, 2] < za + .5].mean(0); B = u[u[:, 2] > ze - .45].mean(0); a = nrm(np.array([[B[0] - A[0], 0, B[2] - A[2]]]))[0]; b = np.array([a[2], 0, -a[0]]); b = b if b[0] > 0 else -b
    s, t = (q - A) @ a, (q - A) @ b; s0, L = s[q[:, 1] < y0 + .45].min(), np.ptp(s[q[:, 1] < y0 + .45]); s = s - s0; O = A + a * s0; w = q[:, 1] < y0 + .45; H = np.stack([s[w], t[w]], 1); H = H[ConvexHull(H).vertices]; R = np.r_[H, H[:1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; k = np.linspace(0, d[-1], 721)[:-1]; C = np.stack([np.interp(k, d, R[:, i]) for i in (0, 1)], 1); C = gf(C, 14, axis=0, mode='wrap')
    T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.stack([T[:, 1], -T[:, 0]], 1); N_ *= np.sign(((C - C.mean(0)) * N_).sum()); C = C + N_ * (spiel + .02); C[:, 0] += .1 * ss(.8 * L, L, C[:, 0]); inn = C[:, 1] < 0; C[inn, 1] += .1 * (ss(.2, .38, C[inn, 0] / L) * ss(.66, .48, C[inn, 0] / L)); C = gf(C, 6, axis=0, mode='wrap')
    k0, k1 = C[:, 0].argmin(), C[:, 0].argmax(); D = np.roll(C, -k0, 0); e = (k1 - k0) % len(C); sa, sb = D[:e + 1], np.r_[D[e:], D[:1]][::-1]; mm = n // 2; lo, hi = C[:, 0].min(), C[:, 0].max(); st = lo + (hi - lo) * (.5 - .5 * np.cos(np.pi * np.arange(mm + 1) / mm)); ha = [np.interp(st, np.maximum.accumulate(q[:, 0]) + np.arange(len(q)) * 1e-7, q[:, 1]) for q in (sa, sb)]; ha[1][0] = ha[0][0]; ha[1][-1] = ha[0][-1]; C = np.r_[np.stack([st, ha[0]], 1), np.stack([st, ha[1]], 1)[-2:0:-1]]
    g = np.linspace(0, L, 60); m = np.array([t[np.abs(s - x) < .12].mean() for x in g]); hh = np.array([q[:, 1][(np.abs(s - x) < .14) & (np.abs(t - y) < .2)].max() - y0 for x, y in zip(g, m)]); hh = np.minimum(hh, 1.2); hh[g < .45 * L] = 1.2; hh = gf(hh, 3); r0 = .4; sm = r0 + (C[:, 0] - lo) / (hi - lo) * (L - 2 * r0); mx = np.r_[(ha[0] + ha[1]) / 2, ((ha[0] + ha[1]) / 2)[-2:0:-1]]; M = np.stack([sm, gf(mx, 2, mode='wrap')], 1); M[1:mm, 1] = (M[1:mm, 1] + M[:mm:-1, 1]) / 2; M[:mm:-1, 1] = M[1:mm, 1]; hm = np.interp(sm, g, hh) + spiel; v = np.linspace(0, 1, reihen) ** .8; r = (1 - v ** 2.5) ** (1 / 2.5); r[-1] = 0
    Q = M[:, None] + (C - M)[:, None] * r[None, :, None]; P = O + a * Q[:, :, :1] + b * Q[:, :, 1:]; P[:, :, 1] = y0 + .015 + hm[:, None] * v[None]
    lok = lambda p: ((np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1) - O) @ a / L, (np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1) - O) @ b, p[..., 1] - y0); W = O + a * C[:, :1] + b * C[:, 1:]; W[:, 1] = y0
    return P, W, lok, y0, L
def naht(g, tol=1e-4): # deckungsgleiche Punkte verschweißen (Bildnaht bleibt)
    _, a, b = np.unique(np.round(g['pos'] / tol).astype(np.int64), axis=0, return_index=True, return_inverse=True); t = b.ravel()[g['tri']]; ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0]); return dict(g, pos=g['pos'][a], tri=t[ok], tu=g['tu'][ok])
def fusspunkt(lok, L): # Bindung an drei feste Punkte der Fußsohle (Ferse, Ballen innen und außen): der Schuh wächst mit dem Fuß, verzieht sich aber nie
    k = koerperdaten(); X = k['VX'][1][:int(k['g0'])]; s, t, y = lok(X); u = y < .32; idx = np.arange(len(X)); R = []
    for e in (1, -1):
        m = u & (np.sign(X[:, 0]) == e); fe = idx[m][np.argmin(np.abs(s[m] - .08) * 3 + y[m])]; b = m & (np.abs(s - .7) < .09); R.append([fe, idx[b][np.argmin(t[b])], idx[b][np.argmax(t[b])]])
    def f(pos, src, m):
        r = np.array(R)[(pos[:, 0] < 0).astype(int)]; A, B, C = X[r[:, 0]][:, [0, 2]], X[r[:, 1]][:, [0, 2]], X[r[:, 2]][:, [0, 2]]; q = pos[:, [0, 2]]; kr = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; d = kr(B - A, C - A); w1 = kr(q - A, C - A) / d; w2 = kr(B - A, q - A) / d; w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1); w = np.round(w / w.sum(1, keepdims=True) * 255) / 255; w[:, 0] = 1 - w[:, 1] - w[:, 2]; return r, w
    return f
def spiegel(g): return dict(g, pos=g['pos'] * [-1, 1, 1], tri=g['tri'][:, ::-1], tu=g['tu'][:, ::-1])
def sohle(W, y, dick, rand, absatz, lok): # Laufsohle mit runder Kante und flachem Absatz unter dem Umriss W
    c = W.mean(0); D = nrm(W - c); s, _, _ = lok(W); ab_ = absatz * ss(.3, .25, s); R = [(-.03, .02), (rand, .005), (rand + .012, -.3 * dick), (rand, -.85 * dick), (rand - .03, -dick), (-.2, -dick)]; Q = np.stack([np.where(True, 1, 1) * 0 + (W + D * o)[:, k] for o, _ in R for k in range(3)], 1).reshape(len(W), len(R), 3)
    for i, (_, h) in enumerate(R): Q[:, i, 1] = y + h - (ab_ if i > 2 else 0)
    Q = np.concatenate([Q, np.repeat(Q[:, -1:].mean(0, keepdims=True), len(W), 0) * [1, 0, 1] + [0, 1, 0] * Q[:, -1:]], 1); return gitter(Q, True, c + [0, .02, 0])
def flach(): # Ballerina über dem Leisten: tiefer, glatter Ausschnitt, dünne Sohle
    P, W, lok, y0, L = leisten(1, .05, 48, 13); o = gewichtet(naht(gitter(P, True, P.reshape(-1, 3).mean(0) - [0, .3, 0])), 1)
    ma = np.array([lok(W)[k] for k in (0, 1)]); gs = np.linspace(.04, .96, 30); mi = np.array([(ma[1][np.abs(ma[0] - g) < .06].max() + ma[1][np.abs(ma[0] - g) < .06].min()) / 2 for g in gs]); mi = np.convolve(np.r_[[mi[0]] * 3, mi, [mi[-1]] * 3], np.ones(7) / 7, 'valid')
    def rand(s, t): q = np.minimum(np.abs(t - np.interp(s, gs, mi)) / .4, 1); return .4 + .17 * ss(.3, .0, s) + 1.8 * ss(.6, .72, s - .05 * q * q)
    def f(p): s, t, y = lok(p); return rand(s, t) - y
    o = ab(o, f); so = gewichtet(sohle(W, y0 + .03, .085, .012, .06, lok), 1); sz = Strahl(o['pos'], o['tri'])
    li = dazu(saum(o, .1, .022), so); s = lok(li['pos'])[0]; z = ss(.66, .8, s); Wn = np.zeros((len(s), len(KN))); Wn[:, KI['footL']] = 1 - z; Wn[:, KI['toeL']] = z; li['ex'] = {'W': Wn}; re = {**spiegel(li)}; W2 = li['ex']['W'].copy(); lr = [KN.index(n[:-1] + ('R' if n.endswith('L') else 'L')) if n[-1] in 'LR' and n[:-1] + ('R' if n.endswith('L') else 'L') in KN else i for i, n in enumerate(KN)]; re['ex'] = {'W': W2[:, lr]}; tz = li['tz']; m = plus(li, dict(re, uv=re['uv'] + [li['uv'][:, 0].max() + 2, 0])); m['tz'] = np.concatenate([tz, tz + 10]); m['sex'] = 1; m.pop('innen', None)
    def f_(c, P, N, a): t = c['teil'] % 10; s, q, y = lok(P); so = t == 1; a[so] = .22; a[so & (y < -.03)] = .4; c['zo'][so] = .5; r = np.abs(f(P.reshape(-1, 3)).reshape(y.shape)); return np.where(t == 0, .014 * ss(.075, .05, r) + linie(r - .08, .01, .008) + linie(np.where(s < .3, np.abs(q - np.median(q)), 9), .01, .01), 0)
    fertig('schuh_flach', m, malen(f_), (5000, 1000, 220, 70), art='schuh', ohne_saum=True, res=512, zone=ZO, anker=fusspunkt(lok, L), eigen=lambda X: (lambda s, t, y: (y < .8) & (y < rand(s, t) - .14))(*lok(X)))
# ---- Kopfbedeckungen ----
class Kopf:
    def __init__(s, f=1): k = koerperdaten(); X = k['VX'][f]; g0 = int(k['g0']); L = k['L0']; T = k['vp'][L]; q = (T < g0).all(1) & ~k['inn'][L].any(1); T = T[q]; s.O = X[:g0, 1].max(); T = T[X[T][:, :, 1].mean(1) > s.O - 3]; s.sz = Strahl(X, T); s.f = f; s.C = np.array([0, s.O - .95, .12])
    def r(s, d): z = s.sz.weit(s.C + d * 4, -d, 5.); return np.where(z < 4.9, 4 - z, 1.)
    def rand(s, a, yr): # Punkte am Kopf auf Höhe yr(a) unter dem Scheitel
        e = np.zeros(len(a))
        for _ in range(8): d = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 1); R = s.r(d); R = (R + np.roll(R, 1) + np.roll(R, -1)) / 3; e = np.arctan2(s.O + yr - s.C[1], np.maximum(R * np.cos(e), .2))
        return e
    def haube(s, yr, auf, na=72, nb=16, glatt_=4): # Haube von der Randlinie bis zum Scheitel; auf(a, t) = Abstand zum Kopf
        a = np.arange(na) / na * 2 * np.pi - np.pi; e0 = s.rand(a, yr(a)); t = np.linspace(0, 1, nb); E = e0[:, None] + (np.pi / 2 - e0[:, None]) * t[None] ** .92; A = np.repeat(a[:, None], nb, 1); D = np.stack([np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E)], 2); R = s.r(D.reshape(-1, 3)).reshape(na, nb); R = np.minimum(R, 1.35)
        for _ in range(glatt_): R = (np.roll(R, 1, 0) + np.roll(R, -1, 0) + R * 2) / 4; R[:, 1:-1] = (R[:, :-2] + R[:, 2:] + 2 * R[:, 1:-1]) / 4; R[:, -1] = R[:, -2:].mean()
        return a, t, s.C + D * (R + auf(A, np.repeat(t[None], na, 0)))[:, :, None], D
def schirm(P0, a, laenge, wo, senk, dick=.04, n=9): # Schirm vor der Randlinie: P0 Randpunkte vorn; oben und unten in einem Gitter
    s = np.linspace(0, 1, n); x = P0[:, 0]; k = np.abs(a) / np.abs(a).max(); L = laenge * np.sqrt(np.maximum(1 - (k * .97) ** 2.6, .0)); top = np.stack([np.stack([x * (1 + .1 * q), P0[:, 1] - senk * q * L / laenge - wo * (np.abs(x) ** 2) * q ** .6, P0[:, 2] + L * q], 1) for q in s], 1); un = top[:, ::-1] - [0, dick, 0]; return np.concatenate([top, un], 1)
def kappe():
    K = Kopf(1); yr = lambda a: np.where(1, -.98 + .25 * np.cos(a) - .02, 0); a, t, Q, D = K.haube(yr, lambda A, T: .1 + .16 * np.exp(-(A / .8) ** 2) * np.sin(np.pi * np.clip(T * 1.25, 0, 1)) ** .8 + .04 * np.sin(np.pi * T)); m = gewichtet(gitter(Q, True, K.C), 1, 'head'); i = np.where(np.abs(a) < 1.02)[0]; P0 = Q[i, 0] + [0, .03, -.03]; b = gewichtet(gitter(schirm(P0, a[i], .82, .3, .1), False, None), 1, 'head'); n = normalen(b['pos'], b['tri']); w = len(i); ob = n.reshape(w, -1, 3)[:, :9, 1].mean()
    if ob < 0: b['tri'], b['tu'] = b['tri'][:, ::-1], b['tu'][:, ::-1]
    kn = K.C + [0, K.r(np.array([[0, 1., 0]]))[0] + .12, 0]; th = np.linspace(0, np.pi / 2, 4); ph = np.arange(10) / 10 * 2 * np.pi; kb = gewichtet(gitter(np.stack([np.stack([np.sin(p) * np.cos(th) * .09, np.sin(th) * .05, np.cos(p) * np.cos(th) * .09], 1) for p in ph]) + kn, True, kn - [0, .1, 0]), 1, 'head'); M = dazu(m, b, kb)
    def f_(c, P, N, a_):
        t_ = c['teil']; A = np.arctan2(P[:, :, 0], P[:, :, 2] - .12); u = A * 3 / np.pi; d = np.abs(u - np.round(u)); rr = np.hypot(P[:, :, 0], P[:, :, 2] - .12); h = np.where(t_ == 0, linie(d * np.pi / 3 * rr, .014, .02) + .004 * np.exp(-((d * np.pi / 3 * rr - .05) / .012) ** 2), 0); b_ = t_ == 1; q = np.hypot(P[:, :, 0] * .9, P[:, :, 2] - 1.1); h += np.where(b_, linie((q * 9 % 1 - .5) / 9, .008, .006), 0); c['zo'][b_ | (t_ == 2)] = 0; v = druck(P, WAPPEN(), (0, K.O - .42), .62, True) * (P[:, :, 2] > .8) * (t_ == 0); c['zo'] = np.minimum(c['zo'], 1 - v); h += v * .015; return h
    fertig('kappe', M, malen(f_, None, 1., .84), (2400, 760, 220, 70), zone=ZO, saumbreite=.12, saumtiefe=.03, res=512)
WP = {}
def WAPPEN(): # eigenes Zeichen: Vulkankegel mit Wellen
    if 0 not in WP: im = Image.new('L', (400, 260)); d = ImageDraw.Draw(im); d.polygon([(40, 170), (160, 40), (185, 62), (215, 62), (240, 40), (360, 170)], 255); d.polygon([(120, 170), (195, 85), (215, 100), (200, 125), (235, 170)], 0); [d.line([(x, y + 9 * np.sin(x / 26)) for x in range(30, 372, 4)], 255, 13) for y in (196, 226)]; WP[0] = cv2.GaussianBlur(np.asarray(im).astype(np.float32) / 255, (0, 0), 1.5)
    return WP[0]
def muetze():
    K = Kopf(1); a, t, Q, D = K.haube(lambda a: -1.0 + .34 * np.cos(a), lambda A, T: .1 + .07 * ss(.34, .28, T) + .16 * ss(.4, 1, T) - .1 * np.cos(A) * ss(.5, 1, T), 72, 22); m = gewichtet(gitter(Q, True, K.C), 1, 'head')
    def f_(c, P, N, a_): A = np.arctan2(P[:, :, 0], P[:, :, 2] - .12); r = np.hypot(P[:, :, 0], P[:, :, 2] - .12); g = rippe(A * 38, 1) ** .7; y = P[:, :, 1]; h = .03 * g * ss(.15, .5, r) + .006 * rippe(y * 70 + 3 * g, 1); a_ *= (.8 + .2 * g)[:, :, None]; return h
    fertig('muetze', m, malen(f_, None, 1., .9), (2200, 700, 200, 60), zone=ZO, art='stoff', saumbreite=.14, saumtiefe=.05, res=512)
def helm():
    K = Kopf(1); na, nb = 72, 30; a = np.arange(na) / na * 2 * np.pi - np.pi; e = np.linspace(-.98, np.pi / 2, nb); A, E = np.meshgrid(a, e, indexing='ij'); D = np.stack([np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E)], 2); C = K.C + [0, -.12, .02]; R = 1 / np.sqrt((D[:, :, 0] / 1.24) ** 2 + (D[:, :, 1] / np.where(D[:, :, 1] > 0, 1.38, 1.62)) ** 2 + (D[:, :, 2] / 1.5) ** 2); R += .16 * np.exp(-((A) / .7) ** 2) * np.exp(-((E + .55) / .28) ** 2) + .05 * np.exp(-((E - .75) / .12) ** 2) * ss(2.2, 1.2, np.abs(A)); Q = C + D * R[:, :, None]; m = gewichtet(gitter(Q, True, C), 1, 'head')
    def f_(c, P, N, a_):
        q = P - C; A = np.arctan2(q[:, :, 0], q[:, :, 2]); y = q[:, :, 1]; v = np.maximum(np.abs(A) - 1.25, np.maximum(y - (.52 - .1 * np.abs(A)), (-.34 - .12 * np.abs(A)) * -1 * -1 - y)); vw = ss(.012, -.012, v); vi = v < .012; h = -.02 * vw + linie(np.abs(v) - .035, .018, .03); a_ *= (1 - vw * .96)[:, :, None]; c['or'] = vw.astype(np.float32); s = (np.abs(np.abs(q[:, :, 0]) - .3) < .09) & (y > .5); c['zo'][s & ~vi] = 0; ve = (np.abs(A) < .3) & (np.abs(y + 1.0) < .06); h += np.where(ve, -.05, 0); a_[ve] = .05; c['zo'][ve] = .5; return h
    fertig('helm', m, malen(f_, None, 1., .86), (2600, 800, 240, 80), zone=ZO, art='schuh', saumbreite=.22, saumtiefe=.12, res=1024, weit=1.6)
def polizeikappe():
    K = Kopf(1); na = 72; a = np.arange(na) / na * 2 * np.pi - np.pi; e = K.rand(a, -.86 + .22 * np.cos(a)); d = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 1); P0 = K.C + d * (K.r(d) + .07)[:, None]; c0 = P0.mean(0); o = P0 - c0; o[:, 1] = 0; o = nrm(o); hv = .5 + .5 * np.cos(a); prof = [(0, 0, 1), (.2, .01, 1), (.42, .02, 1), (.5, .1, 1), (.64, .26, 1), (.72, .32, 1), (.78, .3, 1), (.82, .2, .97), (.85, 0, .8), (.87, 0, .5), (.88, 0, .2), (.88, 0, .02)]; Q = []
    for h, r, s in prof: p = P0 * 1.; p[:, [0, 2]] = c0[[0, 2]] + (P0 - c0)[:, [0, 2]] * s; p = p + o * (r * s)[..., None] if np.ndim(r) else p + o * r * s; p[:, 1] = P0[:, 1] * (1 - ss(.4, .8, h)) + ss(.4, .8, h) * c0[1] + h * (1 + .22 * hv * ss(.42, .8, h)) + .12 * hv * ss(.42, .8, h) - .08 * (1 - s) * 0; Q.append(p)
    Q = np.stack(Q, 1); m = gewichtet(gitter(Q, True, c0 + [0, .2, 0]), 1, 'head'); i = np.where(np.abs(a) < .98)[0]; b = gewichtet(gitter(schirm(P0[i] + o[i] * .02 + [0, .04, 0], a[i], .56, .22, .34, .035), False, None), 1, 'head'); n = normalen(b['pos'], b['tri'])
    if n.reshape(len(i), -1, 3)[:, :9, 1].mean() < 0: b['tri'], b['tu'] = b['tri'][:, ::-1], b['tu'][:, ::-1]
    M = dazu(m, b)
    def f_(c, P, N, a_): t = c['teil']; y = P[:, :, 1]; A = np.arctan2(P[:, :, 0], P[:, :, 2] - c0[2]); yb = np.interp(A, a, P0[:, 1]); q = y - yb; ba = (t == 0) & (q < .43) & (q > -.05); c['zo'][ba] = 0; h = np.where(ba, .004 * rippe(q * 90, 1), 0) + np.where(t == 0, linie(q - .44, .014, .02), 0); s = t == 1; a_[s] = .03; c['zo'][s] = .5; w = druck(P, WAPPEN(), (0, P0[:, 1].max() + .5), .5, True) * (P[:, :, 2] > .6) * (t == 0); g = w > .4; a_[g] = [.86, .66, .28]; c['zo'][g] = .5; ko = (np.abs(q - .06) < .035) & (np.abs(A) < 1.1) & (t == 0); a_[ko] = [.75, .57, .24]; c['zo'][ko] = .5; return h + w * .03 + np.where(ko, .02, 0)
    fertig('polizeikappe', M, malen(f_, None, 1., .84), (2600, 800, 240, 80), zone=ZO, saumbreite=.12, saumtiefe=.03, res=512)
# ---- Brillen ----
def brille(id, bx, by, ex, dunkel, dr=.026):
    f = 1; k = koerperdaten(); X = k['VX'][f]; g0 = int(k['g0']); X = X[:g0]; O = X[:, 1].max(); A = [v for n, v in G[f].items() if n.startswith('eye.') and n.endswith('L____head')]; E = A[0] if A else np.array([.32, O - 1.15, 1.]); nah = X[(np.abs(X[:, 0] - E[0]) < .3) & (np.abs(X[:, 1] - E[1]) < .3)]; z0 = nah[:, 2].max() + .055; oh = X[(np.abs(X[:, 1] - E[1]) < .25) & (np.abs(X[:, 2] - .0) < .5)]; xo = oh[:, 0].max(); zo = oh[np.argmax(oh[:, 0])][2]; T = []; an = []
    def ort(w, s, r=1.): c, q = np.cos(w), np.sin(w); x = np.sign(c) * np.abs(c) ** (2 / ex) * bx * r; y = np.sign(q) * np.abs(q) ** (2 / ex) * by * r * np.where(np.sign(c) < 0, .96, 1.); xx = s * (E[0] + .015) + x * s; return np.stack([xx, E[1] - .03 + y, z0 - .22 * (np.abs(xx) - .1) ** 2 - .06 * y], 1)
    w = np.arange(44) / 44 * 2 * np.pi
    for s in (1, -1):
        T.append(rohr(ort(w, s), dr, 8, True)); an.append('n')
        if dunkel: q = np.linspace(0, 1, 7); g = gitter(np.stack([ort(w, s, r) + np.array([0, 0, .035 * (1 - r * r)]) for r in q], 1), True, None); n = normalen(g['pos'], g['tri']); (g.update(tri=g['tri'][:, ::-1], tu=g['tu'][:, ::-1]) if n[:, 2].mean() < 0 else 0); T.append(g); an.append('g')
        p = ort(np.array([.42]), s)[0]; K_ = kurve(np.array([p, p + [s * .07, .0, -.12], [s * (xo * .5 + p[0] * s * .5 + .06), E[1] + .06, (z0 + zo) * .5], [s * (xo - .06), E[1] + .08, zo + .16], [s * (xo - .07), E[1] - .02, zo - .12], [s * (xo - .13), E[1] - .28, zo - .24]]), 18); T.append(rohr(K_, dr * .8, 6)); an.append('b')
    i0, i1 = ort(np.array([np.pi - .5]), 1)[0], ort(np.array([np.pi - .5]), -1)[0]; T.append(rohr(kurve(np.array([i0, i0 * [.35, 1, 1] + [0, .045, .02], i1 * [.35, 1, 1] + [0, .045, .02], i1]), 9), dr * .9, 6)); an.append('n'); M = [gewichtet(g, f, 'head') for g in T]; m0 = dict(M[0]); M = dazu(m0, *M[1:]); art = np.array(an); NA = X[np.argmin(((X - [0, E[1] + .12, z0]) ** 2).sum(1))]
    def anker(pos, src, m): q = np.tile(NA, (len(pos), 1)); t = np.clip((z0 - .3 - pos[:, 2]) / .25, 0, 1); far = t >= 1; q[far] = pos[far]; return q
    def f_(c, P, N, a): g = art[np.minimum(c['teil'], len(art) - 1)] == 'g'; a[g] = .05 + .05 * ss(-.2, .25, (P[:, :, 1] - E[1])[g])[:, None]; c['zo'][g] = 0; return 0 * P[:, :, 0]
    fertig(id, M, malen(f_), (3600, 900, 220, 70) if dunkel else (3000, 700, 180, 60), zone=ZO, art='brille', ohne_saum=True, res=256, anker=anker, offen=True, extra=lambda pos, src, m: {'zus': np.isin(src, np.unique(m['tri'][art[m['tz']] == 'g'])).astype(np.float32)})
S2 = {'hoodie': hoodie, 'pulli': pulli, 'sportjacke': sportjacke, 'lederjacke': lederjacke, 'hemd_kurz': hemd_kurz, 'warnweste': warnweste, 'schutzweste': schutzweste, 'jogger': jogger, 'chino': chino, 'shorts': shorts, 'schuh_turn': turn, 'schuh_flach': flach, 'kappe': kappe, 'muetze': muetze, 'helm': helm, 'polizeikappe': polizeikappe, 'brille': lambda: brille('brille', .212, .163, 2.8, False, .021), 'sonnenbrille': lambda: brille('sonnenbrille', .245, .185, 3.2, True, .025)}
if __name__ == '__main__':
    import traceback; koerperdaten()
    for k in sys.argv[1:] or list(S2):
        try: S2[k]()
        except Exception: print('FEHLER', k); traceback.print_exc()
