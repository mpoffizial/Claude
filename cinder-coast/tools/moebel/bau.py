# Baut die Straßenmöbel: python bau.py <Ziel models.json> [namen…]   (ohne Namen: alle; KERNE = Prozesse; ORD = Zwischenordner)
import sys, os, json, re, time, multiprocessing as mp
from stoff import *
import moebel1, moebel2, moebel3, haus1, haus2, haus3, haus4
# Name: (Funktion, Fehlergrenze je Stufe in m, Reichweite der Verdeckung, Bodenkontakt)
F = lambda m, *n: {k: getattr(m, k) for k in n}
ART = {**F(moebel1, 'bank', 'bank2', 'lampeA', 'lampeW', 'lampeP', 'lampeD', 'lampeB', 'lampeC', 'eimer', 'eimer2', 'hydrant', 'brief', 'zeitung', 'kuebelG', 'kuebelK', 'parkuhr', 'trog', 'topf'), 'kasten': moebel1.kasten_, **F(moebel2, 'roller', 'fahrrad', 'buegel', 'halt', 'strschild', 'wegweiser', 'plakat', 'ampelA', 'ampelW', 'poller', 'ring', 'tisch', 'stuhl', 'sessel', 'schirm', 'strandschirm', 'liege', 'handtuch', 'brett'), **F(moebel3, 'kiosk', 'stand', 'container', 'muell', 'palette', 'paletten', 'turm', 'leitplanke', 'leitpfosten', 'strommast', 'baumscheibe', 'korb', 'aufsteller', 'fahne'), **F(haus1, *haus1.ARTEN), **F(haus2, *haus2.ARTEN), **F(haus3, *haus3.ARTEN), **F(haus4, *haus4.ARTEN)}
FEHLER = (.0005, .003, .011)
def baue(a):
    name, L = a; t = time.time(); b = Bau(L, 7); ART[name](b); q = b.fertig()
    if b.wand: q.T, q.m, q.b = (lambda k: (q.T[k], q.m[k], q.b[k]))(~((q.V[q.T][:, :, 2].max(1) < 6e-4) & (q.N[q.T][:, :, 2].mean(1) < -.9))) # Rückseiten an der Wand
    roh = len(q.T); sp = float(np.ptp(q.V, axis=0).max()); f = FEHLER[L] * np.clip(sp / 1.6, .6, 3.2 if L else 1.6)
    # Bildflächen und Glas bleiben unverändert, der Rest wird vereinfacht
    fest = np.isin(q.m, (Mo.schild, Mo.schild2, Mo.plakat, Mo.plakat2, Mo.papier, Mo.kreide, Mo.schirm, Mo.eis, Mo.glas, Mo.glasm, Mo.tafel, Mo.pv, Mo.uhr, Mo.anzeige)); A = Netz(q.V, q.N, q.T[~fest], q.m[~fest], q.G, q.b[~fest]); B = Netz(q.V, q.N, q.T[fest], q.m[fest], q.G, q.b[fest]); v = einfach(A, 1, f, wn=.02, wg=.0, zelle=9.0)
    if fest.any(): v = netz.sauber(eins([v, B]))
    else: v = netz.sauber(v)
    # Verdeckung: Glas wirft keinen Schatten; auf der feinsten Stufe werden Flächen mit Schattenverlauf geteilt
    v.vb = np.zeros(len(v.V), int); v.b[:] = 0; W_ = dict(extra=Netz(np.array([[-40., -40, 0], [40, -40, 0], [40, 40, 0], [-40, 40, 0]]), np.tile([0., 0, 1], (4, 1)), [[0, 1, 2], [0, 2, 3]]) if b.wand else None, n=[64, 40, 32][L], weit=float(np.clip(sp * .22, .18, .8)), boden=b.boden, mitte=True, klar=(Mo.glas, Mo.glasm), hell=(), fuge=-1)
    if L == 0: v, ao = verdeckung(v, fein=dict(runden=getattr(b, 'runden', 3), lang=max(.12, sp * .05), stufe=getattr(b, 'stufe', .13)), **W_)
    else: ao = verdeckung(v, **W_)
    ao = np.where(np.isin(v.vm, (Mo.led, Mo.milch, Mo.glas, Mo.glasm, Mo.schirm)), 1, ao)
    r = packe(v, ao); r['id'] = 'm.' + name + (f'@{L}' if L else ''); r['s'] = b.s; return r, f"{r['id']:16s} {roh:6d} -> {r['t']:6d}  {r['n']:6d} Punkte  {time.time() - t:5.1f} s"
if __name__ == '__main__':
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'render', 'moebel.js')).read(); assert re.search(r"STOFF = '([^']+)'", js)[1].split() == NAMEN, 'Materialliste in moebel.js weicht ab'; assert set(re.search(r"ARTEN = '([^']+)'", js)[1].split()) == set(ART), 'Artenliste in moebel.js weicht ab'
    ziel = sys.argv[1]; namen = sys.argv[2:] or list(ART); jobs = [(n, L) for n in namen for L in range(3)]; jobs.sort(key=lambda j: (j[0] not in ('kiosk', 'stand', 'turm', 'halt', 'container', 'fahrrad'), j[1])); t = time.time(); out = {}
    with mp.Pool(int(os.environ.get('KERNE', 4))) as p:
        for r, s in p.imap_unordered(baue, jobs, chunksize=1): out[r['id']] = r; print(s, flush=True)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'autos')); import importlib.util as iu; sp = iu.spec_from_file_location('autopack', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'autos', 'pack.py')); ap = iu.module_from_spec(sp); sp.loader.exec_module(ap)
    alt = [z.rstrip(',\n') for z in open(ziel).read().split('\n') if z.startswith('{')]; kopf, alt = alt[0], [z for z in alt[1:]]; weg = {f'm.{n}{e}' for n in namen for e in ('', '@1', '@2')}; ids = [json.loads(z)['id'] if len(z) < 400 else z[7:z.index('"', 7)] for z in alt]; alt = [z for i, z in zip(ids, alt) if i not in weg]; pk = lambda r: {**ap.packen(r), **({'s': [round(float(v), 4) for v in r['s']]} if r['s'] else {})}; neu = [json.dumps(pk(r), separators=(',', ':')) for _, r in sorted(out.items())]; open(ziel, 'w').write('[\n' + ',\n'.join([kopf] + alt + neu) + '\n]\n')
    print(len(alt) + len(neu), 'Modelle; Möbel %.2f MB, gesamt %.2f MB, %.0f s' % (sum(map(len, neu)) / 1e6, os.path.getsize(ziel) / 1e6, time.time() - t))
