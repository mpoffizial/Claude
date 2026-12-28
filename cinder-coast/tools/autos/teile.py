# Anbauteile und Ausstattung: Punkte auf der Außenhaut, Leuchten, Grill, Spiegel, Griffe, Wischer, Kennzeichen, Auspuff, Fenster- und Türlinien
from form import *
def strahl(F, P, D, n=70): # vom Startpunkt in Richtung D bis zur Außenhaut
    P = np.array(P, float).reshape(-1, 3).copy(); D = norm(np.broadcast_to(np.asarray(D, float), P.shape).copy()); g = np.where(P[:, :1] < 0, [[-1.0, 1, 1]], [[1.0, 1, 1]]); P = P * g; D = D * g # die Formel gilt nur für x >= 0
    for _ in range(n): f = F.F(P); P = P + D * np.clip(f, -0.04, 0.25)[:, None] * 0.85
    return P * g, norm(grad(F.F, P)) * g
def umlauf(F, u, y, k=1.0, hinten=False): # Punkt der Bug- oder Heckrundung zur Koordinate u = x + k * Abstand zur Wagenspitze
    u, y = np.broadcast_arrays(np.asarray(u, float), np.asarray(y, float)); u, y = u.ravel(), y.ravel(); s = -1 if hinten else 1; ze = F.zr if hinten else F.zf; w = np.linspace(-0.25, 1.75, 60); c = ze - s * 0.9; n = len(u); W = np.tile(w, n); Y = np.repeat(y, len(w)); D = np.stack([np.sin(W), W * 0, s * np.cos(W)], 1); P, _ = strahl(F, np.array([0, 0, c]) + D * 1.7 + Y[:, None] * [0, 1, 0], -D); U_ = (P[:, 0] + k * s * (ze - P[:, 2])).reshape(n, -1); a = np.array([np.interp(q, r, w) for q, r in zip(u, U_)]); D = np.stack([np.sin(a), a * 0, s * np.cos(a)], 1); return strahl(F, np.array([0, 0, c]) + D * 1.7 + y[:, None] * [0, 1, 0], -D)
def fein(L, d=0.02): # Linienzug gleichmäßig unterteilen
    L = np.asarray(L, float); o = [L[:1]]
    for a, b in zip(L[:-1], L[1:]): n = max(1, int(np.ceil(np.linalg.norm(b - a) / d))); o.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(o)
def glattweg(L, d=0.015, r=0.03): return fein(L, d) if len(L) < 3 else _gw(np.asarray(L, float), d, r)
def _gw(L, d, r): L = fein(L, d); k = max(1, r / d); q = ndimage.gaussian_filter1d(L, k, axis=0, mode='nearest'); q[0], q[-1] = L[0], L[-1]; return q
def leiste(P, N, prof, m, **k): return zug(P, prof, m, hochs=N, **k) # Profil auf der Außenhaut: Achse 1 quer, Achse 2 nach außen
class Bau(Wagen):
    def dist(s, fn, k): # Funktion f(P) auf der Außenhaut als echter Abstand zur Linie f = 0
        V = s.q.V; d = np.full(len(V), 9.0); i = np.where(k)[0]; f = fn(V[i]); n = np.abs(f) < 0.12; j = i[n]; g = grad(fn, V[j]); N = s.q.N[j]; g -= N * (g * N).sum(1, keepdims=True); d[i] = f; d[j] = f[n] / np.clip(np.linalg.norm(g, axis=1), 0.25, 4); return d
    # Abstände zu den Kabinenflächen (innen negativ)
    def fA(s, P): F = s.F; return (P[:, 2] - F.cW(P[:, 0], P[:, 1])) * F.cW.norm(P[:, 0], P[:, 1])
    def fC(s, P): F = s.F; return (F.cR(P[:, 0], P[:, 1]) - P[:, 2]) * F.cR.norm(P[:, 0], P[:, 1])
    def fD(s, P): F = s.F; return (P[:, 1] - F.cD(P[:, 0], P[:, 2])) * F.cD.norm(P[:, 0], P[:, 2])
    def fS(s, P): F = s.F; return (P[:, 0] - F.cS(P[:, 2], P[:, 1])) * F.cS.norm(P[:, 2], P[:, 1])
    tolS = 0.02 # wie weit die Seitenscheibe in die Rundung zu Dach und Frontscheibe reichen darf
    def m_seite(s, tol=0.02): return s.F.an_seite(s.q.V, tol) & (s.q.V[:, 0] > 0.3)
    # Seitenfenster: gemeinsamer Umriss, dann Scheiben zwischen den Pfosten (Liste von (z vorn(y), z hinten(y)))
    def seitenfenster(s, dlo, scheiben, leiste=0.009, zier=Mt.chrome, gummi=0.007, tief=0.005, pfosten=Mt.piano):
        d = s.dist(dlo, s.m_seite(s.tolS) & (s.q.V[:, 1] > s.F.belt(s.q.V[:, 2]) - 0.04)); q = s.q
        if s.lod == 2: q.linien(d, (0,)); q.m[q.zwischen(q.f, -9, 0)] = Mt.glass; return
        d = q.linien(d, ((-leiste, 0, 0.004) if s.lod == 0 else (-leiste, 0)) if leiste else (0,)); q.m[q.zwischen(d, -9, -leiste)] = pfosten; k = q.zwischen(d, -leiste, 0)
        if leiste: q.m[k] = zier; q.woelbe(k, 0.7) if s.lod == 0 else None
        for a, b in scheiben:
            fn = lambda P: R(R(dlo(P) + leiste + 0.001, P[:, 2] - a(P[:, 1]) if a else -9 + 0 * P[:, 2], 0.012), b(P[:, 1]) - P[:, 2] if b else -9 + 0 * P[:, 2], 0.012)
            d = s.dist(fn, s.m_seite(s.tolS) & (s.q.V[:, 1] > s.F.belt(s.q.V[:, 2]) - 0.04)); s.fenster(d, 0, gummi, tief)
    # Front- oder Heckscheibe mit schwarzem Rand
    def scheibe(s, fn, vorn=True, rand=0.028, unten=0.05, tief=0.003):
        V = s.q.V; k = (s.q.N[:, 2] * (1 if vorn else -1) > 0.05) & (V[:, 1] > s.F.belt(V[:, 2]) - 0.12) & ((s.fA(V) if vorn else s.fC(V)) > -0.08); d = s.dist(fn, k); q = s.q
        if s.lod == 2: d = q.linien(d, (-0.015,)); q.m[q.zwischen(d, -9, -0.015)] = Mt.glass; return
        d = q.linien(d, (-rand, 0, 0.004) if s.lod == 0 else (-rand, 0)); q.m[q.zwischen(d, -rand, 0)] = Mt.piano; k = q.zwischen(d, -9, -rand); q.m[k] = Mt.glass
        if s.lod == 0: q.b[q.zwischen(d, 0, 0.004)] = 1; q.senke(q.zwischen(d, -9, 0), tief, Mt.rubber, None, 0.5)
    def linie(s, fn, k, **o): s.fuge(s.dist(fn, k), **o)
    def fleck(s, fn, k, m, nur=None): return s.flaeche(s.dist(fn, k), m, nur)
    # Leuchte: Umriss in (u, y); Gehäuse, Lichtleiter und Linsen folgen der Rundung, darüber klare Abdeckung
    def leuchte(s, L, hinten=False, k=1.0, tief=0.05, r=0.012, wand=Mt.housing, boden=Mt.housing, deckel=Mt.cover, leiter=(), linsen=(), dir=None, z0=1.0, lu=False):
        L = rundweg(L, r); d = s.hinten(L, -z0, k) if hinten else s.vorn(L, z0, k); sg = -1 if hinten else 1
        if s.lod == 2: s.flaeche(d, Mt.tail if hinten else Mt.lens); return
        s.oeffnung(d, tief if s.lod == 0 else 0.012, wand, boden, (0, 0, -sg) if dir is None else dir, deckel=deckel, rund=0.003)
        for g in leiter: # (Punkte (u, y), Breite, Höhe, Material, Tiefe)
            W = np.asarray(g[0], float); W = glattweg(W, 0.018 if s.lod == 0 else 0.05, 0.012); P, N = umlauf(s.F, W[:, 0], W[:, 1], k, hinten); b, h, m, t = g[1:5]; s.teil.append(leiste(P - N * t, N, recht(b / 2, h / 2, min(b, h) * 0.3, 2) if s.lod == 0 else recht(b / 2, h / 2), m))
        for g in linsen: # (x, y, Radius, Material, Tiefe)
            x, y, ra, m, t = g[:5]; P, N = umlauf(s.F, [x], [y], k, hinten) if lu else strahl(s.F, [[x, y, s.F.zf * sg + sg * 0.3 if not hinten else s.F.zr - 0.3]], (0, 0, -sg)); s.linse(P[0] - np.array([0, 0, sg * t]), ra, m, sg)
    def linse(s, c, ra, m=Mt.lens, sg=1, ring=Mt.chrome):
        n = 22 if s.lod == 0 else 10; a = [dreh([(ra * np.sin(t), ra * 0.55 * np.cos(t)) for t in np.linspace(1.45, 0, 6 if s.lod == 0 else 3)], n, m, hart=0)]
        if s.lod == 0: a.append(dreh([(ra * 0.97, -0.004), (ra * 1.03, 0.008), (ra * 1.12, 0.009), (ra * 1.2, 0.002), (ra * 1.2, -0.03)][::-1], n, ring)); a.append(dreh([(ra * 1.22, 0.004), (ra * 1.50, 0.016), (ra * 1.54, 0.014)][::-1], n, Mt.spiegelweiss)); a.append(dreh([(ra * 1.54, 0.014), (ra * 1.62, 0.006), (ra * 1.62, -0.05)][::-1], n, Mt.piano))
        for q in a: s.teil.append(q.bewegt(np.diag([1, 1, sg]), c))
    # Grill: Öffnung mit waagerechten Lamellen (oder Gitter) hinter dem Rahmen
    def grill(s, L, tief=0.045, r=0.02, rahmen=0.010, rm=Mt.chrome, lamellen=6, lm=Mt.piano, dick=0.007, breit=0.022, vor=0.010, senkrecht=0, sm=None, hinten=False, boden=Mt.dark, u=0.0, z0=1.0):
        L = rundweg(L, r); d = s.hinten(L, -z0, u) if hinten else s.vorn(L, z0, u); sg = -1 if hinten else 1; s.oeffnung(d, tief if s.lod < 2 else 0, Mt.piano, boden, (0, 0, -sg), rahmen=rahmen if s.lod < 2 else 0, rm=rm)
        if s.lod == 2: return
        y0, y1 = L[:, 1].min(), L[:, 1].max(); ze = s.F.zr if hinten else s.F.zf
        def spanne(L, y, a=0): p, q = L, np.roll(L, -1, 0); k = (p[:, 1 - a] > y) != (q[:, 1 - a] > y); return p[k, a] + (y - p[k, 1 - a]) / (q[k, 1 - a] - p[k, 1 - a]) * (q[k, a] - p[k, a])
        for i in range(lamellen):
            y = y0 + (y1 - y0) * (i + 0.5) / lamellen; X = spanne(L, y)
            if len(X) < 2: continue
            x0, x1 = max(0.0, X.min()), X.max(); x0 = X.min() if u else x0; x = np.linspace(x0, x1 - max(0.006, vor * 0.4 + dick * 0.5), 14 if s.lod == 0 else 5); P, _ = umlauf(s.F, x, x * 0 + y, u, hinten) if u else strahl(s.F, np.stack([x, x * 0 + y, x * 0 + ze + sg * 0.25], 1), (0, 0, -sg)); P = P - [0, 0, sg * vor]; p = recht(dick / 2, breit / 2, dick * 0.35, 2) if s.lod == 0 else recht(dick / 2, breit / 2); q = zug(P, p[:, ::-1] if False else p, lm, hoch=(0, 0, sg), kappen=False); s.teil.append(q)
        for i in range(senkrecht):
            x = (i + 0.5) / senkrecht * L[:, 0].max(); Y = spanne(L, x, 1)
            if len(Y) < 2: continue
            y = np.linspace(Y.min(), Y.max(), 6); P, _ = strahl(s.F, np.stack([y * 0 + x, y, y * 0 + ze + sg * 0.25], 1), (0, 0, -sg)); s.teil.append(zug(P - [0, 0, sg * (vor + 0.004)], recht(dick / 2, breit / 2.4), sm if sm is not None else lm, hoch=(0, 0, sg), kappen=False))
    def kennzeichen(s, y, hinten=False, hx=0.26, hy=0.056, neig=None, x=0.0, vor=0.004):
        if s.lod == 2: return
        sg = -1 if hinten else 1; F = s.F; P, N = strahl(F, [[0, y - hy, (F.zr if hinten else F.zf) + sg * 0.3], [0, y + hy, (F.zr if hinten else F.zf) + sg * 0.3], [hx * 0.9, y, (F.zr if hinten else F.zf) + sg * 0.3]], (0, 0, -sg)); a = np.arctan2((P[1, 2] - P[0, 2]) * sg, 2 * hy) if neig is None else neig; z = (P[:2, 2] * sg).mean() * sg; c = np.array([x, y, z + sg * (vor + 0.006)]); D = drehung('x', a * 1.0 if hinten else a) if sg > 0 else drehung('y', np.pi) @ drehung('x', a); g = []
        g.append(quader((0, 0, 0), (hx + 0.008, hy + 0.008, 0.006), 0.003, Mt.trim)); V = np.array([[-hx, -hy, 0], [hx, -hy, 0], [hx, hy, 0], [-hx, hy, 0]]) + [0, 0, 0.0068]; g.append(Netz(V, np.tile([0, 0, 1.0], (4, 1)), [[0, 1, 2], [0, 2, 3]], Mt.plate, [[0, 0], [1, 0], [1, 1], [0, 1]]))
        if s.lod == 0:
            for sx in (-1, 1): g.append(dreh([(0.004, 0), (0.004, 0.0022), (0, 0.0028)], 8, Mt.chrome).bewegt(np.eye(3), (sx * 0.09, hy * 0.72, 0.0066)))
        s.ganz += [q.bewegt(D, c) for q in g]
    ganz = None
    def schrift(s, t, h, wo, x, y, m=Mt.chrome, art='breit', dick=0.0028, sperr=1.06, mitte=False, fern=False): # fern: auch in der mittleren Stufe (Folien)
        if s.lod > (1 if fern else 0): return
        import schrift as S; V, T = S.text(t, h, art, dick, sperr, 3 if s.lod == 0 else 1); b = np.ptp(V[:, 0]); e = -1 if wo in 'hl' else 1; q = S.aufbringen(strahl, s.F, V, T, wo, x - (e * b / 2 if mitte else 0), y, m); s.ganz.append(q); return b
    def __init__(s, F, h=0.009, lod=0): super().__init__(F, h, lod); s.ganz = []; s.innen = []; s.innenh = []
    # Außenspiegel: tropfenförmiges Gehäuse, Fuß, Spiegelglas, Blinkerstreifen
    def spiegel(s, x, y, z, g=1.0, m=Mt.paint, fuss=Mt.piano, hoch=0.068, breit=0.105, lang=0.075, blink=True, eck=0.045):
        a = [x + 0.075 + breit * g, y + 0.02 + hoch * g, z]; hx, hy, hz = breit * g, hoch * g, lang * g
        def F(P):
            u, v, w = (P - a).T; vk = v + 0.10 * (u + hx) * 0.25; e = R(np.abs(u) - hx, np.abs(vk) - hy * (1 - 0.16 * (u / hx) - 0.10 * np.maximum(w / hz, 0)), eck * g); fr = w - hz * (1 - 0.42 * ((u - 0.02) / hx) ** 2 - 0.45 * (vk / hy) ** 2); f = R(e, fr * 0.8, 0.03 * g); return R(f, -w - 0.028 * g - 0.10 * u, 0.006)
        h = 0.0065 if s.lod == 0 else 0.014 if s.lod == 1 else 0.03; q = flaeche(F, np.array(a) - [hx + 0.02, hy + 0.03, 0.06], np.array(a) + [hx + 0.02, hy + 0.03, hz + 0.02], h, False, m)
        if s.lod < 2:
            V = q.V - a; u, v = V[:, 0], V[:, 1] + 0.10 * (V[:, 0] + hx) * 0.25; d = np.where(q.N[:, 2] < -0.4, R(np.abs(u) - hx, np.abs(v) - hy * (1 - 0.16 * (u / hx)), eck * g) + 0.009, 9.0); d = q.linien(d, (0,)); k = q.zwischen(d, -9, 0); q.senke(k, 0, Mt.trim, Mt.mirror, 0.4, dir=(0, 0, 0.006)) if s.lod == 0 else q.m.__setitem__(k, Mt.mirror); iv = np.unique(q.T[q.m == Mt.mirror]); q.N[iv] = norm(np.array([[-0.10, 0, -1.0]]))[0]
            if blink: V = q.V - a; d = np.where((q.N[:, 2] > -0.3) & (V[:, 0] > -0.2 * hx), np.abs(V[:, 1] + 0.012) - 0.0045, 9.0); q.teile(d); k = q.f[q.T].max(1) <= 1e-9; q.m[k] = Mt.turn
            V = q.V - a; d = np.where(q.N[:, 1] < 0.3, V[:, 1] + hy * 0.62, 9.0); q.teile(d); k = (q.f[q.T].max(1) <= 1e-9) & (q.m == m); q.m[k] = fuss
        s.teil.append(q); P = np.array([[x - 0.03, y - 0.012, z + 0.012], [x + 0.03, y + 0.0, z + 0.012], [x + 0.085, y + 0.018, z + 0.008], [x + 0.13, y + 0.04, z + 0.006]]); s.teil.append(zug(P, recht(0.034 * g, 0.013, 0.010, 2) if s.lod == 0 else recht(0.03, 0.012), fuss, skala=[1.25, 1.1, 0.95, 0.8]))
    # Türgriff: Mulde und Bügel
    def griff(s, z, y, m=Mt.paint, lang=0.095, mulde=True, hoch=0.0115):
        if s.lod == 2: return
        F = s.F
        if mulde and s.lod == 0:
            V = s.q.V; k = s.m_seite() & (np.abs(V[:, 2] - z) < 0.16) & (np.abs(V[:, 1] - y) < 0.1); d = np.full(len(V), 9.0); e = np.hypot((V[k, 2] - z - 0.01) / 0.062, (V[k, 1] - y) / 0.030) - 1; d[k] = e * 0.032; d = s.q.linien(d, (-0.022, -0.012, 0)); t = 0.016 * sst(0, -0.024, d); sel = s.q.zwischen(d, -9, 0); i = np.unique(s.q.T[sel]); s.q.V[i] -= s.q.N[i] * t[i][:, None]
            s.q.N[i] = norm(s.q.N[i] + np.stack([0 * i, -(s.q.V[i, 1] - y) / 0.03 * 0.7, -(s.q.V[i, 2] - z) / 0.062 * 0.5], 1) * sst(0, -0.008, d[i])[:, None])
        a = np.linspace(-1, 1, 15 if s.lod == 0 else 5); P, N = strahl(F, np.stack([a * 0 + 1.4, y + a * 0.0, z + a * lang], 1), (-1, 0, 0)); h = 0.020 * (1 - np.abs(a) ** 6) + 0.001; s.teil.append(leiste(P + N * h[:, None], N, recht(hoch, 0.0065, 0.005, 2) if s.lod == 0 else recht(hoch, 0.006), m))
    # Scheibenwischer auf der Frontscheibe: Arm und Blatt
    def wischer(s, x0, x1, y0=0.0, spiegelb=True, l=0.03):
        if not hasattr(s, 'wisch'): s.wisch = []
        s.wisch.append([x0, x1]) # Drehpunkt und Blattende: Im Spiel zeichnet src/render/scheiben.js die Wischer, dieses Netz dient nur der Vorschau (Material 70)
        if s.lod == 2: return
        F = s.F; t = np.linspace(0, 1, 12 if s.lod == 0 else 4); o = []
        for a, b, y1 in ((x0, x1, y0), ):
            x = a + (b - a) * t; zz = x * 0 + F.zf; y = F.belt(1.0) * 0 + y1 + 0.028 * t + 0.022 * (x / 0.7) ** 2 * 0; S0 = np.stack([x, y, zz], 1); P, N = strahl(F, S0, (0, 0, -1)); o.append(leiste(P + N * 0.010, N, recht(0.006, 0.006, 0.002, 2), Mt.wischer)); i = np.array([0.0, 0.25, 0.5]); x = a - 0.02 + (b - a) * i * 0.98; P2, N2 = strahl(F, np.stack([x, y1 - 0.02 + 0.055 * i, x * 0 + F.zf], 1), (0, 0, -1)); o.append(leiste(P2 + N2 * np.array([0.012, 0.024, 0.02])[:, None], N2, recht(0.008, 0.004, 0.002, 2), Mt.wischer, skala=[1.5, 1, 0.7])); o.append(kugel(P2[0] + N2[0] * 0.01, 0.017, Mt.wischer, 10, 6, (1, 0.8, 1)))
        s.ganz += o
    def auspuff(s, x, y, r=0.034, r2=None, z=None, lang=0.16, m=Mt.chrome, vor=0.012):
        if s.lod == 2: return
        r2 = r if r2 is None else r2; ze = z if z is not None else strahl(s.F, [[x, y, s.F.zr - 0.3]], (0, 0, 1))[0][0, 2]; n = 26 if s.lod == 0 else 10; q = dreh([(r - 0.003, 0.0), (r, 0.002), (r, -lang)], n, m); i = dreh([(r - 0.003, 0.0), (r - 0.005, -0.004), (r - 0.006, -lang * 0.9), (0, -lang * 0.9)], n, Mt.dark)
        for k in (q, i): s.teil.append(k.bewegt(np.diag([1.0, r2 / r, -1.0]), (x, y, ze - vor)))
    def band(s, U, Y, b, h, m, k=1.0, hinten=False, vor=0.0, ganz=False): # Leiste auf Bug- oder Heckrundung
        W = glattweg(np.stack([U, Y], 1), 0.02 if s.lod == 0 else 0.06, 0.02); P, N = umlauf(s.F, W[:, 0], W[:, 1], k, hinten); s.teil.append(leiste(P + N * vor, N, recht(b / 2, h / 2, min(b, h) * 0.3, 2) if s.lod == 0 else recht(b / 2, h / 2), m))
    def seitenleiste(s, Z, Y, b, h, m, vor=0.0):
        if s.lod == 2: return
        W = glattweg(np.stack([Z, Y], 1), 0.03 if s.lod == 0 else 0.12, 0.03); P, N = strahl(s.F, np.stack([W[:, 0] * 0 + 1.5, W[:, 1], W[:, 0]], 1), (-1, 0, 0)); s.teil.append(leiste(P + N * vor, N, recht(b / 2, h / 2, min(b, h) * 0.35, 2) if s.lod == 0 else recht(b / 2, h / 2), m))
    def unterseite(s, y=None): # Unterboden und Schwellerkante schwarz
        V = s.q.V; f = V[:, 1] - (s.F.yb(V[:, 2]) + 0.012 if y is None else y(V[:, 2])); f = np.where(V[:, 1] < 0.7, f, 9.0); s.q.teile(f); k = s.q.f[s.q.T].max(1) <= 1e-9; s.q.m[k & (s.q.m == 0)] = Mt.dark if y is None else Mt.trim
