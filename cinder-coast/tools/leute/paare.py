# Lagen: was liegt über was? Innere Dreiecke ausblenden, äußeren Stoff nach außen schieben, damit nichts durchsticht
from kleidung import *
OBEN = ['tee', 'tee_w', 'langarm', 'hemd', 'bluse', 'feldjacke', 'sakko', 'zweireiher', 'blazer', 'hoodie', 'pulli', 'sportjacke', 'lederjacke', 'hemd_kurz']; UNTEN = ['jeans', 'jeans_eng', 'shorts_jeans', 'anzughose', 'rock', 'leggings', 'jogger', 'chino', 'shorts']; SCHUH = ['schuh_leder', 'schuh_wander', 'schuh_fein', 'schuh_schwarz', 'schuh_turn', 'schuh_flach']; WESTE = ['warnweste', 'schutzweste']; GANZ = ['latzhose', 'kleid_midi', 'kleid_stufen', 'kleid_glocke']
def lade_teil(id): return dict(np.load(AUS + f'roh/{id}.npz', allow_pickle=True))
def lage(d, f): return (koerperdaten()['VX'][f][d['r']] * d['w'][:, :, None]).sum(1) + d['off']
def koerpernormale(d, f): # Normale der Haut unter jedem Stoffpunkt: schiebt Knöpfe und Kragen gleichmäßig mit
    k = koerperdaten(); T = k['vp'][k['L0']]; T = T[(T < int(k['g0'])).all(1)]; N = normalen(k['VX'][f], T); return nrm((N[d['r']] * d['w'][:, :, None]).sum(1))
def paar(a, i, spalt=.045, weit=1.3): # a außen, i innen
    A, I = lade_teil(a), lade_teil(i); sch, ver = np.zeros(len(A['pos'])), np.ones(len(I['pos']), bool)
    for f in (0, 1):
        pa, pi = lage(A, f), lage(I, f); sa, si = Strahl(pa, A['L0']), Strahl(pi, I['L0']); wa = np.unique(np.round(A['pos'], 4), axis=0, return_inverse=True)[1].ravel(); wi = np.unique(np.round(I['pos'], 4), axis=0, return_inverse=True)[1].ravel()
        def nn(p, T, w): q = np.zeros((w.max() + 1, 3)); q[w] = p; return normalen(q, w[T])[w]
        na, ni = koerpernormale(A, f), nn(pi, I['L0'], wi); D = halb(ni, 22, .45).reshape(-1, 3); t = sa.weit(np.repeat(pi - ni * .06, 22, 0), D, weit); ver &= (t < weit).reshape(-1, 22).mean(1) >= .95
        d1 = si.weit(pa + na * .002, na, .5); d2 = si.weit(pa - na * .002, -na, .4); zurueck = si.weit(pa + na * .5, -na, .5); s = np.where(d1 < 9, d1 + spalt, np.where(d2 < spalt, spalt - d2, 0)); s = np.where((zurueck < .5) & (d1 > 9), np.maximum(s, .5 - zurueck + spalt), s); s = np.minimum(s, .6); q = np.zeros(wa.max() + 1); np.maximum.at(q, wa, s); e = wa[A['L0']]; e = np.concatenate([e[:, [0, 1]], e[:, [1, 2]], e[:, [2, 0]]])
        for _ in range(2): m = q.copy(); np.maximum.at(m, e[:, 0], q[e[:, 1]] * .72); np.maximum.at(m, e[:, 1], q[e[:, 0]] * .72); q = m
        sch = np.maximum(sch, q[wa])
    return np.clip(np.round(sch / .006), 0, 255).astype(np.uint8), ver
HAAR = ['haar_lang', 'haar_bob', 'haar_pony', 'haar_zopf']
def haar_ueber(a, i): # lange Haare liegen auf dem Stoff, nicht darin
    A, I = lade_teil(a), lade_teil(i); sch = np.zeros(len(A['pos']))
    for f in (0, 1):
        pa, pi = lage(A, f), lage(I, f); s = Strahl(pi, I['L0']); n = koerpernormale(A, f); O = koerperdaten()['VX'][f][:, 1].max(); q = pa[:, 1] < O - 2.1; d1 = s.weit(pa + n * .002, n, .7); d2 = s.weit(pa - n * .002, -n, .06); sch = np.maximum(sch, np.where(q, np.where(d1 < 9, d1 + .06, np.where(d2 < .06, .06 - d2, 0)), 0))
    return np.clip(np.round(np.minimum(sch, .8) / .006), 0, 255).astype(np.uint8), np.zeros(len(I['pos']), bool)
HUT = ['kappe', 'muetze', 'helm', 'polizeikappe']
def hut_ueber(a, i): # Haare unter dem Hut verschwinden
    A, I = lade_teil(a), lade_teil(i); ver = np.ones(len(I['pos']), bool); C = np.array([0, koerperdaten()['VX'][1][:, 1].max() - .95, .12])
    for f in (0, 1): pa, pi = lage(A, f), lage(I, f); s = Strahl(pa, A['L0']); d = nrm(pi - C); r = np.linalg.norm(pi - C, axis=1); t = s.weit(C + d * 4, -d, 4.); ver &= (t < 3.99) & (4 - t > r - .16)
    return np.zeros(len(A['pos']), np.uint8), ver
def alle(da):
    P = {}; ex = lambda L: [x for x in L if x in da]
    for a in ex(OBEN):
        for i in ex(UNTEN): P[a + '|' + i] = (a, i)
    for a in ex(WESTE):
        for i in ex(['tee', 'langarm', 'hemd', 'hemd_kurz', 'pulli', 'latzhose', 'jeans', 'anzughose', 'chino']): P[a + '|' + i] = (a, i)
    for a in ex(['jeans', 'jeans_eng', 'anzughose', 'latzhose', 'leggings', 'jogger', 'chino']):
        for i in ex(SCHUH): P[a + '|' + i] = (a, i)
    for a in ex(HUT):
        for i in da:
            if i.startswith('haar_') and i != 'haar_bart': P[a + '|' + i] = (a, i)
    for a in ex(HAAR):
        for i in ex(OBEN + GANZ + WESTE): P[a + '|' + i] = (a, i)
    return P
