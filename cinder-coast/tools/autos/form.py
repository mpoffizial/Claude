# Karosserie als Formel: Seiten-, Dach-, Bug- und Heckflächen mit eigenen Radien, dazu die Kabine; Werkzeuge für Fenster, Fugen, Leuchten, Radhäuser
from netz import *
M = dict(paint=0, glass=1, trim=2, chrome=3, lens=4, tail=5, turn=6, dark=7, paint2=8, gap=9, drl=10, mirror=11, rubber=12, rim=13, brake=14, reverse=15, housing=16, interior=17, plate=18, blueLight=19, redLight=20, wood=21, grille=22, door=23, roof=24, piano=25, cover=26, leder=27, teppich=28, schirm=29, alu=30, scheibe=31, flanke=32, innen=33, himmel=34, reflektor=35, sattel=36, kabel=37, rotglas=38, spiegelweiss=39, lauf=40, felge2=41, anzeige=42, wischer=70)
class Mt: pass
for k, v in M.items(): setattr(Mt, k, v)
def sab(t, r): return np.sqrt(t * t + r * r) - r            # |t| mit runder Spitze
def auf(t, r): return (sab(t, r) + t) / 2                   # weiches max(t, 0)
def aufp(t, r, p): return np.maximum(auf(t, r), 0) ** p
def ab(t, r): return (sab(t, r) - t) / 2                    # weiches max(-t, 0)
class Form:
    # erwartet: B, H, zf, zr, yb(z), Xs(z,y), Yt(x,z), Zf(x,y), Zr(x,y); Kabine Cs(z,y), Cw(x,y), Cr(x,y), Cd(x,z); Radien
    rO = 0.045; rF = 0.07; rR = 0.06; rU = 0.03; rA = 0.05; rC = 0.05; rW = 0.1; rH = 0.12; rD = 0.06; rB = 0.012; kab = True
    def __init__(s, **k):
        s.__dict__.update(k); B, a, b, H = s.B, s.zr - 0.25, s.zf + 0.25, s.H; g = getattr(s, 'glatt', (0, 0)); mx = lambda f: lambda x, q: f(np.abs(x), q)
        s.tS = Tafel(a, b, -0.05, H + 0.1, s.Xs); s.tO = Tafel(-0.12, B + 0.15, a, b, mx(s.Yt)); s.tB = Tafel(-0.12, B + 0.15, -0.05, H + 0.1, mx(s.Zf)); s.tH = Tafel(-0.12, B + 0.15, -0.05, H + 0.1, mx(s.Zr))
        if s.kab: s.cS = Tafel(a, b, 0.3, H + 0.1, s.Cs); s.cW = Tafel(-0.12, B + 0.15, 0.3, H + 0.1, mx(s.Cw)); s.cR = Tafel(-0.12, B + 0.15, 0.3, H + 0.1, mx(s.Cr)); s.cD = Tafel(-0.12, B + 0.15, a, b, mx(s.Cd))
    def r(s, n, z): v = getattr(s, n); return v(z) if callable(v) else v
    def rumpf(s, P):
        x, y, z = P.T; f = R((x - s.tS(z, y)) * s.tS.norm(z, y), (y - s.tO(x, z)) * s.tO.norm(x, z), s.r('rO', z)); f = R(f, (z - s.tB(x, y)) * s.tB.norm(x, y), s.r('rF', y)); f = R(f, (s.tH(x, y) - z) * s.tH.norm(x, y), s.r('rR', y)); return R(f, s.yb(z) - y, s.rU)
    def kabine(s, P):
        x, y, z = P.T; f = R((x - s.cS(z, y)) * s.cS.norm(z, y), (z - s.cW(x, y)) * s.cW.norm(x, y), s.rA); f = R(f, (s.cR(x, y) - z) * s.cR.norm(x, y), s.rC); d = (y - s.cD(x, z)) * s.cD.norm(x, z); return np.maximum(R(f, d, s.r('rD', z)), s.belt(z) - 0.13 - y)
    def F(s, P):
        f = s.rumpf(P)
        if s.kab: f = U(f, s.kabine(P), s.r('rB', P[:, 2]))
        for g in getattr(s, 'zusatz', []): f = g(P, f)
        return f
    def netz(s, h=0.009): e = getattr(s, 'rand0', 0.06); return flaeche(s.F, (0, float(np.min(s.yb(np.linspace(s.zr, s.zf, 60)))) - 0.12, s.zr - e), (s.B + e, s.H + 0.03, s.zf + e), h)
    # Seite des Wagens (Türen, Seitenfenster): Punkt liegt an der Außenhaut
    def an_seite(s, P, tol=0.02): x, y, z = P.T; k = x > s.tS(z, y) - 0.08; return np.where(y > s.belt(z) - 0.02, x > s.cS(z, y) - tol, k) if s.kab else k
class Wagen:
    def __init__(s, F, h=0.009, lod=0): s.F = F; s.lod = lod; s.q = F.netz(h if lod == 0 else h * 1.6); s.teil = []
    # Abstände zu Umrissen in verschiedenen Ansichten
    def _d(s, A, k, L): d = np.full(len(s.q.V), 9.0); L = np.asarray(L, float); lo, hi = L.min(0) - 0.06, L.max(0) + 0.06; k = k & (A >= lo).all(1) & (A <= hi).all(1); d[k] = abstand(A[k], L); return d
    def seite(s, L, tol=0.02, k=None): V = s.q.V; m = s.F.an_seite(V, tol); return s._d(V[:, [2, 1]], m if k is None else m & k, L)
    def vorn(s, L, z0=1.0, u=0.0): V = s.q.V; return s._d(np.stack([V[:, 0] + u * (s.F.zf - V[:, 2]), V[:, 1]], 1), V[:, 2] > z0, L)
    def hinten(s, L, z0=-1.0, u=0.0, k=None): V = s.q.V; m = V[:, 2] < z0; return s._d(np.stack([V[:, 0] + u * (V[:, 2] - s.F.zr), V[:, 1]], 1), m if k is None else m & k, L)
    def oben(s, L, ny=0.3, k=None): V = s.q.V; m = s.q.N[:, 1] > ny; return s._d(V[:, [0, 2]], m if k is None else m & k, L)
    # Fuge entlang d = 0: Rille mit gerundeten Kanten; innen: Material der eingeschlossenen Fläche
    def fuge(s, d, b=0.0021, t=0.012, innen=None, m=Mt.gap, rund=0.0035, kipp=0.8):
        q = s.q
        if s.lod == 0: d = q.linien(d, (-b - rund, -b, b, b + rund))
        elif s.lod == 1: b = 0.0032; d = q.linien(d, (-b, b))
        else: d = q.linien(d, (0,)); b = 0
        if innen is not None: k = q.zwischen(d, -9, -b) & np.isin(q.m, (0, 23)); q.m[k] = innen
        if s.lod < 2: sel = q.zwischen(d, -b, b); q.m[sel] = m
        if s.lod == 0: q.b[q.zwischen(d, -b - rund, -b) | q.zwischen(d, b, b + rund)] = 2; sel = q.zwischen(d, -b, b); q.b[sel] = 2; n0 = len(q.T); q.senke(sel, t, Mt.paint, m, kipp); q.b[n0:] = 2
    # Fenster: Zierleiste, Dichtung, Glas (versenkt)
    def fenster(s, d, leiste=0.0, gummi=0.011, tief=0.004, zier=Mt.chrome, glas=Mt.glass, gm=Mt.rubber):
        q = s.q
        if s.lod == 2: d = q.linien(d, (-gummi * 0.5,)); q.m[q.zwischen(d, -9, -gummi * 0.5)] = glas; return
        a = leiste; L = [-gummi - a, -a] + ([0] if a else []) + ([0.003] if s.lod == 0 else []); d = q.linien(d, L)
        if a: q.m[q.zwischen(d, -a, 0)] = zier
        q.m[q.zwischen(d, -gummi - a, -a)] = gm; k = q.zwischen(d, -9, -gummi - a); q.m[k] = glas
        if s.lod == 0:
            k = q.zwischen(d, -9, -gummi - a); q.senke(k, tief, gm, glas, 0.3); k2 = q.m == zier
    def flaeche(s, d, m, nur=None): q = s.q; d = q.linien(d, (0,)); k = q.zwischen(d, -9, 0); k = k if nur is None else k & np.isin(q.m, nur); q.m[k] = m; return d
    # Öffnung (Grill, Lufteinlass, Leuchte): Fläche fällt um tiefe in Richtung dir nach innen
    def oeffnung(s, d, tiefe, wand, boden, dir=(0, 0, -1), rund=0.004, kipp=0.7, deckel=None, rahmen=0, rm=Mt.chrome):
        q = s.q; L = ([-rahmen] if rahmen else []) + [0] + ([rund] if s.lod == 0 else []); d = q.linien(d, L)
        if rahmen: q.m[q.zwischen(d, -rahmen, 0)] = rm
        if s.lod == 0: q.b[q.zwischen(d, 0, rund)] = 1
        k = q.zwischen(d, -9, -rahmen); ret = None
        if deckel is not None and s.lod == 0: ids, inv = np.unique(q.T[k], return_inverse=True); ret = Netz(q.V[ids] - q.N[ids] * 0.0012, q.N[ids], inv.reshape(-1, 3), deckel); s.teil.append(ret)
        if s.lod == 2: q.m[k] = boden; return d
        q.senke(k, 0, wand, boden, kipp, dir=np.asarray(dir, float) * tiefe); return d
    def radhaus(s, z0, Ra, tief=0.34, lippe=0.022, m=Mt.dark, n=40, lm=Mt.paint):
        q = s.q; F = s.F; xi = F.B - tief; yc = F.Rw; ro = lambda: np.hypot(q.V[:, 2] - z0, q.V[:, 1] - yc)
        def dist(): r = ro(); V = q.V; return np.where((r < Ra + 0.12) & (V[:, 0] > xi - 0.1) & (V[:, 1] < F.belt(V[:, 2]) - 0.02), r - Ra, 9.0)
        q.linien(dist(), (0,) if s.lod else (0, 0.004, 0.022)); V = q.V; q.teile(np.where((np.abs(V[:, 2] - z0) < Ra + 0.05) & (V[:, 1] < yc), xi - V[:, 0], -9.0)); d = dist(); C = q.mitte(); weg = q.zwischen(d, -9, 0) & (C[:, 0] > xi); E = q.rand(weg)[:, ::-1]; k = (np.abs(d[E]) < 2e-3).all(1) & (q.N[E][..., 0].mean(1) > 0.3); E = E[k]; q.b[q.zwischen(d, 0, 0.004)] = 1; q.ohne(weg)
        if s.lod < 2: q.kragen(E, np.array([-lippe, 0, 0.0]), lm, 0.9 if s.lod == 0 else 0)
        # Innenverkleidung: Halbzylinder und Innenwand
        R1 = Ra + (0.012 if s.lod == 0 else 0); wa = lambda zz: np.arcsin(np.clip((float(F.yb(zz)) + 0.02 - yc) / R1, -0.42, 0.42)); a = np.linspace(wa(z0 + R1), np.pi - wa(z0 - R1), (n if s.lod == 0 else 16) + 1); c, si = np.cos(a), np.sin(a); xo = F.tS(z0 + c * R1, yc + si * R1) - (lippe * 0.6 if s.lod < 2 else 0); k = len(a); j = np.arange(k - 1); V = np.vstack([np.stack([x, yc + si * R1, z0 + c * R1], 1) for x in (xo, np.full(k, xi))]); N = np.stack([a * 0, -si, -c], 1); s.teil += [richtig(Netz(V, np.vstack([N, N]), np.vstack([np.stack([j, j + 1, j + k], 1), np.stack([j + 1, j + k + 1, j + k], 1)]), m))]; V2 = np.vstack([[[xi, yc, z0]], V[k:]]); s.teil.append(richtig(Netz(V2, np.tile([1.0, 0, 0], (len(V2), 1)), np.stack([np.zeros(k - 1, int), j + 1, j + 2], 1), m)))
    def fertig(s): h = eins([s.q] + s.teil); return h
