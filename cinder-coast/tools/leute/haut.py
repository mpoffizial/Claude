# Haut: Inseln neu anordnen (Kopf und Hände groß), 18 Hauttypen, Masken (Kopfhaut, Bart, Lippen, Glanz, Dicke), Brauen/Wimpern/Iris-Blatt
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kleidung import *
R = 1024
# Inseln: (Quelle u0 v0 u1 v1) → Bildpunkte (x y Breite), y von oben; linke Hand gespiegelt auf die rechte
INS = [((.641, .149, .994, .818), (8, 14, 524)), ((.009, .138, .752, .974), (540, 8, 476)), ((.361, .012, .554, .197), (540, 552, 440)), ((.758, .012, .924, .136), (984, 556, 34)), ((.012, .547, .077, .633), (984, 600, 34)), ((.086, .547, .151, .633), (984, 660, 34)), ((.023, .01, .191, .169), (984, 720, 34)), ((.198, .01, .366, .169), (984, 760, 34))]
def neu_uv(uv, L): # jede Insel als Ganzes in ihr Feld legen
    n, l = inseln(uv, L); o = np.full(uv.shape, .999); u = uv.copy()
    for i in np.unique(l[np.unique(L)]):
        m = l == i; c = (u[m].min(0) + u[m].max(0)) / 2
        if .562 < c[0] < .765 and c[1] < .13 and np.ptp(u[m][:, 0]) > .1 and c[0] < .72: u[m, 0] = 1.124 - u[m, 0]; c = (u[m].min(0) + u[m].max(0)) / 2
        q = [np.hypot(c[0] - (a[0] + a[2]) / 2, c[1] - (a[1] + a[3]) / 2) for a, _ in INS]; (a, b, c2, d), (x, y, w) = INS[int(np.argmin(q))]; sc = w / (c2 - a); o[m] = np.stack([x + (u[m, 0] - a) * sc, y + (d - u[m, 1]) * sc], 1) / R
    o[:, 1] = 1 - o[:, 1]; return o
def abbild(im, res=R): # Bild in die neue Anordnung übertragen
    k = koerperdaten(); global _R
    if '_R' not in globals():
        T = np.concatenate([k['L0'], k['L4']]); uv = neu_uv(k['uv'], T); ti, ba = raster(uv, T, res); mk = ti >= 0; _R = (T, uv, ti, ba, mk, werte(ti, ba, T, k['uv']))
    T, uv, ti, ba, mk, U = _R; return fuellen(holen(im, U, ti), mk)
def masken():
    k = koerperdaten(); T0 = 'skin_{}_{}_{}{}.jpg'; d = 0; n = 0
    for a in ('young', 'middleage'):
        for e in ('caucasian', 'asian'): x = lade(TEX + T0.format(a, e, 'male', ''))[:, :, :3]; y = lade(TEX + T0.format(a, e, 'male', '_bare'))[:, :, :3]; q = np.clip((y - x) @ np.array([.3, .6, .1], np.float32), 0, 1); d = d + q / max(np.quantile(q[q > .02], .8), .02); n += 1
    d = weich((d / n).astype(np.float32), 9); s = np.clip((d - .18) / .5, 0, 1); s = abbild(np.dstack([s] * 3))[:, :, 0]
    T, uv, ti, ba, mk, U = _R; X = k['VX'][1][k['vp']]; P = werte(ti, ba, T, X); N = werte(ti, ba, T, normalen(k['VX'][1], k['vp'][T])[k['vp']]); J = gelenke(VB[1]); kp = (k['reg'][T] <= 1).all(1); kopf = np.zeros(ti.shape, bool); kopf[mk] = kp[ti[mk]]
    s = haarmaske(P, .075, (rauschen(R, 90, 8) - .5) * .09 + (rauschen(R, 26, 9) - .5) * .06).astype(np.float32); np.savez(AUS + 'hautraster.npz', P=P, N=N, kopf=kopf, mk=mk, s=s); return s, P, N, kopf, J
ANS = np.array([(-.7, -1.80), (-.3, -1.76), (-.14, -1.52), (-.03, -1.16), (.1, -.93), (.3, -.86), (.5, -.88), (.57, -1.04), (.72, -1.10), (.80, -.92), (.90, -.74), (1.04, -.62), (1.18, -.53), (1.42, -.50)])
def haarmaske(P, weichheit=.07, rausch=0): # P in dm (Mann), 1 = behaart
    x, y, z = np.abs(P[..., 0]), P[..., 1] - 9.1, P[..., 2]; yl = np.interp(z, ANS[:, 0], ANS[:, 1]) + .05 * np.exp(-((x - .42) / .13) ** 2) * (z > .8); ohr = (x > .735 - .0 * z) & (z > .02) & (z < .62) & (y < -.72); m = ss(-weichheit, weichheit, y - yl + rausch); return np.where(ohr, 0, m)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rauschen(res, f, seed=1):
    r = np.random.default_rng(seed); o = np.zeros((res, res), np.float32); w = 0
    for k in range(4): n = r.random((f * 2 ** k, f * 2 ** k)).astype(np.float32); o += cv2.resize(n, (res, res), interpolation=cv2.INTER_CUBIC) * .5 ** k; w += .5 ** k
    return o / w
def bau():
    s, P, N, kopf, J = masken(); mk = _R[4]; H = 512; x, y, z = np.abs(P[:, :, 0]), P[:, :, 1], P[:, :, 2]; os.makedirs(AUS + 't', exist_ok=True)
    typen = [f'skin_{a}_{e}_{g}' for g in ('male', 'female') for e in ('caucasian', 'african', 'asian') for a in ('young', 'middleage', 'old')]; B = [abbild(lade(TEX + t + '_bare.jpg')[:, :, :3]) for t in typen]
    lab = np.mean([cv2.cvtColor(b.astype(np.float32), cv2.COLOR_RGB2LAB)[:, :, 1] for b in B], 0); box = kopf & (x < .34) & (y > 7.03) & (y < 7.47) & (z > 1.25); d = lab - np.median(lab[kopf & (z > 1) & (x > .4)]); lip = np.where(box, ss(4.5, 11, d), 0).astype(np.float32); lip = np.clip(weich(lip, 1.6), 0, 1)
    n = rauschen(R, 48, 3); n2 = rauschen(R, 14, 5); yo = np.interp(z, [.4, .58, .8, 1.05, 1.3, 1.45], [8.05, 7.98, 7.62, 7.42, 7.3, 7.24]) + (n2 - .5) * .16; wange = ss(.05, -.05, y - yo) * ss(.36, .52, z + (y - 7.2) * .1); schn = ss(.36, .27, x + np.maximum(0, 7.4 - y) * .5) * ss(7.5, 7.44, y) * ss(1.2, 1.3, z); unten = ss(6.62, 6.86, y - (1.05 - z) * .12 + (n2 - .5) * .2); bart = np.maximum(wange, schn) * unten * kopf * (1 - lip); bart = weich((bart * (.72 + .56 * n)).astype(np.float32), 1.2)
    g = lambda cx, cy, cz, r: np.exp(-(((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2)); oel = np.clip(g(0, 8.55, 1.4, .36) + g(.0, 7.75, 1.68, .22) + g(.42, 7.72, 1.33, .2) * .7 + g(0, 7.0, 1.42, .2) * .7 + g(0, 8.05, 1.5, .16) * .6, 0, 1) * kopf
    sm = lambda a: cv2.resize(a.astype(np.float32), (H, H), interpolation=cv2.INTER_AREA); P5, N5 = P[1::2, 1::2], nrm(N[1::2, 1::2]); m5 = mk[1::2, 1::2]; T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); sz = Strahl(VB[1][:NB], T); ao = np.ones((H, H), np.float32); ao[m5] = verdeckt([sz], P5[m5], N5[m5], 56, 1.2, .012); ao = weich(fuellen(ao, m5), 1.)
    di = halb(-N5[m5], 12, .8).reshape(-1, 3); t = sz.weit(np.repeat(P5[m5] - N5[m5] * .02, 12, 0), di, 3.).reshape(-1, 12); t = np.where(t > 3, 3, t); du = np.zeros((H, H), np.float32); du[m5] = np.exp(-np.median(t, 1) / .16); du = weich(fuellen(du, m5), 1.)
    webp(AUS + 't/hautmaske1.webp', np.dstack([sm(s * kopf), sm(bart), sm(lip)]), 84); webp(AUS + 't/hautmaske2.webp', np.dstack([sm(oel), du, ao]), 84)
    # Rumpf und Oberschenkel glätten: immer bekleidet, keine Einzelheiten in der Textur
    k = koerperdaten(); reg = np.zeros((R, R), np.int8) - 1; ti = _R[2]; tr = k['reg'][_R[0]]; reg[mk] = tr[ti[mk], 0]; ru = np.isin(reg, [2, 3]) | ((reg == 7) & (y > 0.2)); gross = ((_R[1][_R[0]][:, :, 0].mean(1)) * R > 536)[np.maximum(ti, 0)] & mk; ru &= gross; w = weich(ru.astype(np.float32), 5)[:, :, None]; mt = {}
    fl = kopf & (z > .7) & (x < .75) & (y > 7) & (y < 8.6) & (lip < .1) & (s < .1) & (x + np.abs(y - 8.) * .3 > .0)
    for t, b in zip(typen, B):
        wt = ru | (gross & np.isin(reg, [4, 7, 8])); a = b.copy(); col = np.median(b[gross & np.isin(reg, [4, 5])], 0); v = wt[:, :, None].astype(np.float32); bl = weich(b * v, 42) / np.maximum(weich(v[:, :, 0], 42), 1e-3)[:, :, None]; bl = bl * .35 + col * .65; a = a * (1 - w) + (bl * (.97 + .06 * n[:, :, None])) * w; li = np.where(b <= .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4); mt[t[5:]] = [round(float(q), 4) for q in np.mean(li[fl], 0)]; webp(AUS + f't/{t}.webp', a, 86)
    json.dump(mt, open(AUS + 'haut.json', 'w')); print(mt)
    # Blatt: 12 Brauen (3×4 Felder zu 340×170), 2 Wimpern und Iris (340×340)
    bl = np.zeros((R, R, 4), np.float32); info = []
    def feld(im, i, j, h): return i * 340 + 2, j * 170 + 2, 336, h
    for q in range(12):
        f = lade(TEX + f'eyebrows_eyebrow{q + 1:03d}.png'); m = prox(f'eyebrows_eyebrow{q + 1:03d}', VB[1]); v0, v1 = max(0, m['uv'][:, 1].min() - .01), min(1, m['uv'][:, 1].max() + .01); h = f.shape[0]; c = f[int(round((1 - v1) * h)):int(round((1 - v0) * h))]; X, Y, B_, H_ = feld(c, q % 3, q // 3, 166); al = cv2.resize(c[:, :, 3], (B_, H_), interpolation=cv2.INTER_AREA); lu = cv2.resize(c[:, :, :3].mean(2) * c[:, :, 3], (B_, H_), interpolation=cv2.INTER_AREA) / np.maximum(al, .01); bl[Y:Y + H_, X:X + B_, :3] = np.clip(.55 + lu * 1.6, 0, 1)[:, :, None]; bl[Y:Y + H_, X:X + B_, 3] = al; info.append([X / R, 1 - (Y + H_) / R, B_ / R, H_ / R, v0, v1])
    for q, e in enumerate((1, 3)):
        f = lade(TEX + f'eyelashes_eyelashes{e:02d}.png'); X, Y = q * 340 + 2, 682; bl[Y:Y + 336, X:X + 336, 3] = cv2.resize(f[:, :, 3], (336, 336), interpolation=cv2.INTER_AREA); bl[Y:Y + 336, X:X + 336, :3] = .5; info.append([X / R, 1 - (Y + 336) / R, 336 / R, 336 / R, 0, 1])
    c = (np.arange(336) + .5) / 168 - 1; X, Y = np.meshgrid(c, -c); r = np.hypot(X, Y); a = (np.arctan2(Y, X) / 6.2831853) % 1; rg = np.random.default_rng(4); f = np.zeros_like(r)
    for fr, am in ((34, .3), (70, .32), (130, .3), (260, .2)): ph = rg.random((6, fr)); k_ = np.clip(r * 5, 0, 4.999); i0 = k_.astype(int); t = k_ - i0; aa = a * fr + (rauschen(336, 6, fr) - .5) * 1.6; j0 = np.floor(aa).astype(int); u_ = aa - j0; u_ = u_ * u_ * (3 - 2 * u_); L_ = lambda i: ph[i, j0 % fr] * (1 - u_) + ph[i, (j0 + 1) % fr] * u_; f += am * (L_(i0) * (1 - t) + L_(np.minimum(i0 + 1, 5)) * t)
    f = np.clip((f - .28) / .55, 0, 1); kr = .06 * np.sin(a * 6.2831853 * 9) + .04 * np.sin(a * 6.2831853 * 23 + 1); br = .38 + .75 * f + .32 * np.exp(-((r - .5 - kr * .7) / .07) ** 2) - .25 * ss(.36, .3, r); br *= 1 - .72 * ss(.82, 1.0, r); bl[682:682 + 336, 682:682 + 336, :3] = np.clip(br, 0, 1)[:, :, None]; bl[682:682 + 336, 682:682 + 336, 3] = 1; info.append([682 / R, 1 - (682 + 336) / R, 336 / R, 336 / R, 0, 1])
    webp(AUS + 't/blatt.webp', bl, 88); json.dump(info, open(AUS + 'blatt.json', 'w')); np.savez(AUS + 'hautuv.npz', uv=_R[1])
if __name__ == '__main__':
    bau(); from PIL import Image; T = AUS + 't/'; n = ['hautmaske1', 'hautmaske2', 'blatt', 'skin_young_caucasian_male', 'skin_young_african_female', 'skin_old_asian_male', 'skin_middleage_caucasian_female', 'skin_young_asian_female']; m = Image.new('RGB', (2000, 1000), (60, 110, 60))
    for i, q in enumerate(n): im = Image.open(T + q + '.webp').convert('RGBA').resize((500, 500)); m.paste(im, (i % 4 * 500, i // 4 * 500), im)
    m.save('/tmp/claude-0/s/957379539502/scratchpad/o/haut_neu.jpg', quality=85); os.system(f'du -sh {T}')
