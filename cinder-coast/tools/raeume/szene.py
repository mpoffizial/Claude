# Bühne für die gerenderten Räume: x rechts, y in die Tiefe, z hoch; Fenster in der Ebene y = 0, Kamera davor.
# Je Raum zwei Lichter: Tageslicht durchs Fenster und die eigenen Lampen; dazu die Tiefe für die räumliche Darstellung im Spiel.
import os, math, random
import numpy as np, bpy, mathutils
import laden
from laden import moebel, flaeche
class Buehne:
    def __init__(s, W, H, T, saat=1):
        bpy.ops.wm.read_factory_settings(use_empty=True); laden.leeren(); s.W, s.H, s.T = W, H, T; s.r = random.Random(saat); s.sc = bpy.context.scene; s.F = {}; s.tag, s.lampe = [], []; s.leucht = []; s.viele = []
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    # ---- Werkstoffe
    def stoff(s, c, rau=.6, metall=0, glanz=0, name=None, schein=0, durch=0, leucht=0, lack=0):
        k = (tuple(np.round(c, 4)), rau, metall, glanz, schein, durch, leucht, lack)
        if k in s.F: return s.F[k]
        m = bpy.data.materials.new(name or 'f'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall; b.inputs['Transmission Weight'].default_value = durch; b.inputs['Sheen Weight'].default_value = schein; b.inputs['Coat Weight'].default_value = lack
        if durch: b.inputs['IOR'].default_value = 1.12 if durch > .95 else 1.4
        if leucht: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = leucht; s.leucht.append((b, leucht))
        s.F[k] = m; return m
    def bunt(s, sat=.6, lo=.05, hi=.6): # gedämpfte Farbe
        import colorsys; h = s.r.random(); v = s.r.uniform(lo, hi); return colorsys.hsv_to_rgb(h, sat * s.r.uniform(.4, 1), v)
    # ---- Körper
    def neu(s, me, mat, ort=(0, 0, 0), dreh=0, gr=(1, 1, 1), rx=0, ry=0, glatt=False):
        o = bpy.data.objects.new('o', me); o.location = ort; o.rotation_euler = (rx, ry, dreh); o.scale = gr; s.sc.collection.objects.link(o)
        if mat is not None: me.materials.clear(); me.materials.append(mat)
        if glatt: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        return o
    def kasten(s, x, y, z, w, d, h, mat, r=.004, dreh=0, rx=0, ry=0, seg=2): # Mitte unten
        me = bpy.data.meshes.new('k'); a, b = w / 2, d / 2; V = [(i * a, j * b, k * h) for k in (0, 1) for j in (-1, 1) for i in (-1, 1)]; me.from_pydata(V, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); o = s.neu(me, mat, (x, y, z), dreh, rx=rx, ry=ry)
        if r: q = o.modifiers.new('b', 'BEVEL'); q.width = min(r, w * .45, d * .45, h * .45); q.segments = seg; q.harden_normals = False; me.polygons.foreach_set('use_smooth', np.ones(6, bool)); q.limit_method = 'NONE'
        else: me.polygons.foreach_set('use_smooth', np.zeros(6, bool))
        return o
    def klein(s, x, y, z, w, d, h, mat, dreh=0): s.viele.append((x, y, z, w, d, h, dreh, mat)) # Mitte unten, ohne Fase, alles wird ein Netz
    def binde(s): # gesammelte Kästen anlegen: getrennt nach Vordergrund und dem, was an den Wänden steht
        q0 = s.viele; s.viele = []
        for hinten in (True, False):
            q = [v for v in q0 if s.wand(v[0] - v[3] / 2, v[0] + v[3] / 2, v[1] + v[4] / 2, v[2], v[2] + v[5]) == hinten]
            if not q: continue
            A = np.array([v[:7] for v in q], float); M = []; mi = {}
            for v in q:
                if v[7].name not in mi: mi[v[7].name] = len(M); M.append(v[7])
            E = np.array([(i, j, k) for k in (0, 1) for j in (-.5, .5) for i in (-.5, .5)]); P = E[None] * A[:, None, 3:6]; c, t = np.cos(A[:, 6])[:, None], np.sin(A[:, 6])[:, None]; X = P[..., 0] * c - P[..., 1] * t + A[:, None, 0]; Y = P[..., 0] * t + P[..., 1] * c + A[:, None, 1]; V = np.stack([X, Y, P[..., 2] + A[:, None, 2]], -1).reshape(-1, 3); F = np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); F = (F[None] + np.arange(len(q))[:, None, None] * 8).reshape(-1, 4)
            me = bpy.data.meshes.new('v'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); n = len(F); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32)); me.polygons.foreach_set('material_index', np.repeat([mi[v[7].name] for v in q], 6).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.zeros(n, bool)); me.update()
            for m in M: me.materials.append(m)
            s.neu(me, None)['hinten'] = hinten
    def wand(s, x0, x1, y1, z0, z1): return s.T - y1 < .45 or s.W / 2 - max(abs(x0), abs(x1)) < .30 or z1 < .06 or z0 > s.H - .10 # steht an Wand, liegt am Boden oder klebt an der Decke
    def vordergrund(s): # was einzeln frei im Raum steht oder hängt; große Möbel (Theke, Sofa, Regalinsel) bleiben auch in der hinteren Lage stehen
        bpy.context.view_layer.update(); R = []
        for o in s.sc.collection.objects:
            if o.type != 'MESH' or not o.visible_camera or 'hinten' in o: continue
            P = np.array([o.matrix_world @ mathutils.Vector(v) for v in o.bound_box]); a, b = P.min(0), P.max(0); d = b - a
            if o.name.split('.')[0] in ('plant', 'light', 'chair', 'stool', 'outdoor', 'ottoman', 'decor'): R.append(o); continue
            if not (s.wand(a[0], b[0], b[1], a[2], b[2]) or not o.get('frei') and (d[0] * d[1] > .7 or max(d[0], d[1]) > 1.2)): R.append(o)
        return R
    def schlauch(s, K, mat, n=22, falten=0, tief=0, dreh=0, ort=(0, 0, 0)): # Körper aus Ellipsen: (x, y, z, halbe Breite, halbe Tiefe), Falten nach unten stärker
        V, F = [], []; k = len(K)
        for a, (x, y, z, rx, ry) in enumerate(K):
            for i in range(n):
                w = i / n * 2 * math.pi; f = 1 + tief * (a / max(k - 1, 1)) ** 1.5 * math.sin(w * falten + a * .25); V.append((x + rx * f * math.cos(w), y + ry * (f if falten else 1) * math.sin(w), z))
        for a in range(k - 1):
            for i in range(n): j = (i + 1) % n; F.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
        F += [tuple(range(n)), tuple(range((k - 1) * n, k * n))[::-1]]; me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); me.validate(); me.update(); o = s.neu(me, mat, ort, dreh, glatt=True); o['frei'] = 1; e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = 1.0; return o
    def dreh(s, prof, x, y, z, mat, n=40, gr=(1, 1, 1), rot=0, rx=0): # Drehkörper aus (Radius, Höhe)
        V, F = [], []
        for i in range(n):
            c, q = math.cos(i / n * 2 * math.pi), math.sin(i / n * 2 * math.pi); V += [(r * c, r * q, h) for r, h in prof]
        k = len(prof)
        for i in range(n):
            j = (i + 1) % n; F += [(i * k + a, j * k + a, j * k + a + 1, i * k + a + 1) for a in range(k - 1)]
        me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); me.validate(); me.update(); o = s.neu(me, mat, (x, y, z), rot, gr, rx=rx, glatt=True); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .7; return o
    def zyl(s, x, y, z, r, h, mat, n=32, r2=None): r2 = r if r2 is None else r2; return s.dreh([(0, 0), (r, 0), (r2, h), (0, h)], x, y, z, mat, n)
    def stab(s, a, b, r, mat, n=10):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); o = s.zyl(0, 0, 0, r, L, mat, n); o.location = a; o.rotation_euler = (math.acos(d[2] / L), 0, math.atan2(d[1], d[0]) + math.pi / 2); return o
    def kugel(s, x, y, z, r, mat, gr=(1, 1, 1), dreh=0): return s.dreh([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 13)], x, y, z, mat, 20, gr, dreh)
    def moebel(s, name, x, y, dreh=0, z=0, gr=1.0, farbe=None):
        R, a, b = moebel(name); O = []
        for me in R:
            o = bpy.data.objects.new(name, me); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(dreh)); o.scale = (gr,) * 3; s.sc.collection.objects.link(o); O.append(o)
        return O
    def tuch(s, x, y, z, w, h, mat, falten=9, tief=.035, ry=0, saat=0, oben=.4): # hängender Stoff mit Falten
        n, m = 120, 24; V = []
        for j in range(m + 1):
            v = j / m
            for i in range(n + 1):
                u = i / n; k = tief * (oben + (1 - oben) * v); V.append(((u - .5) * w + .25 * k * math.sin(u * falten * 6.283 * 2 + saat), k * math.sin(u * falten * 6.283 + .8 * math.sin(u * 11 + saat) + .3 * v), -v * h))
        F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); return s.neu(me, mat, (x, y, z), ry, glatt=True)
    # ---- Hülle
    def huelle(s, wand, boden, decke=(.78, .77, .74), seite=None, sockel=True, balken=False):
        W, H, T = s.W, s.H, s.T; seite = seite or wand; q = lambda P, m: s.neu((lambda me: (me.from_pydata(P, [], [(0, 1, 2, 3)]), me)[1])(bpy.data.meshes.new('w')), m)
        q([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, T, 0), (-W / 2, T, 0)], boden); q([(-W / 2, T, H), (W / 2, T, H), (W / 2, 0, H), (-W / 2, 0, H)], s.stoff(decke, .9) if isinstance(decke, tuple) else decke); q([(-W / 2, T, 0), (W / 2, T, 0), (W / 2, T, H), (-W / 2, T, H)], wand); q([(-W / 2, 0, 0), (-W / 2, T, 0), (-W / 2, T, H), (-W / 2, 0, H)], seite); q([(W / 2, T, 0), (W / 2, 0, 0), (W / 2, 0, H), (W / 2, T, H)], seite)
        if sockel: m = s.stoff((.72, .71, .68), .5); s.kasten(0, T - .008, 0, W, .016, .08, m, .003); s.kasten(-W / 2 + .008, T / 2, 0, .016, T, .08, m, .003); s.kasten(W / 2 - .008, T / 2, 0, .016, T, .08, m, .003)
        # Fensterwand von innen hell: hält das Licht im Raum
        m = s.stoff((.62, .61, .58), .9); o = q([(-W / 2, -.01, 0), (-W / 2, -.01, H), (W / 2, -.01, H), (W / 2, -.01, 0)], m); o.visible_camera = False; o.visible_shadow = True; s.vorn = o
    def tuer(s, x, seite=0, m=None, h=2.02, w=.86): # Zimmertür: seite 0 = Rückwand, ±1 = Seitenwand
        m = m or s.stoff((.70, .69, .65), .4); g = s.stoff((.6, .6, .58), .3, 1); a = {0: (x, s.T - .02, 0), 1: (s.W / 2 - .02, x, -math.pi / 2), -1: (-s.W / 2 + .02, x, math.pi / 2)}[seite]; c, q = math.cos(a[2]), math.sin(a[2]); P = lambda u, t: (a[0] + u * c + t * q, a[1] + u * q - t * c)
        for u in (-1, 1): s.kasten(*P(u * (w / 2 + .035), 0), 0, .07, .06, h + .07, m, .006, a[2])
        s.kasten(*P(0, 0), h, w + .14, .06, .07, m, .006, a[2]); s.kasten(*P(0, -.012), 0, w, .035, h, m, .004, a[2]); s.kasten(*P(0, .010), .22, w * .66, .02, h * .32, m, .012, a[2]); s.kasten(*P(0, .010), h * .5, w * .66, .02, h * .4, m, .012, a[2]); p = P(-w * .4, .05); s.kasten(p[0], p[1], 1.0, .12, .02, .022, g, .008, a[2])
    def bild(s, x, z, w, h, seite=0, rahmen=(.05, .04, .035), motiv=None):
        a = {0: (x, s.T - .02, 0), 1: (s.W / 2 - .02, x, -math.pi / 2), -1: (-s.W / 2 + .02, x, math.pi / 2)}[seite]; s.kasten(a[0], a[1], z, w, .03, h, s.stoff(rahmen, .4), .004, a[2]); c, q = math.cos(a[2]), math.sin(a[2]); g = lambda t: (a[0] + t * q, a[1] - t * c); s.kasten(*g(.012), z + .025, w - .05, .012, h - .05, s.stoff((.82, .8, .75), .7), 0, a[2])
        # abstraktes Motiv aus wenigen Farbflächen
        P = motiv or [s.bunt(.7, .12, .75) for _ in range(4)]; bw, bh = w - .15, h - .15
        for i in range(5): u, v = s.r.uniform(-.5, .3), s.r.uniform(0, .7); ww, hh = s.r.uniform(.2, .5 - u if u > 0 else .7), s.r.uniform(.12, 1 - v); ww = min(ww, .5 - u); xx = (u + ww / 2) * bw; s.kasten(g(.019 + i * .0012)[0] + xx * c, g(.019 + i * .0012)[1] + xx * q, z + .075 + v * bh, ww * bw, .001, hh * bh, s.stoff(P[i % 4], .8), 0, a[2])
    # ---- Licht
    def himmel(s, k=1.0): # Tageslicht: Fensterfläche als leuchtender Himmel, unten der helle Boden draußen
        for (z0, z1, c, e) in ((s.H * .42, s.H * .97, (.80, .90, 1.0), 1.0), (s.H * .06, s.H * .42, (1.0, .95, .86), .55)):
            l = bpy.data.lights.new('t', 'AREA'); l.shape = 'RECTANGLE'; l.size = s.W * .92; l.size_y = z1 - z0; l.color = c; l.energy = k * e * math.pi * l.size * l.size_y * 2.6; o = bpy.data.objects.new('t', l); o.location = (0, .012, (z0 + z1) / 2); o.rotation_euler = (math.radians(90 if e == 1 else 104), 0, 0); o.visible_camera = False; s.sc.collection.objects.link(o); s.tag.append(o)
    def punkt(s, x, y, z, w, c=(1, .80, .58), r=.06): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = (x, y, z); o.visible_camera = False; s.sc.collection.objects.link(o); s.lampe.append(o); return o
    def strahler(s, x, y, z, w, ziel=None, c=(1, .84, .66), winkel=70): l = bpy.data.lights.new('s', 'SPOT'); l.energy = w; l.color = c; l.spot_size = math.radians(winkel); l.spot_blend = .5; l.shadow_soft_size = .03; o = bpy.data.objects.new('s', l); o.location = (x, y, z); t = ziel or (x, y, 0); d = np.array(t, float) - (x, y, z); L = np.linalg.norm(d); o.rotation_euler = (math.acos(-d[2] / L), 0, math.atan2(d[1], d[0]) - math.pi / 2); o.visible_camera = False; s.sc.collection.objects.link(o); s.lampe.append(o)
    def flaechenlicht(s, x, y, z, w, d, e, c=(1, .95, .88), rahmen=True): # flache Deckenleuchte
        s.kasten(x, y, z - .012, w, d, .012, s.stoff(c, .5, leucht=5.0), 0); l = bpy.data.lights.new('f', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, d; l.energy = e; l.color = c; o = bpy.data.objects.new('f', l); o.location = (x, y, z - .02); o.visible_camera = False; s.sc.collection.objects.link(o); s.lampe.append(o)
        if rahmen: s.kasten(x, y, z - .010, w + .03, d + .03, .010, s.stoff((.7, .7, .7), .4), 0)
    def strahlerschiene(s, y, xs, z, e=60, ziel=None, c=(1, .86, .70)):
        m = s.stoff((.03, .03, .032), .4); s.kasten(0, y, z - .02, max(xs) - min(xs) + .5, .03, .02, m, .003)
        for x in xs: t = ziel(x) if ziel else (x, y + .8, 0); s.stab((x, y, z - .02), (x, y, z - .08), .008, m); d = np.array(t, float) - (x, y, z - .13); d /= np.linalg.norm(d); p = np.array((x, y, z - .13)); s.stab(p - d * .07, p + d * .07, .035, m, 16); s.stab(p + d * .071, p + d * .073, .029, s.stoff((1, .9, .75), .5, leucht=22), 16); s.strahler(*(p + d * .09), e, t, c)
    def stehlampe(s, x, y, h=1.5, e=45, c=(1, .72, .45)): m = s.stoff((.10, .08, .05), .3, .8); s.zyl(x, y, 0, .14, .02, m); s.stab((x, y, 0), (x, y, h), .011, m); s.dreh([(.19, h - .06), (.13, h + .20)], x, y, 0, s.stoff((1, .80, .56), .8, leucht=2.6)); s.punkt(x, y, h + .06, e, c, .05); s.punkt(x, y, h + .32, e * .5, c, .08)
    def tischlampe(s, x, y, z, h=.42, e=22, fuss=(.75, .72, .66)): m = s.stoff(fuss, .35); s.dreh([(0, 0), (.05, 0), (.06, .02), (.045, .10), (.02, h * .55), (.008, h * .62), (.008, h * .8)], x, y, z, m); s.dreh([(.13, h * .58), (.09, h)], x, y, z, s.stoff((1, .78, .52), .8, leucht=3.0)); s.punkt(x, y, z + h * .75, e, (1, .70, .42), .04)
    def haengelampe(s, name, x, y, z, gr=1.0, e=45, c=(1, .78, .55), tief=-.05): s.moebel(name, x, y, 0, z, gr); s.zyl(x, y, z - .012, .055 * gr, .01, s.stoff((1, .82, .58), .5, leucht=14)); s.punkt(x, y, z + tief * gr, e, c, .06); s.punkt(x, y, z + .55 * gr, e * .16, c, .1)
    # ---- Inhalt
    def buecher(s, x0, x1, y, z, hmax=.30, tief=.17, dichte=.92, dreh=0, ux=(1, 0)):
        x = x0
        while x < x1 - .02:
            b = s.r.uniform(.016, .048); h = min(hmax * .94, s.r.uniform(.17, .29)); t = s.r.uniform(.12, tief)
            if s.r.random() > dichte: x += s.r.uniform(.05, .16); continue
            c = s.r.choice([s.bunt(.75, .08, .5), s.bunt(.5, .15, .7), (.62, .58, .48), (.05, .05, .055), (.45, .08, .05)]); m = s.stoff(tuple(round(v * 12) / 12 for v in c), .65); s.klein((x + b / 2) if ux == (1, 0) else y, y - tief + t / 2 if ux == (1, 0) else x + b / 2, z, b * .94, t, h, m, 0 if ux == (1, 0) else math.pi / 2); x += b
    def regal(s, x, y, w, h, d=.30, reihen=5, mat=None, inhalt=None, rueck=True, spalten=1):
        m = mat or s.stoff((.32, .20, .11), .5); t = .022
        for i in range(spalten + 1): s.kasten(x - w / 2 + i * w / spalten, y, 0, t, d, h, m, .003)
        for i in range(reihen + 1): s.kasten(x, y, i * (h - t) / reihen, w, d - .004, t, m, .003)
        if rueck: s.kasten(x, y + d / 2 - .005, 0, w, .008, h, m, 0)
        if inhalt:
            for i in range(reihen):
                for j in range(spalten): inhalt(x - w / 2 + j * w / spalten + .02, x - w / 2 + (j + 1) * w / spalten - .02, y, i * (h - t) / reihen + t, (h - t) / reihen - t, i, j)
    def flasche(s, x, y, z, h=.30, c=(.02, .06, .02), r=.036): s.dreh([(0, 0), (r, 0), (r, h * .55), (r * .85, h * .64), (r * .38, h * .76), (r * .34, h * .97), (r * .42, h * .97), (r * .42, h), (0, h)], x, y, z, s.stoff(c, .08, lack=1), 18); s.dreh([(r * 1.01, h * .16), (r * 1.01, h * .44)], x, y, z, s.stoff((.75, .70, .58), .7), 18)
    def teller(s, x, y, z, r=.12, c=(.8, .8, .78)): s.dreh([(0, .004), (r * .6, .004), (r, .018), (r, .022), (r * .6, .010), (0, .010)], x, y, z, s.stoff(c, .25), 28)
    def becher(s, x, y, z, h=.09, r=.038, c=(.8, .8, .78)): s.dreh([(0, 0), (r * .8, 0), (r, h), (r * .9, h), (r * .72, .01), (0, .01)], x, y, z, s.stoff(c, .25), 20)
    def tisch(s, x, y, w, d, h=.74, platte=None, bein=None, dreh=0, dick=.035):
        p = platte or s.stoff((.38, .25, .14), .4); b = bein or p; c, q = math.cos(dreh), math.sin(dreh); s.kasten(x, y, h - dick, w, d, dick, p, .006, dreh)
        for i in (-1, 1):
            for j in (-1, 1): u, v = i * (w / 2 - .06), j * (d / 2 - .06); s.kasten(x + u * c - v * q, y + u * q + v * c, 0, .045, .045, h - dick, b, .004, dreh)
    def bildschirm(s, x, y, z, w=.55, h=.32, dreh=0, hell=(.35, .55, .8), e=1.2): m = s.stoff((.015, .015, .017), .25); c, q = math.cos(dreh), math.sin(dreh); s.kasten(x, y, z + .10, w, .022, h, m, .004, dreh); s.kasten(x + q * .0125, y - c * .0125, z + .108, w - .016, .001, h - .016, s.stoff(hell, .2, leucht=e), 0, dreh); s.kasten(x - q * .03, y + c * .03, z, .05, .03, .16, m, .004, dreh); s.kasten(x, y, z, .22, .16, .012, m, .005, dreh)
    def schreibtisch(s, x, y, w=1.5, d=.75, dreh=0, holz=None, schirme=1, stuhl='chair.shell-stacking', papier=True):
        me = s.stoff((.6, .6, .6), .3, .7); s.tisch(x, y, w, d, .73, holz or s.stoff((.72, .70, .66), .35), me, dreh, .026); c, q = math.cos(dreh), math.sin(dreh); P = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
        for i in range(schirme): u = (i - (schirme - 1) / 2) * .58; p = P(u, .16); s.bildschirm(p[0], p[1], .73, dreh=dreh + (-.12 * (i - (schirme - 1) / 2) * 2), hell=s.r.choice([(.25, .5, .8), (.7, .75, .8), (.1, .16, .2)]))
        p = P(0, -.14); s.kasten(p[0], p[1], .73, .42, .13, .014, s.stoff((.05, .05, .055), .5), .004, dreh); p = P(.32, -.14); s.kasten(p[0], p[1], .73, .06, .10, .025, s.stoff((.05, .05, .055), .4), .012, dreh)
        if papier:
            for i in range(3): p = P(s.r.uniform(-w * .42, -w * .25), s.r.uniform(-.2, .2)); s.kasten(p[0], p[1], .73 + i * .003, .21, .297, .003, s.stoff((.82, .82, .80), .8), 0, dreh + s.r.uniform(-.4, .4))
            p = P(w * .4, .1); s.becher(p[0], p[1], .73, c=s.bunt(.6, .2, .7))
        if stuhl: p = P(s.r.uniform(-.1, .1), -d * .75); s.moebel(stuhl, p[0], p[1], math.degrees(dreh) + 180 + s.r.uniform(-25, 25))
    def teppich(s, x, y, w, d, c=None, dreh=0): s.kasten(x, y, 0, w, d, .012, flaeche('floor.carpet-wool', 1.4, farbe=c or (1, 1, 1)), .004, dreh)
    # ---- Aufnahme
    def aufnahme(s, pfad, px, py, proben=96, hinten=False): # hinten: erst die Dicke der freien Möbel (doppelte Größe), dann das Bild ohne sie
        s.binde(); sc = s.sc; W, H, T = s.W, s.H, s.T; cam = bpy.data.cameras.new('k'); cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan(W / 2 / T); cam.clip_start = T * 1.0 + .0005; cam.clip_end = 60; o = bpy.data.objects.new('k', cam); o.location = (0, -T, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
        ax = (W / H) * (py / px); sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (ax, 1) if ax >= 1 else (1, 1 / ax); sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.adaptive_threshold = .02; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = 1; c.denoiser = 'OPENIMAGEDENOISE'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('KERNE', '4')); sc.view_settings.view_transform = 'Raw'; sc.render.use_persistent_data = True
        sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.image_settings.color_mode = 'RGB'; E = {}
        def mach(k, f=1): sc.render.resolution_x, sc.render.resolution_y = px * f, py * f; sc.render.filepath = f'{pfad}_{k}.exr'; bpy.ops.render.render(write_still=True); I = bpy.data.images.load(sc.render.filepath); a = np.array(I.pixels[:], np.float32).reshape(py * f, px * f, -1)[::-1, :, :3].copy(); bpy.data.images.remove(I); os.remove(sc.render.filepath); return a
        def tief(k, f=1, lage=0): # Tiefe der ersten oder einer dahinter liegenden Fläche; Grün = Rückseite, Blau = getroffen
            m = bpy.data.materials.new('z'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); cd = N.new('ShaderNodeCameraData'); mt = N.new('ShaderNodeMath'); mt.operation = 'MULTIPLY_ADD'; mt.inputs[1].default_value = 1 / T; mt.inputs[2].default_value = -1; L.new(cd.outputs['View Z Depth'], mt.inputs[0]); em = N.new('ShaderNodeEmission'); ge = N.new('ShaderNodeNewGeometry'); co = N.new('ShaderNodeCombineXYZ'); co.inputs[2].default_value = 1; L.new(mt.outputs[0], co.inputs[0]); L.new(ge.outputs['Backfacing'], co.inputs[1]); L.new(co.outputs[0], em.inputs[0]); ou = N.new('ShaderNodeOutputMaterial'); lp = N.new('ShaderNodeLightPath'); le = N.new('ShaderNodeMath'); le.operation = 'LESS_THAN'; le.inputs[1].default_value = lage - .5; L.new(lp.outputs['Transparent Depth'], le.inputs[0]); mi = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); L.new(le.outputs[0], mi.inputs[0]); L.new(em.outputs[0], mi.inputs[1]); L.new(tr.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], ou.inputs[0])
            v = [(q, q.hide_render) for q in s.lampe + s.tag]
            for q, _ in v: q.hide_render = True
            sc.view_layers[0].material_override = m; c.use_denoising = False; c.samples = 1; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BOX'; c.max_bounces = 0; a = mach(k, f); sc.view_layers[0].material_override = None
            for q, h in v: q.hide_render = h
            return a
        if hinten: # Dicke: von der Vorderseite bis dahin, wo der Körper wieder verlassen ist; offene Häute gelten als dünn
            t0 = tief('d0', 2)[..., 0]; n = np.ones_like(t0); d = np.full_like(t0, .03 / T)
            for k in range(1, 5): a = tief(f'd{k}', 2, k); da = a[..., 2] > .5; n = n + np.where(da, np.where(a[..., 1] > .5, -1, 1), 0); zu = da & (n == 0); d[zu] = np.maximum(a[..., 0] - t0, .03 / T)[zu]; n[zu] = 99
            E['dicke'] = np.clip(d, 0, 1); E['vorn'] = np.clip(t0, 0, 1)
            for q in s.vordergrund(): q.visible_camera = False # nur für die Kamera weg: ihre Schatten bleiben
        def fein(): c.samples = proben; c.use_adaptive_sampling = True; c.max_bounces = 7; c.use_denoising = True; c.pixel_filter_type = 'BLACKMAN_HARRIS'
        fein()
        for q in s.lampe: q.hide_render = True
        for b, e in s.leucht: b.inputs['Emission Strength'].default_value = 0
        E['tag'] = mach('tag')
        for q in s.lampe: q.hide_render = False
        for q in s.tag: q.hide_render = True
        for b, e in s.leucht: b.inputs['Emission Strength'].default_value = e
        E['lampe'] = mach('lampe'); E['tiefe'] = np.clip(tief('tiefe')[..., 0], 0, 1); return E
