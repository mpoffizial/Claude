# Eigene Fahrzeugentwürfe. Maße in Metern, z nach vorn, y nach oben; halbe Karosserie x >= 0
from teile import *; import innen as I
AUTOS = {}
def auto(f): AUTOS[f.__name__] = f; return f
def bogen(a, b, e): return lambda x: a * (x / b) ** e
def wulst(z, y, z0, yc, Ra, h, w=0.11, k=0.012): # Kotflügelwulst um den Radausschnitt mit feiner Kante
    r = np.hypot(z - z0, y - yc) - Ra; return h * (1 - sst(0.0, w, r)) + k * gauss(r - 0.034, 0.02) * 0.35
def kabine(w, lod, sitz, lenk, bankz, dlo, ws, hs, zv, zh, tuer, bw, bb=0.6, yf=0.27, stil='modern', sart='normal', bankart=True, tunnel=0.15, neig=0.0, dashz=None, spz=None, **k):
    if lod == 2: return
    sx, sy, sz = sitz; sl = I.sitz(lod, sart); w.innen += [sl.bewegt(np.eye(3), (s * sx, sy, sz)) for s in (1, -1)]
    if bankart: w.innen.append(I.bank(bb, lod).bewegt(np.eye(3), (0, sy - 0.0, bankz)))
    ly, lz = lenk; w.innen.append(I.brett(lod, bw, sx, stil, zv(0.9) - lz + 0.02).bewegt(np.eye(3), (0, ly, lz)))
    if lod == 0:
        I.schale(w, zv, zh, yf, tuer, dlo, ws, hs, tunnel, **k); P, N = strahl(w.F, [[0, ly + 0.40 if spz is None else spz, w.F.zf]], (0, 0, -1)); w.innen.append(I.innenspiegel(P[0] + [0, -0.045, -0.095]))
# Baukasten für Karosserien: Kurven als Punktlisten, Flächen aus Neigungen und Wölbungen
def karo(lod, B, H, Rw, Ra, ax, zf, zr, hw, ysh, yl, belt, top, nase, po, bug, heck, cab, wind, rueck, dach, yb, h=0.009, schulter=(0.27, 0.75, 0.015), tuck=(0.42, 0.006), hohl=0.024, kante=0.014, rad=(0.016, 0.11, 0.012), haube=None, Xp=None, Yp=None, Zp=None, Rp=None, zusatz=(), eb=2.4, **r):
    hw, ysh, yl, belt = (K(q, 0.1) for q in (hw, ysh, yl, belt)); top = K(top, 0.06); nase, po = K(nase, 0.02), K(po, 0.02); CB = K(cab[0], 0.1); D = K(dach[0], 0.08); kap = K(haube[0], 0.1) if haube else None
    def Xs(z, y):
        sh, lo = ysh(z), yl(z); t = y - sh; q = np.clip((sh - y) / (sh - lo), 0, 1); u = auf(t, kante); x = hw(z) - schulter[0] * u - schulter[1] * u * u - schulter[2] * ab(t, kante) - hohl * (4 * q * (1 - q)) ** 1.2 * sst(zr + 0.08, zr + 0.78, z) * sst(zf - 0.24, zf - 0.94, z) - tuck[0] * ab(y - lo, 0.012) + tuck[1] * q
        for z0 in ax: x = x + wulst(z, y, z0, Rw, Ra, *rad)
        return x + (Xp(z, y) if Xp else 0)
    def Yt(x, z):
        y = top(z) + (belt(z) - top(z)) * np.clip(x / (hw(z) - 0.05), 0, 1.3) ** eb
        if haube: v = sst(haube[1], haube[1] + 0.35, z); y = y - v * haube[2] * auf(x - kap(z), 0.01) + v * haube[3] * sst(0, 0.3, x - kap(z))
        return y + (Yp(x, z) if Yp else 0)
    zw, yw, w1, w2, wb = wind; zh, yh, h1, h2, hb = rueck; c0, c1, c2 = cab[1:]; d2, d4 = dach[1:]
    w = Bau(Form(B=B, H=H, zf=zf, zr=zr, Rw=Rw, belt=belt, yb=K(yb, 0.1), Xs=Xs, Yt=Yt, Zf=lambda x, y: zf + nase(y) - bug[0] * (x / bug[1]) ** bug[2] + (Zp(x, y) if Zp else 0), Zr=lambda x, y: zr + po(y) + heck[0] * (x / heck[1]) ** heck[2] + (Rp(x, y) if Rp else 0),
        Cs=lambda z, y: CB(z) - c1 * (y - c0) - c2 * np.maximum(y - c0, 0) ** 2, Cw=lambda x, y: zw - w1 * (y - yw) - w2 * (y - yw) * np.abs(y - yw) - wb * (x / 0.7) ** 2.4, Cr=lambda x, y: zh + h1 * (y - yh) + h2 * np.maximum(y - yh, 0) ** 2 + hb * (x / 0.65) ** 2.4, Cd=lambda x, z: D(z) - d2 * x ** 2 - d4 * x ** 4, zusatz=list(zusatz), **r), h, lod)
    w.belt, w.hw, w.ysh, w.yl, w.ax, w.Ra = belt, hw, ysh, yl, ax, Ra; return w
Y, Z, X = (lambda P: P[:, 1]), (lambda P: P[:, 2]), (lambda P: np.abs(P[:, 0]))
# Seitenscheiben und Türen: pf = [(z(y), halbe Pfostenbreite)], tueren = [(vordere Kante, hintere Kante)] als Punktlisten (y, z)
def seite(w, A=0.055, D=0.044, C=0.075, u=0.012, pf=(), leiste=0.009, zier=Mt.chrome, tueren=(), schweller=0.268, rA=0.020, rD=0.016, rC=0.045, ende=None, tm=Mt.door, r=0.05, pm=Mt.piano, ruek=True):
    dlo = lambda P: R(R(R(R(w.fA(P) + A, w.fD(P) + D, r), w.fC(P) + C, r), w.belt(Z(P)) + u - Y(P), 0.012), ende(P) if ende else -9 + 0 * Y(P), 0.03)
    k = [None] + list(pf) + [None]; mk = lambda q, s: None if q is None else (lambda y: q[0](y) + s * q[1]); w.seitenfenster(dlo, [(mk(k[i], -1), mk(k[i + 1], 1)) for i in range(len(k) - 1)], leiste, zier, pfosten=pm)
    ob = lambda P, h: R(w.fA(P) + rA, w.fD(P) + rD, 0.05) if not h else R(R(w.fA(P) + rA, w.fD(P) + rD, 0.05), w.fC(P) + rC, 0.06); sw = schweller if callable(schweller) else (lambda z: schweller)
    for v, hi in tueren: v, hi = K(v, 0.04), K(hi, 0.04); w.linie(lambda P: R(R(R(hi(Y(P)) - Z(P), Z(P) - v(Y(P)), 0.02), sw(Z(P)) - Y(P), 0.04), np.where(Y(P) > w.belt(Z(P)) - 0.05, ob(P, ruek), -9), 0.004), w.m_seite(), innen=tm)
    return dlo
def dachfarbe(w, y0, ny=0.55):
    if w.lod < 2: w.q.m[(w.q.m == 0) & (w.q.mitte()[:, 1] > y0) & (w.q.N[w.q.T].mean(1)[:, 1] > ny)] = Mt.roof
def bogenring(w, b, m=Mt.trim, h=0.0): # Radlaufverkleidung
    for z0 in w.ax: w.fleck(lambda P: np.hypot(Z(P) - z0, Y(P) - w.F.Rw) - w.Ra - b, (w.q.V[:, 0] > w.F.B - 0.25) & (w.q.V[:, 1] < w.belt(z0) - 0.02), m, (0, 23))
def ende(w, wheel, **k): [w.radhaus(z0, w.Ra, lm=k.pop('lm', Mt.paint)) for z0 in w.ax]; F = w.F; return w, dict(axles=w.ax, Rw=F.Rw, W=F.B * 2, H=F.H, wheel=wheel, **k)
def fl(L): return rundweg(L, 0.0) if False else L
# --- Kontor 220: elegante Limousine ---------------------------------------------------------------------------------------
@auto
def kontor(lod=0):
    B, H, Rw, Ra, ax = 0.92, 1.43, 0.335, 0.378, (1.42, -1.42)
    hw = K([(-2.42, 0.80), (-2.1, 0.872), (-1.42, 0.915), (-0.5, 0.918), (0.5, 0.914), (1.42, 0.912), (1.9, 0.885), (2.36, 0.80)], 0.12)
    ysh = K([(-2.4, 0.865), (-1.4, 0.845), (0, 0.79), (1.3, 0.745), (2.3, 0.66)], 0.1); yl = K([(-2.4, 0.46), (-1, 0.405), (1, 0.345), (2.3, 0.32)], 0.1); belt = K([(-2.4, 1.0), (-1.9, 1.02), (-1.3, 1.015), (0, 0.955), (0.9, 0.918), (1.5, 0.865), (2.0, 0.785), (2.35, 0.70)], 0.1); top = K([(-2.42, 1.035), (-2.25, 1.052), (-1.8, 1.05), (-1.2, 1.0), (0, 0.95), (0.9, 0.975), (1.3, 0.95), (1.7, 0.885), (2.0, 0.815), (2.2, 0.755), (2.36, 0.70)], 0.06)
    def Xs(z, y):
        sh = ysh(z); lo = yl(z); t = y - sh; q = np.clip((sh - y) / (sh - lo), 0, 1); u = auf(t, 0.014); x = hw(z) - 0.27 * u - 0.75 * u * u - 0.015 * ab(t, 0.014) - 0.024 * (4 * q * (1 - q)) ** 1.2 * sst(-2.3, -1.6, z) * sst(2.1, 1.4, z) - 0.42 * ab(y - lo, 0.012) + 0.006 * q
        for z0 in ax: x = x + wulst(z, y, z0, Rw, Ra, 0.016)
        return x
    kap = K([(0.8, 0.60), (1.4, 0.52), (2.0, 0.40), (2.3, 0.34)], 0.1)
    def Yt(x, z): h = hw(z) - 0.05; y = top(z) + (belt(z) - top(z)) * np.clip(x / h, 0, 1.3) ** 2.4; v = sst(0.75, 1.1, z); y = y - v * 0.075 * auf(x - kap(z), 0.01) + v * 0.012 * sst(0, 0.3, x - kap(z)) ; return y + 0.02 * gauss(z + 2.34, 0.05) * (z < -1.9)
    nase = K([(0.1, -0.13), (0.2, -0.085), (0.27, -0.03), (0.36, -0.008), (0.5, 0.0), (0.6, -0.012), (0.68, -0.045), (0.74, -0.10), (0.85, -0.25)], 0.02); po = K([(0.1, 0.16), (0.22, 0.09), (0.32, 0.035), (0.45, 0.0), (0.6, 0.0), (0.68, 0.022), (0.76, 0.035), (0.9, 0.05), (1.0, 0.035), (1.06, 0.03)], 0.02)
    F = Form(B=B, H=H, zf=2.34, zr=-2.38, Rw=Rw, belt=belt, yb=K([(-2.4, 0.30), (-2.0, 0.215), (-1.2, 0.185), (1.2, 0.18), (2.0, 0.19), (2.36, 0.215)], 0.1), Xs=Xs, Yt=Yt, Zf=lambda x, y: 2.34 + nase(y) - 0.34 * (x / 0.86) ** 2.7, Zr=lambda x, y: -2.38 + po(y) + 0.20 * (x / 0.86) ** 3,
        Cs=lambda z, y: K([(-2.2, 0.70), (-1.7, 0.765), (-1.1, 0.822), (-0.4, 0.846), (0.3, 0.845), (0.9, 0.815), (1.3, 0.77)], 0.1)(z) - 0.27 * (y - 0.95) - 0.40 * (y - 0.95) ** 2 * (y > 0.95), Cw=lambda x, y: 1.13 - 1.72 * (y - 0.96) - 0.72 * (y - 0.96) ** 2 - 0.17 * (x / 0.7) ** 2.4, Cr=lambda x, y: -1.80 + 1.95 * (y - 1.04) + 1.8 * np.maximum(y - 1.04, 0) ** 2 + 0.12 * (x / 0.65) ** 2.4,
        Cd=lambda x, z: K([(-1.9, 1.10), (-1.5, 1.225), (-1.2, 1.315), (-0.9, 1.375), (-0.55, 1.415), (-0.2, 1.43), (0.15, 1.42), (0.45, 1.385), (0.9, 1.29)], 0.08)(z) - 0.10 * x ** 2 - 0.10 * x ** 4, rO=K([(-2.4, 0.03), (-1.5, 0.035), (0, 0.022), (1, 0.03), (1.6, 0.05), (2.3, 0.06)], 0.1), rF=lambda y: 0.05, rR=lambda y: 0.05, rD=lambda z: 0.06 + 0.05 * sst(-0.9, -1.4, z) + 0.05 * sst(0.2, 0.5, z), rA=0.045, rC=0.045, rB=lambda z: 0.012 + 0.05 * sst(-1.35, -1.75, z))
    w = Bau(F, 0.009, lod); Y, Z, X = (lambda P: P[:, 1]), (lambda P: P[:, 2]), (lambda P: P[:, 0]); V = lambda: w.q.V; N = lambda: w.q.N
    zB = lambda y: -0.205 - 0.05 * (y - 1)
    dlo = lambda P: R(R(R(w.fA(P) + 0.055, w.fD(P) + 0.044, 0.05), w.fC(P) + 0.075, 0.05), belt(Z(P)) + 0.012 - Y(P), 0.012)
    w.seitenfenster(dlo, [(None, lambda y: zB(y) + 0.034), (lambda y: zB(y) - 0.034, lambda y: -1.075 + 0.1 * (y - 1)), (lambda y: -1.10 + 0.1 * (y - 1), None)])
    ws = lambda P: R(R(w.fS(P) + 0.048, w.fD(P) + 0.03, 0.05), 0.99 - 0.02 * (np.abs(X(P)) / 0.7) ** 2 - Y(P), 0.03); hs = lambda P: R(R(w.fS(P) + 0.055, Z(P) + 1.10 - 0.10 * (X(P) / 0.6) ** 2, 0.06), 1.068 - Y(P), 0.04); w.scheibe(ws); w.scheibe(hs, False)
    hint = lambda x: 1.185 - 0.17 * (np.abs(x) / 0.7) ** 2.4; w.fleck(lambda P: R(np.maximum(Z(P) - hint(X(P)), 1.02 - 0.17 * (np.abs(X(P)) / 0.7) ** 2.4 - Z(P)), X(P) - 0.735, 0.03), (N()[:, 1] > 0.3) & (V()[:, 2] > 0.7), Mt.trim, (0,))
    xh = K([(1.0, 0.742), (1.5, 0.715), (1.9, 0.655), (2.2, 0.57)], 0.1); w.linie(lambda P: R(R(X(P) - xh(Z(P)), Z(P) - (2.262 - 0.34 * (np.abs(X(P)) / 0.86) ** 2.7), 0.05), hint(X(P)) - Z(P), 0.02), (N()[:, 1] > 0.2) & (V()[:, 2] > 0.8))
    w.linie(lambda P: R(R(X(P) - 0.672, Z(P) + 1.875 - 0.12 * (np.abs(X(P)) / 0.65) ** 2.4, 0.03), 0.575 - Y(P), 0.03), (V()[:, 2] < -1.65) & ((N()[:, 1] > 0.3) | (N()[:, 2] < -0.3)))
    vk = K([(0.2, 0.895), (0.45, 0.955), (0.9, 0.975), (1.3, 0.975)], 0.05); hk = K([(0.2, -0.90), (0.40, -0.975), (0.55, -1.065), (0.7, -1.165), (0.9, -1.24), (1.05, -1.27), (1.4, -1.22)], 0.04); oben = lambda P: R(w.fA(P) + 0.020, w.fD(P) + 0.016, 0.05)
    w.linie(lambda P: R(R(R(zB(Y(P)) - Z(P), Z(P) - vk(Y(P)), 0.02), 0.268 - Y(P), 0.04), np.where(Y(P) > 0.9, oben(P), -9), 0.004), w.m_seite(), innen=Mt.door)
    w.linie(lambda P: R(R(R(Z(P) - zB(Y(P)), hk(Y(P)) - Z(P), 0.02), 0.268 - Y(P), 0.04), np.where(Y(P) > 0.9, R(oben(P), w.fC(P) + 0.045, 0.06), -9), 0.004), w.m_seite(), innen=Mt.door)
    w.fuge(w.seite([(1.69, -0.1), (1.69, 0.575), (1.86, 0.648), (2.7, 0.648), (2.7, -0.1)], k=(V()[:, 0] > 0.7) & (V()[:, 2] < 2.02))); w.fuge(w.seite([(-1.70, -0.1), (-1.70, 0.60), (-1.93, 0.735), (-2.7, 0.735), (-2.7, -0.1)], k=V()[:, 0] > 0.68))
    # Front: schmale Leuchten, trapezförmiger Grill, unterer Einlass
    w.leuchte([(0.555, 0.590), (0.535, 0.655), (0.95, 0.700), (1.40, 0.752), (1.44, 0.735), (1.30, 0.655), (0.95, 0.600)], leiter=[([(0.575, 0.603), (0.95, 0.614), (1.28, 0.668), (1.395, 0.733)], 0.010, 0.008, Mt.drl, 0.010), ([(1.02, 0.683), (1.36, 0.728)], 0.008, 0.006, Mt.turn, 0.012)], linsen=[(0.610, 0.634, 0.021, Mt.lens, 0.040), (0.690, 0.641, 0.021, Mt.lens, 0.044)])
    w.grill([(-0.44, 0.665), (-0.47, 0.60), (-0.38, 0.455), (0.38, 0.455), (0.47, 0.60), (0.44, 0.665)], lamellen=6, lm=Mt.chrome, dick=0.006, breit=0.026, vor=0.012)
    w.grill([(-0.60, 0.262), (-0.52, 0.345), (0.52, 0.345), (0.60, 0.262)], rahmen=0, lamellen=4, lm=Mt.trim, dick=0.007, vor=0.02, r=0.015); w.grill([(0.80, 0.30), (0.86, 0.45), (0.96, 0.45), (1.0, 0.30)], u=1.0, rahmen=0.006, rm=Mt.piano, lamellen=0, tief=0.03, r=0.015)
    w.kennzeichen(0.402); w.band(np.array([0.0, 0.5, 0.85, 1.25]), np.array([0.225, 0.225, 0.232, 0.25]), 0.012, 0.010, Mt.chrome)
    # Heck: zweiteilige Rückleuchten, Kennzeichenmulde, Schürze
    for L in ([(0.40, 0.765), (0.38, 0.852), (0.652, 0.872), (0.652, 0.778)], [(0.69, 0.780), (0.69, 0.874), (1.05, 0.905), (1.27, 0.932), (1.25, 0.880), (1.0, 0.795)]):
        u0, u1 = L[0][0] + 0.022, L[-1][0] - 0.03; w.leuchte(L, True, boden=Mt.reflektor, wand=Mt.reflektor, tief=0.032, deckel=Mt.rotglas, r=0.012, leiter=[([(u0, L[0][1] + 0.020 + i * 0.026), (min(u1 + 0.12 * (len(L) > 4), 1.2), L[0][1] + 0.022 + i * 0.026 + (0.030 if len(L) > 4 else 0.008))], 0.011, 0.007, Mt.tail if i != 1 or len(L) < 5 else Mt.turn, 0.010) for i in range(3)])
    w.oeffnung(w.hinten(rundweg([(-0.30, 0.595), (-0.33, 0.725), (0.33, 0.725), (0.30, 0.595)], 0.02), -1.9), 0.022, Mt.paint, Mt.paint, (0, 0, 1), rund=0.012, kipp=0.8); w.kennzeichen(0.655, True, vor=-0.017); w.band(np.array([0.0, 0.31]), np.array([0.742, 0.742]), 0.012, 0.012, Mt.chrome, hinten=True)
    w.flaeche(w.hinten([(-0.2, 0.1), (-0.2, 0.335), (0.62, 0.335), (0.76, 0.40), (1.25, 0.40), (1.25, 0.1)], -1.75, 1.0), Mt.trim, (0,)); w.fleck(lambda P: np.maximum(np.abs(Y(P) - 0.445) - 0.011, np.abs(X(P) + (Z(P) + 2.38) - 0.86) - 0.13), (V()[:, 2] < -1.95), Mt.tail, (0,)); w.auspuff(0.60, 0.292, 0.042, 0.028)
    w.unterseite(); w.spiegel(0.80, 0.965, 0.70); w.griff(-0.055, 0.835); w.griff(-1.06, 0.862)
    if lod < 2: w.q.m[(w.q.m == 0) & (w.q.mitte()[:, 1] > 1.05) & (w.q.N[w.q.T].mean(1)[:, 1] > 0.55)] = Mt.roof
    w.wischer(0.62, -0.02, 1.0); w.wischer(-0.04, -0.62, 1.0); w.nach = lambda w: w.fuge(w._d(w.q.V[:, [2, 1]], w.q.V[:, 0] < -0.6, rundweg([(-1.70, 0.755), (-1.70, 0.895), (-1.545, 0.885), (-1.545, 0.745)], 0.025)))
    for z0 in ax: w.radhaus(z0, Ra)
    kabine(w, lod, (0.37, 0.5, -0.02), (0.86, 0.46), -0.90, dlo, ws, hs, zv=lambda y: 0.98 + 0.3 * sst(0.75, 0.45, y), zh=lambda y: -1.22 - 0.62 * sst(0.80, 0.98, y), tuer=((0.93, -0.18), (-0.24, -1.05)), bw=0.735, bb=0.63)
    return w, dict(axles=ax, Rw=Rw, W=B * 2, H=H, wheel='multi', lenk=[0.86, 0.46, 0.42], auge=[0.37, 1.18, -0.12])

# --- Brisa: Kompaktwagen mit freundlichem Gesicht --------------------------------------------------------------------------
@auto
def brisa(lod=0):
    B, H, Rw, Ra, ax = 0.86, 1.50, 0.305, 0.345, (1.22, -1.24)
    sp = lambda P, f: U(f, R(R(np.abs(P[:, 0]) - 0.575 + 0.25 * np.maximum(-1.45 - P[:, 2], 0), np.abs(P[:, 1] - 1.432 - 0.13 * (P[:, 2] + 1.45) + 0.10 * P[:, 0] ** 2) - 0.012, 0.010), np.abs(P[:, 2] + 1.52) - 0.115, 0.010), 0.015)
    w = karo(lod, B, H, Rw, Ra, ax, 1.92, -1.90, [(-1.93, 0.75), (-1.6, 0.822), (-1.24, 0.853), (0, 0.856), (1.22, 0.852), (1.6, 0.815), (1.92, 0.735)], [(-1.9, 0.875), (-1.2, 0.865), (0, 0.815), (1.2, 0.775), (1.9, 0.70)], [(-1.9, 0.45), (0, 0.385), (1.9, 0.35)], [(-1.92, 1.06), (-1.4, 1.055), (-0.5, 1.0), (0.5, 0.955), (1.0, 0.925), (1.4, 0.875), (1.7, 0.80), (1.92, 0.70)], [(-1.93, 1.06), (0, 0.97), (0.8, 0.985), (1.1, 0.96), (1.45, 0.89), (1.7, 0.80), (1.92, 0.70)],
        [(0.1, -0.13), (0.2, -0.07), (0.3, -0.015), (0.42, 0), (0.56, -0.004), (0.66, -0.026), (0.74, -0.07), (0.85, -0.2)], [(0.1, 0.14), (0.2, 0.07), (0.3, 0.02), (0.45, 0), (0.6, 0.012), (0.72, 0.055), (0.9, 0.08), (1.06, 0.10), (1.2, 0.14)], (0.33, 0.80, 2.6), (0.17, 0.80, 3), ([(-1.9, 0.70), (-1.5, 0.755), (-0.8, 0.79), (0, 0.797), (0.6, 0.785), (1.1, 0.735)], 0.97, 0.22, 0.26), (1.10, 0.96, 1.33, 0.42, 0.15), (-1.795, 1.06, 0.78, 0.45, 0.10), ([(-1.75, 1.40), (-1.45, 1.437), (-1.0, 1.482), (-0.5, 1.50), (0, 1.492), (0.3, 1.46), (0.7, 1.37)], 0.09, 0.10), [(-1.9, 0.30), (-1.5, 0.21), (-1, 0.19), (1.2, 0.185), (1.6, 0.20), (1.92, 0.235)], haube=([(0.8, 0.52), (1.5, 0.42), (1.9, 0.34)], 0.72, 0.05, 0.008), zusatz=(sp,), rO=0.04, rF=0.055, rR=0.05, rD=lambda z: 0.06 + 0.04 * sst(0.2, 0.5, z), rA=0.05, rC=0.05, rB=lambda z: 0.012)
    zB = lambda y: -0.135 - 0.05 * (y - 1); dlo = seite(w, 0.055, 0.046, 0.12, 0.014, [(zB, 0.032), (lambda y: -0.985 + 0.35 * (y - 1), 0.012)], 0.0, tueren=[([(0.2, 0.80), (0.5, 0.855), (0.95, 0.875), (1.4, 0.875)], [(0.2, -0.105), (0.9, -0.135), (1.5, -0.16)]), ([(0.2, -0.105), (0.9, -0.135), (1.5, -0.16)], [(0.2, -0.735), (0.38, -0.80), (0.52, -0.90), (0.66, -1.0), (0.85, -1.065), (1.05, -1.06), (1.4, -0.96)])], schweller=0.27, rC=0.09)
    ws = lambda P: R(R(w.fS(P) + 0.046, w.fD(P) + 0.03, 0.05), 0.985 - 0.02 * (X(P) / 0.7) ** 2 - Y(P), 0.03); hs = lambda P: R(R(w.fS(P) + 0.075, Y(P) - 1.385 + 0.05 * (X(P) / 0.55) ** 2, 0.05), 1.075 + 0.02 * (X(P) / 0.6) ** 2 - Y(P), 0.05); w.scheibe(ws); w.scheibe(hs, False)
    V, N = (lambda: w.q.V), (lambda: w.q.N); hint = lambda x: 1.15 - 0.15 * (x / 0.7) ** 2.4; w.fleck(lambda P: R(np.maximum(Z(P) - hint(X(P)), 1.0 - 0.15 * (X(P) / 0.7) ** 2.4 - Z(P)), X(P) - 0.685, 0.03), (N()[:, 1] > 0.3) & (V()[:, 2] > 0.7), Mt.trim, (0,))
    xh = K([(1.0, 0.69), (1.4, 0.655), (1.7, 0.56), (1.9, 0.46)], 0.1); w.linie(lambda P: R(R(X(P) - xh(Z(P)), Z(P) - (1.825 - 0.33 * (X(P) / 0.80) ** 2.6), 0.06), hint(X(P)) - Z(P), 0.02), (N()[:, 1] > 0.15) & (V()[:, 2] > 0.8))
    xk = K([(0.5, 0.60), (0.9, 0.615), (1.1, 0.60), (1.4, 0.52)], 0.05); w.linie(lambda P: R(X(P) - xk(Y(P)), 0.60 - Y(P), 0.05), (V()[:, 2] < -1.35) & (N()[:, 2] < -0.3) & (V()[:, 1] < 1.40))
    w.fuge(w.seite([(1.47, -0.1), (1.47, 0.545), (1.60, 0.625), (2.3, 0.625), (2.3, -0.1)], k=(V()[:, 0] > 0.66) & (V()[:, 2] < 1.66))); w.fuge(w.seite([(-1.49, -0.1), (-1.49, 0.545), (-1.62, 0.70), (-2.3, 0.70), (-2.3, -0.1)], k=V()[:, 0] > 0.62))
    # Gesicht: runde Lichtaugen in gerundeten Rechtecken, breites Maul
    ring = np.array([(0.655 + 0.098 * np.cos(a), 0.716 + 0.044 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)]); w.leuchte([(0.525, 0.655), (0.515, 0.765), (0.75, 0.800), (1.02, 0.815), (1.05, 0.775), (0.98, 0.695), (0.80, 0.650)], r=0.036, leiter=[(ring, 0.011, 0.008, Mt.drl, 0.010), ([(0.82, 0.70), (0.90, 0.735), (0.98, 0.785)], 0.012, 0.007, Mt.turn, 0.012)], linsen=[(0.612, 0.716, 0.026, Mt.lens, 0.045)], boden=Mt.spiegelweiss)
    w.flaeche(w.vorn(rundweg([(-0.50, 0.690), (-0.50, 0.722), (0.50, 0.722), (0.50, 0.690)], 0.012)), Mt.piano, (0,)); w.grill([(-0.50, 0.275), (-0.585, 0.37), (-0.52, 0.475), (0.52, 0.475), (0.585, 0.37), (0.50, 0.275)], r=0.045, rahmen=0.013, rm=Mt.piano, lamellen=7, lm=Mt.trim, dick=0.008, vor=0.018, senkrecht=0); w.kennzeichen(0.553); w.leuchte([(0.86, 0.315), (0.88, 0.415), (0.97, 0.425), (1.0, 0.33)], r=0.02, deckel=Mt.cover, leiter=[([(0.905, 0.33), (0.92, 0.41)], 0.014, 0.007, Mt.drl, 0.012)], tief=0.03)
    # Heck: hohe Rückleuchten neben der Klappe
    w.leuchte([(0.640, 0.775), (0.628, 0.975), (0.70, 1.045), (0.88, 1.035), (0.955, 0.94), (0.92, 0.80), (0.80, 0.755)], True, r=0.035, boden=Mt.reflektor, wand=Mt.reflektor, tief=0.03, deckel=Mt.rotglas, leiter=[([(0.665, 0.80), (0.655, 0.965), (0.71, 1.015), (0.85, 1.008), (0.92, 0.93), (0.89, 0.815), (0.79, 0.785), (0.665, 0.80)], 0.011, 0.007, Mt.tail, 0.010), ([(0.735, 0.955), (0.85, 0.95)], 0.026, 0.007, Mt.turn, 0.012), ([(0.735, 0.845), (0.84, 0.845)], 0.026, 0.007, Mt.reverse, 0.012)])
    w.oeffnung(w.hinten(rundweg([(-0.29, 0.655), (-0.31, 0.785), (0.31, 0.785), (0.29, 0.655)], 0.02), -1.6), 0.016, Mt.paint, Mt.paint, (0, 0, 1), rund=0.012, kipp=0.8); w.kennzeichen(0.715, True, vor=-0.010); w.band(np.array([0.0, 0.26]), np.array([0.80, 0.80]), 0.016, 0.014, Mt.trim, hinten=True); w.band(np.array([0.0, 0.17]), np.array([1.392, 1.392]), 0.008, 0.006, Mt.tail, hinten=True, vor=0.002)
    w.flaeche(w.hinten([(-0.2, 0.1), (-0.2, 0.385), (0.60, 0.385), (0.72, 0.42), (1.2, 0.42), (1.2, 0.1)], -1.45, 1.0), Mt.trim, (0,)); w.fleck(lambda P: np.maximum(np.abs(Y(P) - 0.47) - 0.011, np.abs(X(P) + (Z(P) + 1.90) - 0.80) - 0.09), V()[:, 2] < -1.6, Mt.tail, (0,)); w.auspuff(0.46, 0.285, 0.026)
    w.unterseite(); w.fleck(lambda P: Y(P) - 0.262, (V()[:, 1] < 0.32) & (np.abs(V()[:, 2]) < 0.9), Mt.trim, (0, 23)); w.spiegel(0.755, 0.965, 0.70, 0.92, fuss=Mt.trim); w.griff(0.02, 0.855); w.griff(-0.80, 0.885); dachfarbe(w, 1.1); w.wischer(0.56, -0.04, 0.995); w.wischer(-0.06, -0.60, 0.995)
    kabine(w, lod, (0.35, 0.58, -0.06), (0.94, 0.40), -0.86, dlo, ws, hs, zv=lambda y: 0.93 + 0.25 * sst(0.75, 0.45, y), zh=lambda y: -1.20 - 0.50 * sst(0.80, 1.02, y), tuer=((0.84, -0.11), (-0.17, -0.90)), bw=0.69, bb=0.59, yf=0.29, spz=1.36)
    return ende(w, 'steel', lenk=[0.94, 0.40, 0.45], auge=[0.35, 1.24, -0.14])
