# Baut Fahrzeuge: python bau.py <ziel.json> name[@lod] ... ; ROH=1 ohne Vereinfachung
import sys, json, os, time
from form import *; from autos import AUTOS, schilder
RZIEL = {0: (0.0008, 0.09, 4200), 1: (0.0035, 0.03, 800), 2: (0.010, 0.02, 220)}
def baue_rad(name, lod=0):
    from raeder import rad, bremse
    t = time.time(); q = bremse(lod) if name == 'bremse' else rad(name, lod); f, wn, z = RZIEL[lod]; v = einfach(q, z, f, wn, L=0.67 if name != 'bremse' else 0.4); r = packe(v, verdeckung(v, n=40, weit=0.12, boden=False)); print('rad.' + name, lod, 'P', r['n'], 'D', r['t'], 'roh', len(q.T), '%.1fs' % (time.time() - t), flush=True); return r
TEILE = {}
def baue_teil(name, lod=0):
    import innen as I
    t = time.time(); q = {'lenkrad': lambda: I.lenkrad(lod), 'lenkrad_k': lambda: I.lenkrad_alt(lod), 'lenkrad_g': lambda: I.lenkrad_alt(lod, True), 'seat': lambda: I.sitz(lod), 'sportsitz': lambda: I.sitz(lod, 'sport'), 'bank': lambda: I.bank(0.66, lod), 'dash': lambda: I.brett(lod, 0.74), 'dash_k': lambda: I.brett(lod, 0.70, stil='klassik')}[name](); v = einfach(q, 200, {0: 0.0012 if 'lenk' not in name else 0.0005, 1: 0.005}[lod], 0.05); r = packe(v, verdeckung(v, n=40, weit=0.25, boden=False)); print('in.' + name, lod, 'P', r['n'], 'D', r['t'], 'roh', len(q.T), '%.1fs' % (time.time() - t), flush=True); return r
ZIEL = {0: 25000, 1: 5200, 2: 1100}
def baue(name, lod=0, roh=False): # liefert {'': Karosserie, 'i': Innenraum (nur lod 0)}
    t = time.time(); w, meta = AUTOS[name](lod); schilder(name, w); h = w.fertig(); re = getattr(w, 'rechts', None); h2 = re.fertig() if re else h; w.q = sauber(eins([h, h2.spiegel()] + w.ganz)); w.teil = []; o = {}
    if hasattr(w, 'nach') and lod < 2: w.nach(w)
    ih = [q for q in w.innenh]; inn = eins(ih + [q.spiegel() for q in ih] + w.innen) if ih or w.innen else None; t1 = time.time()
    if lod: w.q = eins([w.q] + ([inn] if inn is not None else [])); inn = None
    f = {0: (0.001, 0.09, 0.07), 1: (0.0035, 0.05, 0.15), 2: (0.014, 0.05, 0.2)}[lod]; z = getattr(w, 'ziel', ZIEL)[lod]
    voll = sauber(w.q) if roh else einfach(w.q, 2 * z, f[0], f[1], rw=f[2]); I = None if inn is None else sauber(inn) if roh else einfach(inn, 38000, 0.0007, 0.05)
    o[''] = packe(voll, np.ones(len(voll.V))) if roh else packe(*verdeckung(voll, I, n=40, weit=0.7, fein=True)) if lod == 0 else packe(voll, verdeckung(voll, I, n=24, weit=0.7))
    if I is not None: o['@i'] = packe(I, np.ones(len(I.V))) if roh else packe(*verdeckung(I, voll, n=48, weit=0.6, fein=True))
    print(name, lod, ' '.join('%s P %d D %d KB %d' % (k, r['n'], r['t'], len(r['bytes']) * 3 // 4096) for k, r in o.items()), 'form %.1fs gesamt %.1fs' % (t1 - t, time.time() - t), flush=True); return o, meta
if __name__ == '__main__':
    out = {}; mt = {}
    for a in sys.argv[2:]:
        n, _, l = a.partition('@')
        if n.startswith('rad.'): out[a] = baue_rad(n[4:], int(l or 0)); continue
        if n.startswith('in.'): out[a] = baue_teil(n[3:], int(l or 0)); continue
        r, m = baue(n, int(l or 0), bool(os.environ.get('ROH'))); mt[n] = m
        for k, v in r.items(): out[a + k] = v
    json.dump(out, open(sys.argv[1], 'w')); json.dump(mt, open(sys.argv[1] + '.meta', 'w'))
