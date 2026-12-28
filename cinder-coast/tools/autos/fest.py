# Brücke zur Fräswerkstatt (tools/waffen/werk.py): geschlossene Körper mit Fasen und exakten Schnitten für Motoren, Gussteile und Beschläge.
# Maße in Millimetern (x links, y oben, z nach vorn, Boden y = 0); fest() liefert ein Netz in Metern mit den Materialnummern der Fahrzeuge.
import os, sys, numpy as np, netz
_g = netz.GEWICHT.copy()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waffen'))
import werk as W
from werk import Manifold, m3, stapel, platte, eck, rund, kasten, zyl, loft, lege, richt, um, schieb, tasche, bohrer, summe, ohne, feder, kerben, implizit, saeule, oval, welle, ccw, versatz, koerper, fl
from werk import dreh as kdreh, zug as kzug, draht as kdraht, spiegel as kspiegel, reifen as kring
netz.GEWICHT[:] = _g
from netz import Netz, eins, norm, rundweg, drehung, kreis, richtig
def fest(M, m=0, w=52, G=None): # Körper → Netz in Metern; Flächen ohne eigenes Material bekommen m
    q = M.to_mesh(); V, N, T, F = W.glaetten(q.vert_properties[:, :3].astype(float), q.tri_verts.astype(np.int64), q.face_id.astype(np.int64), w); tm = np.array(W.TM)[F]; g = np.zeros((len(V), 2))
    if G is not None: g[:] = G(V) if callable(G) else G
    return Netz(V * .001, N, T, np.where(tm < 0, m, tm), g)
def bogen(P, r, n=8): # Linienzug im Raum mit runden Ecken (Radius r), gleichmäßig genug für Rohre und Schläuche
    P = [np.asarray(p, float) for p in P]; r = [r] * (len(P) - 2) if np.isscalar(r) else r; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = norm(a - b), norm(c - b); w = np.arccos(np.clip(u @ v, -1, 1))
        if w > 3.1 or r[i - 1] <= 0: out.append(b); continue
        d = min(r[i - 1] / np.tan(w / 2), np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49); R = d * np.tan(w / 2); m = b + norm(u + v) * (R / np.sin(w / 2)); p, q = b + u * d - m, b + v * d - m; da = np.arccos(np.clip(p @ q / R ** 2, -1, 1)); k = max(int(np.ceil(n * da / 1.5)), 2)
        for t in np.linspace(0, 1, k + 1): out.append(m + (np.sin((1 - t) * da) * p + np.sin(t * da) * q) / np.sin(da))
    return np.array(out + [P[-1]])
def weg(P, n=40): # glatte Kurve durch Stützpunkte (Catmull-Rom über die Bogenlänge)
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]); return CubicSpline(s, P)(np.linspace(0, s[-1], n))
def hochweg(P, h=(0, 1, 0)): # Bezugsrichtung für Rohre, deren Bahn fast parallel zu h läuft: verdrehungsarm mitgeführt
    P = np.asarray(P, float); t = norm(np.gradient(P, axis=0)); h = np.asarray(h, float); a = norm(h - t[0] * (h @ t[0])) if abs(h @ t[0]) < .95 else norm(np.cross(t[0], [1., .2, .1])); o = [a]
    for i in range(1, len(P)): a = norm(a - t[i] * (a @ t[i])); o.append(a)
    return np.array(o)
def schlauch(P, r, m, n=10, lagen=None): # Rohr entlang einer Raumkurve als Netz in Metern; r Zahl oder Verlauf
    P = np.asarray(P, float) * .001; H = hochweg(P); sk = None if np.isscalar(r) else np.asarray(r, float) / np.max(r); return netz.zug(P, kreis(np.max(r) * .001, n), m, hochs=H, skala=sk, hart=.2)
# Schraubenköpfe: Achse z, Auflage bei 0
def inbus(r=4, h=None, m=14, loch=9): h = h or r * 1.1; return ohne(zyl(-1, h, r, (0, r * .14), 20, m=m), kdreh([(r * .56, h * .35), (r * .56, h + 1)], 6, m=loch, facette=True))
def sechskant(r=6, h=None, m=14, bund=1.35): # Bundschraube: Sechskant mit Teller
    h = h or r * .95; q = kdreh([(r, 0), (r, h * .84), (r * .84, h)], 6, m=m, facette=True); return summe(q, zyl(-1, r * .16, r * bund, (0, r * .08), 20, m=m)) if bund else q
def mutter(r=8, h=8, d=5, m=14): return summe(kdreh([(r * .9, 0), (r, h * .12), (r, h * .88), (r * .9, h)], 6, m=m, facette=True), zyl(h * .5, h + 4, d, (0, .8), 16, m=m))
