# Liest freie Möbelmodelle (CC0, Poly Haven, als GLB mit Meshopt gepackt) und legt sie als Blender-Objekte an. Nur Daten, kein fremder Code.
import base64, json, os, re, struct
import numpy as np, meshoptimizer as mo, bpy
QUELLE = os.environ.get('MOEBEL', ''); TMP = os.environ.get('AUS_RA', '/tmp/') + 'tex/'
KT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NK = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def glb(name):
    t = open(f'{QUELLE}/{name}.js', encoding='utf8').read(); b = base64.b64decode(re.search(r'["\'`]([A-Za-z0-9+/=]{200,})["\'`]', t).group(1)); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); return j, b[28 + n:]
def sicht(j, B, i, memo):
    if i in memo: return memo[i]
    v = j['bufferViews'][i]; e = v.get('extensions', {}).get('EXT_meshopt_compression')
    if not e: r = np.frombuffer(B, np.uint8, v['byteLength'], v.get('byteOffset', 0)), v.get('byteStride', 0)
    else:
        q = bytes(B[e.get('byteOffset', 0):e.get('byteOffset', 0) + e['byteLength']]); st, c = e['byteStride'], e['count']
        if e['mode'] == 'ATTRIBUTES':
            a = np.ascontiguousarray(mo.decode_vertex_buffer(c, st, q)); a = np.frombuffer(a.tobytes(), np.uint8).reshape(c, st).copy(); f = e.get('filter', 'NONE')
            if f == 'OCTAHEDRAL': a = oct(a, st)
            elif f != 'NONE': raise SystemExit('Filter ' + f)
        else: a = np.frombuffer(np.asarray(mo.decode_index_buffer(c, st, q)).tobytes()[:c * st], np.uint8).reshape(c, st)
        r = a.reshape(-1), st
    memo[i] = r; return r
def oct(a, st): # Normalen aus der Achteck-Ablage
    T = np.int8 if st == 4 else np.int16; m = 127 if st == 4 else 32767; q = np.frombuffer(a.tobytes(), T).reshape(-1, 4).astype(np.float32); x, y, o = q[:, 0], q[:, 1], np.maximum(q[:, 2], 1); x, y = x / o, y / o; z = 1 - np.abs(x) - np.abs(y); t = np.maximum(-z, 0); x = x + np.where(x >= 0, -t, t); y = y + np.where(y >= 0, -t, t); l = np.sqrt(x * x + y * y + z * z); r = np.round(np.stack([x / l, y / l, z / l, q[:, 3] / m], 1) * m).astype(T); return np.frombuffer(r.tobytes(), np.uint8).reshape(-1, st).copy()
def feld(j, B, i, memo):
    a = j['accessors'][i]; d, st = sicht(j, B, a['bufferView'], memo); T = KT[a['componentType']]; k = NK[a['type']]; w = np.dtype(T).itemsize * k; st = st or w; o = a.get('byteOffset', 0); n = a['count']; ix = o + np.arange(n)[:, None] * st + np.arange(w)[None]; r = np.frombuffer(d[ix].tobytes(), T).reshape(n, k)
    if a.get('normalized'): r = np.maximum(r.astype(np.float32) / np.iinfo(T).max, -1)
    return r
def matrix(k):
    if 'matrix' in k: return np.array(k['matrix'], float).reshape(4, 4).T
    M = np.eye(4); s = k.get('scale', [1, 1, 1]); x, y, z, w = k.get('rotation', [0, 0, 0, 1]); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(s); M[:3, 3] = k.get('translation', [0, 0, 0]); return M
BILD = {}
def bild(name, j, B, ti, daten):
    q = j['textures'][ti]; i = q.get('extensions', {}).get('EXT_texture_webp', {}).get('source', q.get('source')); k = (name, i, daten)
    if k in BILD: return BILD[k]
    v = j['bufferViews'][j['images'][i]['bufferView']]; os.makedirs(TMP, exist_ok=True); p = f'{TMP}{name}_{i}.webp'
    if not os.path.exists(p): open(p, 'wb').write(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
    I = bpy.data.images.load(p, check_existing=True)
    if daten: I = I.copy(); I.colorspace_settings.name = 'Non-Color'
    BILD[k] = I; return I
MAT = {}
def stoff(name, j, B, mi, kasten=0.0, farbe=None, rau=None, hell=1.0): # kasten > 0: Projektion von drei Seiten, Kachel in Metern
    k = (name, mi, kasten, farbe, rau, hell)
    if k in MAT: return MAT[k]
    m = j['materials'][mi]; p = m.get('pbrMetallicRoughness', {}); M = bpy.data.materials.new(name); M.use_nodes = True; T = M.node_tree; N, L = T.nodes, T.links; bs = N['Principled BSDF']; co = None
    if kasten: g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = 1 / kasten; L.new(g.outputs['Position'], mp.inputs[0]); co = mp.outputs[0]
    def tex(ti, daten):
        x = N.new('ShaderNodeTexImage'); x.image = bild(name, j, B, ti, daten)
        if kasten: x.projection = 'BOX'; x.projection_blend = 0.1; L.new(co, x.inputs[0])
        return x
    if 'baseColorTexture' in p:
        x = tex(p['baseColorTexture']['index'], False); c = x.outputs[0]
        if farbe or hell != 1.0: mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(c, mx.inputs[6]); f = farbe or (1, 1, 1); mx.inputs[7].default_value = (f[0] * hell, f[1] * hell, f[2] * hell, 1); mx.clamp_result = False; c = mx.outputs[2]
        L.new(c, bs.inputs['Base Color'])
        if m.get('alphaMode') in ('MASK', 'BLEND'): L.new(x.outputs[1], bs.inputs['Alpha'])
    else: bs.inputs['Base Color'].default_value = p.get('baseColorFactor', [.8, .8, .8, 1])
    if 'metallicRoughnessTexture' in p and rau is None: x = tex(p['metallicRoughnessTexture']['index'], True); s = N.new('ShaderNodeSeparateColor'); L.new(x.outputs[0], s.inputs[0]); L.new(s.outputs[1], bs.inputs['Roughness']); (L.new(s.outputs[2], bs.inputs['Metallic']) if p.get('metallicFactor', 1) > 0 else None)
    else: bs.inputs['Roughness'].default_value = rau if rau is not None else p.get('roughnessFactor', .8); bs.inputs['Metallic'].default_value = p.get('metallicFactor', 0) if 'metallicRoughnessTexture' not in p else 0
    if 'normalTexture' in m and not kasten: x = tex(m['normalTexture']['index'], True); nm = N.new('ShaderNodeNormalMap'); L.new(x.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], bs.inputs['Normal'])
    MAT[k] = M; return M
NETZ = {}
def moebel(name): # Liste (Netz, Matrix) je Modell; Blender: x rechts, y Tiefe, z hoch
    if name in NETZ: return NETZ[name]
    j, B = glb(name); memo = {}; R = []
    def geh(i, M):
        k = j['nodes'][i]; M = M @ matrix(k)
        if 'mesh' in k:
            for pr in j['meshes'][k['mesh']]['primitives']:
                A = pr['attributes']; V = feld(j, B, A['POSITION'], memo).astype(np.float64); V = (M @ np.c_[V, np.ones(len(V))].T).T[:, :3]; Nn = feld(j, B, A['NORMAL'], memo)[:, :3].astype(np.float64); Nn = (np.linalg.inv(M[:3, :3]).T @ Nn.T).T; Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9); UV = feld(j, B, A['TEXCOORD_0'], memo).astype(np.float64); tt = j['materials'][pr['material']]['pbrMetallicRoughness'].get('baseColorTexture', {}).get('extensions', {}).get('KHR_texture_transform'); UV = UV * np.array(tt.get('scale', [1, 1])) + np.array(tt.get('offset', [0, 0])) if tt else UV; I = feld(j, B, pr['indices'], memo).ravel().astype(np.int64); I = I[:len(I) // 3 * 3].reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; I = I[np.unique(np.sort(I, 1), axis=0, return_index=True)[1]].ravel()
                V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); Nn = np.stack([Nn[:, 0], -Nn[:, 2], Nn[:, 1]], 1); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); f = len(I) // 3; me.loops.add(f * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32)); me.polygons.add(f); me.polygons.foreach_set('loop_start', np.arange(0, f * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(f, bool)); uv = me.uv_layers.new(name='uv'); u = UV[I]; uv.data.foreach_set('uv', np.stack([u[:, 0], 1 - u[:, 1]], 1).astype(np.float32).ravel()); me.validate(clean_customdata=False); me.update(); me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in Nn]); me.materials.append(stoff(name, j, B, pr['material'])); R.append(me)
        for c in k.get('children', []): geh(c, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: geh(i, np.eye(4))
    P = np.concatenate([np.array([v.co for v in m.vertices]) for m in R]); NETZ[name] = (R, P.min(0), P.max(0)); return NETZ[name]
def flaeche(name, meter, farbe=None, rau=None, hell=1.0): j, B = glb(name); return stoff(name, j, B, 0, kasten=meter, farbe=farbe, rau=rau, hell=hell)
def leeren(): NETZ.clear(); MAT.clear(); BILD.clear()
