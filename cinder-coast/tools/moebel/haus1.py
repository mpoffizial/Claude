# Hausteile I: Fenstereinfassungen, Klappläden, Haustüren, Eisenbalkone, Traufen, Gesimse, Fallrohre, Klimageräte, Markisen, Ladenschilder.
# Ursprung an der Wand (z = 0), Blick +z; Nennmaße werden im Spiel gedehnt (Bau.bauteil)
from stoff import *
from netz import sst
ARTEN = 'fensterA fensterB ladenO ladenH ladenZ tuerA tuerB balkA balkB bkasten traufe first ecke gesimsA gesimsB gurtA rohrA klima markA markB markC schildA schildB schildN tafelL schwan leuchteA'.split()
def ohren(P): # Vieleck (gegen den Uhrzeiger) in Dreiecke zerlegen
    I = list(range(len(P))); A = lambda a, b, c: (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[c, 0] - P[a, 0]) * (P[b, 1] - P[a, 1]); T = []
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]; f = A(a, b, c)
            if abs(f) < 1e-11: del I[k]; break
            if f < 0 or any(A(a, b, p) > -1e-12 and A(b, c, p) > -1e-12 and A(c, a, p) > -1e-12 for p in I if p not in (a, b, c)): continue
            T.append((a, b, c)); del I[k]; break
        else: break
    if len(I) == 3: T.append(tuple(I))
    return np.array(T)
def aussen(q): # Umlauf geschlossener Körper nach außen
    a, c, d = (q.V[q.T[:, i]] for i in range(3))
    if np.einsum('ij,ij->i', np.cross(a, c), d).sum() < 0: q.T = q.T[:, ::-1]; q.N = -q.N
    return q
def strang(b, P, x0, x1, m, g=None, w=32, M=None, o=(0, 0, 0)): # Profil (z, y) von x0 bis x1 ziehen, Enden geschlossen
    P = np.asarray(P, float); F = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if F > 0 else P[::-1]; k = len(P); T = ohren(P); I = np.arange(k); J = np.roll(I, -1)
    V = np.vstack([np.column_stack([np.full(k, x), P[:, 1], P[:, 0]]) for x in (x0, x1)]); q = aussen(glatt(V, np.vstack([np.stack([I, J, J + k], 1), np.stack([I, J + k, I + k], 1), T[:, ::-1], T + k]), m, w)); q.G[:] = (0, b.z()) if g is None else g
    return b.dazu(q.bewegt(np.eye(3) if M is None else M, o))
def viertel(c, r, a0, a1, n): w = np.linspace(np.radians(a0), np.radians(a1), n + 1); return [(c[0] + np.cos(t) * r, c[1] + np.sin(t) * r) for t in w]
def schnecke(c, r0, r1, a0, a1, n): w = np.linspace(np.radians(a0), np.radians(a1), n + 1); r = np.linspace(r0, r1, n + 1); return [(c[0] + np.cos(t) * k, c[1] + np.sin(t) * k) for t, k in zip(w, r)]
def zy(P, x): P = np.asarray(P, float); return np.stack([np.full(len(P), x), P[:, 1], P[:, 0]], 1)
def bahn(b, fn, nu, nv, m, dick=.0016, G=None, gy=(.5, 0.)): # dünner Stoff: Ober- und Unterseite; fn(u, v) -> Punkt, G(u, v) -> Beweglichkeit; Unterseite G.y = 0, Oberseite .5
    U_, V_ = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.array([[fn(u, v) for v in V_[0]] for u in U_[:, 0]], float); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = norm(np.cross(dv, du)); I = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); a, c, d, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    f = np.zeros_like(U_) if G is None else np.vectorize(G)(U_, V_); out = []
    for s, y in ((1, gy[0]), (-1, gy[1])):
        T = np.vstack([np.stack([a, d, c], 1), np.stack([a, e, d], 1)]); T = T if s > 0 else T[:, ::-1]; q = Netz((P + N * s * dick / 2).reshape(-1, 3), (N * s).reshape(-1, 3), T, m, np.stack([f.ravel(), np.full(f.size, y)], 1)); X_ = np.cross(q.V[T[:, 1]] - q.V[T[:, 0]], q.V[T[:, 2]] - q.V[T[:, 0]])
        if (X_ * q.N[T[:, 0]]).sum() < 0: q.T = q.T[:, ::-1]
        out.append(b.dazu(q))
    return out
def beidseitig(b, V, m, g): # Rechteck mit zwei Seiten
    V = np.asarray(V, float); n = norm(np.cross(V[1] - V[0], V[2] - V[0])); T = np.array([[0, 1, 2], [0, 2, 3]]); b.dazu(Netz(V, np.tile(n, (4, 1)), T, m, np.tile(g, (4, 1)).astype(float))); b.dazu(Netz(V.copy(), np.tile(-n, (4, 1)), T[:, ::-1], m, np.tile(g, (4, 1)).astype(float)))
F_ = [.012, .009, .004]
# ---------- Fenster und Türen
def fenster_(b, w, H, art): # Einfassung um die Öffnung (Mitte unten = Ursprung)
    b.bauteil(w, w - .04, H, .12, H - .12); f, h = F_[b.L], Mo.haust; g = .165 if art == 'A' else .14
    for s in (-1, 1):
        if art == 'A' and b.L < 2: # Gewände aus drei Steinen, der mittlere schmaler
            for y0, y1, br in ((0, .40, g), (.40, H - .42, g * .86), (H - .42, H, g)): b.q((s * (w + br / 2), (y0 + y1) / 2, .024 if br == g else .021), (br / 2, (y1 - y0) / 2 - .0012, .024 if br == g else .021), f, h)
        else: b.q((s * (w + g / 2), H / 2, .023), (g / 2, H / 2, .023), f, h)
    if art == 'A':
        b.q((0, H + .1, .026), (w + g + .012, .1, .026), f, h); q = w + g + .012
        strang(b, [(0, H + .2), (.052, H + .2), (.052, H + .212), *([(.058, H + .222), (.072, H + .236), (.092, H + .246)] if b.L < 2 else []), (.112, H + .25), (.112, H + .272), (0, H + .292)], -q - .055, q + .055, h, w=40)
    else:
        n = 7 if b.L == 0 else 3 # gerader Sturz mit Schlussstein
        for i in range(n): x0, x1 = -w - g + (2 * w + 2 * g) * i / n, -w - g + (2 * w + 2 * g) * (i + 1) / n; mi = i == n // 2; b.q(((x0 + x1) / 2, H + .09 + (.018 if mi else 0), .023 + (.012 if mi else 0)), ((x1 - x0) / 2 - .001, .09 + (.018 if mi else 0), .023 + (.012 if mi else 0)), f, h)
    # Sohlbank mit Gefälle, Wassernase und Ohren
    q = w + g + .05; P = [(0, .004), (.115, -.010), (.122, -.018), (.122, -.060), (.108, -.064), (.108, -.056), (.098, -.056), (.098, -.075), (0, -.075)] if b.L < 2 else [(0, .004), (.12, -.012), (.12, -.07), (0, -.07)]
    strang(b, P, -q, q, h, w=30)
    if art == 'B' and b.L < 2: # Schürze unter der Bank
        b.q((0, -.20, .012), (w + .02, .12, .012), f, h)
        for s in (-1, 1): b.q((s * (w - .05), -.12, .04), (.05, .05, .036), f, h)
def fensterA(b): fenster_(b, .54, 1.7, 'A')
def fensterB(b): fenster_(b, .54, 1.7, 'B')
def fluegel(b, bw, H, M=None, o=(0, 0, 0), s=1, aussen_=True): # Ladenflügel: Band bei x = 0, reicht bis x = bw; s = -1 spiegelt
    M = np.eye(3) if M is None else M; S = np.diag([s, 1., 1.]); d = .017; m = Mo.holzlack; lage = (b.M, b.o); b.lage(o, M); sch, unt, mit, ob, ym = .052, .06, .036, .036, H * .40; f = .005
    def q(c, h, r=f, mm=m, g=None): c = np.array(c, float); c[0] *= s; b.q(c, h, r, mm, g)
    if b.L < 2:
        for x in (sch / 2, bw - sch / 2): q((x, H / 2, 0), (sch / 2, H / 2, d), f, m, (.5, b.z()))
        for y, h in ((unt, unt), (ym, mit), (H - ob, ob)): q((bw / 2, y, 0), (bw / 2 - sch, h, d - .001), f, m, (0, b.z()))
    else: q((bw / 2, H / 2, 0), (bw / 2, H / 2, d), 0, m, (.5, .5))
    for y0, y1 in ((2 * unt, ym - mit), (ym + mit, H - 2 * ob)):
        if b.L == 0:
            n = max(3, round((y1 - y0) / .047)); t = (y1 - y0) / n; M2 = dx(-1.0)
            for i in range(n): c = np.array([s * bw / 2, y0 + (i + .5) * t, 0]); b.dazu(kasten(np.array([bw / 2 - sch + .003, .004, .0275]), m).bewegt(M2, c), (0, b.z()))
        else:
            for z in (1, -1): c, hx, hy = s * bw / 2, bw / 2 - sch * .9, (y1 - y0) / 2; V = np.array([[-hx, -hy, 0], [hx, -hy, 0], [hx, hy, 0], [-hx, hy, 0]]) * [z, 1, 1] + [c, (y0 + y1) / 2, z * (d - .006 if b.L < 2 else d + .001)]; b.dazu(Netz(V, np.tile([0., 0, z], (4, 1)), [[0, 1, 2], [0, 2, 3]], Mo.lamelle))
    if b.L == 0: # Langbänder, Knauf, Kloben
        for y in (.15, H - .13):
            q((.15, y, d + .0025), (.15, .016, .0025), .001, Mo.guss, (.6, .5)); b.stab((s * -.006, y - .035, .004), (s * -.006, y + .035, .004), .009, Mo.guss, 8); [b.schraube((s * x, y, d + .005), (0, 0, 1), .006, m=Mo.guss) for x in (.05, .16, .27)]
        q((bw - .03, H * .47, d + .004), (.008, .05, .004), .002, Mo.guss, (.6, .5))
    b.M, b.o = lage
def laden_(b, li, re): # li/re: Öffnungswinkel je Flügel in Grad (0 = zu, 176 = an der Wand)
    w, H = .54, 1.7; b.bauteil(w, -w, H, .12, H - .12)
    for s, a in ((-1, li), (1, re)):
        t = np.radians(a); zu = a < 5; o = (s * (w + (.012 if not zu else 0)), .004, .072 if not zu else .034); fluegel(b, w - .004, H - .008, dy(s * (np.pi - t) if False else 0) @ np.eye(3) if zu else dy(-s * t), o, -s)
        if b.L == 0 and a > 150: x = s * (2 * w - .03); b.zug([(x, -.03, 0), (x, -.03, .06), (x, -.022, .1), (x, .02, .108)], recht(.007, .0025), Mo.guss, hoch=(1, 0, 0)) # Ladenhalter
def ladenO(b): laden_(b, 176, 174)
def ladenH(b): laden_(b, 175, 118)
def ladenZ(b): laden_(b, 0, 0)
def tuer_(b, art): # Haustür mit Portal: 1,5 x 2,45 m
    w, H, L = .72, 2.42, b.L; b.bauteil(w, .5, H, .4, 2.0); f, h = F_[L], Mo.haust; g, t = .19, .075
    for s in (-1, 1):
        b.q((s * (w + g / 2), .16, t + .008), (g / 2 + .012, .16, t + .008), f, h); b.q((s * (w + g / 2), (H + .32) / 2, t), (g / 2, (H - .32) / 2, t), f, h)
        if L < 2: b.q((s * (w + g / 2), H - .03, t + .01), (g / 2 + .014, .03, t + .01), f, h)
    b.q((0, H + .11, t), (w + g + .01, .11, t), f, h); q = w + g + .01
    if art == 'A': strang(b, [(0, H + .22), (.15, H + .22), (.15, H + .236), *([(.16, H + .25), (.178, H + .268), (.205, H + .28)] if L < 2 else []), (.235, H + .285), (.235, H + .315), (0, H + .345)], -q - .08, q + .08, h, w=40)
    else:
        for s in (-1, 1): b.q((s * (w + .06), H + .1, .19), (.05, .1, .06), f, h)
        b.q((0, H + .245, .2), (q + .1, .03, .2), f, h); strang(b, [(0, H + .275), (.38, H + .275), (.06, H + .36), (0, H + .37)], -q - .06, q + .06, Mo.zink, w=20) # kleines Vordach
    b.q((0, .02, .2), (w + g + .06, .075, .2), f * 1.3, h); b.q((0, -.09, .34), (w + g + .22, .07, .34), f * 1.3, h) # zwei Stufen
    # Türblatt: zwei Flügel mit Füllungen, Oberlicht
    y0, oh = .1, 2.02; z = .03; hl = Mo.holzlack; b.q((0, (y0 + H) / 2, .012), (w, (H - y0) / 2, .012), 0, hl, (.5, .3))
    for x in (-w + .035, w - .035): b.q((x, (y0 + H) / 2, .045), (.035, (H - y0) / 2, .022), .004, hl, (.5, b.z()))
    b.q((0, oh + .035, .05), (w - .07, .035, .027), .004, hl, (0, b.z())); b.q((0, H - .03, .045), (w - .07, .03, .022), .004, hl, (0, b.z())); b.bild((0, (oh + H) / 2 + .005, .035), w - .07, (H - oh) / 2 - .06, Mo.schirm) if False else b.q((0, (oh + H) / 2 + .005, .026), (w - .07, (H - oh) / 2 - .06, .004), 0, Mo.scheibe)
    if L < 2:
        for x in (-.21, .21): b.q((x, (oh + H) / 2 + .005, .036), (.012, (H - oh) / 2 - .06, .012), .003, hl, (.5, b.z()))
    for s in (-1, 1):
        fb = (w - .07) / 2; c = s * fb
        for x in (c - fb + .045, c + fb - .045): b.q((x, (y0 + oh) / 2, z + .012), (.045, (oh - y0) / 2, .014), .003, hl, (.5, b.z()))
        for y, k in ((y0 + .09, .09), (.98, .06), (oh - .05, .05)): b.q((c, y, z + .011), (fb - .09, k, .013), .003, hl, (0, b.z()))
        if L < 2:
            for u, v in ((y0 + .18, .92), (1.04, oh - .1)): # Füllungen mit Fase
                hy, hx, ym = (v - u) / 2 - .012, fb - .1, (u + v) / 2; r = .035; P = np.array([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]]); S = [np.column_stack([P * k + [c, ym], np.full(4, zz)]) for k, zz in ((np.array([1, 1.]), z - .004), (np.array([1, 1.]), z), (np.array([1 - r / hx, 1 - r / hy]), z + .012))]; b.loft(np.array(S), hl, w=15, g=(.5, b.z()))
    if L < 2: # Beschläge: Knauf, Briefschlitz, Klopfer, Drücker, Klingel
        b.dr([(.0, .055), (.018, .052), (.027, .04), (.024, .028), (.011, .018), (.011, .006), (.026, .004), (.026, 0)], 16, Mo.chrom, 'z', (-.055, 1.02, z + .026), (.5, .5)); b.q((.055, 1.03, z + .029), (.018, .085, .003), .002, Mo.edel); b.stab((.055, 1.06, z + .03), (.055, 1.06, z + .062), .008, Mo.edel, 8); b.stab((.055, 1.06, z + .062), (.155, 1.055, z + .062), .008, Mo.edel, 8)
        b.q((-.33, .98, z + .028), (.12, .028, .004), .003, Mo.edel); b.q((w + .1, 1.3, 2 * t + .008), (.035, .06, .008), .004, Mo.edel); b.dr([(0, .02), (.009, .018), (.011, .012), (.011, 0)], 12, Mo.schwarz, 'z', (w + .1, 1.32, 2 * t + .014))
    if L == 0: torus(b, (0.33, 1.5, z + .034), .045, .007, Mo.guss, 'z', 24, 8); b.dr([(0, .03), (.016, .024), (.02, .01), (.02, 0)], 14, Mo.guss, 'z', (.33, 1.548, z + .024))
def tuerA(b): tuer_(b, 'A')
def tuerB(b): tuer_(b, 'B')
# ---------- Eisenbalkone
def gelaender(b, P, y0, H, m=Mo.guss, sp=.105, bauch=0., ringe_=False, hand=(.022, .009), r=.0065, pf=None, kn=True): # Stabgeländer entlang P (x, z); bauch = Auswölbung unten
    P = np.asarray(P, float); L = b.L; yo, yu = y0 + H, y0 + .075; ro = y0 + H - (.115 if ringe_ else .0)
    b.zug(np.column_stack([P[:, 0], np.full(len(P), yo), P[:, 1]]), rundweg([[-hand[0], -hand[1]], [hand[0], -hand[1]], [hand[0], hand[1]], [-hand[0], hand[1]]], .006, 3) if L == 0 else recht(*hand), m, (.5, b.z())); b.zug(np.column_stack([P[:, 0], np.full(len(P), yu), P[:, 1]]), recht(.006, .014), m, (.2, b.z()))
    if ringe_ and L < 2: b.zug(np.column_stack([P[:, 0], np.full(len(P), ro), P[:, 1]]), recht(.006, .011), m, (.2, b.z()))
    for a, c in zip(P[:-1], P[1:]):
        d = c - a; l = np.linalg.norm(d); d /= l; n = np.array([d[1], -d[0]]); n = n if n @ ((a + c) / 2 - P.mean(0)) >= 0 or l < 1e-6 else -n
        if L == 2: V = [(a[0], yu, a[1]), (c[0], yu, c[1]), (c[0], yo, c[1]), (a[0], yo, a[1])]; beidseitig(b, V, Mo.gitter, (1. if m == Mo.lack2 else 0., .5)); continue
        k = max(1, round(l / sp))
        for i in range(k + (1 if c is P[-1] else 0)):
            p = a + d * l * i / k
            if bauch: t = np.linspace(0, 1, 11 if L == 0 else 5); y = yu + (ro - yu) * t; z = bauch * sst(0, .24, t) * (1 - sst(.22, .92, t)); b.rohr(np.column_stack([p[0] + n[0] * z, y, p[1] + n[1] * z]), r, m, 6)
            else: b.stab((p[0], yu, p[1]), (p[0], ro, p[1]), r, m, 6)
            if ringe_ and L == 0 and i < k: q = a + d * l * (i + .5) / k; torus(b, (q[0], (ro + yo) / 2 + .001, q[1]), .040, .0045, m, 'z' if abs(d[0]) > .7 else 'x', 18, 5)
            if L == 0 and not bauch and not ringe_ and kn: b.dr([(.0065, -.02), (.0135, 0), (.0065, .02)], 8, m, 'y', (p[0], y0 + H * .56, p[1])) # Knoten im Stab
    for p in ((P if pf is None else P[list(pf)]) if L < 2 else []): b.q((p[0], y0 + H / 2, p[1]), (.011, H / 2, .011), .003, m) # Eckpfosten
    if L == 0 and kn:
        for p in P[1:-1]: b.kugel((p[0], yo + .03, p[1]), .021, m, 12, 8)
def konsole(b, x, t, h, br, m=Mo.haust): # Steinkonsole mit S-Schwung unter der Platte (Oberkante y = 0)
    P = [(0, 0), (t, 0), (t, -.05), *([(t - .012, -.075), *schnecke((t - .075, -.10), .06, .03, 0, -170, 7 if b.L == 0 else 4), (t * .5, -.13), (t * .34, -.2), (t * .2, -h * .82)] if b.L < 2 else [(t * .4, -h * .6)]), (.05, -h), (0, -h)]; strang(b, P, x - br, x + br, m, w=48)
def balkA(b): # Steinplatte auf Konsolen, Stabgeländer mit Knoten
    w, d, L = .86, .64, b.L; b.bauteil(w, w - .12); P = [(0, -.10), (d - .035, -.10), (d - .03, -.082), (d - .02, -.075), *([(d - .012, -.05), (d + .004, -.028)] if L < 2 else []), (d + .012, -.024), (d + .012, 0), (0, .006)]; strang(b, P, -w, w, Mo.haust, w=34)
    for s in (-1, 1): konsole(b, s * (w - .2), d * .74, .36, .055); b.boden = False
    z = d - .03; gelaender(b, [(-w + .03, 0), (-w + .03, z), (w - .03, z), (w - .03, 0)], 0, .98)
def balkB(b): # Bauchgitter auf Eisenträgern, Ringfries
    w, d, L = .86, .60, b.L; b.bauteil(w, w - .12); b.q((0, -.022, d / 2), (w, .022, d / 2), F_[L] * .6, Mo.haust); m = Mo.guss
    if L < 2: b.zug([(-w - .004, -.03, 0), (-w - .004, -.03, d + .004), (w + .004, -.03, d + .004), (w + .004, -.03, 0)], recht(.004, .026), m)
    for s in (-1, 1):
        x = s * (w - .16)
        if L < 2: b.zug(zy([(.0, -.055), (d - .02, -.055)], x), recht(.02, .008), m); b.zug(zy([*schnecke((.075, -.40), .02, .062, -420, -10, 14 if L == 0 else 7), (.16, -.27), (.27, -.16), *schnecke((d - .15, -.135), .062, .018, 170, -190, 14 if L == 0 else 7)], x), recht(.013, .006), m, hoch=(1, 0, 0)); b.q((x, -.26, .006), (.016, .2, .006), .002, m)
        else: b.zug(zy([(.01, -.42), (d - .1, -.06)], x), recht(.013, .012), m)
    z = d - .10; gelaender(b, [(-w + .10, 0), (-w + .10, z), (w - .10, z), (w - .10, 0)], 0, .98, bauch=.13, ringe_=True)
def bkasten(b): # Blumenkasten 0,8 m mit Haltern, Erde bei y = .15
    w, L = .40, b.L; b.bauteil(w, .3); S = []
    for y, hx, z0, z1 in ((0, w - .02, .03, .165), (.0, w - .02, .03, .165), (.145, w - .004, .018, .186), (.145, w, .012, .192), (.172, w, .012, .192), (.172, w - .014, .026, .178), (.15, w - .015, .027, .177)): S.append([(-hx, y, z0), (hx, y, z0), (hx, y, z1), (-hx, y, z1)])
    b.loft(np.array(S), Mo.ton, kappen=False, w=20, g=(.5, .5)); q = Netz(np.array([[-w + .016, .152, .028], [w - .016, .152, .028], [w - .016, .152, .176], [-w + .016, .152, .176]]), np.tile([0., 1, 0], (4, 1)), [[0, 2, 1], [0, 3, 2]], Mo.erde); b.dazu(q)
    if L < 2:
        for s in (-1, 1): b.zug([(s * .26, .12, 0), (s * .26, -.012, .006), (s * .26, -.012, .2), (s * .26, .07, .206)], recht(.008, .003), Mo.guss, hoch=(1, 0, 0))
# ---------- Dachrand
def traufe(b): # 1,92 m Traufe: acht Ziegelreihen, Rinne mit Haltern. Ursprung: Dachkante oben, Dach fällt mit 0,42 rad nach +z
    L = b.L; n, t, a = 8, .24, .42; hx = n * t / 2; b.bauteil(hx, hx, wand=False); M = dx(a); lage = (b.M, b.o); b.lage((0, 0, 0), M); c1 = Mo.ton
    def schale(x, r, y, z0, z1, auf, dick=.014): # halbrunder Ziegel: auf = +1 Deckziegel (gewölbt), -1 Nonne
        k = [7, 4, 3][L]; w = np.linspace(0, np.pi, k + 1); S = []
        for z, q in ((z0, .93), (z1, 1.)):
            A = [(x + np.cos(u) * r * q, y + auf * np.sin(u) * r * q * .86, z) for u in w]; S.append(A + [(x + np.cos(u) * (r * q - dick), y + auf * np.sin(u) * (r * q - dick) * .86, z) for u in w[::-1]] if L < 2 else A)
        if L < 2: b.loft(np.array(S), c1, w=50, g=(.4, b.z()))
        else: q = glatt(np.array(S).reshape(-1, 3), np.vstack([[[i, i + 1, i + k + 2], [i, i + k + 2, i + k + 1]] for i in range(k)]), c1, 60); q = q if (q.N[:, 1] * auf).mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (.4, b.z()))
    R_ = b.R
    for i in range(n):
        x = -hx + (i + .5) * t; e = R_.uniform(-.008, .008); schale(x, .088, .030, -.24, .070 + e, 1)
        if L < 2: schale(x + t / 2 if i < n - 1 else -hx, .080, .052, -.10, .045 + R_.uniform(-.006, .006), -1)
        if L == 0: b.kugel((x, .034, .035 + e), .06, Mo.beton, 10, 6, (1.05, .8, .35)) # Mörtel im Ziegelmund
    b.M, b.o = lage
    # Rinne: halbrund, vorn mit Wulst
    r, zc, yc = .066, .105, -.085; k = [9, 5, 3][L]; w = np.linspace(0, -np.pi, k + 1); A = [(zc + np.cos(u) * r, yc + np.sin(u) * r) for u in w]; I = [(zc + np.cos(u) * (r - .003), yc + np.sin(u) * (r - .003)) for u in w[::-1]]
    if L < 2: strang(b, A + I, -hx, hx, Mo.zink, w=50); b.stab((-hx, yc + .004, zc + r + .004), (hx, yc + .004, zc + r + .004), .009, Mo.zink, 8); [b.zug(zy([(.0, yc + .055), (zc - r, yc + .012), *[(zc + np.cos(u) * (r + .003), yc + np.sin(u) * (r + .003)) for u in np.linspace(np.pi, 2 * np.pi, 8)]], x), recht(.0125, .002), Mo.zink, hoch=(1, 0, 0)) for x in ((-.48, .48) if L == 0 else ())]
    else: strang(b, A, -hx, hx, Mo.zink, w=60)
def first(b): # 1,6 m Dachfirst aus vier Hohlziegeln
    L = b.L; hx = .8; b.bauteil(hx, hx, wand=False)
    for i in range(4):
        k = [9, 5, 3][L]; w = np.linspace(-.16, np.pi + .16, k + 1); S = []
        for x, r in ((-hx + i * .4 - .05, .112), (-hx + i * .4 + .4, .132)): A = [(x, np.sin(u) * r * .9 + .015, np.cos(u) * r) for u in w]; S.append(A + [(x, np.sin(u) * (r - .016) * .9 + .015, np.cos(u) * (r - .016)) for u in w[::-1]] if L < 2 else A + [(x, -.03, 0)])
        b.loft(np.array(S), Mo.ton, w=50, g=(.4, b.z()))
def ecke(b): # Ecksteine: vier Lagen, abwechselnd lang und kurz; Ecke bei x = 0, z = 0, Wand liegt bei -x und -z
    L = b.L; H = 1.28; b.bauteil(.4, 9., H, 0, H, wand=False)
    for i in range(4): a, c = (.44, .25) if i % 2 else (.25, .44); b.q((-a / 2 + .028, (i + .5) * .32, -c / 2 + .028), (a / 2, .158, c / 2), [.016, .014, 0][L], Mo.haust, (0 if L else None) if False else None)
def gesimsA(b): # Kranzgesims unter der Traufe (Oberkante y = 0)
    L = b.L; hx = 1.; b.bauteil(hx, hx); P = [(0, 0), (.255, 0), (.255, -.028), (.24, -.03), *([(.235, -.05), (.215, -.075), (.18, -.092), (.165, -.112)] if L < 2 else [(.165, -.112)]), (.165, -.128), (.14, -.13), (.14, -.175), *([*viertel((.14, -.225), .05, 90, 180, 5)] if L < 2 else []), (.09, -.23), (.075, -.232), (.075, -.262), (.045, -.268), (.045, -.31), (0, -.315)]
    strang(b, P, -hx, hx, Mo.putz, w=36)
def gesimsB(b): # Gesims mit Zahnschnitt, 1,2 m
    L = b.L; hx = .6; b.bauteil(hx, hx); P = [(0, 0), (.27, 0), (.27, -.03), *([(.255, -.036), (.245, -.062), (.225, -.085), (.2, -.098)] if L < 2 else []), (.195, -.1), (.195, -.12), (.1, -.122), (.1, -.225), (.085, -.23), (.07, -.26), (.04, -.285), (.03, -.33), (0, -.335)]; strang(b, P, -hx, hx, Mo.putz, w=36)
    if L < 2:
        for i in range(8): b.q((-hx + (i + .5) * .15, -.168, .135), (.044, .044, .038), F_[L] * .5, Mo.putz)
def gurtA(b): # Gurtgesims (Mitte y = 0)
    hx = 1.; b.bauteil(hx, hx); strang(b, [(0, .085), (.055, .07), (.075, .06), (.08, .035), (.08, .01), *([(.07, -.012), (.05, -.03)] if b.L < 2 else []), (.045, -.035), (.045, -.07), (.02, -.08), (0, -.085)], -hx, hx, Mo.haust, w=36)
def rohrA(b): # Fallrohr mit Wasserfangkasten, Schellen und Auslauf; Höhe 6 m
    H, L = 6., b.L; b.bauteil(.05, 9., H, .6, H - .7); m = Mo.lack; r, z = .043, .085; b.stab((0, .22, z), (0, H - .35, z), r, m, 14)
    b.rohr(bogen([(0, .24, z), (0, .10, z), (0, .045, z + .14)], [5, 3, 2][L], .06), r * 1.03, m, 14, kappen=False)
    for y in ((.5, 2.3, 4.1, H - .55) if L < 2 else ()): torus(b, (0, y, z), r + .003, .0, m, 'y', 18, 4, prof=[(-.012, -.003), (.012, -.003), (.012, .003), (-.012, .003)]) if False else b.saule([(r, y - .014), (r + .005, y - .014), (r + .005, y + .014), (r, y + .014)], 16, Mo.zink, (0, 0, z)); b.q((0, y, .024), (.012, .012, .024), 0, Mo.zink); b.q((r + .012, y, z), (.012, .013, .004), .001, Mo.zink) if L == 0 else None
    for y in ((1.4, 3.3) if L < 2 else ()): b.saule([(r, y - .035), (r + .004, y - .035), (r + .005, y + .03), (r, y + .035)], 16, m, (0, 0, z)) # Muffen
    S = [[(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)] for y, x, z0, z1 in ((H - .36, .045, .04, .13), (H - .24, .10, .02, .2), (H - .06, .115, .01, .22), (H - .055, .128, .004, .235), (H - .02, .128, .004, .235))]; b.loft(np.array(S), m, w=20, g=(.4, .5))
# ---------- Klimagerät
def klima(b): # Außengerät 0,84 x 0,58 x 0,30 m auf Winkeln; Ursprung Mitte unten am Gerät
    L = b.L; b.bauteil(.42, 9.); w, h, z0, z1 = .42, .29, .09, .39; m = Mo.lack; zc, d = (z0 + z1) / 2, (z1 - z0) / 2
    if L == 2: b.q((0, h, zc), (w, h, d), 0, m); b.dr([(0, .003), (.21, .003), (.21, 0)], 12, Mo.schwarz, 'z', (-.12, h, z1)); return
    P = rundweg([[-w, 0], [w, 0], [w, 2 * h], [-w, 2 * h]], .028, 5 if L == 0 else 2); S = [np.column_stack([P * [k, 1] + [0, (1 - 1) * h], np.full(len(P), z)]) for k, z in ((1, z0), (1, z1 - .018), (.985, z1 - .004))]; b.loft(np.array(S), m, w=40, g=(.2, .5))
    cx, cy, R0 = -.125, h, .222; b.q((w - .13, h, z1 + .001), (.095, h - .05, .004), .003, m)
    # Lüfter: Mulde, Schaufeln, Nabe, Ringgitter
    b.dr([(R0 + .02, .0), (R0 + .012, .012), (R0, .013), (R0 - .008, 0), (R0 - .012, -.05), (0, -.052)], 40, Mo.lack if L else Mo.lack, 'z', (cx, cy, z1), (.3, .5), hart=.5); b.dr([(R0 - .013, -.047), (0, -.047)], 28, Mo.schwarz, 'z', (cx, cy, z1))
    if L == 0:
        for i in range(3): # drei Schaufeln
            a = i * 2.0944 + .4; Q = [[(np.cos(a + v * (1.15 - .35 * u)) * (.05 + .15 * u), np.sin(a + v * (1.15 - .35 * u)) * (.05 + .15 * u), -.043 + .024 * v) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 5)]; Q = np.array(Q) + [cx, cy, z1]; I = np.arange(30).reshape(5, 6); a_, b_, c_, d_ = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); q = glatt(Q.reshape(-1, 3), np.vstack([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)]), Mo.kunst if False else Mo.schwarz, 60); q = q if q.N[:, 2].mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (.5, .5))
        b.dr([(0, -.008), (.036, -.012), (.048, -.022), (.05, -.045)], 20, Mo.schwarz, 'z', (cx, cy, z1))
    for r in ((.055, .083, .111, .139, .167, .195) if L == 0 else (.07, .13, .19)): torus(b, (cx, cy, z1 + .006 + .012 * (1 - (r / .21) ** 2)), r, .0024 if L == 0 else .004, m, 'z', 44, 5)
    for i in range(12 if L == 0 else 6):
        a = i * np.pi / (6 if L == 0 else 3) + .13; b.rohr([(cx + np.cos(a) * u, cy + np.sin(a) * u, z1 + .004 + .012 * (1 - (u / .21) ** 2)) for u in (.03, .09, .15, .217)], .0024 if L == 0 else .004, m, 5)
    b.dr([(0, .022), (.03, .021), (.036, .014)], 18, m, 'z', (cx, cy, z1))
    if L == 0:
        for i in range(11): b.q((w + .0005, .1 + i * .036, zc - .02), (.003, .007, d - .06), .002, m) # Lamellen seitlich
        for i in range(8): b.q((w - .13, .07 + i * .02, z1 + .006), (.075, .004, .003), .001, m)
        b.q((w - .13, 2 * h - .1, z1 + .0055), (.05, .016, .001), 0, Mo.edel); b.q((w + .012, .16, zc + .06), (.012, .07, .055), .006, m)
    # Winkel, Füße, Rohre
    for x in (-.27, .27):
        b.q((x, -.022, (z1 - .01) / 2), (.018, .004, (z1 - .01) / 2), .001, Mo.zink); b.q((x + .016, -.04, (z1 - .01) / 2), (.0025, .02, (z1 - .01) / 2), .001, Mo.zink); b.q((x, -.17, .003), (.018, .16, .003), .001, Mo.zink); b.zug(zy([(.006, -.30), (.30, -.045)], x + .008), recht(.012, .0025), Mo.zink, hoch=(1, 0, 0))
        for z in (z0 + .05, z1 - .06): b.q((x, -.009, z), (.024, .009, .02), .003, Mo.gummi)
    for i, (r, y) in enumerate(((.017, .12), (.013, .17))): P = bogen([(w + .02, y, zc + .05), (w + .085 + i * .02, y, zc + .05), (w + .085 + i * .02, y + .12, .03), (w + .085 + i * .02, 2 * h + .16, .022), (w + .085 + i * .02, 2 * h + .2, -.02)], [5, 3, 2][L], .045); b.rohr(P, r, Mo.schwarz if i else Mo.weiss, 10, kappen=False)
    b.rohr(bogen([(.1, -.004, zc), (.1, -.08, zc), (.12, -.2, .03), (.13, -.75, .02)], [4, 2, 2][L], .05), .009, Mo.kunst if False else Mo.weiss, 8)
# ---------- Markisen. Ursprung: Oberkante an der Wand
def markA(b): # Gelenkarmmarkise mit Kassette, Volant in Bögen; 3,06 m breit, 1,36 m Ausfall
    L = b.L; hx, z1, y1 = 1.53, 1.34, -.44; b.bauteil(hx, 1.02); al = Mo.lack2 if False else Mo.weiss
    K = [(.012, -.135), (.012, -.006), (.03, 0), (.09, -.004), (.125, -.02), (.145, -.05), (.147, -.085), (.135, -.115), (.115, -.13)] if L < 2 else [(.0, -.13), (.0, 0), (.13, -.02), (.145, -.1)]; strang(b, K, -hx - .02, hx + .02, al, w=50)
    if L < 2:
        for s in (-1, 1): strang(b, np.array(K) * [1.03, 1.03] + [.0, .003], s * (hx + .02), s * (hx + .034), Mo.kunst if False else Mo.weiss, w=50)
    nu, nv = [(18, 10), (8, 4), (1, 2)][L]; f = lambda v: np.array([.11 + (z1 - .11) * v, -.075 + (y1 + .075) * v - .035 * np.sin(np.pi * v)])
    bahn(b, lambda u, v: (-hx + .01 + (2 * hx - .02) * u, f(v)[1] - .006 * np.sin(np.pi * v) * np.cos(u * np.pi * 4) * (L < 2), f(v)[0]), nu, nv, Mo.streif)
    F = [(z1 - .012, y1 + .022), (z1 + .02, y1 + .026), (z1 + .036, y1 + .012), (z1 + .038, y1 - .03), (z1 + .028, y1 - .042), (z1 - .012, y1 - .042)]; strang(b, F, -hx, hx, al, w=40)
    # Volant: jede Bahn endet im Bogen
    n = 18; t = 2 * hx / n; vz = z1 + .012; ku = [6, 3, 1][L]
    for i in range(n if L < 2 else 1):
        x0, br = (-hx + i * t, t) if L < 2 else (-hx, 2 * hx); bahn(b, lambda u, v: (x0 + br * u, y1 - .035 - v * (.15 + (.045 * np.sin(np.pi * u) ** .6 if L < 2 else .02)), vz + .004 * np.sin(u * np.pi)), ku, 3 if L == 0 else 1, Mo.streif, G=lambda u, v: v * .9)
        if L == 0: b.rohr([(x0 + br * u, y1 - .035 - .15 - .045 * np.sin(np.pi * u) ** .6, vz + .004 * np.sin(u * np.pi)) for u in np.linspace(0, 1, 7)], .003, Mo.streif, 5, (.9, 1.))
    # Gelenkarme
    for s in (-1, 1) if L < 2 else ():
        a, e, c = np.array([s * 1.22, -.11, .06]), np.array([s * .84, -.31, .66]), np.array([s * 1.18, y1 - .012, z1 - .01]); b.q((s * 1.22, -.09, .03), (.05, .06, .03), .006, al)
        b.flach(a, e, .021, .014, al, .004); b.flach(e, c, .017, .012, al, .004); [b.dr([(0, .026), (.026, .024), (.03, .018), (.03, -.018), (.026, -.024), (0, -.026)], 14, al, 'y', p) for p in (a + [0, 0, .005], e)]; b.dr([(0, .018), (.02, .016), (.02, -.016), (0, -.018)], 12, al, 'y', c)
    if L == 0: b.rohr(bogen([(hx - .12, -.13, .1), (hx - .12, -.19, .1), (hx - .12, -.23, .07), (hx - .12, -1.35, .05)], 4, .02), .008, al, 8); b.stab((hx - .12, -1.35, .05), (hx - .12, -1.44, .09), .007, Mo.schwarz, 8)
def markC(b): # feste Markise: Rohrrahmen, steile Schräge, Wangen, gerader Volant mit Borte
    L = b.L; hx, z1, y1 = 1.53, 1.02, -.60; b.bauteil(hx, 1.2); r = .0125; m = Mo.guss
    f = lambda v: (.02 + (z1 - .02) * v, -.02 + (y1 + .02) * v - .02 * np.sin(np.pi * v)); nu, nv = [(20, 8), (8, 3), (1, 1)][L]
    bahn(b, lambda u, v: (-hx + 2 * hx * u, f(v)[1] - .010 * np.sin(np.pi * v) * abs(np.sin(u * np.pi * 3)) * (L < 2), f(v)[0]), nu, nv, Mo.streif)
    for s in (-1, 1): bahn(b, lambda u, v: (s * hx, (-.62 + .02 * 0) * (1 - v) + f(u)[1] * v if u > 0 else f(0)[1] - .6 * (1 - v), f(u)[0]), 1 if L else 4, 1, Mo.streif)
    bahn(b, lambda u, v: (-hx + 2 * hx * u, y1 - v * .17, z1 + .006 * np.sin(u * 40)), nu, 2 if L == 0 else 1, Mo.streif, G=lambda u, v: v)
    if L < 2:
        b.rohr([(-hx, y1 - .17, z1), (hx, y1 - .17, z1)], .005, Mo.streif, 6, (1., 1.)); b.rohr([(-hx, y1 + .004, z1 - .004), (hx, y1 + .004, z1 - .004)], r, m, 8); b.stab((-hx, -.012, .02), (hx, -.012, .02), r, m, 8)
        for x in (-hx + .012, -.51, .51, hx - .012): b.stab((x, -.024, .02), (x, y1 - .006, z1 - .01), r * .9, m, 8); b.stab((x, y1 - .01, .015), (x, y1 - .006, z1 - .01), r * .9, m, 8)
def markB(b): # Korbmarkise: Viertelkreis aus Bügeln, Bahnen leicht eingezogen, seitlich Zwickel
    L = b.L; hx, D, H = 1.5, .92, .82; b.bauteil(hx, 1.1); n = [7, 7, 5][L]; W_ = np.linspace(0, np.pi / 2, n); nu = [14, 6, 1][L]; Y = lambda w: -H + np.sin(np.pi / 2 - w) * H * 0 + H * np.cos(w); Zf = lambda w: D * np.sin(w)
    for i in range(n - 1):
        w0, w1 = W_[i], W_[i + 1]; g = lambda v: (w0 + (w1 - w0) * v, 1 - .035 * np.sin(np.pi * v)); bahn(b, lambda u, v: (-hx + 2 * hx * u, -H + H * np.cos(g(v)[0]) * g(v)[1], D * np.sin(g(v)[0]) * g(v)[1]), nu, 4 if L == 0 else 2 if L == 1 else 1, Mo.streif)
        for s in (-1, 1): bahn(b, lambda u, v: (s * hx, -H + H * np.cos(g(v)[0]) * g(v)[1] * u, D * np.sin(g(v)[0]) * g(v)[1] * u), 1, 4 if L == 0 else 1, Mo.streif)
    bahn(b, lambda u, v: (-hx + 2 * hx * u, -H - v * .14, D + .004 * np.sin(u * 50)), nu, 1, Mo.streif, G=lambda u, v: v)
    for s in (-1, 1): bahn(b, lambda u, v: (s * hx, -H - v * .14, D * u), 1, 1, Mo.streif, G=lambda u, v: v * .6)
    if L < 2:
        for w in W_: b.rohr([(-hx + .006, -H, .006), (-hx + .006, -H + (H - .024) * np.cos(w), (D - .024) * np.sin(w)), (hx - .006, -H + (H - .024) * np.cos(w), (D - .024) * np.sin(w)), (hx - .006, -H, .006)], .011, Mo.weiss, 7)
        b.rohr([(-hx, -H - .14, 0), (-hx, -H - .14, D), (hx, -H - .14, D), (hx, -H - .14, 0)], .005, Mo.streif, 6, (.8, 1.))
# ---------- Schilder und Leuchten. Schilder: Seitenverhältnis 4:1, halbe Breite 2 m
def kastenbild(b, hx, hy, z0, z1, ra, m, bild_=Mo.schild, rand=.028): # Leuchtkasten: Rahmenprofil, Bildfläche
    L = b.L; P = rundweg([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]], ra, [6, 3, 1][L]); k = np.array([1 - rand / hx, 1 - rand / hy]); S = [np.column_stack([P * q, np.full(len(P), z)]) for q, z in ((np.array([1., 1.]), z0), (np.array([1., 1.]), z1 - .006), (np.array([1 - .006 / hx, 1 - .006 / hy]), z1), (k, z1), (k, z1 - .01))]; b.loft(np.array(S), m, kappen=False, w=30, g=(.3, .5)); q = b.tafel((0, 0, z1 - .008), hx - rand, hy - rand, max(ra - rand, .004), bild_)
def schildA(b): # Leuchtkasten auf Schienen
    b.bauteil(2., 9.); kastenbild(b, 2., .5, .05, .19, .05, Mo.alu)
    if b.L < 2: [b.q((x, y, .025), (.03, .02, .025), .002, Mo.zink) for x in (-1.5, 0, 1.5) for y in (-.3, .3)]; b.rohr(bogen([(1.85, .3, .08), (1.85, .62, .08), (1.85, .66, .0)], 3, .03), .009, Mo.schwarz, 8)
def schildB(b): # gemalte Holztafel mit profiliertem Rahmen, von Strahlern beleuchtet
    b.bauteil(2., 9.); L = b.L; hx, hy, r = 2., .5, .055; P = np.array([[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]], float); q = lambda d: P * [1 - d / hx, 1 - d / hy]; S = [np.column_stack([q(d), np.full(4, z)]) for d, z in (((0, 0.), (0, .07), (.012, .085), (.026, .085), (.034, .072), (.046, .066), (r, .052), (r, .046)) if L < 2 else ((0, 0.), (0, .08), (r, .06)))]; b.loft(np.array(S), Mo.holzlack, kappen=False, w=25, g=(.5, .5)); b.bild((0, 0, .047), hx - r + .002, hy - r + .002, Mo.schild)
def schildN(b): # Nasenschild quer zur Wand an Eisenarm; beidseitig, 1,5 x 0,42 m, Mitte bei z = .98
    L = b.L; b.bauteil(.05, 9.); m = Mo.guss; lage = (b.M, b.o); hx, hy, zc = .74, .2, .98
    for s in (1, -1): b.lage((0, -.32, zc), dy(s * np.pi / 2)); kastenbild(b, hx, hy, 0, .042, .03, m, Mo.schild, .02)
    b.M, b.o = lage; b.q((0, -.1, .008), (.03, .16, .008), .003, m); b.stab((0, 0, .01), (0, 0, 1.76), .013, m, 10); b.kugel((0, 0, 1.775), .024, m, 12, 8)
    for z in (zc - .5, zc + .5): b.stab((0, 0, z), (0, -.12, z), .006, m, 6); torus(b, (0, -.012, z), .02, .005, m, 'x', 14, 6) if L == 0 else None
    if L < 2: b.zug(zy([*schnecke((.10, -.30), .016, .055, -380, -30, 14 if L == 0 else 7), (.2, -.2), (.33, -.1), *schnecke((.47, -.065), .052, .014, 170, -170, 12 if L == 0 else 6)], 0), recht(.012, .005), m, hoch=(1, 0, 0))
def tafelL(b): # Blende hinter dem Ladenschild: Rahmen, Feld, Deckgesims; 1 m hoch, Mitte y = 0
    L = b.L; hx, hy = 1.6, .5; b.bauteil(hx, hx - .2); m = Mo.lack; b.q((0, 0, .014), (hx, hy, .014), F_[L] * .4, m)
    if L < 2:
        for y in (-hy + .05, hy - .05): b.q((0, y, .036), (hx, .05, .012), .004, m)
        for x in (-hx + .05, hx - .05): b.q((x, 0, .035), (.05, hy - .1, .011), .004, m)
        strang(b, [(0, hy), (.05, hy), (.054, hy + .012), (.075, hy + .03), (.105, hy + .038), (.11, hy + .055), (0, hy + .075)], -hx - .03, hx + .03, m, w=40); strang(b, [(0, -hy), (.05, -hy), (.056, -hy - .012), (.05, -hy - .03), (0, -hy - .04)], -hx, hx, m, w=40)
    else: strang(b, [(0, hy), (.1, hy + .03), (.1, hy + .055), (0, hy + .07)], -hx - .03, hx + .03, m)
def schwan(b): # Schwanenhalsleuchte über dem Schild: Teller y = 0 an der Wand, Schirm bei z = .56
    L = b.L; b.bauteil(.1, 9.); m = Mo.lack; b.dr([(0, .026), (.03, .024), (.042, .012), (.044, 0)], 18, m, 'z'); b.rohr(bogen([(0, 0, .02), (0, .02, .12), (0, .26, .30), (0, .20, .56), (0, .06, .60)], [7, 4, 2][L], [.05, .16, .10]), .0105, m, 10, kappen=False)
    M = dx(-.42); o = (0, .06, .60); lage = (b.M, b.o); b.lage(o, M); b.dr([(.012, .02), (.03, .012), (.034, -.03), (.05, -.05), (.10, -.085), (.135, -.12), (.14, -.128), (.134, -.126), (.097, -.09), (.046, -.056), (.0, -.05)], 26, m, 'y', hart=.55); b.dr([(.09, -.088), (.045, -.06), (0, -.056)][::-1], 18, Mo.weiss, 'y'); b.kugel((0, -.082, 0), .03, Mo.milch, 12, 8); b.M, b.o = lage
def leuchteA(b): # Wandlaterne: Schnörkelarm, viereckiges Glasgehäuse; Licht bei (0, -.02, .33)
    L = b.L; b.bauteil(.12, 9.); m = Mo.guss; b.q((0, .02, .008), (.034, .13, .008), .004, m); b.zug(zy([(.01, .11), (.14, .15), (.27, .19), *([*schnecke((.33, .185), .028, .012, 160, -150, 10)] if L < 2 else [(.33, .2)])], 0), recht(.0075, .0075), m, hoch=(1, 0, 0))
    if L < 2: b.zug(zy([(.01, -.09), (.05, -.08), (.09, -.02), (.10, .06), *schnecke((.075, .09), .028, .012, 0, 330, 10)], 0), recht(.006, .005), m, hoch=(1, 0, 0))
    z = .33; b.stab((0, .16, z), (0, .19, z), .006, m, 6); q = lambda r, y: [(-r, y, z - r), (r, y, z - r), (r, y, z + r), (-r, y, z + r)]; b.loft(np.array([q(.105, .085), q(.115, .09), q(.112, .10), q(.05, .145), q(.03, .15), q(.02, .168)]), m, w=20); b.loft(np.array([q(.06, -.155), q(.066, -.15), q(.07, -.135), q(.066, -.128)]), m, w=20); b.dr([(0, -.19), (.014, -.18), (.008, -.166), (.02, -.155)], 10, m, 'y', (0, 0, z))
    u, o = q(.066, -.13), q(.10, .088)
    for i in range(4):
        j = (i + 1) % 4
        if L < 2: b.stab(u[i], o[i], .0065, m, 5)
        V = (np.array([u[i], u[j], o[j], o[i]]) - [0, 0, z]) * [.97, 1, .97] + [0, 0, z]; nn = np.cross(V[1] - V[0], V[2] - V[0]); t = np.array([[0, 1, 2], [0, 2, 3]]); gl = Netz(V, np.tile(norm(nn), (4, 1)), t, Mo.glas) if nn @ ((V.mean(0) - [0, 0, z]) * [1, 0, 1]) > 0 else Netz(V, np.tile(-norm(nn), (4, 1)), t[:, ::-1], Mo.glas); b.dazu(gl)
    b.saule([(.02, -.128), (.02, -.09), (.026, -.085)], 10, Mo.weiss, (0, 0, z)); b.saule([(.022, -.085), (.032, -.05), (.03, .01), (.012, .04), (0, .045)], 14, Mo.milch, (0, 0, z), (.5, .5))
