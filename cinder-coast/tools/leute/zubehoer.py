# Brauen, Wimpern, Zähne und Zunge: kleine Teile am Kopf, an den Körper gebunden
from kleidung import *
def einfach(id, m, uv, L, art, farbe=None, rauh=.6):
    f = 1; pos = m['pos']; s = teilen(pos, m['tri'], m['tu'], uv); src, tri = s['src'], s['tri']; p = pos[src]; g = [ordnen(x, len(src)) for x in L(tri, p, s['uv'])]
    u = np.unique(np.concatenate([x.ravel() for x in g])); neu = np.full(len(src), -1); neu[u] = np.arange(len(u)); g = [neu[x] for x in g]; src = src[u]; r, w, off = binden(pos[src], f); W = (WB[m['refs']] * m['w'][:, :, None]).sum(1)[src]
    np.savez(AUS + f'roh/{id}.npz', pos=pos[src], r=r, w=w, off=off, uv=s['uv'][u], W=W, ao=np.ones(len(u)), cov=np.full((2, 10042), 255, np.uint8), sex=1, art=art, rauh=rauh, sc=1, zus=(np.zeros(len(u)) if farbe is None else farbe[src]), **{f'L{i}': x for i, x in enumerate(g)}); print(id, len(u), [len(x) for x in g])
if __name__ == '__main__':
    info = json.load(open(AUS + 'blatt.json')); leer = np.zeros((0, 3), int)
    def zelle(uv, c): x, y, b, h, v0, v1 = c; return np.stack([x + uv[:, 0] * b, y + (uv[:, 1] - v0) / (v1 - v0) * h], 1)
    for i in range(12): m = prox(f'eyebrows_eyebrow{i + 1:03d}', VB[1]); einfach(f'braue{i}', m, zelle(m['uv'], info[i]), lambda t, p, u: [t, stufe(t, p, u, 48, nw=.1, uw=.1), leer, leer], 'braue')
    for i, e in enumerate((1, 3)): m = prox(f'eyelashes_eyelashes{e:02d}', VB[1]); einfach(f'wimper{i}', m, zelle(m['uv'], info[12 + i]), lambda t, p, u: [t, leer, leer, leer], 'wimper')
    m = prox('teeth_teeth_base', VB[1]); im = lade(TEX + 'teeth_teeth_base.png'); h, w = im.shape[:2]; nv = len(m['pos']); fu = np.zeros((nv, 3)); c = np.zeros(nv)
    for a in range(3): u = m['uv'][m['tu'][:, a]]; px = im[np.clip(((1 - u[:, 1]) * h).astype(int), 0, h - 1), np.clip((u[:, 0] * w).astype(int), 0, w - 1), :3]; np.add.at(fu, m['tri'][:, a], px); np.add.at(c, m['tri'][:, a], 1)
    fu /= np.maximum(c, 1)[:, None]; rot = (fu[:, 0] - fu[:, 1] > .18).astype(float); m = dict(m, uv=np.zeros((1, 2)), tu=np.zeros_like(m['tri'])); fr = lambda t: (rot[m['tri'][:, 0]] > .5)
    # rot (Zahnfleisch) und weiß getrennt vereinfachen
    sel = rot[m['tri']].mean(1) > .5; q = prox('tongue_tongue01', VB[1]); n0 = len(m['pos']); m = dict(m, pos=np.concatenate([m['pos'], q['pos']]), refs=np.concatenate([m['refs'], q['refs']]), w=np.concatenate([m['w'], q['w']]), tri=np.concatenate([m['tri'], q['tri'] + n0]), tu=np.zeros((len(m['tri']) + len(q['tri']), 3), int)); farb = np.concatenate([rot, np.full(len(q['pos']), .7)]); zu = np.concatenate([np.where(sel, 1, 0), np.full(len(q['tri']), 2)])
    # Punkte an der Grenze verdoppeln, damit Farben hart bleiben
    k = m['tri'].ravel() * 3 + np.repeat(zu, 3); u, ix, inv = np.unique(k, return_index=True, return_inverse=True); sr = m['tri'].ravel()[ix]; fz = np.repeat(zu, 3)[ix]; m = dict(m, pos=m['pos'][sr], refs=m['refs'][sr], w=m['w'][sr], tri=inv.reshape(-1, 3)); farb = np.where(fz == 1, 1., np.where(fz == 2, .7, 0.)); uv0 = np.zeros((len(m['tri']) * 3, 2)); m['tu'] = m['tri']; uvd = np.zeros((len(m['pos']), 2)); T = m['tri']; print('Zähne roh', len(T), [int((zu == a).sum()) for a in (0, 1, 2)])
    L = lambda t, p, u: [np.concatenate([stufe(t[farb_[t[:, 0]] == a], p, u, z, nw=.1, uw=.0) for a, z in ((0., 520), (1., 160), (.7, 60))]), leer, leer, leer]
    s = teilen(m['pos'], m['tri'], m['tu'], uvd); farb_ = farb[s['src']]; einfach('zaehne', m, uvd, L, 'zahn', farb)
