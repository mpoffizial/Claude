# Die einzelnen Pflanzenfelder. Jede Funktion liefert (Zweig, Breite, Höhe) in Metern; Laubzweige wachsen von unten (0,-h/2) nach oben.
from bau import *
HOLZ = lin(0x6d5a45); HOLZ2 = lin(0x57483a); GRUENHOLZ = lin(0x6f7a3a)
def rdir(r, n, k): return k * r.standard_normal((n, 3))
# Zweiggerüst: Haupttrieb mit Seitentrieben; liefert Ansatzpunkte und Wuchsrichtungen der Blätter
def geruest(z, h, seiten, laenge, winkel, abst, ab=.18, dicke=.0045, tief=.05, spitze=.92, holz=HOLZ):
    r = z.r; hp = kurve((0, -h / 2, -.02), (r.uniform(-.05, .05) * h, h / 2 * spitze - abst, 0), (r.uniform(-.09, .09) * h, 0, r.uniform(-.04, .04)), 14); z.rohr(hp, [dicke, dicke * .32], holz); A = []; triebe = [(hp, .30)]
    for i in range(seiten):
        t = ab + (1 - ab - .06) * (i + r.uniform(-.2, .2)) / seiten; p, d = auf(hp, t); s = 1 if i % 2 else -1; w = s * (winkel + r.uniform(-.18, .18)); c, q = np.cos(w), np.sin(w); e = nor(V(d[0][0] * c + d[0][1] * q, -d[0][0] * q + d[0][1] * c, r.uniform(-.5, .5) * .7)); L = laenge * (1 - .42 * abs(t - .38)) * r.uniform(.8, 1.12); k = kurve(p[0], p[0] + e * L, (0, .06 * L, r.uniform(-tief, tief)), 9); z.rohr(k, [dicke * .5, dicke * .2], holz); triebe.append((k, .12))
    for k, a in triebe:
        L = np.linalg.norm(np.diff(k, axis=0), axis=1).sum(); n = max(2, int(L * (1 - a) / abst)); t = a + (1 - a) * (np.arange(n) + .5 + r.uniform(-.25, .25, n)) / n; p, d = auf(k, t); A.append((p, d, np.arange(n) % 2 * 2 - 1, t)); A.append((k[-1:], nor(k[-1:] - k[-2:-1]), np.array([0]), np.array([1.0])))
    return [np.concatenate(q) for q in zip(*A)]
def seitlich(d, s, w, r, streu=.3): # aus der Triebrichtung um w herausdrehen, abwechselnd links und rechts
    a = s * w + r.normal(0, streu, len(s)); c, q = np.cos(a), np.sin(a); return nor(np.stack([d[:, 0] * c + d[:, 1] * q, -d[:, 0] * q + d[:, 1] * c, d[:, 2] + r.normal(0, .28, len(s))], 1))
def oben(r, n, k=.42): return nor(V(0, 0, 1) + rdir(r, n, k))
def misch(r, n, a, b, k=1.0): t = np.clip(r.random((n, 1)) ** k, 0, 1); return lin(a) * (1 - t) + lin(b) * t
def laub(saat): # sommergrüner Straßenbaum: gezähnte, spitze Blätter
    z = Zweig(saat); r = z.r; p, d, s, t = geruest(z, .78, 12, .37, 1.0, .030); p2 = np.repeat(p, 2, 0)[::1]; n = len(p); z.blaetter(p, seitlich(d, s, .95, r), oben(r, n), r.uniform(.062, .092, n) * (1 - .25 * (t > .95)), r.uniform(.040, .056, n), misch(r, n, 0x3d5a24, 0x6f8a35, 1.4), 'ovat', 13, 5, .55, .22, .05, 9, .25, stiel=.14); m = int(n * .85); i = r.choice(n, m, False); z.blaetter(p[i] + rdir(r, m, .022) - V(0, 0, .035), seitlich(d[i], -s[i], 1.1, r, .5), oben(r, m, .6), r.uniform(.055, .088, m), r.uniform(.036, .054, m), misch(r, m, 0x34501f, 0x5c7a2e), 'ovat', 9, 5, .6, .22, .05, 0, .3); return z, .80, .80
def lorbeer(saat): # Lorbeerfeige: kleine glänzende, dicht sitzende Blätter
    z = Zweig(saat); r = z.r; p, d, s, t = geruest(z, .78, 14, .36, .92, .022, holz=lin(0x7c7264)); n = len(p); z.blaetter(p, seitlich(d, s, .85, r, .35), oben(r, n, .5), r.uniform(.052, .078, n), r.uniform(.024, .034, n), misch(r, n, 0x2f4a1c, 0x5a7a2a, 1.9), 'ellip', 9, 5, .35, .3, .02, 0, .2, stiel=.1, ader=.7); m = int(n * .7); i = r.choice(n, m, False); z.blaetter(p[i] - V(0, 0, .035), seitlich(d[i], -s[i], 1.0, r, .6), oben(r, m, .7), r.uniform(.05, .07, m), r.uniform(.022, .032, m), misch(r, m, 0x263c17, 0x43601f), 'ellip', 7, 3, .4, .3)
    j = np.where(t > .93)[0]; z.blaetter(p[j], seitlich(d[j], s[j] + .2, .3, r, .4), oben(r, len(j), .5), .05, .02, misch(r, len(j), 0x8fa53c, 0xa9b955), 'ellip', 7, 3, .2, .5); return z, .80, .80
TRICHTER = [(.10, 0, .95), (.13, .12, .85), (.20, .42, .55), (.27, .72, .35), (.34, .90, .22), (.52, 1.0, .1), (.60, .985, 0)]
def bluetenrispe(z, a, e, n, gr, c0, c1): # Blütenstand der Jacaranda: lockere Rispe mit Trichterblüten und Knospen
    r = z.r; k = kurve(a, e, (0, 0, r.uniform(-.02, .02)), 12); z.rohr(k, [.0022, .0009], lin(0x5b4a3c), 5); L = np.linalg.norm(V(*e) - V(*a)); t = r.random(n) ** .8 * .95 + .05; p, d = auf(k, t); w = r.random(n) * tau; q = nor(np.cross(d, V(.3, .2, 1))); o = np.cross(d, q); aus = nor(q * np.cos(w)[:, None] + o * np.sin(w)[:, None] + d * .35); l = L * .30 * (1.15 - t) * np.sqrt(r.uniform(.06, 1.35, n)) + .006; b = p + aus * l[:, None]; b[:, 2] = np.clip(b[:, 2], a[2] - .09, a[2] + .12)
    for i in range(0, n, 3): z.rohr(np.stack([p[i], (p[i] + b[i]) / 2 + V(0, 0, .004), b[i]]), [.0008, .0006], lin(0x6d5a6a), 3)
    D = nor(aus * .8 + V(0, -.35, .5) + rdir(r, n, .45)); C = misch(r, n, c0, c1); kn = t > .86; o1 = ~kn; z.kelche(b[o1], D[o1], gr * r.uniform(.8, 1.15, o1.sum()), TRICHTER, C[o1], C[o1] * V(.70, .68, .82), 13, 5, .13); z.kelche(b[kn], D[kn], gr * .5, [(.02, 0, 1), (.22, .25, 1), (.24, .5, .6), (.12, .78, .3), (.0, .85, .3)], C[kn] * .8, C[kn] * .6, 7)
def jaca(saat):
    z = Zweig(saat); r = z.r; hp = kurve((0, -.40, -.03), (r.uniform(-.05, .05), .12, 0), (r.uniform(-.08, .08), 0, .02), 12); z.rohr(hp, [.007, .003], HOLZ2); 
    for i, (w, L, t) in enumerate([(-1.15, .38, .35), (1.1, .38, .42), (-.66, .42, .66), (.64, .42, .7), (-.16, .32, 1.0), (.28, .34, .98), (-1.35, .33, .12), (1.4, .33, .16), (-.9, .40, .5), (.92, .40, .55), (-.45, .36, .9), (.5, .36, .92)]):
        p, d = auf(hp, t); w += r.uniform(-.15, .15); e = p[0] + V(np.sin(w), np.cos(w), r.uniform(-.25, .25)) * L; bluetenrispe(z, tuple(p[0]), tuple(e), int(r.integers(78, 100)), .029, 0x9486c0, 0xc0b4de)
    p, d = auf(hp, np.array([.5, .9])); n = 2
    return z, .82, .82
def fieder(z, a, w, L, paare, fl, fb, c0, c1, bieg=.5, tz=0.0): # doppelt gefiedertes Blatt der Jacaranda
    r = z.r; e = V(np.sin(w), np.cos(w), 0); s = V(np.cos(w), -np.sin(w), 0); t = np.linspace(0, 1, 14)[:, None]; k = V(*a) + e * t * L + V(0, 0, 1) * (tz * t - bieg * .22 * L * t * t) + s * .05 * L * np.sin(t * 3) * r.uniform(-1, 1); z.rohr(k, [.0013, .0005], GRUENHOLZ, 4)
    for i in range(paare):
        u = .14 + .84 * i / (paare - 1); p, d = auf(k, u); q = L * .30 * np.sin(pi * (u * .82 + .12)) ** .8
        for sd in (-1, 1): f = nor(s * sd * np.sin(1.05) + e * np.cos(1.05) + V(0, 0, r.uniform(-.25, .1))); m = max(5, int(q / .0068)); tt = (np.arange(m) + .6) / m; pp = p[0] + f * (tt * q)[:, None] - V(0, 0, .12) * (tt ** 2 * q)[:, None]; g = np.cross(V(0, 0, 1), f); z.rohr(np.stack([p[0], pp[-1]]), [.0005], GRUENHOLZ, 3); ss = np.where(np.arange(m) % 2, 1, -1); c = misch(r, m, c0, c1) ; z.blaetter(pp, f[None] * .55 + g[None] * ss[:, None], oben(r, m, .22), fl * (1 - .35 * tt), fb, c, 'ellip', 4, 3, .1, .15, ader=.2, streu=.08)
def jacl(saat): # Laub der Jacaranda
    z = Zweig(saat); r = z.r; hp = kurve((0, -.40, -.02), (.02, .05, 0), (.05, 0, 0), 10); z.rohr(hp, [.006, .003], HOLZ2)
    for i, (w, L, t) in enumerate([(-1.3, .37, .3), (1.25, .37, .38), (-.95, .40, .6), (.9, .40, .7), (-.45, .42, .9), (.42, .42, .95), (0, .38, 1), (-1.6, .28, .12), (1.6, .28, .16)]): p, _ = auf(hp, t); fieder(z, p[0] + V(0, 0, (i % 3) * .02), w + r.uniform(-.1, .1), L, 15, .0125, .0050, 0x486b26, 0x7d9b3c, tz=.03)
    return z, .82, .82
def feige(saat): # Großblättrige Feige: ledrige Blätter in Büscheln an den Triebenden
    z = Zweig(saat); r = z.r; hp = kurve((0, -.42, -.03), (.0, .10, 0), (r.uniform(-.07, .07), 0, .02), 10); z.rohr(hp, [.009, .0055], lin(0x85796a)); E = [(hp, 1.0)]
    for i, (w, L, t) in enumerate([(-1.1, .30, .28), (1.05, .30, .36), (-.68, .27, .72), (.74, .27, .78), (-1.25, .22, .55), (1.25, .22, .6)]): p, _ = auf(hp, t); k = kurve(p[0], p[0] + V(np.sin(w), np.cos(w), r.uniform(-.2, .3)) * L, (0, .02, 0), 7); z.rohr(k, [.006, .0045], lin(0x85796a)); E.append((k, .8))
    for k, g in E: n = 11; t = 1 - .42 * (np.arange(n) / n) ** 1.1; p, d = auf(k, t); a = np.arange(n) * 2.4 + r.random() * 6; o = 1.35 - .95 * t ** 3 + r.normal(0, .12, n); q = np.stack([np.cos(a), np.sin(a) * .8, np.abs(np.sin(a * 1.3)) * .35 + .05], 1); D = nor(d * np.cos(o)[:, None] + q * np.sin(o)[:, None]); z.blaetter(p + rdir(r, n, .003), D, nor(V(0, 0, 1.2) + d * .7 + rdir(r, n, .25)), r.uniform(.125, .185, n) * g, r.uniform(.058, .078, n) * g, misch(r, n, 0x2f4d1e, 0x587a2c, 1.7), 'ellip', 13, 7, .4, .28, .02, 0, .15, stiel=.12, ader=1.5, rand=lin(0x6b7f3a))
    return z, .86, .86
def kugelblume(z, c, R, n, c0, c1): # Hortensienball: viele vierblättrige Einzelblüten
    r = z.r; i = np.arange(n); y = 1 - 1.55 * (i + .5) / n; a = i * 2.399963; q = np.sqrt(np.maximum(0, 1 - y * y)); d = np.stack([q * np.cos(a), q * np.sin(a) * .98, y], 1); d = nor(d + rdir(r, n, .07)); p = V(*c) + d * R * V(1, 1, .8) * r.uniform(.93, 1.05, (n, 1)); C = misch(r, n, c0, c1); u = nor(np.cross(d, V(.2, .9, .1))); v = np.cross(d, u); w0 = r.random(n) * tau
    for k in range(4): w = w0 + k * pi / 2; e = u * np.cos(w)[:, None] + v * np.sin(w)[:, None]; z.blaetter(p, e + d * .18, d, .0148, .0165, C * r.uniform(.92, 1.08, (n, 1)), 'obov', 5, 5, .25, .12, .06, ader=.12, streu=.04, durch=.9)
    z.kelche(p + d * .0015, d, .0022, [(.9, 0, 0), (.8, .6, 0), (0, .9, 0)], C * .8, C, 5)
def hort(saat): # Hortensienstrauch
    z = Zweig(saat); r = z.r; n = 60; a = np.arange(n) * 2.4; q = np.sqrt((np.arange(n) + .5) / n) * .37; p = np.stack([np.cos(a) * q, np.sin(a) * q, .12 * (1 - (q / .37) ** 2)], 1); D = nor(np.stack([np.cos(a), np.sin(a), np.full(n, -.1)], 1) + rdir(r, n, .45)); z.blaetter(p - D * .05, D, oben(r, n, .35), r.uniform(.10, .15, n), r.uniform(.070, .092, n), misch(r, n, 0x3c5c24, 0x6d8c3a, 1.3), 'ovat', 17, 5, .5, .2, .05, 15, .1, ader=1.4)
    for i in range(24): z.rohr(np.stack([V(p[i][0] * .5, p[i][1] * .5, -.1), p[i] - V(0, 0, .02)]), [.003, .002], GRUENHOLZ, 4)
    F = [(0x6f86c4, 0x9fb2de), (0x8a86c8, 0xb8b2e0), (0x7b9ad0, 0xa8c2e4), (0xb79ccf, 0xd8c4e2), (0x6a7fbe, 0x8fa6d8)]
    for i, (x, y, R) in enumerate([(-.17, .20, .082), (.13, .24, .078), (.24, .03, .084), (-.05, .03, .088), (-.26, -.05, .076), (.06, -.18, .082), (-.16, -.24, .072), (.25, -.21, .070)]): kugelblume(z, (x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), .15), R, 190, *F[i % 5])
    return z, .88, .88
def busch(saat): # immergrüner Strauch mit Blattquirlen
    z = Zweig(saat); r = z.r; n = 74; a = np.arange(n) * 2.4; q = np.sqrt((np.arange(n) + .5) / n) * .36
    for i in range(n):
        e = V(np.cos(a[i]) * q[i], np.sin(a[i]) * q[i], .10 * (1 - (q[i] / .33) ** 2) + r.uniform(-.03, .03)); b = e * .35 - V(0, 0, .10); k = kurve(b, e, (0, 0, .02), 6); z.rohr(k, [.003, .0014], HOLZ, 4); m = 15; t = 1 - .5 * np.arange(m) / m; p, d = auf(k, t); w = np.arange(m) * 2.4 + r.random() * 6; u = nor(np.cross(d, V(.31, .2, .9))); v = np.cross(d, u); o = 1.35 - .75 * (t - .5) * 2; D = nor(d * np.cos(o)[:, None] + (u * np.cos(w)[:, None] + v * np.sin(w)[:, None]) * np.sin(o)[:, None]); g = 1 - .35 * np.arange(m)[::-1] / m
        z.blaetter(p, D, nor(d + V(0, 0, .8) + rdir(r, m, .15)), r.uniform(.050, .070, m) * g, r.uniform(.020, .027, m) * g, misch(r, m, 0x3a5522, 0x6e8a3a, 1.2) * (1 + .25 * (np.arange(m)[:, None] < 4)), 'obov', 7, 3, .3, .25, ader=.7)
    return z, .82, .82
def oleander(saat): # Oleander: schmale Blätter, rosa Blüten
    z = Zweig(saat); r = z.r; hp = [kurve((r.uniform(-.06, .06), -.42, -.04), (x, y, .02), (x * -.2, 0, .05), 10) for x, y in [(-.27, .17), (.27, .2), (-.1, .27), (.12, .28), (-.3, -.06), (.31, -.05), (0, .08)]]
    for j, k in enumerate(hp):
        z.rohr(k, [.005, .0025], GRUENHOLZ); n = 26; t = .25 + .74 * np.arange(n) / n; p, d = auf(k, t); w = np.arange(n) * 2.1; u = nor(np.cross(d, V(0, 0, 1))); v = np.cross(d, u); D = nor(d * .75 + u * np.cos(w)[:, None] + v * np.sin(w)[:, None] * .7); z.blaetter(p, D, nor(V(0, 0, 1) + d * .5 + rdir(r, n, .3)), r.uniform(.09, .13, n), r.uniform(.014, .019, n), misch(r, n, 0x41602f, 0x6f8c48, 1.3), 'lanz', 9, 3, .4, .3, stiel=.06)
        if j < 5: m = 11; c = k[-1] + V(0, .01, .03); P = c + rdir(r, m, .026) * V(1, 1, .6); D = nor((P - c) + V(0, .02, .045)); C = misch(r, m, 0xd4789a, 0xefb4c6); u = nor(np.cross(D, V(.2, .9, .1))); v = np.cross(D, u); q0 = r.random(m) * tau; [z.blaetter(P, u * np.cos(q0 + i * tau / 5)[:, None] + v * np.sin(q0 + i * tau / 5)[:, None] + D * .25, D, .021, .017, C, 'obov', 5, 5, .5, .1, .08, ader=.15, streu=.05, durch=.9) for i in range(5)]; z.kelche(P, D, .008, [(.2, -.6, 0), (.5, 0, 0), (.25, .4, 1), (0, .5, 1)], C, C * .7 + .2, 6)
    return z, .88, .88
def boug(saat): # Bougainvillea: drei papierdünne Hochblätter je Blüte
    z = Zweig(saat); r = z.r; T = []
    for i in range(9): w = -1.7 + 3.4 * i / 8 + r.uniform(-.15, .15); L = .36 + .08 * np.cos(w); T.append(kurve((0, -.12, -.05), (np.sin(w) * L, np.cos(w) * L - .02, r.uniform(0, .05)), (r.uniform(-.05, .05), .04, .03), 12)); z.rohr(T[-1], [.004, .0015], HOLZ, 5)
    P = []; D = []
    for k in T: n = 18; t = .2 + .8 * r.random(n); p, d = auf(k, t); P.append(p + rdir(r, n, .022)); D.append(d); m = 14; p, d = auf(k, .1 + .85 * np.arange(m) / m); z.blaetter(p - V(0, 0, .02), seitlich(d, np.arange(m) % 2 * 2 - 1, 1.0, r, .4), oben(r, m, .5), r.uniform(.045, .065, m), r.uniform(.030, .04, m), misch(r, m, 0x3f6126, 0x74903c), 'ovat', 7, 5, .4, .2, stiel=.12)
    P = np.concatenate(P); D = np.concatenate(D); n = len(P); N = nor(V(0, 0, .8) + D * .4 + rdir(r, n, .55)); u = nor(np.cross(N, V(.2, .9, .1))); v = np.cross(N, u); q0 = r.random(n) * tau; C = misch(r, n, 0xb02a72, 0xd85a9c)
    for i in range(3): w = q0 + i * tau / 3; z.blaetter(P, u * np.cos(w)[:, None] + v * np.sin(w)[:, None] + N * .55, N, r.uniform(.030, .038, n), r.uniform(.022, .028, n), C * r.uniform(.88, 1.1, (n, 1)), 'ovat', 7, 5, .55, .25, .06, ader=.45, streu=.05, durch=.9)
    z.kelche(P + N * .006, N, .010, [(.10, -.2, 0), (.12, .7, 0), (.32, 1, 0), (.0, 1.02, 0)], np.tile(lin(0xf2ead0), (n, 1)), np.tile(lin(0xf2ead0), (n, 1)), 5); return z, .92, .92
def rosette(saat): # Drachenbaum: dichter Schopf steifer Schwertblätter
    z = Zweig(saat); r = z.r; n = 150; i = np.arange(n); a = i * 2.399963; o = np.linspace(1.72, .10, n); D = np.stack([np.sin(o) * np.cos(a), np.sin(o) * np.sin(a), np.cos(o)], 1); L = r.uniform(.44, .56, n) * (1 - .25 * i / n); U = nor(V(0, 0, 1) - D * D[:, 2:3] + 1e-3); alt = (o > 1.45)[:, None]; C = misch(r, n, 0x54705a, 0x86a184); C = np.where(alt, misch(r, n, 0x6e6a48, 0x8f8a60), C); z.blaetter(D * .03, D, U, L, r.uniform(.028, .036, n), C, 'schwert', 9, 3, .32, .35, ader=.12, rand=lin(0x7a6a55), durch=.35); return z, 1.12, 1.12
def farn(saat):
    z = Zweig(saat); r = z.r
    for i in range(13): w = -1.15 + 2.3 * i / 12 + r.uniform(-.1, .1); L = r.uniform(.44, .60) * (1 - .12 * abs(w)); a = V(r.uniform(-.03, .03), -.30, r.uniform(-.05, .05)); e = a + V(np.sin(w) * L * .9, np.cos(w) * L * .86, r.uniform(-.1, .22)); k = kurve(a, e, (-.05 * np.sin(w), .09, .04), 16); z.rohr(k, [.002, .0006], lin(0x5d5a30), 4); m = 34; t = .12 + .87 * np.arange(m) / m; p, d = auf(k, t); q = .105 * np.sin(pi * np.minimum(1, t * .86 + .14)) ** .9 + .004; [z.blaetter(p, seitlich(d, np.full(m, s), 1.2, r, .06), nor(V(0, .1, 1) + rdir(r, m, .15)), q * r.uniform(.92, 1.06, m), q * .22, misch(r, m, 0x3f6324, 0x7a9a3c), 'lanz', 13, 3, .35, .1, 0, 13, ader=.5) for s in (-1, 1)]
    return z, .92, .66
def efeu(saat):
    z = Zweig(saat); r = z.r; n = 210; p = np.stack([r.uniform(-.38, .38, n), r.uniform(-.38, .38, n), r.uniform(-.02, .05, n)], 1); 
    for i in range(9): x = r.uniform(-.36, .36); k = kurve((x, -.45, -.02), (x + r.uniform(-.2, .2), .44, -.02), (r.uniform(-.12, .12), 0, 0), 12); z.rohr(k, [.003, .002], HOLZ2, 4)
    w = r.normal(pi, .9, n); D = np.stack([np.sin(w), np.cos(w), np.full(n, .15)], 1); C = misch(r, n, 0x2c4a20, 0x5c7d34, 1.5); 
    for dw, g in ((0, 1.0), (.85, .72), (-.85, .72)): c, q = np.cos(dw), np.sin(dw); E = np.stack([D[:, 0] * c + D[:, 1] * q, -D[:, 0] * q + D[:, 1] * c, D[:, 2]], 1); z.blaetter(p, E, oben(r, n, .22), r.uniform(.050, .062, n) * g, .030 * g, C, 'ovat', 7, 3, .25, .12, ader=1.6, streu=.03)
    return z, .84, .84
# ---------------- lange Felder: Ansatz links, Spitze rechts ----------------
def wedel(saat, L, h, m, w0, w1, br, hang, c0, c1, tot=0.0, falt=.35): # gefiederter Palmwedel von oben
    z = Zweig(saat); r = z.r; k = np.stack([np.linspace(-L / 2, L / 2, 30), np.zeros(30), np.zeros(30)], 1); z.rohr(k, [.018, .010, .002], lin(0x8c9148), 6); t = np.linspace(.05, .995, m); prof = np.sin(pi * np.clip(t * .84 + .15, 0, 1)) ** .55; 
    for s in (-1, 1): p, d = auf(k, np.clip(t + r.normal(0, .003, m), 0, 1)); w = (w0 + (w1 - w0) * t) + r.normal(0, .05, m); l = h * .49 * prof / np.sin(np.maximum(w, .35)) * r.uniform(.9, 1.03, m); l = np.minimum(l, h * .8); D = np.stack([np.cos(w), s * np.sin(w), r.normal(0, .10, m)], 1); weg = r.random(m) > .025; C = misch(r, m, c0, c1); C = np.where(r.random((m, 1)) < tot, lin(0x9a8a55), C); z.blaetter(p[weg], D[weg], nor(V(0, 0, 1) + rdir(r, weg.sum(), .28)), l[weg], br * r.uniform(.85, 1.1, weg.sum()), C[weg], 'schmal', 13, 3, hang, falt, dreh=.35, ader=.35, durch=.8)
    return z, L, h
def palme(saat): return wedel(saat, 2.9, .725, 92, 1.12, .42, .036, .30, 0x47682a, 0x86a044, .012)
def phoenix(saat): return wedel(saat, 3.2, .80, 150, .95, .42, .021, .12, 0x4c6a3c, 0x809658, .02, .6)
def pinie(saat): # Zweig der Norfolktanne: seilartige Triebe voller kurzer Nadeln
    z = Zweig(saat); r = z.r; L = 2.0; h = .5; k = np.stack([np.linspace(-L / 2, L / 2, 20), np.zeros(20), np.zeros(20)], 1); z.rohr(k, [.012, .004], lin(0x6a5540), 6); m = 46; T = [(k, .0)]
    for s in (-1, 1):
        for i in range(m): t = .02 + .95 * i / m; w = 1.0 - .35 * t + r.normal(0, .05); l = h * .47 * (1 - t) ** .45 / np.sin(w) * r.uniform(.82, 1.05) + .02; a = V(-L / 2 + t * L, 0, 0); T.append((kurve(a, a + V(np.cos(w), s * np.sin(w), r.uniform(-.12, .02)) * l, (.01, .0, -.015), 8), 1))
    for k, a in T: l = np.linalg.norm(np.diff(k, axis=0), axis=1).sum(); n = int(l / .0017); t = r.random(n); p, d = auf(k, t); w = r.random(n) * tau; u = nor(np.cross(d, V(0, .02, 1))); v = np.cross(d, u); D = nor(d * .95 + u * np.cos(w)[:, None] + v * np.sin(w)[:, None]); z.blaetter(p, D, nor(np.cross(D, V(.3, .3, 1))), r.uniform(.015, .022, n), .0058, misch(r, n, 0x33502c, 0x6f8c4c, 1.4), 'lanz', 3, 2, .1, .2, ader=0, durch=.35)
    return z, L, h
def banane(saat):
    z = Zweig(saat); r = z.r; L = 2.2; h = .55; t = np.linspace(0, 1, 260); W = h * .485 * np.minimum(1, (t * 7) ** .6) * (1 - np.maximum(0, (t - .72) / .28) ** 2.2) ** .6; q = np.linspace(0, 1, 9); wellen = .05 * np.sin(t * 40) * .35
    for s in (-1, 1):
        x0 = 0; risse = np.sort(r.choice(np.arange(8, 250), 17, False)).tolist() + [259]
        for e in risse: i = np.arange(x0, e + 1); x0 = e; 
        x0 = 0
        for e in risse:
            i = np.arange(x0, e + 1); x0 = e
            if len(i) < 2: continue
            kipp = r.normal(0, .16); g = r.uniform(0, .008); f = np.linspace(-1, 1, len(i)); X = -L / 2 + t[i][:, None] * L + q[None] * W[i][:, None] * .42 - f[:, None] * g * q[None] ** 1.5; Y = s * q[None] * W[i][:, None] * (1 - .05 * abs(kipp)); Z = -.12 * q[None] ** 2 * W[i][:, None] + kipp * q[None] ** 2 * W[i][:, None] + wellen[i][:, None] * q[None] * .25; P = np.stack([X, Y, Z], -1); n, m = X.shape; ix = np.arange(n * m).reshape(n, m); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]] if s > 0 else [ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); streif = 1 + .10 * np.sin(t[i][:, None] * 620) + .05 * r.standard_normal((n, 1)); rd = np.clip((q[None] - .93) / .07, 0, 1) * np.ones((n, 1)); c = (lin(0x5f8432) * r.uniform(.88, 1.12))[None, None] * streif[..., None] * (1 - rd[..., None]) + lin(0x8a7440) * rd[..., None]; z._netz(P, F, np.clip(c, .002, 1), np.full((n, m, 2), [-1., .5]), .85)
    z.rohr(np.stack([np.linspace(-L / 2, L / 2, 20), np.zeros(20), np.full(20, .004)], 1), [.020, .012, .003], lin(0xa3ad58), 8, .3); return z, L, h
def agave(saat):
    z = Zweig(saat); r = z.r; L = 1.0; h = .25; z.blaetter(V(-L / 2, 0, 0), V(1, 0, 0), V(0, 0, 1), L * .985, h * .86, lin(0x7d937c)[None], 'agave', 60, 15, .0, .30, ader=.0, streu=0, rand=lin(0xb5b487), durch=.1); n = 34; t = .05 + .86 * np.arange(n) / n; w = umriss('agave', t) * h * .43
    for s in (-1, 1): z.blaetter(np.stack([-L / 2 + t * L * .985, s * w * .99, .30 * w], 1), np.stack([np.full(n, .7), np.full(n, float(s)), np.zeros(n)], 1), V(0, 0, 1), .012, .009, lin(0x5a3a28)[None], 'schwert', 3, 3, 0, 0, ader=0)
    z.blaetter(V(L * .478, 0, .004), V(1, 0, 0), V(0, 0, 1), .022, .010, lin(0x3a2418)[None], 'schwert', 4, 3, 0, 0, ader=0); return z, L, h
# ---------------- Büschel von der Seite, unten verankert ----------------
def halme(z, n, w, h0, h1, b0, b1, c0, c1, dry, dc=(0xa89a62, 0xc6b985), neig=.5, y0=-.25):
    r = z.r; x = (r.random(n) + r.random(n) - 1) * w; H = r.uniform(h0, h1, n) * (1 - .3 * np.abs(x) / w); a = x / w * neig + r.normal(0, .2, n); D = np.stack([np.sin(a), np.cos(a), r.normal(0, .18, n)], 1); C = misch(r, n, c0, c1); C = np.where(r.random((n, 1)) < dry, misch(r, n, *dc), C); u = np.stack([-np.cos(a) * np.sign(a + 1e-6), np.sin(np.abs(a)), r.normal(0, 1.1, n)], 1); z.blaetter(np.stack([x, np.full(n, y0 - .01), r.uniform(-.06, .06, n)], 1), D, u, H, r.uniform(b0, b1, n), C, 'halm', 12, 3, r.uniform(.25, 1.25, n), .45, ader=.25, streu=.12, dreh=.4, durch=.75); return x, H
def gras(saat): z = Zweig(saat); halme(z, 170, .21, .20, .47, .0035, .0062, 0x55702c, 0x8a9c48, .14); return z, .50, .50
def wiese(saat):
    z = Zweig(saat); r = z.r; halme(z, 120, .2, .16, .44, .003, .0055, 0x5a7430, 0x8f9f4c, .2)
    for i in range(9): x = r.uniform(-.17, .17); h = r.uniform(.24, .42); k = kurve((x * .7, -.25, 0), (x, -.25 + h, .02), (r.uniform(-.03, .03), 0, 0), 9); z.rohr(k, [.0011, .0007], lin(0x7f8f4a), 4); p = k[-1]; c = [(0xf4f1e6, 0xffffff), (0xe8c23a, 0xf2d75c), (0xf4f1e6, 0xffffff), (0xc24a3a, 0xd9604a), (0xb48ac8, 0xc9a6d8)][i % 5]; m = 13; w = np.arange(m) / m * tau; N = nor(V(r.uniform(-.5, .5), .75, .65)); u = nor(np.cross(N, V(1, .1, .1))); v = np.cross(N, u); z.blaetter(np.tile(p, (m, 1)), u * np.cos(w)[:, None] + v * np.sin(w)[:, None] + N * .1, N, .0155, .0052, misch(r, m, *c), 'obov', 5, 3, .2, .1, ader=.1); z.kelche(p[None], N, .0052, [(1, 0, 0), (.8, .5, 0), (0, .7, 0)], lin(0xd9a520)[None], lin(0xd9a520)[None], 8)
    for i in range(16): x = r.uniform(-.2, .2); h = r.uniform(.30, .47); k = kurve((x * .8, -.25, 0), (x, -.25 + h, 0), (r.uniform(-.04, .04), 0, 0), 9); z.rohr(k, [.0009, .0006], lin(0xb5a868), 3); n = 34; t = .72 + .28 * r.random(n); p, d = auf(k, t); z.blaetter(p, nor(d + rdir(r, n, .35)), oben(r, n, .5), .011, .0026, misch(r, n, 0xb09c5e, 0xd2c288), 'lanz', 4, 3, .1, .2, ader=0)
    return z, .50, .50
def duene(saat): z = Zweig(saat); halme(z, 210, .16, .30, .60, .0032, .0050, 0x7d8a52, 0xaab075, .35, (0xb8a670, 0xd8c896), .85, -.31); return z, .62, .62
def rebe(saat): # Weinlaub mit Trauben
    z = Zweig(saat); r = z.r
    for i in range(7): x = -.3 + .1 * i; k = kurve((x, -.42, -.03), (x + r.uniform(-.1, .1), .42, 0), (r.uniform(-.12, .12), 0, 0), 12); z.rohr(k, [.004, .0025], lin(0x7a6038), 5)
    n = 120; p = np.stack([r.uniform(-.36, .36, n), r.uniform(-.34, .40, n), r.uniform(-.05, .08, n)], 1); w = r.normal(pi, .7, n); D = np.stack([np.sin(w), np.cos(w), np.full(n, .2)], 1); C = misch(r, n, 0x3f6124, 0x82993a, 1.2); U = oben(r, n, .3)
    for dw, g in ((0, 1.0), (.78, .92), (-.78, .92), (1.65, .68), (-1.65, .68)): c, q = np.cos(dw), np.sin(dw); E = np.stack([D[:, 0] * c + D[:, 1] * q, -D[:, 0] * q + D[:, 1] * c, D[:, 2]], 1); z.blaetter(p, E, U, r.uniform(.070, .085, n) * g, .058 * g, C, 'ovat', 13, 5, .35, .10, .03, 7, ader=1.2, streu=.02)
    for i in range(6): c = V(r.uniform(-.28, .28), r.uniform(-.22, .12), .10); m = 46; v = r.random(m); P = c + np.stack([r.uniform(-1, 1, m) * .030 * (1 - v * .85), -v * .12, r.uniform(-1, 1, m) * .026 * (1 - v * .85)], 1); z.kelche(P, oben(r, m, .8), .0088, [(0, -1, 0), (.6, -.8, 0), (.95, -.3, 0), (1, 0, 0), (.95, .3, 0), (.6, .8, 0), (0, 1, 0)], misch(r, m, 0x2e1f3c, 0x57406a), misch(r, m, 0x2e1f3c, 0x57406a), 9, durch=.2)
    return z, .84, .84
# ---------------- Streu am Boden: Blütenblätter, welkes Laub ----------------
def blueten(saat):
    z = Zweig(saat); r = z.r; n = 230; q = np.sqrt(r.random(n)) * .47; a = r.random(n) * tau; p = np.stack([np.cos(a) * q, np.sin(a) * q, np.zeros(n)], 1); C = misch(r, n, 0x8f82b8, 0xbcb0d8); C[r.random(n) < .22] = lin(0x7a6a72); D = nor(np.stack([np.cos(a * 7), np.sin(a * 7), r.uniform(.0, .35, n)], 1)); z.kelche(p + V(0, 0, .008), D, r.uniform(.022, .036, n), TRICHTER, C, C * V(.62, .60, .78), 11, 5, .13); m = 260; p = np.stack([r.uniform(-.47, .47, m), r.uniform(-.47, .47, m), np.zeros(m)], 1); w = r.random(m) * tau; z.blaetter(p, np.stack([np.cos(w), np.sin(w), np.zeros(m)], 1), V(0, 0, 1), r.uniform(.006, .012, m), .005, misch(r, m, 0x8a8048, 0x6b7a3a), 'ellip', 3, 3, 0, 0); return z, 1.0, 1.0
def falllaub(saat):
    z = Zweig(saat); r = z.r; n = 170; p = np.stack([r.uniform(-.45, .45, n), r.uniform(-.45, .45, n), r.uniform(0, .02, n)], 1); w = r.random(n) * tau; C = np.concatenate([misch(r, n // 3, 0x9a7238, 0xc09a4e), misch(r, n // 3, 0x6b4a2a, 0x8f6638), misch(r, n - 2 * (n // 3), 0x8a8a3c, 0xb0a04a)]); z.blaetter(p, np.stack([np.cos(w), np.sin(w), r.uniform(0, .2, n)], 1), oben(r, n, .35), r.uniform(.045, .085, n), r.uniform(.026, .048, n), C, 'ovat', 11, 5, r.uniform(-.6, 1.1, n), .3, .1, 9, .4, stiel=.12); return z, 1.0, 1.0
# acht einzelne Fiederblätter, flächig nebeneinander (für nahe Palmen aus echter Geometrie)
def fieder8(saat):
    z = Zweig(saat); r = z.r; q = np.linspace(0, 1, 17); t = np.linspace(0, 1, 60)
    for k in range(8):
        X, Y = np.meshgrid((k + q) / 8 - .5, t - .5); s = q * 2 - 1; f = 1 - np.abs(s); str1 = 1 + .10 * np.sin(q * 61 + k) * np.sin(q * 37 + 2 * k) + .04 * r.standard_normal((60, 17)); tr = np.clip((t - r.uniform(.86, .96)) / .05, 0, 1)[:, None] * .8 * (k % 3 != 0); c = (lin(0x5b7d32) * r.uniform(.82, 1.2) * np.array([r.uniform(.85, 1.25), 1, 1]))[None, None] * str1[..., None] * (1 + .35 * np.exp(-(s / .09) ** 2))[None, :, None] * (.86 + .2 * t[:, None, None]); c = c * (1 - tr[..., None]) + lin(0xa58f5a) * tr[..., None]; Z = f[None] * .012 * np.ones((60, 1)); i = np.arange(60 * 17).reshape(60, 17); z._netz(np.stack([X, Y, Z], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), np.clip(c, .002, 1), np.full((60, 17, 2), [-1., .5]), .8)
    return z, 1.0, 1.0
# Hecke: kachelbare Blattwand
def hecke(saat):
    z = Zweig(saat); r = z.r; n = 5200; p = np.stack([r.random(n) - .5, r.random(n) - .5, r.uniform(-.09, 0, n)], 1); w = r.random(n) * tau; D = nor(np.stack([np.cos(w), np.sin(w), r.uniform(-.1, .7, n)], 1)); C = misch(r, n, 0x33501f, 0x6c8836, 1.4) * (1 + 3.2 * (p[:, 2:3] + .04)); U = nor(V(0, 0, 1) + D * V(-.2, -.2, 0) + rdir(r, n, .35)); L = r.uniform(.026, .040, n); W = r.uniform(.013, .019, n); 
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            m = (np.abs(p[:, 0] + dx) < .56) & (np.abs(p[:, 1] + dy) < .56); z.r = rnd(saat + 1); z.blaetter(p + V(dx, dy, 0), D, U, L, W, C, 'ellip', 5, 3, .3, .25, ader=.6, streu=0) if m.any() else None
    return z, 1.0, 1.0
