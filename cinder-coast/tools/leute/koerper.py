# Körpernetz: Auflösungsstufen, Regler, Gelenke. Ergebnis als npz im Arbeitsordner.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daten import *; from netz import *
AUS = os.environ.get('AUS', '/tmp/claude-0/s/957379539502/scratchpad/leute/aus/'); os.makedirs(AUS, exist_ok=True)
def bau():
    vm, vf = koerper(MITTEL[1])[:NB], koerper(MITTEL[0])[:NB]; mid = (vm + vf) / 2; R = BA['regions']; W, _ = gewichte()
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); TU = np.concatenate([FU[:, [0, 1, 2]], FU[:, [0, 2, 3]]])
    # Füße stecken immer in Schuhen: unterhalb des Knöchels weglassen
    # (der Fußrücken bleibt für offene Schuhe stehen, Zehen und Sohle fallen weg)
    fu = (R[:NB] == 9) & (V0[:NB, 0] > 0); y0 = V0[:NB][fu][:, 1].min(); z0, z1 = V0[:NB][fu][:, 2].min(), V0[:NB][fu][:, 2].max(); c = V0[T].mean(1); rueck = (c[:, 1] > y0 + .14) & (c[:, 2] < z0 + .7 * (z1 - z0))
    keep = ~((R[T] == 9).all(1) & (V0[T][:, :, 1].max(1) < -7.45) & ~rueck); T, TU = T[keep], TU[keep]
    m = teilen(mid, T, TU, UV); src, uv, tri = m['src'], m['uv'], m['tri']; pos = mid[src]; reg = R[src]; n = len(src)
    # Mundhöhle und Augenhöhlen erkennen: eigene Texturinseln
    inn = ((uv[:, 0] > .75) & (uv[:, 1] < .14)); aug = (uv[:, 0] < .16) & (uv[:, 1] > .54) & (uv[:, 1] < .64)
    kopf = (reg[tri] <= 1).any(1); hand = (reg[tri] == 6).any(1) & ~kopf; rest = ~kopf & ~hand; innen = (inn | aug)[tri].all(1)
    used = lambda s: np.isin(np.arange(n), np.unique(tri[s])); welt = {}
    # Randpunkte zwischen den Gruppen festhalten (auch geteilte Zwillinge)
    zw = lambda a, b: np.isin(src, np.intersect1d(src[np.unique(tri[a])], src[np.unique(tri[b])]))
    lock = zw(kopf, rest) | zw(hand, rest)
    def grp(s, ziel, **k): t = tri[s]; return t if ziel is None else simp(t, pos, uv, ziel, lock, 1e3, **k)
    kp = kopf & ~innen
    L0 = np.concatenate([tri[kopf], grp(rest, 2900), grp(hand, 2400, nw=.12)])
    AW = W[:, [KI[k + q] for q in 'LR' for k in ('arm', 'fore', 'hand', 'fing', 'foreTw', 'armTw')] + [KI[f'f{f}{k}{q}'] for q in 'LR' for f in range(1, 6) for k in (1, 2, 3)]].sum(1)[src] > .5
    FP = np.concatenate([tri[hand], tri[rest & ((reg[tri] == 5).any(1) | AW[tri].all(1))]])         # Ich-Sicht: volle Hände und Arme (Käfig für hand.py)
    L1 = np.concatenate([grp(kp, 1500), simp(tri[rest], pos, uv, 900, lock, 1e3), grp(hand, 560, nw=.05)])
    # ferne Stufen: ganzer Körper auf einmal, Kopf gestreckt gewichtet
    st = pos.copy(); hc = np.array([0, 7.2, .5]); g = (reg <= 1); st[g] = hc + (st[g] - hc) * 1.0
    al = tri[~innen]; L2 = np.concatenate([simp(tri[kp], pos, uv, 420, lock, 1e3, uw=.1), simp(tri[~kopf], pos, uv, 620, zw(kopf, rest), 1e3, nw=.05, uw=.05)]); L3 = simp(al, pos, uv, 300, None, 1e3, nw=.05, uw=.0)
    ord0 = np.unique(np.concatenate([L0, L1, L2, L3])); rem = np.setdiff1d(np.unique(FP), ord0); neu = np.full(n, -1); neu[ord0] = np.arange(len(ord0)); neu[rem] = len(ord0) + np.arange(len(rem)); alt = np.concatenate([ord0, rem])
    S = src[alt]; gp, ginv = np.unique(S, return_inverse=True)  # gp: Grundpunkte, ginv: Eckpunkt → Grundpunkt
    # Grundpunkte so ordnen, dass die nur für die Ego-Ansicht nötigen am Ende stehen
    first = np.zeros(len(gp), bool); first[ginv[:len(ord0)]] = 1; o2 = np.concatenate([np.where(first)[0], np.where(~first)[0]]); inv = np.empty(len(gp), int); inv[o2] = np.arange(len(gp)); gp = gp[o2]; ginv = inv[ginv]
    LOD = [ordnen(neu[l], len(alt)) for l in (L0, L1, L2, L3, FP)]
    print('Eckpunkte', len(alt), 'nah', len(ord0), 'Grundpunkte', len(gp), 'nah', first.sum(), 'Dreiecke', [len(l) for l in LOD])
    # Gewichte: Brauen in innen/außen teilen
    Wg = W[gp].copy(); x = np.abs(V0[gp][:, 0]); k = np.clip((x - .2) / .25, 0, 1); k = k * k * (3 - 2 * k)
    for s in 'LR': a = Wg[:, KI['browI' + s]].copy(); Wg[:, KI['browI' + s]] = a * (1 - k); Wg[:, KI['browO' + s]] = a * k
    # Regler
    E = ['caucasian', 'african', 'asian']; N = []
    for g in ('female', 'male'):
        for a in ('young', 'old'): N += [f'macrodetails/{e}-{g}-{a}' for e in E]
        N += [f'macrodetails/universal-{g}-{a}-{mu}muscle-{we}weight' for a in ('young', 'old') for mu in ('min', 'average', 'max') for we in ('min', 'average', 'max')]
        N += [f'macrodetails/proportions/{g}-young-averagemuscle-averageweight-{q}proportions' for q in ('ideal', 'uncommon')]
    N += [f'breast/female-young-averagemuscle-averageweight-{c}cup-averagefirmness' for c in ('min', 'max')]
    N = [k for k in N if k in TM and TM[k][1] > 0]; voll = len(N)
    D = [k for k in TM if k.split('/')[0] in ('head', 'forehead', 'eyebrows', 'eyes', 'nose', 'mouth', 'chin', 'cheek', 'ears', 'neck', 'torso', 'hip', 'stomach', 'buttocks')]; N += D
    J = ['root____tail', 'spine04____head', 'spine02____head', 'neck01____head', 'head____head', 'jaw____head'] + [f'{b}.{s}____{e}' for s in 'LR' for b, e in [('clavicle', 'head'), ('upperarm01', 'head'), ('lowerarm01', 'head'), ('wrist', 'head'), ('upperleg01', 'head'), ('lowerleg01', 'head'), ('foot', 'head'), ('toe3-1', 'head'), ('eye', 'head'), ('eye', 'tail')] + [(f'finger{f}-{h}', 'head') for f in range(1, 6) for h in (1, 2, 3)] + [(f'finger{f}-3', 'tail') for f in range(1, 6)]]
    # Augapfel: sechs äußerste Punkte der Hilfskugeln je Seite → Mitte und Radius
    A = []
    for s in (1, -1): u = np.unique(prox('eyes_low-poly', V0)['refs']); u = u[V0[u][:, 0] * s > 0]; A += [int(u[f(V0[u][:, a])]) for a in (0, 1, 2) for f in (np.argmin, np.argmax)]
    J = [j if j in BM['joints'] else j.replace('____tail', '____head') for j in J]; miss = [j for j in J if j not in BM['joints']]; print('Gelenke fehlen', miss)
    def zeile(v): return np.concatenate([v[gp], np.array([v[BM['joints'][j]].mean(0) for j in J]), v[A]])
    G = zeile(V0); Z = np.zeros((len(N), len(G), 3), np.float32)
    for i, k in enumerate(N): d = np.zeros((len(V0), 3)); ix, dd = target(k); d[ix] = dd; Z[i] = zeile(d)
    lee = [N[i] for i in range(len(N)) if np.abs(Z[i]).max() < 1e-4]; print('Regler', len(N), 'davon ganz', voll, 'leer', lee[:9])
    np.savez(AUS + 'koerper.npz', G=G, gp=gp, vp=ginv, uv=uv[alt], reg=reg[alt], n0=len(ord0), g0=int(first.sum()), W=Wg, Z=Z, N=np.array(N), J=np.array(J), voll=voll, **{f'L{i}': l for i, l in enumerate(LOD)}, vm=vm[gp], vf=vf[gp], inn=(inn | aug)[alt])
if __name__ == '__main__': bau()
