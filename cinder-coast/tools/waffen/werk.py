# Fräswerkstatt für Waffen und Werkzeuge: geschlossene Körper mit Fasen, exakte Schnitte (manifold3d). Maße in Millimetern:
# x links, y oben, z nach vorn (Laufrichtung), Ursprung = Mitte der rechten Griffhand.
# Jede ebene Fläche trägt eine Nummer; in den Tafeln stehen dazu Material (-1 = Material des Teils), Abrieb und ob sie im Licht weich an ihre Nachbarn anschließt.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'autos'))
import numpy as np, netz, manifold3d as m3
from manifold3d import Manifold, Mesh
from netz import Netz, eins, norm, rundweg, drehung, kreis
netz.GEWICHT[:] = 1.0
NAMEN = 'stahl bruen poly holz gummi messing gelb glas rotlicht loch lack rot weiss stoff klinge tuerkis polyg holzg alu kupfer gravur grau titan band etikett huelse schirm rohling gravurd federstahl leder farbe flaschenglas fluessig'.split()
class Mo: pass
for i, k in enumerate(NAMEN): setattr(Mo, k, i)
TM, TW, TS = [], [], []
def fl(n, m=-1, w=0.0, s=False): # n neue Flächennummern
    a = len(TM); TM.extend([m] * n); TW.extend([w] * n if np.isscalar(w) else list(w)); TS.extend([s] * n if np.isscalar(s) else list(s)); return np.arange(a, a + n)
def koerper(V, T, F):
    V = np.asarray(V, float); T = np.asarray(T, np.int64); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: T = T[:, ::-1]
    M = Manifold(Mesh(V.astype(np.float32), T.astype(np.uint32), face_id=np.asarray(F).astype(np.uint32))); assert M.status() == m3.Error.NoError, M.status(); return M
def ccw(P): P = np.asarray(P, float); return P if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) > 0 else P[::-1]
def versatz(P, d): # Vieleck (gegen den Uhrzeiger) um d nach innen versetzen, Punktzahl bleibt
    e = norm(np.roll(P, -1, 0) - P); n = np.stack([-e[:, 1], e[:, 0]], 1); q = np.roll(n, 1, 0); return P + (n + q) / np.maximum(1 + (n * q).sum(1), 0.3)[:, None] * d
def lagen(P, h, ach): h = np.full(len(P), h) if np.isscalar(h) else h; return np.stack({'x': [h, P[:, 1], P[:, 0]], 'y': [P[:, 0], h, P[:, 1]], 'z': [P[:, 0], P[:, 1], h]}[ach], 1)
def stapel(L, ach='x', m=-1, weich=None, abrieb=None): # Lagen [(Höhe, Vieleck)] mit gleicher Punktzahl zu einem Körper; Vielecke liegen für x in (z, y), für y in (x, z), für z in (x, y)
    k = len(L[0][1]); P = L[len(L) // 2][1]; e = np.roll(P, -1, 0) - P; le = np.linalg.norm(e, axis=1); en = norm(e); w = np.degrees(np.arctan2(np.roll(en, 1, 0)[:, 0] * en[:, 1] - np.roll(en, 1, 0)[:, 1] * en[:, 0], (en * np.roll(en, 1, 0)).sum(1))); w2 = np.roll(w, -1); kl = (np.abs(w) > .3) & (np.abs(w) < 50) & (np.abs(w2) > .3) & (np.abs(w2) < 50); s = kl if weich is None else np.full(k, weich); kante = np.where(kl & (w > 6) & (w2 > 6) & (le < 1.9), 1.0, 0.0)
    V = np.vstack([lagen(p, h, ach) for h, p in L]); T, F = [], []; i = np.arange(k); j = (i + 1) % k
    for a in range(len(L) - 1):
        dh = abs(L[a + 1][0] - L[a][0]); d = np.linalg.norm(L[a + 1][1] - L[a][1], axis=1).max(); fase = d > 1e-6 and dh < 2.6; f = fl(k, m, 1.0 if fase and abrieb is not False else kante, True if fase else s); o, u = a * k, (a + 1) * k; T += [np.stack([o + i, o + j, u + j], 1), np.stack([o + i, u + j, u + i], 1)]; F += [f, f]
    for a in (0, len(L) - 1):
        t = np.asarray(m3.triangulate([L[a][1].astype(float)])); t = t[:, ::-1] if a == 0 else t; T.append(t + a * k); F.append(np.repeat(fl(1, m), len(t)))
    return koerper(V, np.vstack(T), np.concatenate(F))
def platte(P, a, b, f=0.6, ach='x', m=-1, weich=None): # Umriss von a bis b, beidseitig gefast (f oder (f_a, f_b))
    P = ccw(P); f = (f, f) if np.isscalar(f) else f; L = [(a, versatz(P, f[0]))] + [(a + f[0], P)] * (f[0] > 0) + [(b - f[1], P)] + [(b, versatz(P, f[1]))] * (f[1] > 0); return stapel(L, ach, m, weich)
def eck(hx, hy, f, c=(0, 0)): return np.array([[-hx + f, -hy], [hx - f, -hy], [hx, -hy + f], [hx, hy - f], [hx - f, hy], [-hx + f, hy], [-hx, hy - f], [-hx, -hy + f]]) + c if f else np.array([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]], float) + c
def rund(hx, hy, r, n=5, c=(0, 0)): return rundweg([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]], r, n) + np.asarray(c, float)
def kasten(c, h, f=0.5, m=-1, ach='x'): # Quader mit gefasten Kanten; c Mitte, h halbe Maße (x, y, z)
    f = min(f, min(h) * .9); c = np.asarray(c, float); i = dict(x=(2, 1, 0), y=(0, 2, 1), z=(0, 1, 2))[ach]; return platte(eck(h[i[0]], h[i[1]], f, (c[i[0]], c[i[1]])), c[i[2]] - h[i[2]], c[i[2]] + h[i[2]], f, ach, m)
def dreh(prof, n=40, ach='z', c=(0, 0, 0), m=-1, w0=0.0, ms=None, facette=False): # Drehkörper aus [(Radius, Höhe)] von unten nach oben; offene Enden werden mit Böden geschlossen
    p = [tuple(q) for q in prof]; p = ([(0.0, p[0][1])] if p[0][0] > 1e-9 else []) + p + ([(0.0, p[-1][1])] if p[-1][0] > 1e-9 else []); ms = None if ms is None else ([-1] if prof[0][0] > 1e-9 else []) + list(ms) + ([-1] if prof[-1][0] > 1e-9 else []); p = np.array(p, float); d = np.diff(p, axis=0); le = np.linalg.norm(d, axis=1); dn = norm(d); A = np.arange(n) / n * 2 * np.pi + w0; V, R, T, F = [], [], [], []
    for r, h in p:
        if r < 1e-9: R.append(np.full(n, sum(map(len, V)))); V.append(np.array([[0, 0, h]]))
        else: R.append(sum(map(len, V)) + np.arange(n)); V.append(np.stack([np.cos(A) * r, np.sin(A) * r, np.full(n, h)], 1))
    kz = [dn[i][0] * dn[i + 1][1] - dn[i][1] * dn[i + 1][0] for i in range(len(d) - 1)]
    for i in range(len(d)):
        a, b = R[i], R[i + 1]; a2, b2 = np.roll(a, -1), np.roll(b, -1); flach = abs(d[i][1]) < 1e-9; mm = m if ms is None or ms[i] < 0 else ms[i]; kan = 0 < i < len(d) - 1 and le[i] < 2.0 and kz[i - 1] > .12 and kz[i] > .12
        f = np.repeat(fl(1, mm), n) if flach else fl(n, mm, 1.0 if kan else 0.0, not facette or kan)
        if p[i][0] > 1e-9: T.append(np.stack([a, a2, b2], 1) if p[i + 1][0] > 1e-9 else np.stack([a, a2, b], 1)); F.append(f)
        if p[i + 1][0] > 1e-9: T.append(np.stack([a, b2, b], 1)); F.append(f)
    V = np.vstack(V); V = V[:, {'z': [0, 1, 2], 'x': [2, 0, 1], 'y': [1, 2, 0]}[ach]] + np.asarray(c, float); return koerper(V, np.vstack(T), np.concatenate(F))
def zyl(a, b, r, f=0.5, n=32, ach='z', c=(0, 0, 0), m=-1, w0=0.0): f = (f, f) if np.isscalar(f) else f; return dreh([(r - f[0], a)] + [(r, a + f[0])] * (f[0] > 0) + [(r, b - f[1])] + [(r - f[1], b)] * (f[1] > 0), n, ach, c, m, w0)
def reifen(prof, n=48, ach='z', c=(0, 0, 0), m=-1): # geschlossenes Profil [(Radius, Höhe)] einmal herum (Rohr, Ring)
    P = ccw(prof); k = len(P); A = np.arange(n) / n * 2 * np.pi; V = np.stack([np.outer(np.cos(A), P[:, 0]), np.outer(np.sin(A), P[:, 0]), np.tile(P[:, 1], (n, 1))], -1).reshape(-1, 3); e = np.roll(P, -1, 0) - P; le = np.linalg.norm(e, axis=1); en = norm(e); w = np.roll(en, 1, 0)[:, 0] * en[:, 1] - np.roll(en, 1, 0)[:, 1] * en[:, 0]; T, F = [], []; I = np.arange(n) * k
    for i in range(k): j = (i + 1) % k; a, b, c1, d1 = I + i, I + j, np.roll(I, -1) + j, np.roll(I, -1) + i; eben = abs(e[i, 1]) < 1e-9; f = np.repeat(fl(1, m), n) if eben else fl(n, m, 1.0 if le[i] < 2 and w[i] > .12 and w[j] > .12 else 0.0, True); T += [np.stack([a, b, c1], 1), np.stack([a, c1, d1], 1)]; F += [f, f]
    V = V[:, {'z': [0, 1, 2], 'x': [2, 0, 1], 'y': [1, 2, 0]}[ach]] + np.asarray(c, float); return koerper(V, np.vstack(T), np.concatenate(F))
def loft(R, m=-1, s=True, w=0.0, mat=None): # Ringe (n x k x 3) verbinden, Enden schließen; mat(i, j) = Material je Feld
    R = np.asarray(R, float); n, k = R.shape[:2]; V = R.reshape(-1, 3); i = np.arange(k); j = (i + 1) % k; T, F = [], []
    for a in range(n - 1):
        f = fl(k, m, w, s); o, u = a * k, (a + 1) * k; T += [np.stack([o + i, o + j, u + j], 1), np.stack([o + i, u + j, u + i], 1)]; F += [f, f]
        if mat is not None:
            for q in range(k): TM[f[q]] = mat(a, q)
    for a, um in ((0, 1), (n - 1, 0)):
        r = R[a]; c = r.mean(0); nn = np.linalg.svd(r - c)[2]; z = nn[2] * (1 if np.dot(np.cross(r - c, np.roll(r, -1, 0) - c).sum(0), nn[2]) > 0 else -1); u_ = nn[0]; v_ = np.cross(z, u_); t = np.asarray(m3.triangulate([np.stack([(r - c) @ u_, (r - c) @ v_], 1)])); T.append((t[:, ::-1] if um else t) + a * k); F.append(np.repeat(fl(1, m), len(t)))
    return koerper(V, np.vstack(T), np.concatenate(F))
def rahmen(P, hoch=(1, 0, 0)): # Bahn → Tangente, Seite, Hoch
    P = np.asarray(P, float); t = norm(np.gradient(P, axis=0)); h = np.broadcast_to(np.asarray(hoch, float), P.shape); s = norm(np.cross(h, t)); return t, s, norm(np.cross(t, s))
def zug(P, prof, hoch=(1, 0, 0), m=-1, skala=None, s=None): # Profil (seitlich, hoch) entlang einer Bahn; scharfe Kanten des Profils bleiben scharf
    P = np.asarray(P, float); t, a, h = rahmen(P, hoch); p = ccw(prof); sk = np.ones(len(P)) if skala is None else np.asarray(skala, float); k = len(p); en = norm(np.roll(p, -1, 0) - p); w = np.degrees(np.arccos(np.clip((en * np.roll(en, 1, 0)).sum(1), -1, 1))); R = P[:, None] + a[:, None] * (p[:, 0] * sk[:, None])[..., None] + h[:, None] * (p[:, 1] * sk[:, None])[..., None]; M = len(TM); q = loft(R, m, True); le = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1); w2 = np.roll(w, -1)
    for i in range(k):
        weich = (.3 < w[i] < 50 and .3 < w2[i] < 50) if s is None else s
        for a_ in range(len(P) - 1): TS[M + a_ * k + i] = True; TW[M + a_ * k + i] = 1.0 if weich and le[i] < 1.9 and w[i] > 6 and w2[i] > 6 else 0.0
    return q
def draht(P, r, n=12, hoch=(1, 0, 0), m=-1): R = kreis(r, n); M = len(TM); q = zug(P, R, hoch, m); TW[M:] = [0.0] * (len(TW) - M); return q
def lege(M, n=(0, 0, 1), c=(0, 0, 0), hoch=None): # z-Achse des Körpers auf Richtung n drehen und nach c schieben
    A = richt(n, hoch); return M.transform(np.column_stack([A, np.asarray(c, float)]))
def richt(n, hoch=None):
    n = norm(np.asarray(n, float)); h = np.asarray(hoch, float) if hoch is not None else (np.array([0, 1., 0]) if abs(n[1]) < .9 else np.array([0, 0, 1.])); x = norm(np.cross(h, n)); return np.stack([x, np.cross(n, x), n], 1)
def um(M, ach, grad, c=(0, 0, 0)): A = drehung(ach, np.radians(grad)); c = np.asarray(c, float); return M.transform(np.column_stack([A, c - A @ c]))
def schieb(M, v): return M.translate([float(x) for x in v])
def spiegel(M, ach=0): v = [0.0, 0.0, 0.0]; v[ach] = 1.0; return M.mirror(v)
# ---- Werkzeuge zum Schneiden ----
def tasche(P, h, tiefe, s=1, f=0.35, ach='x', m=-1, e=0.6, bf=0.0): # Vertiefung in eine Fläche bei h (Außenseite s); Rand mit Fase f, Boden mit Kehle bf
    P = ccw(P); L = [(h + s * e, versatz(P, -(f + e) if f else 0)), (h - s * f, P)] + ([(h - s * (tiefe - bf), P), (h - s * tiefe, versatz(P, bf))] if bf else [(h - s * tiefe, P)]); L = L if s < 0 else L[::-1]; return stapel(L, ach, m)
def bohrer(c, n, r, tiefe, f=0.3, nk=24, m=-1, e=0.5): return lege(dreh([(r, -tiefe), (r, -f), (r + f + e, e)] if f else [(r, -tiefe), (r, e)], nk, m=m), n, c) # n zeigt aus dem Teil heraus
def riffel(z0, n, schritt, breite, y0, y1, x, tiefe, neig=0.0, s=1, f=0.0): # n schräge Rillen in eine Seitenfläche bei x; Rillen mit Sägezahn-Querschnitt
    out = []
    for i in range(n):
        z = z0 + i * schritt; k = np.tan(np.radians(neig)); y = np.array([y0 - 2, y1 + 2]); q = np.array([[-breite * .5, .7], [breite * .5, .7], [breite * .5, 0], [breite * .18, -tiefe], [-breite * .3, -tiefe], [-breite * .5, 0]]); R = np.array([[[x + s * b, yy, z + a + k * (yy - (y0 + y1) / 2)] for a, b in q] for yy in y]); out.append(loft(R, s=False))
    return Manifold.batch_boolean(out, m3.OpType.Add) ^ kasten((x, (y0 + y1) / 2, z0 + (n - 1) * schritt / 2), (40, (y1 - y0) / 2, n * schritt + 60), 0)
def summe(*L): L = [q for q in L if q is not None]; return Manifold.batch_boolean(L, m3.OpType.Add)
def ohne(a, *L): return Manifold.batch_boolean([a] + [q for q in L if q is not None], m3.OpType.Subtract)
# ---- Kleinteile: liefern Körper zum Einsetzen ----
def inbus(r=2.2, h=1.6, m=Mo.bruen): return ohne(zyl(0, h, r, (0, min(.35, r * .2)), 24, m=m), dreh([(r * .56, h * .35), (r * .56, h + 1)], 6, m=Mo.loch, facette=True)) # Zylinderkopf mit Sechskant
def schlitz(r=2.4, h=1.0, m=Mo.stahl, w=.3): return um(ohne(dreh([(r, -.6), (r, h * .35), (r * .86, h * .8), (r * .5, h)], 24, m=m), kasten((0, 0, h), (r * 1.3, r * .16, h * .55), 0, Mo.loch)), 'z', np.degrees(w))
def torx(r=2.2, h=1.0, m=Mo.bruen):
    a = np.arange(24) / 24 * 2 * np.pi; q = r * (.5 + .1 * np.cos(6 * a)); return ohne(dreh([(r, -.6), (r, h * .4), (r * .82, h * .9), (r * .6, h)], 24, m=m), platte(np.stack([np.cos(a) * q, np.sin(a) * q], 1), h * .1, h + 1, 0, 'z', Mo.loch))
def stift(r=1.4, h=.5, m=Mo.stahl): return zyl(-1, h, r, (0, .25), 16, m=m)
def feder(a, b, r, dr, n, c=(0, 0), m=Mo.federstahl, k=8, ns=14): # Schraubenfeder entlang z
    t = np.linspace(0, 1, int(n * ns) + 1); w = t * n * 2 * np.pi; P = np.stack([c[0] + np.cos(w) * r, c[1] + np.sin(w) * r, a + (b - a) * t], 1); T = norm(np.gradient(P, axis=0)); s = np.stack([np.cos(w), np.sin(w), 0 * w], 1); h = np.cross(T, s); q = kreis(dr, k); return loft(P[:, None] + s[:, None] * q[None, :, :1] + h[:, None] * q[None, :, 1:], m)
def patrone(r=4.9, l=19, rg=4.5, lg=10, m=Mo.messing, mg=Mo.kupfer, n=20, flasche=0, rand=0): # Patrone entlang z, Boden bei 0; flasche: Halsradius bei Gewehrpatronen
    p = [(r * .28, .35), (r * .3, 0), (r - .5 + rand, 0), (r + rand, .4), (r + rand, 1.1), (r - .55, 1.4), (r - .55, 2.1), (r, 2.7)]; p += [(r * .98, l * .74), (flasche, l * .84), (flasche, l)] if flasche else [(r, l)]; q = flasche or rg; h = dreh(p, n, m=m); s = [(q * .96, l - .6), (q * .96, l + lg * .2)] + [(q * .96 * np.sqrt(max(1 - ((t - .2) / .8) ** 2, .02)), l + lg * t) for t in (.4, .6, .8, .92, 1)]; return h, dreh(s, n, m=mg)
def schiene(z0, z1, y, hx=10.6, h=5.2, t=10.0, m=-1, x=0.0): # Montageschiene mit Quernuten
    P = np.array([[-7.6, -2.2], [7.6, -2.2], [7.6, 0], [hx, h - 2.6], [hx, h - 1.5], [hx - 1.5, h], [-hx + 1.5, h], [-hx, h - 1.5], [-hx, h - 2.6], [-7.6, 0]]) + [x, y]; q = platte(P, z0, z1, .5, 'z', m, False); n = int((z1 - z0 - 5) // t); a = (z0 + z1 - (n - 1) * t) / 2; return ohne(q, *[tasche(eck(hx + 4, 2.7, 0, (x, a + i * t)), y + h, 3.0, 1, .35, 'y', bf=.4) for i in range(n)])
# ---- Sammeln und Abschließen ----
def glaetten(V, T, F, w=52): # Normalen je Ecke; große Flächen führen, weiche Flächen schließen an ihre Nachbarn an, harte bleiben getrennt
    s = np.array(TS, bool)[F]; X = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(X, axis=1); g = A > 1e-9; T, F, s, X, A = T[g], F[g], s[g], X[g], A[g]; N = X / A[:, None]; _, gi = np.unique(F, return_inverse=True); Ag = np.bincount(gi, A)[gi]; W = np.empty((len(T), 3))
    for j in range(3): a = norm(V[T[:, (j + 1) % 3]] - V[T[:, j]]); b = norm(V[T[:, (j + 2) % 3]] - V[T[:, j]]); W[:, j] = np.arccos(np.clip((a * b).sum(1), -1, 1)) * Ag
    ec = T.ravel(); o = np.argsort(ec, kind='stable'); es = ec[o]; st = np.searchsorted(es, np.arange(len(V))); zl = np.bincount(ec, minlength=len(V)); t_ = np.repeat(np.arange(len(T)), 3); k = zl[ec]; P = np.repeat(np.arange(len(ec)), k); off = np.arange(len(P)) - np.repeat(np.concatenate([[0], np.cumsum(k)[:-1]]), k); Q = o[st[ec[P]] + off]; tp, tq = t_[P], t_[Q]; d = (N[tp] * N[tq]).sum(1); ok = (gi[tp] == gi[tq]) | ((d > np.cos(np.radians(w))) & (s[tp] | s[tq])) | (d > .9998); NN = np.zeros((len(ec), 3)); ww = W.ravel()[Q[ok]][:, None] * N[tq[ok]]
    for a in range(3): NN[:, a] = np.bincount(P[ok], ww[:, a], len(ec))
    return V[ec], norm(NN), np.arange(len(ec)).reshape(-1, 3), F
class Bau: # sammelt die Teile eines beweglichen Stücks; L = Detailstufe (0 Nahansicht, 1 dritte Person)
    def __init__(s, L=0, saat=1): s.L = L; s.t = []; s.R = np.random.default_rng(saat)
    def z(s): return float(s.R.random())
    def t_(s, M, m=0, g=None, w=52, fein=0): # Körper ablegen; g = zweite Kennzahl (Zufall) oder (Faserrichtung, Zufall) für Holz
        q = M.to_mesh(); V, N, T, F = glaetten(q.vert_properties[:, :3].astype(float), q.tri_verts.astype(np.int64), q.face_id.astype(np.int64), w); tm = np.array(TM)[F]; tm = np.where(tm < 0, m, tm); we = np.repeat(np.array(TW)[F], 3); z = s.z(); G = np.column_stack([we, np.full(len(V), z)])
        hz = np.repeat(np.isin(tm, (Mo.holz, Mo.holzg)), 3); G[hz] = (1.0, z)
        if g is not None: G[:] = g
        n = Netz(V, N, T, tm, G)
        if fein: # dichte Freiformen (Holz) schon hier ausdünnen; fein = Fehlergrenze in mm
            n = netz.einfach(Netz(V * .02, N, T, tm, G), 1, fein * .02, wn=.02, wg=.004, zelle=99.0); n = Netz(n.V * 50, n.N, n.T, n.m, n.G)
        s.t.append(n); return n
    def __call__(s, M, m=0, g=None, w=52, fein=0): return s.t_(M, m, g, w, fein)
    def schrift(s, c, breite, zeile, n=(1, 0, 0), hoch=(0, 1, 0), hh=None, m=Mo.gravur, u=(0, 1)): # Schriftzeile aus der Bildtafel (16 Zeilen, Seitenverhältnis 1024 x 64) auf eine Fläche; Leserichtung = hoch x n
        if s.L > 0: return
        A = richt(n, hoch); w = breite / 2; h = hh / 2 if hh else breite * (64 / 1024) / (u[1] - u[0]) / 2; v0, v1 = 1 - (zeile + 1) / 16, 1 - zeile / 16; V = np.array([[-w, -h, .06], [w, -h, .06], [w, h, .06], [-w, h, .06]]) @ A.T + np.asarray(c, float); s.t.append(Netz(V, np.tile(A[:, 2], (4, 1)), [[0, 1, 2], [0, 2, 3]], m, np.array([[u[0], v0], [u[1], v0], [u[1], v1], [u[0], v1]])))
    def rundschrift(s, c, r, breite, zeile, hh, w0=0.0, m=Mo.gravur, u=(0, 1), n=18): # Schriftzeile um eine stehende Dose (Achse y) gelegt; w0 = Blickrichtung in Grad (0 = vorn, 90 = links)
        if s.L > 0: return
        v0, v1 = 1 - (zeile + 1) / 16, 1 - zeile / 16; t = np.linspace(0, 1, n + 1); w = np.radians(w0) + (t - .5) * breite / r; N = np.stack([np.sin(w), 0 * w, np.cos(w)], 1); P = N * (r + .07) + np.asarray(c, float); U = u[0] + (u[1] - u[0]) * t; h = np.array([0, hh / 2, 0]); V = np.vstack([P - h, P + h]); i = np.arange(n); k = n + 1; T = np.vstack([np.stack([i, i + 1, i + 1 + k], 1), np.stack([i, i + 1 + k, i + k], 1)]); s.t.append(Netz(V, np.vstack([N, N]), T, m, np.column_stack([np.concatenate([U, U]), np.repeat([v0, v1], k)])))
    def fertig(s): return eins(s.t)
# ---- Formen, die mehrere Waffen brauchen ----
def bahn(P, r, n=6): # offener Linienzug in (z, y) mit runden Ecken → Raumpunkte bei x = 0
    P = [np.asarray(p, float) for p in P]; r = [r] * (len(P) - 2) if np.isscalar(r) else r; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = norm(a - b), norm(c - b); w = np.arccos(np.clip(u @ v, -1, 1))
        if w > 3.1 or r[i - 1] <= 0: out.append(b); continue
        d = min(r[i - 1] / np.tan(w / 2), np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49); rr = d * np.tan(w / 2); m = b + norm(u + v) * (rr / np.sin(w / 2)); p, q = b + u * d, b + v * d; a0 = np.arctan2(*(p - m)[::-1]); da = (np.arctan2(*(q - m)[::-1]) - a0 + np.pi) % (2 * np.pi) - np.pi; out += [m + rr * np.array([np.cos(a0 + da * t), np.sin(a0 + da * t)]) for t in np.linspace(0, 1, max(int(n * abs(da) / 1.5), 2) + 1)]
    q = np.array(out + [P[-1]]); return np.column_stack([np.zeros(len(q)), q[:, 1], q[:, 0]])
def welle(P, n): # glatte Zwischenwerte einer Tafel [(t, a, b, …)] an n Stellen
    from scipy.interpolate import PchipInterpolator
    P = np.array(sorted(map(tuple, P)), float); t = np.linspace(P[0, 0], P[-1, 0], n) if np.isscalar(n) else np.asarray(n, float); return np.column_stack([t, PchipInterpolator(P[:, 0], P[:, 1:])(t)])
def oval(hx, a, b, e, k): # Querschnitt: x-Halbmaß, Bereich a..b der anderen Achse, Exponent; Punkte gleich weit auseinander
    w = np.linspace(0, 2 * np.pi, 361); c, s = np.cos(w), np.sin(w); p = np.stack([hx * np.sign(c) * np.abs(c) ** (2 / e), (a + b) / 2 + (b - a) / 2 * np.sign(s) * np.abs(s) ** (2 / e)], 1); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.arange(k) / k * l[-1]; return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)
def saeule(S, auf=0.0, n=30, k=44, e=2.7, f=1.0, ach='y', m=-1, w=0.0, bieg=None): # Formkörper aus Schnitten [(t, von, bis, halbe Breite[, Exponent])] entlang y (Griff) oder z (Schaft); auf = Aufmaß
    S = [tuple(q) + (e,) * (5 - len(q)) for q in S]; W = welle(S, n); W = np.vstack([W[0], W, W[-1]]); d = np.zeros(len(W)); d[0] = d[-1] = -f; W[0, 0] -= 0; W[1, 0] += f; W[-2, 0] -= f; R = []
    for (t, a, b, hx, ex), o in zip(W, d): p = oval(hx + auf + o, a - auf - o, b + auf + o, ex, k); R.append(np.column_stack([p[:, 0], np.full(k, t), p[:, 1]] if ach == 'y' else [p[:, 0], p[:, 1], np.full(k, t)]))
    return loft(R, m, True, w)
def belag(S, P, auf=.5, tief=.6, ach='y', m=-1, **o): # Griffschale: Formkörper mit Aufmaß, ausgeschnitten mit dem Umriss P in (z, y)
    return ohne(saeule(S, auf, ach=ach, m=m, **o) ^ platte(P, -60, 60, 0), saeule(S, -tief, ach=ach, **o))
def implizit(F, lo, hi, h, m=-1): # Freiform aus einer Formel (Abstand in mm, innen negativ) als geschlossener Körper
    from skimage.measure import marching_cubes
    lo, hi = np.array(lo, float), np.array(hi, float); ax = [np.linspace(lo[i], hi[i], int(np.ceil((hi[i] - lo[i]) / h)) + 1) for i in range(3)]; sp = [a[1] - a[0] for a in ax]; f = lambda P: F(P[:, 0], P[:, 1], P[:, 2]); W = f(np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)).reshape([len(a) for a in ax]); W = np.where(np.abs(W) < h * 1e-3, h * 1e-3, W); W = np.pad(W, 1, constant_values=h); V, T, _, _ = marching_cubes(W, 0.0, spacing=sp); V = V + lo - sp; frei = np.abs(f(V)) < h * .45 # am Rand des Kastens wird gerade abgeschnitten
    for _ in range(7):
        g = netz.grad(f, V, 1e-3); w = f(V); l = np.maximum((g ** 2).sum(1), 1e-3); V = V - g * (np.clip(w / l, -h * .5, h * .5) * frei)[:, None]
        if np.abs(w[frei]).max() < 2e-4: break
    return koerper(V, T, fl(len(T), m, 0.0, True))
def quer(x, y, z, S, e=2.5): # Formel für einen Schaft entlang z: Schnitte [(z, y_unten, y_oben, halbe Breite)]
    S = np.array(sorted(S), float); from scipy.interpolate import PchipInterpolator; f = PchipInterpolator(S[:, 0], S[:, 1:]); t = np.clip(z, S[0, 0], S[-1, 0]); w = f(t); m = (w[:, 0] + w[:, 1]) / 2; hy = (w[:, 1] - w[:, 0]) / 2; hx = w[:, 2]; return ((np.abs(x) / hx) ** e + (np.abs(y - m) / hy) ** e + 1e-9) ** (1 / e) * np.minimum(hx, hy) - np.minimum(hx, hy)
def griffform(x, y, z, S, R, e=2.5): c, s = np.cos(np.radians(R)), np.sin(np.radians(R)); u, v = z * c - y * s, z * s + y * c; return quer(x, u, v, S, e), v # wie quer, aber entlang der Griffachse (v nach oben, u nach vorn)
def gewehrgriff(F, L, R=24, m=Mo.poly, belagm=Mo.polyg, tief=-56, oben=34, breit=14.6): # Pistolengriff für Langwaffen
    k = (oben - tief) / 90; GS = [(tief, -21.5, 23.5, breit * .98), (tief + 4, -23.4, 25.2, breit * 1.08), (tief + 12, -23.6, 24.0, breit * 1.05), (tief + 28 * k, -22.8, 22.6, breit), (tief + 46 * k, -22.2, 21.6, breit * .98), (tief + 62 * k, -21.6, 21.2, breit * .94), (tief + 76 * k, -21.6, 22.4, breit * .88), (oben, -23, 25, breit * .84)]; o = dict(n=32 if L == 0 else 11, k=48 if L == 0 else 22, f=2.2); g = saeule(GS, **o)
    if L == 0:
        P = rundweg([(-13.5, tief + 10), (13.5, tief + 9), (13.5, -10), (11.5, 8), (0, 15), (-11, 10), (-14, -8)], [4, 4, 14, 6, 6, 6, 16], 5); F(um(belag(GS, P, .45, .8, **o), 'x', R), belagm); hint = ohne(saeule(GS, .45, **o) ^ platte(rundweg([(-8.5, tief + 9), (8.5, tief + 9), (8.5, 6), (5, 12), (-5, 12), (-8.5, 6)], 2, 3), -40, -12, 0, 'z'), saeule(GS, -.8, **o)); F(um(hint, 'x', R), belagm)
        fing = [(-8.5, tief + 10), (8.5, tief + 10), (8.5, 2), (5, 7), (-5, 7), (-8.5, 2)]; F(um(ohne(saeule(GS, .45, **o) ^ platte(rundweg(fing, 2, 3), 12, 40, 0, 'z'), saeule(GS, -.8, **o)), 'x', R), belagm); g = ohne(g, tasche(rund(8, 14, 3, 4), tief, 1.2, -1, .4, 'y')); F(um(lege(inbus(3.2, 1.4), (0, -1, 0), (0, tief + 1.6, 0)), 'x', R), Mo.bruen)
    return um(g, 'x', R)
def abzug(F, z, y, hx=3.2, m=Mo.bruen, h=25): F(platte(rundweg([(z + 5, y), (z - 5, y), (z - 7, y - h * .32), (z - 7, y - h * .6), (z - 3.4, y - h * .92), (z + .6, y - h), (z + 2.4, y - h * .96), (z - .8, y - h * .8), (z - 1.6, y - h * .55), (z + .6, y - h * .28)], [0, 0, 6, 7, 4, 1.1, 1.1, 5, 9, 7], 5), -hx, hx, 1.0), m)
def bolzen(F, L, orte, x, r=2.6, art='torx', m=Mo.bruen): # Schrauben oder Stifte auf beiden Seiten; orte [(y, z)]
    for y, z in orte:
        for s in (1, -1): F(lege(dict(torx=torx, inbus=inbus, schlitz=schlitz)[art](r, r * .42) if L == 0 else zyl(-.5, r * .4, r, .3, 12), (s, 0, 0), (s * x, y, z)), m)
def reflexvisier(F, L, y0, ym, z, hx, hy, m=Mo.alu): # offenes Leuchtpunktvisier: Grundkörper ab Höhe y0, Fenster mit Mitte ym bei z, halbe Öffnung hx × hy
    aus = rundweg([(-hx - 3.4, y0 + 2), (hx + 3.4, y0 + 2), (hx + 3.4, ym + hy * .55), (hx - 1.5, ym + hy + 3.4), (-hx + 1.5, ym + hy + 3.4), (-hx - 3.4, ym + hy * .55)], [1.5, 1.5, 5, 4, 4, 5], 5); inn = rundweg([(-hx, ym - hy), (hx, ym - hy), (hx, ym + hy * .5), (hx - 3.2, ym + hy), (-hx + 3.2, ym + hy), (-hx, ym + hy * .5)], [2, 2, 4, 3, 3, 4], 5)
    seite = platte(rundweg([(z - 34, y0 + 1), (z + 9, y0 + 1), (z + 9, ym + hy + 9), (z - 3.5, ym + hy + 9), (z - 8, ym - hy + 9), (z - 16, ym - hy + 2.5), (z - 34, ym - hy + 1.5)], [2, 1, 1, 2, 14, 10, 3], 5), -60, 60, 0); q = platte(aus, z - 36, z + 7, (1.5, 1.0), 'z') ^ seite; q = ohne(q, platte(inn, z - 60, z + 40, 0, 'z'), tasche(versatz(ccw(inn), -.5), z + 7, .9, 1, .5, 'z'), kasten((0, ym - hy + 2, z - 21), (hx - 3, 4, 7.5), .8)); F(q, m); F(kasten((0, ym - hy - 1.8, z - 21), (3.4, 1.6, 4), .5), Mo.poly); F(zyl(z - 19, z - 16.4, 1.3, .2, 16, c=(0, ym - hy + .2, 0)), Mo.rotlicht)
    F(kasten((0, y0 + .4, z - 13), (12.4, 2.6, 19), .8), m)
    for s in (1, -1): F(kasten((s * 12.6, y0 - 2.6, z - 13), (1.6, 3.6, 17), .8), m)
    for dz in (-9, 9): F(lege(inbus(2.9, 2.2), (1, 0, 0), (14.0, y0 - 1.6, z - 13 + dz)), Mo.stahl)
    for i, w in enumerate((-5, 5)): F(zyl(0, 1.6, 3.0, .5, 20).transform(np.column_stack([richt((1, 0, 0)), (hx + 3.0, ym - hy + 1.2, z - 20 + w)])), Mo.gummi)
    F(lege(schlitz(2.3, .7), (0, 1, 0), (hx - 1, ym + hy + 3.2, z + 2)) if 0 else lege(schlitz(2.4, .6), (-1, 0, 0), (-hx - 3.2, ym - hy + 2, z - 12)), Mo.stahl)
def beide(M): return [M, spiegel(M)] # rechte und linke Seite
def wahlhebel(F, L, y, z, x, w0=28): # Sicherungshebel links mit drei Marken (weiß = sicher, rot = Feuer)
    F(zyl(x - 1.2, x + 2.2, 5.8, .7, 32 if L == 0 else 12, 'x', (0, y, z)), Mo.bruen); F(um(platte(rundweg([(z - 9, y - 3.2), (z + 18, y - 2), (z + 20, y), (z + 18, y + 2), (z - 9, y + 3.2)], [2, 1.5, 1.5, 1.5, 2], 4 if L == 0 else 1), x + 1, x + 4.2, .8), 'x', w0, (0, y, z)), Mo.bruen)
    if L == 0:
        for w, mm in ((w0, Mo.weiss), (0, Mo.rot), (-w0, Mo.rot)): a = np.radians(w); F(zyl(x - .4, x + .22, 1.15, .1, 16, 'x', (0, y - np.sin(a) * 23, z + np.cos(a) * 23)), mm)
def magazin(L, z0, y0, lang, bogen, hz, hx, r=2.6, n=15): # gebogenes Stangenmagazin: Mitte oben (z0, y0), nach unten lang, unten um bogen nach vorn; liefert Körper und Ort(Anteil, Versatz) → y, z, Winkel
    w = lambda a: np.arctan2(2 * bogen * a, lang); ort = lambda a, d=0.0: (y0 - lang * a + d * np.sin(w(a)), z0 + bogen * a * a + d * np.cos(w(a)), np.degrees(w(a))); p = rund(hz, hx, r, 3 if L == 0 else 1); R = []
    for a in np.linspace(0, 1, n if L == 0 else 6): y, z, _ = ort(a); k = w(a); R.append(np.column_stack([p[:, 1], y + p[:, 0] * np.sin(k), z + p[:, 0] * np.cos(k)]))
    return loft(R), ort
def kerben(r, z0, z1, n, t=.5, b=.5, ach='z', c=(0, 0, 0)): # Rändelung: n Längskerben am Umfang
    q = np.array([[-b, .6], [b, .6], [0, -t]]); return [um(platte(q + [0, r], z0, z1, 0, 'z'), 'z', i * 360 / n) if ach == 'z' else um(platte(q + [0, r], z0, z1, 0, 'z'), 'z', i * 360 / n).transform(np.column_stack([{'x': richt((1, 0, 0)), 'y': richt((0, 1, 0))}[ach], (0, 0, 0)])) for i in range(n)] if c == (0, 0, 0) else [schieb(k, c) for k in kerben(r, z0, z1, n, t, b, ach)]
def rohrvisier(F, L, y0, ym, z0, z1, ri, ra, m=Mo.alu): # rundes Leuchtpunktvisier auf Schiene bei y0, Achse ym
    n = 48 if L == 0 else 16; zm = (z0 + z1) / 2 - 2; t = reifen([(ri, z0 + .8), (ri + .8, z0), (ra + 1.4, z0), (ra + 2.2, z0 + .8), (ra + 2.2, z0 + 9), (ra, z0 + 12), (ra, z1 - 16), (ra + 3.2, z1 - 12), (ra + 3.2, z1 - .8), (ra + 2.4, z1), (ri + .8, z1), (ri, z1 - .8)], n, c=(0, ym, 0)); t = ohne(t, *([] if L else kerben(ra + 3.2, z1 - 9.5, z1 - 3, 40, .5, .5, c=(0, ym, 0)))); F(t, m); hn = max(ym - ra, y0 + 9)
    F(platte(rundweg([(-13.4, y0 - 4.5), (13.4, y0 - 4.5), (13.4, y0 + 5), (8.4, y0 + 9), (8.4, hn + 5), (-8.4, hn + 5), (-8.4, y0 + 9), (-13.4, y0 + 5)], [1, 1, 2, 3, .5, .5, 3, 2], 3) if 0 else rundweg([(-13.4, y0 + .3), (13.4, y0 + .3), (13.4, y0 + 5), (8.4, y0 + 9), (8.4, hn + 5), (-8.4, hn + 5), (-8.4, y0 + 9), (-13.4, y0 + 5)], [.5, .5, 2, 3, .5, .5, 3, 2], 3), z0 + 13, z1 - 18, 1.0, 'z'), m)
    for s in (1, -1): F(kasten((s * 12.6, y0 - 2.4, (z0 + z1 - 5) / 2), (1.7, 3.6, (z1 - z0 - 33) / 2), .8), m)
    for dz in (z0 + 19, z1 - 24): F(lege(inbus(3.2, 2.6) if L == 0 else zyl(0, 2.6, 3.2, .4, 10), (1, 0, 0), (14.1, y0 - 1.4, dz)), Mo.stahl)
    k = ohne(zyl(ra - 2.5, ra + 7.5, 8.2, (0, 1.0), 32 if L == 0 else 12), *([] if L else kerben(8.2, ra + 1, ra + 6.2, 24, .45, .5)), *([] if L else [kasten((0, 0, ra + 7.6), (5, .8, 1.0), 0)])); F(ohne(k.transform(np.column_stack([richt((0, 1, 0)), (0, ym, zm)])), zyl(z0 - 5, z1 + 5, ri, 0, n, c=(0, ym, 0))), m); F(ohne(k.transform(np.column_stack([richt((-1, 0, 0)), (0, ym, zm)])), zyl(z0 - 5, z1 + 5, ri, 0, n, c=(0, ym, 0))), m)
    F(ohne(zyl(ra - 2.5, ra + 5.5, 9.4, (0, 1.2), 32 if L == 0 else 12).transform(np.column_stack([richt((1, 0, 0)), (0, ym, zm)])), zyl(z0 - 5, z1 + 5, ri, 0, n, c=(0, ym, 0))), Mo.poly); F(zyl(z0 + 1.6, z0 + 2.6, ri + .5, 0, n, c=(0, ym, 0)) if 0 else reifen([(ri - .9, z0 + 2), (ri + .3, z0 + 2), (ri + .3, z0 + 5), (ri - .9, z0 + 5)], n, c=(0, ym, 0)), Mo.gummi)
    if L: F(zyl(z1 - 9, z1 - 8, ri + .3, 0, n, c=(0, ym, 0)), Mo.glas)
