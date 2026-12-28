# Alles in eine Datei packen: src/generated/leute.bin (gzip) und Bilder nach src/generated/t/
import gzip, shutil, glob; from paare import *; from concurrent.futures import ProcessPoolExecutor
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/generated/')
class Datei:
    def __init__(s): s.b = []; s.n = 0; s.a = {}
    def lege(s, k, enc, d, n): s.a[k] = [s.n, len(d), enc, n]; s.b.append(d); s.n += len(d)
    def u8(s, k, a): a = np.asarray(a).astype(np.uint8).ravel(); s.lege(k, 'B', a.tobytes(), len(a))
    def d16(s, k, a): # Differenzen, Zickzack, Bytes getrennt
        a = np.asarray(np.round(a)).astype(np.int64).ravel(); assert a.min(initial=0) >= -32768 and a.max(initial=0) <= 65535, (k, a.min(), a.max()); d = np.diff(a, prepend=0); d = ((d + 32768) % 65536) - 32768; z = ((d << 1) ^ (d >> 63)) & 0xffff; s.lege(k, 'D', (z & 255).astype(np.uint8).tobytes() + (z >> 8).astype(np.uint8).tobytes(), len(a))
def top4(W): i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); q = np.floor(w * 255); q[:, 0] += 255 - q.sum(1); return i.astype(np.uint8), q.astype(np.uint8)
def _p(x): return x, (hut_ueber(*x) if x[0] in HUT else haar_ueber(*x) if x[0].startswith('haar_') else paar(*x))
if __name__ == '__main__':
    D = Datei(); k = koerperdaten(); g0 = int(k['g0']); n0 = int(k['n0']); V = int(k['voll']); Z = k['Z']; kopf = {'g0': g0, 'n0': n0, 'gn': len(k['gp']), 'jn': [str(j) for j in k['J']], 'ziele': [str(n) for n in k['N']], 'voll': V, 'knochen': KN, 'teile': {}, 'paare': {}}
    D.d16('G', k['G'].T / .002); D.d16('ZV', Z[:V].transpose(0, 2, 1) / .002); I = [np.where(np.abs(z).max(1) > 1.5e-4)[0] for z in Z[V:]]; kopf['zl'] = [len(i) for i in I]; D.d16('ZI', np.concatenate(I)); D.d16('ZW', np.concatenate([Z[V + j][i].T.ravel() for j, i in enumerate(I)]) / .0005)
    uv = np.load(AUS + 'hautuv.npz')['uv']; X = k['VX'][1]; T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); N = normalen(VB[1][:NB], T)[k['gp']]; ao = verdeckt([Strahl(VB[1][:NB], T)], X, N, 48, 1.4, .012); ao = np.clip(ao * 255, 1, 255)[k['vp']]
    D.d16('kvp', k['vp']); D.d16('kuv', uv.T * 65535); i4, w4 = top4(k['W']); D.u8('kbi', i4.T); D.u8('kbw', w4.T); D.u8('kart', np.where(k['inn'], 2, np.where(k['reg'] <= 1, 0, 1))); D.u8('kao', ao)
    for l in range(5): D.d16(f'kL{l}', k[f'L{l}'])
    # Käfig der Hände für die Ich-Sicht (hand.py)
    hz = np.load(AUS + 'hand.npz'); gi = {int(g): i for i, g in enumerate(k['gp'])}; fehlt = [int(x) for x in np.concatenate([hz['L'], hz['R']]) if int(x) not in gi]; assert not fehlt, ('Käfigpunkte fehlen', len(fehlt)); D.d16('hd.L', [gi[int(x)] for x in hz['L']]); D.d16('hd.R', [gi[int(x)] for x in hz['R']]); D.d16('hd.Q', hz['Q']); D.d16('hd.u', hz['U'].reshape(-1, 2).T * 65535); D.u8('hd.p', hz['pal'] * 255); D.u8('hd.g', hz['ge']); D.u8('hd.s', hz['st'] * 255); kopf['hand'] = [len(hz['L']), len(hz['Q'])]; hf = json.load(open(AUS + 'handfarben.json'))
    ids = sorted(os.path.basename(f)[:-4] for f in glob.glob(AUS + 'roh/*.npz')); os.makedirs(ZIEL + 't', exist_ok=True)
    for id in ids:
        d = lade_teil(id); n = len(d['pos']); wl = np.unique(np.round(d['pos'], 4), axis=0, return_inverse=True)[1].ravel(); D.d16(id + '.r', d['r'].T); D.u8(id + '.w', np.round(d['w'][:, 1:].T * 255)); D.d16(id + '.o', d['off'].T / .0005); D.d16(id + '.u', np.clip(d['uv'], 0, 1).T * 65535); a, b = top4(d['W']); D.u8(id + '.bi', a.T); D.u8(id + '.bw', b.T); D.u8(id + '.ao', np.clip(d['ao'] * 255, 0, 255)); D.d16(id + '.g', wl); [D.d16(f'{id}.L{l}', d[f'L{l}']) for l in range(4)]
        if d['cov'].min() < 255: D.u8(id + '.c', d['cov'])
        if 'zus' in d: D.u8(id + '.z', d['zus'] * 255)
        kopf['teile'][id] = {'n': n, 'ng': int(wl.max() + 1), 'art': str(d['art']), 'f': int(d['sex']), 'rauh': float(d['rauh']), **({'hell': [round(float(q), 4) for q in d['hell']]} if 'hell' in d else {}), **({'info': json.loads(str(d['info']))} if 'info' in d else {}), **({'blatt': str(d['blatt'])} if 'blatt' in d else {})}
    P = alle(ids)
    with ProcessPoolExecutor(4) as ex:
        for (a, i), (s, v) in ex.map(_p, P.values()): D.u8(f'{a}|{i}.s', s); D.u8(f'{a}|{i}.v', np.packbits(v)); kopf['paare'][a + '|' + i] = [int(s.max()), round(float(v.mean()), 2)]
    print(kopf['paare']); fa = sorted({os.path.basename(f)[:-7] for f in glob.glob(AUS + 'roh/*_a.webp')}); kopf['farbe'] = fa; kopf['normale'] = sorted({os.path.basename(f)[:-7] for f in glob.glob(AUS + 'roh/*_n.webp')}); kopf['haut'] = {q: v[:3] + sum(hf[q], []) for q, v in json.load(open(AUS + 'haut.json')).items()}; kopf['arr'] = D.a; h = json.dumps(kopf, separators=(',', ':')).encode(); raw = b'CCL1' + np.uint32(len(h)).tobytes() + h + b''.join(D.b); z = gzip.compress(raw, 9); open(ZIEL + 'leute.bin', 'wb').write(z); print('roh', len(raw) // 1024, 'KB, gepackt', len(z) // 1024, 'KB')
    # nur die eigenen Bilder tauschen: Oberflächen (o_), Räume (r_) und Laub gehören anderen Werkstätten
    for f in glob.glob(ZIEL + 't/*.webp'):
        if not os.path.basename(f).startswith(('o_', 'r_', 'laub')): os.remove(f)
    for f in glob.glob(AUS + 't/*.webp') + glob.glob(AUS + 'roh/*.webp'): shutil.copy(f, ZIEL + 't/')
    os.system(f'du -sh {ZIEL}t; ls {ZIEL}t | wc -l')
