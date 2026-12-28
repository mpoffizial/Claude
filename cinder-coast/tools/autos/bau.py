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
def baue_krad(lod=0): # Motorrad: feste und bewegte Teile getrennt (vorn lenkt, unten federt, schwinge dreht, staender klappt); ab lod 1 ein Stück
    import krad2 as K
    t = time.time(); T = {k: getattr(K, n)(lod) for k, n in (('', 'rumpf'), ('.v', 'vorn'), ('.u', 'unten'), ('.s', 'schwinge'))}; o = {}
    if lod: v = einfach(eins(list(T.values())), {1: 7800, 2: 1700}[lod], {1: 0.0035, 2: 0.022}[lod], 0.04, L=2); o[''] = packe(v, verdeckung(v, n=24, weit=0.5))
    else:
        T['.t'] = K.staender(0); r = [K.rad_v(1).bewegt(np.eye(3), K.VA * .001), K.rad_h(1).bewegt(np.eye(3), K.HA * .001)]
        for k, q in T.items(): v = einfach(q, {'': 52000, '.v': 32000, '.u': 13000, '.s': 26000, '.t': 1500}[k], 0.0006, 0.05, L=2); g = eins([x for j, x in T.items() if j != k and j != '.t'] + r); o[k] = packe(v, verdeckung(v, g, n=40, weit=0.35))
    print('libelle', lod, ' '.join('%s P %d D %d' % (k or 'rumpf', r['n'], r['t']) for k, r in o.items()), '%.1fs' % (time.time() - t), flush=True)
    return o, dict(axles=[.730, -.690], Rw=.310, W=.80, H=1.12, wheel='kradv', wheel2='kradh', wx=0, auge=[0, 1.5, -.03], krad=dict(kopf=[round(float(x) * .001, 5) for x in K.S0[1:]], achse=[round(float(x), 6) for x in K.A[1:]], lager=[.430, -.190], staender=[.118, .262, -.112]))
def baue_boot(lod=0): # Motorboot: fester Rumpf, Cockpit, Außenborder und Lenkrad getrennt; ab lod 1 ein Stück
    import moewe as B
    t = time.time(); T = B.moewe(lod); o = {}; lage = {'.l': (drehung('x', .66), (-.4, .905, .33))}
    if lod: v = einfach(eins([q.bewegt(*lage[k]) if k in lage else q for k, q in T.items() if lod == 1 or k != '.l']), {1: 9800, 2: 2000}[lod], {1: .006, 2: .035}[lod], .04, L=7.5); o[''] = packe(v, verdeckung(v, n=24, weit=.8, boden=False))
    else:
        for k, q in T.items(): v = einfach(q, {'': 36000, '.i': 52000, '.m': 11000, '.l': 3400}[k], .0006, .05, L=7.5); g = eins([x for j, x in T.items() if j != k and j != '.l']) if k != '.l' else None; o[k] = packe(v, verdeckung(v, g, n=40, weit=.6, boden=False))
    print('moewe', lod, ' '.join('%s P %d D %d' % (k or 'rumpf', r['n'], r['t']) for k, r in o.items()), '%.1fs' % (time.time() - t), flush=True)
    return o, dict(axles=[1, -1], Rw=.3, W=2.42, H=1.2, lenk=[.905, .33, .66], auge=[-.4, 1.33, -.10], schiff=dict(motor=[0, .45, -3.48]), teile={'.l': [-.4, .905, .33, .66]})
def baue_heli(lod=0): # Hubschrauber: Zelle, Kabine und beide Rotoren getrennt; ab lod 1 Zelle und Kabine in einem Stück, die Rotoren drehen immer für sich
    import segler as B
    t = time.time(); T = B.segler(lod); o = {}; NR, NH = tuple(B.NABE * .001), tuple(B.HECKR * .001)
    if lod:
        v = einfach(eins([T[''], T['.i']]) if lod == 1 else T[''], {1: 13000, 2: 1900}[lod], {1: .006, 2: .035}[lod], .04, L=7.5); v = sauber(eins([v, T['.kufen']])) if lod == 2 else v; o[''] = packe(v, verdeckung(v, n=24, weit=.8, boden=False))
        for k, z in (('.r', {1: 500, 2: 60}), ('.b', {1: 700, 2: 160}), ('.h', {1: 160, 2: 40}), ('.g', {1: 160, 2: 60})): v = einfach(T[k], z[lod], {1: .006, 2: .03}[lod], .04, L=5.); o[k] = packe(v, verdeckung(v, n=24, weit=.5, boden=False))
    else:
        fest_ = {'': eins([T['.i'], T['.r'].bewegt(np.eye(3), NR), T['.h'].bewegt(np.eye(3), NH)]), '.i': T[''], '.r': eins([T['.b'], T[''].bewegt(np.eye(3), tuple(-x for x in NR))]), '.b': T['.r'], '.h': T['.g'], '.g': T['.h'], '.s': None, '.k': None, '.p': None}
        for k, q in T.items(): v = einfach(q, {'': 72000, '.i': 56000, '.r': 12000, '.b': 4200, '.h': 2200, '.g': 900, '.s': 1800, '.k': 1600, '.p': 3400}[k], .0005, .05, L=7.5); o[k] = packe(v, verdeckung(v, fest_[k], n=40, weit=.6, boden=False))
    print('kolibri', lod, ' '.join('%s P %d D %d' % (k or 'rumpf', r['n'], r['t']) for k, r in o.items()), '%.1fs' % (time.time() - t), flush=True)
    r_ = lambda a: [round(float(x), 4) for x in a]; return o, dict(axles=[1, -1], Rw=.3, W=2.2, H=3.1, auge=[-.335, 1.615, .47], heli=dict(r=r_(NR), h=r_(NH), R=4.9, Rh=.79, s=r_(B.KNUEPPEL * .001), k=[r_(x * .001) for x in B.HEBEL]), teile={'.r': r_(NR) + [0], '.b': r_(NR) + [0], '.h': r_(NH) + [0], '.g': r_(NH) + [0], '.s': r_(B.KNUEPPEL * [-.001, .001, .001]) + [0], '.k': r_(B.HEBEL[0] * .001) + [0]})
def baue_segel(lod=0): # Segelyacht: Rumpf, stehendes Gut, gepackte Segel, gesetzte Segel, Bordteil der Leinen, Namen; ab lod 1 je ein Stück für Liegeplatz und Fahrt
    import segel as B
    t = time.time(); T = B.segel(lod); o = {}
    if lod:
        for k, L in (('', ['', '.r', '.p']), ('.f', ['', '.r', '.s'])): v = einfach(eins([T[j] for j in L] + ([B.leinen(1)] if lod == 1 and not k else [])), {1: 7600, 2: 1900}[lod], {1: .004, 2: .012}[lod], .04, L=7.5); o[k] = packe(v, verdeckung(v, n=24, weit=.8, boden=False))
        if lod == 1:
            for k, q in (('.k', B.stegklampe(1)), ('.z', B.stegsaeule(1))): v = sauber(q); o[k] = packe(v, verdeckung(v, n=24, weit=.3, boden=False))
    else:
        T['.l'] = B.leinen(0); T['.k'] = B.stegklampe(0); T['.z'] = B.stegsaeule(0); T.update({'.n%d' % i: B.name(i) for i in range(len(B.NAMEN))})
        rest = {'': [T['.r'], T['.p']], '.r': [T['']], '.p': [T[''], T['.r']], '.l': [T['']]}
        for k, q in T.items(): v = einfach(q, {'': 60000, '.r': 9000, '.p': 26000, '.s': 9000}.get(k, 9000), .0004, .05, L=7.5); o[k] = packe(v, verdeckung(v, eins(rest[k]) if k in rest else None, n=40, weit=.6, boden=False))
    print('segel', lod, ' '.join('%s P %d D %d' % (k or 'rumpf', r['n'], r['t']) for k, r in o.items()), '%.1fs' % (time.time() - t), flush=True); return {(k + '@%d' % lod if lod else k): r for k, r in o.items()}
def baue_kradrad(name, lod=0):
    import krad2 as K
    t = time.time(); q = {'kradv': K.rad_v, 'kradh': K.rad_h}[name](lod); v = einfach(q, {0: 18000, 1: 1500, 2: 340}[lod], {0: .0005, 1: .003, 2: .009}[lod], {0: .06, 1: .03, 2: .02}[lod], L=.62); r = packe(v, verdeckung(v, n=40, weit=.12, boden=False)); print('rad.' + name, lod, 'P', r['n'], 'D', r['t'], 'roh', len(q.T), '%.1fs' % (time.time() - t), flush=True); return r
def baue(name, lod=0, roh=False): # liefert {'': Karosserie, 'i': Innenraum (nur lod 0)}
    t = time.time(); w, meta = AUTOS[name](lod); schilder(name, w); h = w.fertig(); re = getattr(w, 'rechts', None); h2 = re.fertig() if re else h; w.q = sauber(eins([h, h2.spiegel()] + w.ganz)); w.teil = []; o = {}
    if hasattr(w, 'nach') and lod < 2: w.nach(w)
    ih = [q for q in w.innenh]; inn = eins(ih + [q.spiegel() for q in ih] + w.innen) if ih or w.innen else None; t1 = time.time()
    if lod: w.q = eins([w.q] + ([inn] if inn is not None else [])); inn = None
    f = {0: (0.001, 0.09, 0.07), 1: (0.0035, 0.05, 0.15), 2: (0.014, 0.05, 0.2)}[lod]; z = getattr(w, 'ziel', ZIEL)[lod]
    voll = sauber(w.q) if roh else einfach(w.q, 2 * z, f[0], f[1], rw=f[2]); I = None if inn is None else sauber(inn) if roh else einfach(inn, 38000, 0.0007, 0.05)
    o[''] = packe(voll, np.ones(len(voll.V))) if roh else packe(*verdeckung(voll, I, n=40, weit=0.7, fein=True)) if lod == 0 else packe(voll, verdeckung(voll, I, n=24, weit=0.7))
    if I is not None: o['@i'] = packe(I, np.ones(len(I.V))) if roh else packe(*verdeckung(I, voll, n=48, weit=0.6, fein=True))
    print(name, lod, ' '.join('%s P %d D %d KB %d' % (k, r['n'], r['t'], len(r['bytes']) * 3 // 4096) for k, r in o.items()), 'form %.1fs gesamt %.1fs' % (t1 - t, time.time() - t), flush=True); meta['wisch'] = getattr(w, 'wisch', []); return o, meta
if __name__ == '__main__':
    out = {}; mt = {}
    for a in sys.argv[2:]:
        n, _, l = a.partition('@')
        if n.startswith('rad.krad'): out[a] = baue_kradrad(n[4:], int(l or 0)); continue
        if n.startswith('rad.'): out[a] = baue_rad(n[4:], int(l or 0)); continue
        if n.startswith('in.'): out[a] = baue_teil(n[3:], int(l or 0)); continue
        if n == 'segel': out.update({n + k: v for k, v in baue_segel(int(l or 0)).items()}); continue
        r, m = baue_krad(int(l or 0)) if n == 'libelle' else baue_boot(int(l or 0)) if n == 'moewe' else baue_heli(int(l or 0)) if n == 'kolibri' else baue(n, int(l or 0), bool(os.environ.get('ROH'))); mt[n] = m
        for k, v in r.items(): out[a + k] = v
    json.dump(out, open(sys.argv[1], 'w')); json.dump(mt, open(sys.argv[1] + '.meta', 'w'))
