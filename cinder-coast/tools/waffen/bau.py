# Baut Waffen, Werkzeuge und Kleinteile: python bau.py <Ziel models.json> [namen…]   (ohne Namen: alle; KERNE = Prozesse; NEU=1: Ziel enthält nur diese Modelle)
import sys, os, json, re, time, multiprocessing as mp
from werk import *
from netz import einfach, sauber, verdeckung, packe
import importlib
ART = {}
for d in ('waffen1', 'waffen2', 'waffen3', 'waffen4'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), d + '.py')): M_ = importlib.import_module(d); ART.update({k: getattr(M_, k) for k in getattr(M_, 'LISTE')})
SK = 0.02 # Rechenmaß: 1 mm = 0,02, damit die für Autos gebauten Netzwerkzeuge in ihrem Bereich arbeiten
def baue(a):
    name, L = a; t = time.time(); T = ART[name](L); out, text = {}, []; Q = {}
    for k, b in T.items(): q = b.fertig(); Q[k] = Netz(q.V * SK, q.N, q.T, q.m, q.G, q.b)
    for k, q in Q.items():
        roh = len(q.T); fest = np.isin(q.m, (Mo.gravur, Mo.gravurd, Mo.etikett, Mo.schirm)); A, B = (Netz(q.V, q.N, q.T[f], q.m[f], q.G, q.b[f]) for f in (~fest, fest)); f = (.00022, .0032)[L]
        v = einfach(A, 1, f, wn=(.012, .02)[L], wg=(.006, 0)[L], zelle=99.0); v = sauber(eins([v, B])) if fest.any() else sauber(v); v.vb = np.zeros(len(v.V), int); v.b[:] = 0
        r_ = [x for j, x in Q.items() if j != k] if k not in ('.mag', '.geschoss') else []; W = dict(extra=eins(r_) if r_ else None, n=[72, 32][L], weit=.62, boden=False, mitte=True, klar=(Mo.glas,), hell=(), fuge=-1)
        if L == 0: v, ao = verdeckung(v, fein=dict(runden=3, lang=.15, stufe=.15), **W)
        else: ao = verdeckung(v, **W)
        ao = np.where(np.isin(v.vm, (Mo.rotlicht, Mo.tuerkis, Mo.schirm)), 1, ao); v.V = v.V * (.001 / SK); r = packe(v, ao); r['id'] = 'w.' + name + k + (f'@{L}' if L else ''); out[r['id']] = r; text.append(f"{r['id']:20s} {roh:6d} -> {r['t']:6d}  {r['n']:6d} Punkte  {'[' + ' '.join('%.3f' % x for x in r['lo']) + ']–[' + ' '.join('%.3f' % x for x in r['hi']) + ']'}")
    return out, '\n'.join(text) + f'   {time.time() - t:4.1f} s'
if __name__ == '__main__':
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'render', 'weaponMaterial.js')).read(); m = re.search(r"WSTOFF = '([^']+)'", js); assert m and m[1].split() == NAMEN, 'Materialliste in weaponMaterial.js weicht ab'
    ziel = sys.argv[1]; namen = sys.argv[2:] or list(ART); jobs = [(n, L) for n in namen for L in (0, 1)]; t = time.time(); out = {}
    with mp.Pool(int(os.environ.get('KERNE', 4))) as p:
        for r, s in p.imap_unordered(baue, jobs, chunksize=1): out.update(r); print(s, flush=True)
    import importlib.util as iu; sp = iu.spec_from_file_location('autopack', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'autos', 'pack.py')); ap = iu.module_from_spec(sp); sp.loader.exec_module(ap); neu = {k: ap.packen(r) for k, r in sorted(out.items())}
    if os.environ.get('NEU'): json.dump(neu, open(ziel, 'w')); print('%.2f MB' % (os.path.getsize(ziel) / 1e6)); sys.exit()
    alt = [z.rstrip(',\n') for z in open(ziel).read().split('\n') if z.startswith('{')]; kopf, alt = alt[0], alt[1:]; ids = [z[7:z.index('"', 7)] for z in alt]; weg = lambda i: any(i == 'w.' + n or i.startswith(('w.' + n + '.', 'w.' + n + '@')) for n in namen); alt = [z for i, z in zip(ids, alt) if not weg(i)]
    open(ziel, 'w').write('[\n' + ',\n'.join([kopf] + alt + [json.dumps(r, separators=(',', ':')) for r in neu.values()]) + '\n]\n'); print(len(alt) + len(neu), 'Modelle; Waffen %.2f MB, gesamt %.2f MB, %.0f s' % (sum(len(r['bytes']) for r in neu.values()) / 1e6, os.path.getsize(ziel) / 1e6, time.time() - t))
