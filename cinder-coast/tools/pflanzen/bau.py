# Pflanzenwerkstatt: Zweige, Blätter und Blüten als echte Geometrie, von Blender (Cycles) senkrecht abfotografiert.
# Ergebnis je Feld: Farbe + Deckung, Normale, Lichtdurchlass. Maße in Metern, x rechts, y oben, z zum Betrachter.
import os, sys, numpy as np, bpy
from math import pi, tau
def rnd(s): return np.random.default_rng(s)
def lin(h): c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float64) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def nor(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def V(*a): return np.array(a, np.float64)
# ---------------- Blattumrisse: halbe Breite über der Länge, Größtwert 1 ----------------
def umriss(art, t):
    s = np.sin(pi * np.clip(t, 0, 1)); e = 1e-4
    w = {'ovat': lambda: np.sin(pi * t ** .62) ** .85 * (1 - .22 * t), 'herz': lambda: np.maximum(t, e) ** .32 * (1 - t) ** .78 * 1.62, 'lanz': lambda: np.sin(pi * t ** .86) ** .82, 'ellip': lambda: s ** .62,
         'obov': lambda: np.sin(pi * t ** 1.45) ** .7, 'schmal': lambda: np.minimum(1, t * 14) * np.minimum(1, (1 - t) ** .75 * 1.6), 'schwert': lambda: np.minimum(1, .55 + t * 3) * (1 - t ** 2.2), 'halm': lambda: (1 - t) ** .55 * np.minimum(1, .75 + t), 'agave': lambda: (.72 + .28 * np.sin(pi * np.minimum(t * 1.5, 1))) * (1 - t ** 3) ** .8, 'kelch': lambda: np.maximum(t, e) ** .55 * (1 - t ** 5) ** .5}[art]()
    return np.maximum(w, 0)
class Zweig:
    def __init__(s, saat): s.r = rnd(saat); s.P = []; s.F = []; s.C = []; s.T = []; s.W = []; s.n = 0
    def _netz(s, P, F, C, uv, w): s.P.append(P.reshape(-1, 3)); s.F.append(F + s.n); s.C.append(np.broadcast_to(C, P.shape).reshape(-1, 3)); s.T.append(uv.reshape(-1, 2)); s.W.append(np.broadcast_to(w, P.shape[:-1]).reshape(-1)); s.n += P.size // 3
    # viele Blätter auf einmal: Ansatz P, Richtung D, Oberseite U, Länge L, Breite W (je Blatt), Farbe C
    def blaetter(s, P, D, U, L, W, C, form='ovat', nu=9, nv=5, bieg=.5, falt=.25, welle=.0, zahn=0, dreh=0, durch=1.0, stiel=.0, ader=1.0, streu=.12, rand=None):
        P = np.atleast_2d(P); m = len(P); r = s.r; D = nor(np.broadcast_to(D, (m, 3)).astype(float)); U = np.broadcast_to(U, (m, 3)).astype(float); U = nor(U - (U * D).sum(-1, keepdims=True) * D); S = np.cross(D, U); L = np.broadcast_to(L, m).astype(float); W = np.broadcast_to(W, m).astype(float)
        t = np.linspace(0, 1, nu); q = np.linspace(-1, 1, nv); w = umriss(form, t); 
        if zahn: w = w * (1 + .07 * (np.abs(((t * zahn) % 1) - .5) * 4 - 1) * (t > .08) * (t < .97))
        b = np.broadcast_to(bieg, m) * (1 + .35 * r.standard_normal(m)); a = b[:, None] * t; ca = np.cos(a); sa = np.sin(a); dt = 1 / (nu - 1); y = np.concatenate([np.zeros((m, 1)), np.cumsum((ca[:, 1:] + ca[:, :-1]) / 2 * dt, 1)], 1); z = -np.concatenate([np.zeros((m, 1)), np.cumsum((sa[:, 1:] + sa[:, :-1]) / 2 * dt, 1)], 1)
        ph = r.random((m, 2)) * tau; fa = np.broadcast_to(falt, m) * (1 + .4 * r.standard_normal(m)); dr = dreh * r.standard_normal(m)[:, None] * t
        X = q[None, None, :] * w[None, :, None] * (W / 2)[:, None, None]; ab = np.abs(q)[None, None, :] * w[None, :, None] * (W / 2)[:, None, None]
        zl = z[:, :, None] * L[:, None, None] + ab * fa[:, None, None] * 1.0 + welle * W[:, None, None] * np.sin(t[None, :, None] * 9 + ph[:, :1, None]) * q[None, None, :] ** 2 * .5
        X2 = X * np.cos(dr)[:, :, None] ; zl = zl + X * np.sin(dr)[:, :, None]
        Y = (y * L[:, None])[:, :, None] + stiel * L[:, None, None]
        # Biegung kippt die Querrichtung nicht, deshalb genügt die einfache Zusammensetzung
        G = P[:, None, None, :] + X2[..., None] * S[:, None, None, :] + Y[..., None] * D[:, None, None, :] + zl[..., None] * U[:, None, None, :]
        C = np.broadcast_to(C, (m, 3)).astype(float); k = 1 + streu * r.standard_normal((m, 1)); C = np.clip(C * k, .002, 1); mid = np.exp(-(q / .10) ** 2)[None, None, :, None]; hell = 1 + ader * .55 * mid; cc = C[:, None, None, :] * hell * (1 - .16 * (1 - t)[None, :, None, None] * 1.0) * np.ones((m, nu, nv, 1))
        if rand is not None: e = np.clip((np.abs(q)[None, None, :, None] - .62) / .38, 0, 1) ** 1.5; cc = cc * (1 - e) + np.asarray(rand)[None, None, None, :] * e
        i = np.arange(nu * nv).reshape(nu, nv); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = (f[None] + (np.arange(m) * nu * nv)[:, None, None]).reshape(-1, 4)
        uv = np.stack([np.broadcast_to(t[:, None], (nu, nv)), np.broadcast_to(q[None] * .5 + .5, (nu, nv))], -1); vv = (r.random(m) * 1000).astype(int); UV = np.broadcast_to(uv, (m, nu, nv, 2)).copy(); UV[..., 0] = (UV[..., 0] * .98 + .01) + 2 * (vv % 8)[:, None, None]  # Nummer der Aderung steckt in der ganzen Zahl
        s._netz(G, F, cc, UV, durch)
        if stiel: 
            for j in range(m): s.rohr(np.stack([P[j], P[j] + D[j] * stiel * L[j]]), [.0012, .0008], C[j] * 1.1, 4)
    def rohr(s, pts, rad, C, sd=6, durch=.05, narbe=0):
        pts = np.asarray(pts, float); n = len(pts); rad = np.broadcast_to(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(rad))), np.atleast_1d(rad)), n); d = nor(np.gradient(pts, axis=0)); a = np.where(np.abs(d[:, :1]) > .8, V(0, 0, 1), V(1, 0, 0)); b = nor(np.cross(d, a)); a = np.cross(b, d); w = np.linspace(0, tau, sd, endpoint=False)
        G = pts[:, None] + (a[:, None] * np.cos(w)[None, :, None] + b[:, None] * np.sin(w)[None, :, None]) * rad[:, None, None]; i = np.arange(n * sd).reshape(n, sd); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4); c = np.asarray(C, float) * (1 + .15 * s.r.standard_normal((n, 1, 1))); s._netz(G, F, np.clip(np.broadcast_to(c, G.shape), .002, 1), np.full((n, sd, 2), [-1., .5]), durch)
    # Drehkörper mit gewelltem Rand: Blütentrichter, Knospen, Beeren. Profil = [(Radius, Höhe, Farbmischung)]
    def kelche(s, P, D, gr, profil, C0, C1, sd=15, lapp=0, lt=.0, kipp=0.0, durch=.8, streu=.1):
        P = np.atleast_2d(P); m = len(P); r = s.r; D = nor(np.broadcast_to(D, (m, 3)).astype(float)); a = np.where(np.abs(D[:, :1]) > .8, V(0, 0, 1), V(1, 0, 0)); b = nor(np.cross(D, a)); a = np.cross(b, D); pr = np.asarray(profil, float); n = len(pr); w = np.linspace(0, tau, sd, endpoint=False); gr = np.broadcast_to(gr, m) * (1 + .12 * r.standard_normal(m)); ph = r.random(m) * tau
        k = np.linspace(0, 1, n) ** 2; ww = w[None, None, :] + ph[:, None, None]; R = pr[None, :, 0, None] * (1 + k[None, :, None] * lt * np.cos(lapp * w)[None, None, :]) * gr[:, None, None]; H = (pr[None, :, 1, None] + k[None, :, None] * lt * .35 * np.cos(lapp * w + .6)[None, None, :]) * gr[:, None, None] * np.ones((1, 1, sd))
        G = P[:, None, None] + a[:, None, None] * (R * np.cos(ww))[..., None] + b[:, None, None] * (R * np.sin(ww))[..., None] + D[:, None, None] * H[..., None]; i = np.arange(n * sd).reshape(n, sd); j = np.roll(i, -1, 1); f = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4); F = (f[None] + (np.arange(m) * n * sd)[:, None, None]).reshape(-1, 4)
        C0 = np.broadcast_to(C0, (m, 3)); C1 = np.broadcast_to(C1, (m, 3)); c = (C0[:, None] * (1 - pr[None, :, 2:3]) + C1[:, None] * pr[None, :, 2:3]) * (1 + streu * r.standard_normal((m, 1, 1))); s._netz(G, F, np.clip(np.broadcast_to(c[:, :, None], G.shape), .002, 1), np.full((m, n, sd, 2), [-1., .5]), durch)
    def netz(s): return np.concatenate(s.P), np.concatenate(s.F), np.concatenate(s.C), np.concatenate(s.T), np.concatenate(s.W)
def kurve(a, b, bogen, n=12): a = V(*a); b = V(*b); m = (a + b) / 2 + V(*bogen); t = np.linspace(0, 1, n)[:, None]; return a * (1 - t) ** 2 + m * 2 * t * (1 - t) + b * t * t
def auf(pts, t): # Punkt und Richtung auf einem Linienzug
    pts = np.asarray(pts); n = len(pts) - 1; x = np.clip(np.atleast_1d(t), 0, 1) * n; i = np.minimum(x.astype(int), n - 1); f = (x - i)[:, None]; return pts[i] * (1 - f) + pts[i + 1] * f, nor(pts[i + 1] - pts[i])
# ---------------- Adern: acht verschiedene Blattflächen übereinander ----------------
def adernbild(z=256):
    B = np.ones((8 * z // 2, z), np.float32); t, q = np.meshgrid((np.arange(z) + .5) / z, (np.arange(z // 2) + .5) / (z // 2) * 2 - 1)
    for k in range(8):
        r = rnd(40 + k); n = r.integers(7, 12); a = np.abs(q); x = t * n - a * 1.9 + .12 * np.sin(t * 9 + k); d = np.abs(x - np.round(x)); b = 1 - .13 * np.exp(-((d - .22) / .16) ** 2) + .10 * np.exp(-(d / .06) ** 2); f = np.fft.irfft2(np.fft.rfft2(r.standard_normal((z // 2, z))) * np.exp(-(np.hypot(*np.meshgrid(np.fft.rfftfreq(z) * z, np.fft.fftfreq(z // 2) * z // 2)) / 14) ** 2), s=(z // 2, z)); f /= f.std() + 1e-6; b *= 1 + .09 * f; fl = np.fft.irfft2(np.fft.rfft2(r.standard_normal((z // 2, z))) * np.exp(-(np.hypot(*np.meshgrid(np.fft.rfftfreq(z) * z, np.fft.fftfreq(z // 2) * z // 2)) / 30) ** 2), s=(z // 2, z)); fl /= fl.std(); b *= 1 - .35 * (fl > 2.75); B[k * z // 2:(k + 1) * z // 2] = b
    return B
# ---------------- Blender ----------------
def szene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = False; c.max_bounces = 0; c.transparent_max_bounces = 24; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.3; s.render.film_transparent = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('KERNE', '2')); s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGBA'; s.render.use_persistent_data = True
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.clip_end = 20; o = bpy.data.objects.new('k', cam); o.location = (0, 0, 8); s.collection.objects.link(o); s.camera = o; return s
def werkstoff(name, art):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0]); g = N.new('ShaderNodeNewGeometry')
    if art == 'farbe':
        c = N.new('ShaderNodeVertexColor'); c.layer_name = 'C'; im = N.new('ShaderNodeTexImage'); b = adernbild(); h, w = b.shape; I = bpy.data.images.new('adern', w, h, float_buffer=True); I.colorspace_settings.name = 'Non-Color'; px = np.ones((h, w, 4), np.float32); px[..., :3] = b[..., None]; I.pixels.foreach_set(px.ravel()); im.image = I; im.extension = 'EXTEND'; u = N.new('ShaderNodeUVMap'); u.uv_map = 'uv'; L.new(u.outputs[0], im.inputs[0]); mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L.new(c.outputs[0], mx.inputs[0]); L.new(im.outputs[0], mx.inputs[1])
        # Rückseite heller und matter
        bk = N.new('ShaderNodeMix'); bk.data_type = 'RGBA'; bk.inputs[0].default_value = 0; L.new(mx.outputs[0], bk.inputs[6]); hb = N.new('ShaderNodeVectorMath'); hb.operation = 'MULTIPLY_ADD'; hb.inputs[1].default_value = (1.25, 1.12, 1.3); hb.inputs[2].default_value = (.012, .014, .008); L.new(mx.outputs[0], hb.inputs[0]); L.new(hb.outputs[0], bk.inputs[7]); L.new(g.outputs['Backfacing'], bk.inputs[0]); L.new(bk.outputs[2], em.inputs[0])
    if art == 'normale': v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (.5,) * 3; v.inputs[2].default_value = (.5,) * 3; L.new(g.outputs['Normal'], v.inputs[0]); L.new(v.outputs[0], em.inputs[0])
    if art == 'schatten': a = N.new('ShaderNodeAmbientOcclusion'); a.samples = 4; a.inputs['Distance'].default_value = .16; L.new(a.outputs['AO'], em.inputs[0])
    if art == 'dicke': # jede Lage halbiert, Holz schluckt fast alles
        t = N.new('ShaderNodeBsdfTransparent'); mi = N.new('ShaderNodeMixShader'); w = N.new('ShaderNodeAttribute'); w.attribute_name = 'W'; r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = -.55; r.inputs[2].default_value = 1; L.new(w.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], mi.inputs[0]); L.new(t.outputs[0], mi.inputs[1]); L.new(em.outputs[0], mi.inputs[2]); em.inputs[0].default_value = (0, 0, 0, 1); L.new(mi.outputs[0], out.inputs[0])
    return m
def rechne(s, M, zw, bw, bh, px, py, tmp, mitte=(0, 0), proben=48):
    P, F, C, T, W = zw.netz(); me = bpy.data.meshes.new('n'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); nf = len(F); me.loops.add(nf * 4); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, nf * 4, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); me.update()
    ca = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); c4 = np.ones((len(P), 4), np.float32); c4[:, :3] = C; ca.data.foreach_set('color', c4.ravel()); wa = me.attributes.new('W', 'FLOAT', 'POINT'); wa.data.foreach_set('value', W.astype(np.float32)); uv = me.uv_layers.new(name='uv'); t = T.copy(); num = np.floor(np.maximum(t[:, 0], 0) / 2); u = np.where(t[:, 0] < 0, .5, t[:, 0] - num * 2); v = (num + np.clip(t[:, 1], .02, .98)) / 8; uv.data.foreach_set('uv', np.stack([u, v], 1)[F.ravel()].astype(np.float32).ravel()); o = bpy.data.objects.new('n', me); s.collection.objects.link(o); cam = s.camera; cam.location = (mitte[0], mitte[1], 8); cam.data.ortho_scale = max(bw, bh); s.render.resolution_x = px; s.render.resolution_y = py; E = {}
    import cv2
    for k, n in (('farbe', proben), ('normale', proben), ('schatten', proben), ('dicke', proben // 2)): me.materials.clear(); me.materials.append(M[k]); s.cycles.samples = n; s.render.filepath = tmp + k + '.png'; bpy.ops.render.render(write_still=True); b = cv2.imread(tmp + k + '.png', cv2.IMREAD_UNCHANGED); E[k] = b[..., [2, 1, 0, 3]].astype(np.float32) / 65535
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); a = E['farbe'][..., 3]; q = lambda k: E[k][..., :3]; ao = np.clip(q('schatten')[..., 0], 0, 1); n = q('normale') * 2 - 1; n[a < .01] = (0, 0, 1); n = nor(n); d = np.clip((1 - E['dicke'][..., 3]) / np.maximum(1 - a * .55, .05), 0, 1); return q('farbe'), a, n, ao, np.where(a > .01, np.clip((1 - E['dicke'][..., 3] - (1 - a)) / np.maximum(a, .02) / .45, 0, 1), 0)
