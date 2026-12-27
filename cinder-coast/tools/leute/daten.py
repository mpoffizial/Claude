# Liest die freien MakeHuman-Körperdaten (CC0, npm-Paket „ara3d-data“) und mischt daraus Körper.
# Ordner mit base.pack, targets.pack, proxies/, textures/ über die Umgebungsvariable MH angeben.
import gzip, json, os, struct
import numpy as np
A = os.environ.get('MH', '/tmp/claude-0/s/957379539502/scratchpad/ext/pk/ara3d-data/package/assets/')
TEX = A + 'textures/'
DT = {'Float32Array': '<f4', 'Uint32Array': '<u4', 'Int32Array': '<i4', 'Uint16Array': '<u2', 'Int16Array': '<i2', 'Uint8Array': 'u1', 'Int8Array': 'i1', 'f32': '<f4', 'u32': '<u4', 'i32': '<i4', 'u16': '<u2', 'i16': '<i2', 'u8': 'u1', 'i8': 'i1'}
def rd(f):
    b = open(A + f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    assert b[:4] == b'MHP1', f; n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    return h['meta'], {a['name']: np.frombuffer(b, DT[a['type']], a['length'], o + a['offset']) for a in h['arrays']}
BM, BA = rd('base.pack')
V0 = BA['positions'].reshape(-1, 3).astype(np.float64)                      # Dezimeter, y oben, Blick nach +z
F = BA['faceVerts'].reshape(-1, 4).astype(int); FU = BA['faceUVs'].reshape(-1, 4).astype(int); UV = BA['uvs'].reshape(-1, 2).astype(np.float64)
NB = 13380                                                                  # Körperpunkte, danach folgt unsichtbare Hilfsgeometrie
_tm, _ta = rd('targets.pack'); TM = _tm['targets']; _c = {}
def target(name):
    if name not in _c:
        o, n, q = TM[name]; g = lambda c: ((np.cumsum((_ta[c + 'lo'][o:o + n].astype(np.int64) | (_ta[c + 'hi'][o:o + n].astype(np.int64) << 8))) + 32768) % 65536 - 32768)
        _c[name] = (np.cumsum(_ta['idx'][o:o + n].astype(int)), np.stack([g(c) for c in 'xyz'], 1) * q)
    return _c[name]
def teile(x, n=('min', 'average', 'max')): return [(n[0], 1 - x * 2), (n[1], x * 2)] if x < .5 else [(n[1], 2 - x * 2), (n[2], x * 2 - 1)]
def makro(p):
    W = {}; a = p.get('age', 0.)
    def add(k, w):
        if abs(w) > 1e-4 and k in TM: W[k] = W.get(k, 0) + w
    for gn, gw in (('female', 1 - p['male']), ('male', p['male'])):
        for an, aw in (('young', 1 - a), ('old', a)):
            for e, ew in p.get('eth', {'caucasian': 1}).items(): add(f'macrodetails/{e}-{gn}-{an}', gw * aw * ew)
            for mn, mw in teile(p.get('muscle', .5)):
                for wn, ww in teile(p.get('weight', .5)):
                    w = gw * aw * mw * ww; add(f'macrodetails/universal-{gn}-{an}-{mn}muscle-{wn}weight', w)
            q = p.get('prop', .5); add(f'macrodetails/proportions/{gn}-young-averagemuscle-averageweight-' + ('idealproportions' if q > .5 else 'uncommonproportions'), gw * aw * abs(q - .5) * 2)
            if gn == 'female':
                for cn, cw in teile(p.get('cup', .5)): add(f'breast/female-young-averagemuscle-averageweight-{cn}cup-averagefirmness', gw * cw)
    return W
def koerper(p):
    W = makro(p)
    for k, w in p.get('t', {}).items(): W[k] = W.get(k, 0) + w
    v = V0.copy()
    for k, w in W.items(): i, d = target(k); v[i] += d * w
    return v
def gelenke(v): return {k: v[i].mean(0) for k, i in BM['joints'].items()}
def prox(name, v):
    m, a = rd('proxies/' + name + '.pack'); n = m['vertexCount']; r = a['refs'].reshape(n, 3).astype(int); w = a['weights'].reshape(n, 3).astype(float); o = a['offsets'].reshape(n, 3).astype(float); s = np.ones(3)
    for x in range(3):
        if m['scale'][x]: i, j, d = m['scale'][x]; s[x] = abs(v[i][x] - v[j][x]) / d
    pos = (v[r] * w[:, :, None]).sum(1) + o * s; fs = a['faceSizes'].astype(int); st = np.concatenate([[0], np.cumsum(fs)])[:-1]; fv = a['faceVerts'].astype(int); fu = a['faceUVs'].astype(int); T = []; TU = []
    for q, k in zip(st, fs):
        for i in range(1, k - 1): T.append((fv[q], fv[q + i], fv[q + i + 1])); TU.append((fu[q], fu[q + i], fu[q + i + 1]))
    return dict(pos=pos, tri=np.array(T), tu=np.array(TU), uv=a['uvs'].reshape(-1, 2).astype(float), refs=r, w=w)
MITTEL = {1: dict(male=1, age=.1, muscle=.5, weight=.5, prop=.6, eth={'caucasian': .4, 'african': .3, 'asian': .3}), 0: dict(male=0, age=.1, muscle=.5, weight=.5, prop=.6, cup=.45, eth={'caucasian': .4, 'african': .3, 'asian': .3})}
# Hautgewichte je Grundpunkt auf die Knochen der Spielfiguren zusammengefasst
KN = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'fingL', 'clavR', 'armR', 'foreR', 'handR', 'fingR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR', 'foreTwL', 'foreTwR', 'armTwL', 'armTwR'] + [f'f{f}{s}{h}' for h in 'LR' for f in range(1, 6) for s in range(1, 4)] + ['jaw', 'eyeL', 'eyeR', 'lidUL', 'lidUR', 'lidLL', 'lidLR', 'browIL', 'browIR', 'browOL', 'browOR', 'mouthL', 'mouthR', 'lipU', 'lipD']
KI = {k: i for i, k in enumerate(KN)}
def _map(b):
    s = b[-1] if b.endswith(('.L', '.R')) else ''; n = b[:-2] if s else b
    if n in ('root', 'pelvis', 'spine05'): return 'hips'
    if n in ('spine04', 'spine03'): return 'spine'
    if n in ('spine02', 'spine01', 'breast'): return 'chest'
    if n in ('neck01', 'neck02'): return 'neck'
    if n in ('clavicle', 'shoulder01'): return 'clav' + s
    if n == 'upperarm01': return 'armTw' + s
    if n == 'upperarm02': return 'arm' + s
    if n == 'lowerarm01': return 'fore' + s
    if n == 'lowerarm02': return 'foreTw' + s
    if n == 'wrist' or n.startswith('metacarpal'): return 'hand' + s
    if n.startswith('finger'): return f'f{n[6]}{n[8]}{s}'
    if n.startswith('upperleg'): return 'thigh' + s
    if n.startswith('lowerleg'): return 'shin' + s
    if n == 'foot': return 'foot' + s
    if n.startswith('toe'): return 'toe' + s
    if n == 'jaw' or n.startswith('tongue') or n == 'special04': return 'jaw'
    if n == 'eye': return 'eye' + s
    if n == 'orbicularis03': return 'lidU' + s
    if n == 'orbicularis04': return 'lidL' + s
    if n in ('oculi01', 'oculi02'): return 'browI' + s
    if n in ('temporalis02', 'temporalis01'): return 'browO' + s
    if n in ('risorius03', 'oris04', 'oris07', 'risorius02'): return ('mouth' + s) if n != 'risorius02' else 'head'
    if n in ('oris05', 'oris06') and not s: return 'lipU'
    if n in ('oris01', 'oris02') and not s: return 'lipD'
    if n in ('oris03',): return 'lipD'
    if n in ('oris06',): return 'lipU'
    return 'head'
BN = [b['name'] for b in BM['bones']]
def gewichte():
    W = np.zeros((len(V0), len(KN)), np.float32); off = BA['wOff'].astype(int); bo = BA['wBone'].astype(int); va = BA['wVal'].astype(float); mp = [KI[_map(b)] for b in BN]
    if len(off) == len(V0) + 1:
        for v in range(len(V0)):
            for k in range(off[v], off[v + 1]): W[v, mp[bo[k]]] += va[k]
    s = W.sum(1, keepdims=True); return W / np.where(s > 0, s, 1), s[:, 0]
