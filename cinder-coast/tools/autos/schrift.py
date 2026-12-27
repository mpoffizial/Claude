# Erhabene Schriftzüge und Folienbeschriftung aus den Spielschriften (Sofia Sans, OFL); alle Namen sind erfunden
import os, tempfile, numpy as np
from netz import *
ORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'node_modules', '@fontsource')
ART = dict(breit='sofia-sans-semi-condensed/files/sofia-sans-semi-condensed-latin-800-normal.woff2', kursiv='sofia-sans-semi-condensed/files/sofia-sans-semi-condensed-latin-700-italic.woff2', schmal='sofia-sans-extra-condensed/files/sofia-sans-extra-condensed-latin-800-normal.woff2')
_f = {}
def text(t, h, art='breit', dick=0.0, sperr=1.06, res=3): # Dreiecke in der Ebene: x nach rechts, y nach oben, z = Dicke; Großbuchstaben h hoch
    import bpy
    if art not in _f:
        from fontTools.ttLib import TTFont
        p = os.path.join(tempfile.mkdtemp(), art + '.ttf'); f = TTFont(os.path.join(ORD, ART[art])); f.flavor = None; f.save(p); _f[art] = (bpy.data.fonts.load(p), f['OS/2'].sCapHeight / f['head'].unitsPerEm)
    f, k = _f[art]; c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = f; c.size = 1; c.resolution_u = res; c.space_character = sperr; c.fill_mode = 'BOTH' if dick else 'FRONT'; c.extrude = 0.5 if dick else 0; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles()
    V = np.array([v.co for v in m.vertices], float).reshape(-1, 3); T = np.array([q.vertices for q in m.loop_triangles], int).reshape(-1, 3); bpy.data.objects.remove(o)
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g = np.linalg.norm(n, axis=1) > 1e-9; T, n = T[g], n[g]; s = h / k / _groesse(f); V = V * [s, s, 1]
    if dick: weg = n[:, 2] < -0.9 * np.linalg.norm(n, axis=1); T = T[~weg]; V[:, 2] = np.where(V[:, 2] > 0, dick, -0.0008)
    else: V[:, 2] = 0; T = np.where((n[:, 2] < 0)[:, None], T[:, ::-1], T)
    V[:, 0] -= V[:, 0].min(); return V, T
_g = {}
def _groesse(f): # Blender skaliert Schriften auf eine eigene Bezugshöhe: am Buchstaben H messen
    import bpy
    if f.name not in _g:
        c = bpy.data.curves.new('t', 'FONT'); c.body = 'H'; c.font = f; c.size = 1; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); y = np.array([v.co for v in m.vertices])[:, 1]; bpy.data.objects.remove(o); _g[f.name] = float(np.ptp(y)) / _f_k(f)
    return _g[f.name]
def _f_k(f): return next(k for g, k in _f.values() if g == f) if any(g == f for g, _ in _f.values()) else 1.0
def aufbringen(strahl, F, V, T, wo, x, y, m, kante=None): # wo: 'v' vorn, 'h' hinten, 'l' links, 'r' rechts; x, y = linke untere Ecke aus Sicht des Betrachters
    e = {'v': (1, 0, 0), 'h': (-1, 0, 0), 'l': (0, 0, -1), 'r': (0, 0, 1)}[wo]; d = {'v': (0, 0, -1), 'h': (0, 0, 1), 'l': (-1, 0, 0), 'r': (1, 0, 0)}[wo]; a = {'v': (0, 0, F.zf + 0.35), 'h': (0, 0, F.zr - 0.35), 'l': (F.B + 0.4, 0, 0), 'r': (-F.B - 0.4, 0, 0)}[wo]
    P0 = np.asarray(a, float) + np.outer(V[:, 0], e) + np.outer(V[:, 1] + y, (0, 1, 0)) + np.asarray(e, float) * 0 + np.asarray({'v': (x, 0, 0), 'h': (x, 0, 0), 'l': (0, 0, x), 'r': (0, 0, x)}[wo], float)
    P, N = strahl(F, P0, d, 40); Q = P + N * (V[:, 2:3] + 0.0012); I = T.ravel(); W = Q[I]; g = norm(np.cross(W[1::3] - W[0::3], W[2::3] - W[0::3])); f = (g * N[I[0::3]]).sum(1) > 0.8; M = np.repeat(g, 3, 0); M[np.repeat(f, 3)] = N[I][np.repeat(f, 3)]
    return Netz(W, M, np.arange(len(W)).reshape(-1, 3), np.where(f, m, m if kante is None else kante))
