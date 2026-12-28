# Bündelt alle Modelle für das Spiel: python pack.py <Basis models.json> <Ordner mit gebauten Autos> <Ziel models.json>
# Format 2: Punkte in Reihenfolge der Dreiecke, Differenzen in Byte-Ebenen, Deflate, Base64 (Gegenstück: src/render/models.js decode)
import sys, json, glob, os, base64, zlib
import numpy as np, meshoptimizer as mo
def ebenen(D, bits=16): # Differenzen je Spalte, Vorzeichen ins unterste Bit, dann Bytes trennen
    D = np.diff(D.astype(np.int64), axis=0, prepend=0); m = 1 << bits; D = (D + m // 2) % m - m // 2; Z = np.where(D >= 0, D * 2, -D * 2 - 1); return b''.join(((Z[:, a] >> s) & 255).astype(np.uint8).tobytes() for a in range(D.shape[1]) for s in range(0, bits, 8))
def lesen(r):
    if r.get('z'): raise SystemExit('schon gepackt: ' + r['id'])
    b = base64.b64decode(r['bytes']); n, t = r['n'], r['t'] * 3; o = 0; f = lambda d, k, c: (np.frombuffer(b, d, k * c, o).reshape(k, c) if c > 1 else np.frombuffer(b, d, k, o))
    P = f('<u2', n, 3); o += n * 6; N = f('<i2', n, 2); o += n * 4; M = f('u1', n, 1); o += n; A = f('u1', n, 1); o += n; G = None
    if r.get('skin'): o += n * 8
    if r.get('gl'): G = f('u1', n, 2); o += n * 2
    return P, N, M, A, G, f('<u4' if r['wide'] else '<u2', t, 1).astype(np.uint32)
def packen(r):
    P, N, M, A, G, I = lesen(r); n = r['n']; J = np.zeros_like(I); mo.optimize_vertex_cache(J, I, len(I), n); _, first = np.unique(J, return_index=True); od = J[np.sort(first)]; neu = np.full(n, -1, np.int64); neu[od] = np.arange(len(od)); I = neu[J]; P, N, M, A = P[od], N[od], M[od], A[od]; n = len(od)
    # Dreiecke: Abstand zum bisher höchsten Punkt; 0 = neuer Punkt
    h = np.maximum.accumulate(np.concatenate([[-1], I[:-1]])) + 1; C = h - I; assert C.min() >= 0
    Nq = np.clip(np.round(N / 32767 * 2047), -2047, 2047).astype(np.int64); g = b'' if G is None else ebenen(G[od], 8)
    b = ebenen(P) + ebenen(Nq) + M.tobytes() + ebenen(A[:, None], 8) + g + b''.join(((C >> s) & 255).astype(np.uint8).tobytes() for s in (0, 8, 16)); c = zlib.compressobj(9, zlib.DEFLATED, 15, 9); z = c.compress(b) + c.flush()
    return dict(id=r['id'], n=n, t=len(I) // 3, lo=r['lo'], hi=r['hi'], gl=int(G is not None), z=len(b), bytes=base64.b64encode(z).decode())
if __name__ == '__main__':
    basis, ord_, ziel = sys.argv[1:4]; L = {r['id']: r for r in json.load(open(basis))}; meta = L.pop('_meta')['cars']; L = {k: r for k, r in L.items() if not k.startswith(('o.', 'k.', 'h.'))}; alt = sum(len(r['bytes']) for r in L.values())
    for p in sorted(glob.glob(os.path.join(ord_, '*.json'))):
        D = json.load(open(p)); mt = json.load(open(p + '.meta')) if os.path.exists(p + '.meta') else {}
        for k, r in D.items(): L[k] = {**r, 'id': k}
        for k, m in mt.items(): meta[k] = {**{q: v for q, v in meta.get(k, {}).items() if q in ('wx',)}, **m, 'neu': 1}
    # Straßenmöbel (m.*) und Waffen (w.*) bauen eigene Werkstätten: vorhandene aus dem Ziel übernehmen
    if os.path.exists(ziel):
        Z = json.load(open(ziel))
        if any(r['id'].startswith('w.') for r in Z): L = {k: r for k, r in L.items() if not k.startswith('w.')}
        for r in Z:
            if r['id'].startswith(('m.', 'w.')) and r['id'] not in L: L[r['id']] = r
    neu = [packen(r) if not r.get('z') else r for r in L.values()]; open(ziel, 'w').write('[\n' + ',\n'.join([json.dumps({'id': '_meta', 'cars': meta}, separators=(',', ':'))] + [json.dumps(r, separators=(',', ':')) for r in neu]) + '\n]\n')
    print(len(neu), 'Modelle', 'roh %.1f MB' % (sum(r['z'] for r in neu) / 1e6), 'gepackt %.1f MB' % (os.path.getsize(ziel) / 1e6))
