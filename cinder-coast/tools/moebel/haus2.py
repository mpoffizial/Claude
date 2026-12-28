# Hausteile II: Hotel- und Wohnungsbalkone, Wäsche, Feuertreppe, Gauben, Schornsteine, Dachtechnik, Vordächer, Eingangstüren.
# Ursprung an der Wand (z = 0) bzw. auf dem Dach; Nennmaße werden im Spiel gedehnt (Bau.bauteil)
from stoff import *
from netz import sst
from haus1 import strang, ohren, aussen, viertel, schnecke, zy, bahn, beidseitig, gelaender, F_
ARTEN = 'balkH balkE trennA trennB balkR balkS balkG balkP tuchA waesche feuerA feuerB gaube schornA schornB antenne schuessel tank dachK kanal lueftA lueftB oberl solarR solarT vordA vordB vordL tuerG tuerS simsF attika'.split()
def grund(hx, d, r, n, e=0.): # Grundriss mit runden Vorderecken, um e eingezogen (x, z)
    q = max(r - e, .001); L = [(-hx + e, 0.)] + [(-hx + r - np.cos(t) * q, d - r + np.sin(t) * q) for t in np.linspace(0, np.pi / 2, n + 1)]; return np.array(L + [(-x, z) for x, z in L[::-1]])
def sicke(b, x, y, z, hx, hy, d=.006, m=Mo.lack, M=None): b.q((x, y, z), (hx, hy, d), min(.004, d * .6), m, None, M)
# ---------- Hotel: durchlaufende Platte mit Glasbrüstung, je Achse ein Stück
ZH, TH = 1.32, 1.38 # Ebene der Brüstung, Tiefe der Platte
def platteA(b, w, d, t=.19, auf=.04, m=Mo.putz): # Plattenquerschnitt mit Aufkantung und Wassernase
    L = b.L; P = [(0, -t), (d - .10, -t), *([(d - .10, -t + .012), (d - .08, -t + .012), (d - .08, -t)] if L == 0 else []), (d - .010, -t), (d, -t + .010), (d, auf - .010), (d - .010, auf), (d - .125, auf), (d - .13, 0), (0, 0)] if L < 2 else [(0, -t), (d, -t), (d, auf), (d - .13, 0), (0, 0)]; strang(b, P, -w, w, m, w=34)
def pfosten(b, x, z, y0=.04, y1=1.0): # Edelstahlpfosten mit Fußplatte
    if b.L == 2: b.q((x, (y0 + y1) / 2, z), (.021, (y1 - y0) / 2, .021), 0, Mo.edel); return
    b.saule([(.0212, y0), (.0212, y1), (.0, y1 + .003)], 14, Mo.edel, (x, 0, z)); b.saule([(.052, y0), (.052, y0 + .007), (.046, y0 + .010), (.026, y0 + .012), (.0215, y0 + .018)], 18, Mo.edel, (x, 0, z)); b.stab((x, y1, z), (x, y1 + .032, z + .004), .007, Mo.edel, 6)
    for a in (.7, 2.8, 4.9): b.schraube((x + np.cos(a) * .038, y0 + .008, z + np.sin(a) * .038), (0, 1, 0), .006, m=Mo.edel)
def klemme(b, p, h=(.021, .021, .014)): b.q(p, h, .005, Mo.edel) if b.L < 2 else None
def balkH(b):
    w, L = 1.65, b.L; b.bauteil(w, w); platteA(b, w, TH); zg, zp = ZH + .012, ZH - .026; y0, y1 = .075, 1.0
    for x in (-w / 2, w / 2): pfosten(b, x, zp)
    for a, c in ((-w, -w / 2 - .012), (-w / 2 + .012, w / 2 - .012), (w / 2 + .012, w)) if L < 2 else ((-w, w),): b.bild(((a + c) / 2, (y0 + y1) / 2, zg), (c - a) / 2, (y1 - y0) / 2, Mo.glasm)
    for x in (-w / 2, w / 2):
        for s in (-1, 1): [klemme(b, (x + s * .032, y, zg - .004)) for y in (.27, .82)]
    if L == 0: [b.q(((a + c) / 2, y1 + .0015, zg), ((c - a) / 2, .0015, .005), 0, Mo.edel) for a, c in ((-w, -w / 2 - .012), (-w / 2 + .012, w / 2 - .012), (w / 2 + .012, w))]
    b.rohr([(-w, 1.052, zp + .004), (w, 1.052, zp + .004)], .0242, Mo.edel, 14) if L < 2 else b.q((0, 1.052, zp), (w, .022, .022), 0, Mo.edel)
def balkE(b): # seitlicher Abschluss der Glasbrüstung
    L = b.L; b.bauteil(.06, 9.); y0, y1 = .02, 1.0; zp = ZH - .026; b.bild((0, (y0 + y1) / 2, (zp - .03 + .05) / 2), (zp - .08) / 2, (y1 - y0) / 2, Mo.glasm, M=dy(np.pi / 2)); pfosten(b, 0, zp)
    if L < 2: b.rohr([(0, 1.052, .004), (0, 1.052, zp + .012)], .0242, Mo.edel, 14); b.dr([(0, .012), (.045, .010), (.05, 0)], 18, Mo.edel, 'z', (0, 1.052, 0)); [klemme(b, (0, y, .035), (.014, .021, .034)) for y in (.25, .82)]; [klemme(b, (0, y, zp - .035), (.012, .021, .02)) for y in (.25, .82)]
    else: b.q((0, 1.052, zp / 2), (.022, .022, zp / 2), 0, Mo.edel)
def trennA(b): # gemauerte Trennwand zwischen zwei Balkonen
    H, D = 3., 1.2; b.bauteil(.06, 9., H, .1, H - .1, D, .1, D - .1); b.q((0, H / 2, D / 2), (.06, H / 2, D / 2), [.014, .012, 0][b.L], Mo.putz)
def trennB(b): # Trennwand aus Milchglas im Rahmen, 1,95 m hoch
    H, D, L = 1.95, 1.2, b.L; b.bauteil(.022, 9., 1., 0, 1, D, .1, D - .1); m = Mo.weiss; f = .003 if L == 0 else 0
    for z in (.02, D - .02): b.q((0, H / 2 + .01, z), (.02, H / 2, .02), f, m)
    for y in (.09, .98, H - .01): b.q((0, y, D / 2), (.017, .02, D / 2 - .04), f, m)
    for u, v in ((.11, .96), (1.0, H - .03)): b.bild((0, (u + v) / 2, D / 2), D / 2 - .04, (v - u) / 2, Mo.glasm, M=dy(np.pi / 2))
    if L == 0: [b.q((0, .015, z), (.03, .015, .04), .003, Mo.edel) for z in (.05, D - .05)]
# ---------- einzelne Balkone
def balkR(b): # runde Vorderecken, Stabgeländer; Platte in Farbe 1, Eisen in Farbe 2
    w, d, r, L = 1.42, 1.25, .44, b.L; b.bauteil(w, w - r - .02); n = [9, 5, 2][L]; S = [(-.17, .035), (-.155, .010), (-.135, 0), (-.035, 0), (-.012, .010), (0, .030)] if L < 2 else [(-.17, .02), (-.1, 0), (0, .01)]
    b.loft(np.array([[(x, y, z) for x, z in grund(w, d, r, n, e)] for y, e in S]), Mo.putz, w=32)
    if L == 0: b.loft(np.array([[(x, y, z) for x, z in grund(w, d, r, n, e)] for y, e in ((-.1705, .16), (-.1705, .145), (-.163, .143), (-.163, .162))]), Mo.schwarz, kappen=False)
    P = grund(w, d, r, n, .055); k = len(P); m0 = (k // 2 - 1, k // 2); a, c = P[m0[0]], P[m0[1]]; P = np.vstack([P[:k // 2], [(a + c) / 2], P[k // 2:]]); k += 1
    gelaender(b, P, 0, 1.02, Mo.lack2, .11, hand=(.026, .007), r=.006, pf=(0, 1, k // 2, k - 2, k - 1), kn=False)
    if L == 0: [b.q((x, 1.02 - .16, .006), (.03, .03, .006), .002, Mo.lack2) for x in (-w + .055, w - .055)]
def balkS(b): # Wohnungsbalkon: Stabgeländer vor die Platte geschraubt
    w, d, L = 1.47, 1.15, b.L; b.bauteil(w, w - .06); platteA(b, w, d, .16, .0); m = Mo.lack2; q = .016; P = np.array([(-w - q, .0), (-w - q, d + q), (0, d + q), (w + q, d + q), (w + q, .0)])
    gelaender(b, P, 0.02, 1.0, m, .108, hand=(.022, .006), r=.006, pf=(0, 1, 2, 3, 4), kn=False)
    if L < 2:
        for x in (-w - q, 0, w + q): b.q((x, -.05, d + q), (.014, .075, .010), .002, m); [b.schraube((x, y, d + q + .010), (0, 0, 1), .008, 'mutter') for y in (-.10, -.03)] if x == 0 else None
        for x in (-w - q, w + q): b.q((x, -.06, d * .5), (.010, .055, .02), .002, m)
def balkG(b): # Brüstung aus getöntem Glas im Aluminiumrahmen
    w, d, L = 1.47, 1.15, b.L; b.bauteil(w, w - .06); platteA(b, w, d, .16, .0); m = Mo.alu; q = .02; f = .004 if L == 0 else 0; z = d + q; X_ = np.linspace(-w - q, w + q, 4)
    b.q((0, 1.02, z), (w + q + .022, .02, .030), .008 if L == 0 else 0, m); b.q((0, .06, z), (w + q, .018, .016), f, m)
    for s in (-1, 1): x = s * (w + q); b.q((x, 1.02, z / 2), (.030, .02, z / 2), .008 if L == 0 else 0, m); b.q((x, .06, z / 2), (.016, .018, z / 2), f, m); b.bild((x, .54, z / 2), z / 2 - .02, .45, Mo.glasm, M=dy(s * np.pi / 2)); b.q((x, .5, .022), (.02, .5, .02), f, m)
    for a, c in zip(X_[:-1], X_[1:]) if L < 2 else ((-w, w),): b.bild(((a + c) / 2, .54, z), (c - a) / 2 - .02, .45, Mo.glasm)
    if L < 2:
        for x in X_: b.q((x, .44, z), (.022, .58, .02), f, m)
        for x in X_[1:-1]: [b.schraube((x, y, z + .02), (0, 0, 1), .008, 'mutter') for y in (-.10, -.03)]
def balkP(b): # massive Brüstung in Wandfarbe mit Abdeckplatten und Handlauf
    w, d, L = 1.47, 1.15, b.L; b.bauteil(w, w - .18); t = .065; f = [.014, .012, 0][L]; platteA(b, w - .02, d - .04, .16, .0)
    b.q((0, .36, d - t), (w, .54, t), f, Mo.putz); [b.q((s * (w - t), .36, (d - 2 * t) / 2), (t, .54, (d - 2 * t) / 2 + .01), f, Mo.putz) for s in (-1, 1)]
    if L < 2:
        b.q((0, .925, d - t), (w + .02, .028, t + .022), .006, Mo.beton); [b.q((s * (w - t), .925, (d - 2 * t) / 2 - .012), (t + .022, .028, (d - 2 * t) / 2 - .012), .006, Mo.beton) for s in (-1, 1)]
        for x in (-w * .62, w * .62): b.rohr([(x, -.01, d - .05), (x, -.022, d + .10)], .022, Mo.zink, 10, kappen=False)
        z = d - t; P = bogen([(-w + t, 1.10, .0), (-w + t, 1.10, z), (w - t, 1.10, z), (w - t, 1.10, .0)], 5 if L == 0 else 2, .06); b.rohr(P, .019, Mo.lack2, 10)
        for x, zz in ((-w + t, z * .45), (-w + t + .12, z), (0, z), (w - t - .12, z), (w - t, z * .45)): b.stab((x, .95, zz), (x, 1.085, zz), .008, Mo.lack2, 6)
    else: b.q((0, 1.10, d - t), (w - t, .018, .018), 0, Mo.lack2)
# ---------- Stoffe
def tuch(b, fn, nu, nv, G, f): bahn(b, fn, nu, nv, Mo.wtuch, .003, G, gy=(f, f))
def tuchA(b): # Badetuch über dem Handlauf (Rohrmitte = Ursprung), 0,72 m breit
    L = b.L; b.bauteil(.36, 9., wand=False); r, v0, h0 = .029, .52, .66; ges = v0 + h0 + np.pi * r
    def fn(u, v):
        s = v * ges; x = -.36 + .72 * u
        if s < v0: a = v0 - s; return (x + .01 * np.sin(a * 5), -a, -r - .006 * a - .012 * a * np.sin(u * 8 + 1))
        s -= v0
        if s < np.pi * r: t = s / r; return (x, np.sin(t) * r, -np.cos(t) * r)
        a = s - np.pi * r; return (x - .012 * np.sin(a * 4), -a, r + .004 * a + .016 * a * np.sin(u * 9 + 2.2) + .006 * np.sin(u * 23) * a)
    tuch(b, fn, [14, 6, 1][L], [22, 10, 4][L], lambda u, v: max(0, (v * ges - v0 - .1) / h0) * .8, .5)
def waesche(b): # Wäscheleine an zwei Auslegern: drei Schnüre, Hose, T-Shirts, Handtuch, Socken
    L = b.L; hx = .92; b.bauteil(hx, 9.); m = Mo.zink
    for s in (-1, 1):
        x = s * hx; b.q((x, -.02, .22), (.012, .012, .22), .003 if L == 0 else 0, m)
        if L < 2: b.zug(zy([(.004, -.24), (.30, -.03)], x), recht(.008, .004), m, hoch=(1, 0, 0)); b.q((x, -.12, .004), (.02, .15, .004), .002, m)
    if L < 2:
        for z in (.12, .26, .41): b.rohr([(-hx, 0, z), (-hx * .5, -.012, z), (0, -.018, z), (hx * .5, -.012, z), (hx, 0, z)], .0022 if L == 0 else .003, Mo.seil, 4)
    W = lambda x, z, a, k: z + .010 * np.sin(x * 11 + k) * min(a * 4, 1) + .022 * a * np.sin(x * 6 + a * 2.2 + k * 2)
    def stueck(x0, x1, h, z, f, k, nu=8, nv=8, form=None, y0=-.016):
        def fn(u, v):
            x = x0 + (x1 - x0) * u; a = h * v
            if form: x, a = form(u, v)
            return (x, y0 - a, W(x, z, a, k))
        tuch(b, fn, [nu, max(nu // 3, 1), 1][L], [nv, max(nv // 3, 1), 1][L], lambda u, v: v * .8, f)
    def shirt(xm, z, f, k): # an den Schultern aufgehängt
        w = .25; stueck(xm - w, xm + w, .64, z, f, k, 9, 9, lambda u, v: (xm - w + 2 * w * u + (.012 * np.sin(v * 5) * (u - .5)), .64 * v + (.05 * np.exp(-((u - .5) * 7) ** 2) * (1 - v))))
        for s in (-1, 1): A, B, C, D_ = np.array([xm + s * w, .0]), np.array([xm + s * (w + .17), .15]), np.array([xm + s * (w + .11), .29]), np.array([xm + s * w, .20]); stueck(0, 0, 0, z, f, k, 4, 3, lambda u, v: tuple((A * (1 - u) + B * u) * (1 - v) + (D_ * (1 - u) + C * u) * v))
        return [xm - w + .03, xm + w - .03]
    def hose(xm, z, f, k):
        w = .2; stueck(xm - w, xm + w, .24, z, f, k, 8, 3)
        for s in (-1, 1): stueck(0, 0, 0, z, f, k, 4, 9, lambda u, v: (xm + s * (.008 + (w - .008) * u + .02 * v * (1 - u) - .02 * v * u), .24 + .74 * v))
        return [xm - w + .03, xm + w - .03]
    K = [(a, .41) for a in hose(-.62, .41, .13, 1.)] + [(a, .41) for a in shirt(.02, .41, .42, 2.3)] + [(a, .12) for a in shirt(-.30, .12, .77, 4.1)]
    for x0, x1, h, z, f, k in ((.10, .66, .62, .26, .25, 5.), (.54, .84, .5, .41, .9, .6)): stueck(x0, x1, h, z, f, k); K += [(x0 + .03, z), (x1 - .03, z)]
    if L < 2:
        for i, x in enumerate((-.82, -.72, .74, .82)): z = .12; stueck(0, 0, 0, z, .61 + (i // 2) * .1, i, 2, 6, lambda u, v: (x + .042 * (u * 2 - 1) + max(0, v - .7) * .16, .30 * v)); K.append((x, z))
    if L == 0: [b.q((x, -.012, z), (.005, .032, .007), .001, Mo.kunst if i % 3 else Mo.holz, (.5, b.z())) for i, (x, z) in enumerate(K)]
# ---------- Feuertreppe an Backsteinhäusern
def rost(b, x0, x1, z0, z1, y, m=Mo.guss, sp=.036): # Gitterrost aus Flachstäben
    L = b.L; n = max(2, round((x1 - x0) / (sp * [1, 3, 9][L])))
    for i in range(n + 1): b.dazu(kasten(np.array([.0022 if L == 0 else .004, .014, (z1 - z0) / 2]), m).bewegt(np.eye(3), (x0 + (x1 - x0) * i / n, y, (z0 + z1) / 2)), (.4, b.z())) if L < 2 else None
    if L < 2: [b.dazu(kasten(np.array([(x1 - x0) / 2, .004, .004]), m).bewegt(np.eye(3), ((x0 + x1) / 2, y + .008, z)), (.4, .5)) for z in np.arange(z0 + .1, z1, .2 if L == 0 else .45)]
    else: b.dazu(kasten(np.array([(x1 - x0) / 2, .012, (z1 - z0) / 2]), Mo.lochblech).bewegt(np.eye(3), ((x0 + x1) / 2, y, (z0 + z1) / 2)))
def podest(b, y, loch=None): # Podest 4,8 x 1,4 m mit Geländer und Konsolen; loch = (x0, x1, z0) für die Treppe
    L = b.L; b.runden, b.stufe = 1, .3; m = Mo.guss; w, z0, z1 = 2.4, .06, 1.42; f = .002 if L == 0 else 0
    if loch: a, c, zl = loch; rost(b, -w + .05, a, z0 + .03, z1 - .03, y); rost(b, c, w - .05, z0 + .03, z1 - .03, y); rost(b, a, c, z0 + .03, zl, y); [b.q((x, y, (zl + z1) / 2), (.005, .045, (z1 - zl) / 2), f, m) for x in (a, c)]; b.q(((a + c) / 2, y, zl), ((c - a) / 2, .045, .005), f, m)
    else: rost(b, -w + .05, w - .05, z0 + .03, z1 - .03, y)
    for z in (z0, z1): b.q((0, y - .01, z), (w, .05, .007), f, m); b.q((0, y - .055, z + (.02 if z < 1 else -.02)), (w, .005, .025), f, m) if L < 2 else None
    for s in (-1, 1): b.q((s * w, y - .01, (z0 + z1) / 2), (.007, .05, (z1 - z0) / 2), f, m)
    for x in (-w + .25, 0, w - .25): # Konsolen
        b.q((x, y - .085, z1 / 2), (.025, .02, z1 / 2), f, m); b.zug(zy([(.0, y - .92), (z1 - .16, y - .10)], x), recht(.022, .016) if L else recht(.022, .006), m, hoch=(1, 0, 0))
        if L == 0: b.q((x, y - .92, .008), (.06, .09, .008), .003, m); [b.schraube((x + u, y - .92 + v, .016), (0, 0, 1), .011, 'mutter') for u in (-.035, .035) for v in (-.05, .05)]
    P = np.array([(-w, z0), (-w, z1), (-w / 3, z1), (w / 3, z1), (w, z1), (w, z0)]); gelaender(b, P, y + .03, 1.05, m, .125, hand=(.016, .016), r=.007, kn=False)
    if L < 2: b.zug(np.array([(x, y + .60, z) for x, z in P]), recht(.012, .005), m)
def lauf(b, a, c, z, br, n, m=Mo.guss): # Treppenlauf von a nach c (x, y) mit Wangen, Roststufen und Handläufen
    L = b.L; a, c = np.array(a, float), np.array(c, float); f = .002 if L == 0 else 0; d = c - a
    for s in (-1, 1): zz = z + s * br / 2; b.zug([(a[0], a[1], zz), (c[0], c[1], zz)], recht(.006, .085), m, hoch=(0, 1, 0)); b.zug([(a[0] - .02, a[1] + .92, zz), (c[0], c[1] + .92, zz)], recht(.014, .014), m); [b.stab((*(a + d * t + [0, 0]), zz), (*(a + d * t + [0, .92]), zz), .009, m, 6) for t in ((.04, .36, .68, .97) if L < 2 else ())]
    if L < 2:
        for i in range(n): p = a + d * (i + .5) / n; b.q((p[0], p[1] + .02, z), (.115, .013, br / 2 - .006), .002 if L == 0 else 0, Mo.lochblech if L else m) if L else [b.dazu(kasten(np.array([.0025, .013, br / 2 - .006]), m).bewegt(np.eye(3), (p[0] + u, p[1] + .02, z)), (.5, b.z())) for u in np.linspace(-.115, .115, 7)]
    else: b.zug([(a[0], a[1], z), (c[0], c[1], z)], recht(br / 2, .02), Mo.lochblech)
def feuerA(b): # Lauf vom Podest darunter (y = 0) und Podest darüber (y = H)
    H = 3.6; b.bauteil(2.4, 9., H, .2, H - 1.1); podest(b, H, (-1.0, 1.45, .74)); lauf(b, (-1.75, .03), (1.42, H), 1.06, .60, 15)
def feuerB(b): # unterstes Podest mit Schiebeleiter
    L = b.L; b.bauteil(2.4, 9.); podest(b, 0, (1.55, 2.2, .74)); m = Mo.guss
    for z in (.84, 1.30): b.q((1.88, -.62, z), (.02, 1.75, .006), .002 if L == 0 else 0, m)
    for i in range([13, 7, 4][L]): y = -2.28 + i * [.28, .52, .9][L]; b.stab((1.88, y, .84), (1.88, y, 1.30), .010, m, 6)
# ---------- Dach: Gauben, Schornsteine, Antennen
NEIG = .42 # Dachneigung der Ziegeldächer
def hohlziegel(b, l, r0, r1, k, dick, auf=1): # halbrunder Dachziegel entlang +z, Mitte (0, 0); Rückgabe Querschnitte
    w = np.linspace(0, np.pi, k + 1); S = []
    for z, r in ((0, r0), (l, r1)): A = [(np.cos(u) * r, auf * np.sin(u) * r * .86, z) for u in w]; S.append(A + [(np.cos(u) * (r - dick), auf * np.sin(u) * (r - dick) * .86, z) for u in w[::-1]] if dick else A)
    return np.array(S)
def decke(b, S, M, o, g=None): # offene Ziegelschale (ohne Dicke)
    S = np.asarray(S, float); k = S.shape[1]; T = np.vstack([[[i, i + 1, i + k + 1], [i, i + k + 1, i + k]] for i in range(k - 1)]); q = glatt(S.reshape(-1, 3), T, Mo.ton, 60); q = q if q.N[:, 1].mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (.4, b.z()) if g is None else g; b.dazu(q.bewegt(M, o))
def gaube(b): # Dachgaube mit Satteldach; Ursprung: Fuß der Vorderwand auf der Dachfläche, Dach steigt nach -z
    L = b.L; w, he, t = .74, 1.15, np.tan(NEIG); b.bauteil(w, 9., wand=False); pu = Mo.putz; f = [.012, .01, 0][L]; fw, y0, y1 = .43, .20, 1.03
    for s in (-1, 1): b.q((s * (w + fw) / 2, he / 2 - .1, -.07), ((w - fw) / 2, he / 2 + .1, .07), f, pu); V = np.array([[s * w, -.3, -.10], [s * w, he, -.10], [s * w, he, -he / t - .1]]); n = np.array([s, 0., 0]); b.dazu(Netz(V, np.tile(n, (3, 1)), [[0, 1, 2]] if np.cross(V[1] - V[0], V[2] - V[0]) @ n > 0 else [[0, 2, 1]], pu))
    b.q((0, y0 / 2 - .1, -.07), (fw, y0 / 2 + .1, .07), f, pu); b.q((0, (y1 + he) / 2, -.07), (fw, (he - y1) / 2, .07), f, pu); a = .46; ta = np.tan(a); hr = he + w * ta
    b.platte(np.array([(-w, he - .002), (w, he - .002), (0, hr)]), .14, pu, r=0) # Giebeldreieck
    if L < 2: b.dr([(.075, .004), (.085, .012), (.10, .012), (.108, 0)], 20, pu, 'z', (0, he + .13, 0)); b.dr([(0, .002), (.075, .002)], 16, Mo.schwarz, 'z', (0, he + .13, 0))
    b.q((0, y0 - .03, .02), (fw + .09, .032, .055), f * .6, Mo.haust); m = Mo.holzlack # Fenster: Rahmen, Kämpfer, Sprossen, Scheibe
    b.q((0, (y0 + y1) / 2, -.075), (fw, (y1 - y0) / 2, .004), 0, Mo.scheibe)
    for x in (-fw + .03, fw - .03, 0): b.q((x, (y0 + y1) / 2, -.055), (.03, (y1 - y0) / 2, .022), .004 if L == 0 else 0, m, (.5, b.z()))
    for y in (y0 + .03, y1 - .03): b.q((0, y, -.055), (fw, .03, .021), .004 if L == 0 else 0, m, (0, b.z()))
    if L < 2: [b.q((s * fw / 2, (y0 + y1) / 2, -.06), (fw / 2 - .03, .010, .012), .003 if L == 0 else 0, m, (0, b.z())) for s in (-1, 1)]
    # Dach: zwei Flächen mit Ziegelreihen vom First zur Traufe
    v, l = .16, (w + .13) / np.cos(a); n = 15; tz = .24
    for s in (-1, 1):
        ex = np.array([0, 0, -s * 1.]); ey = np.array([np.sin(a) * s, np.cos(a), 0]); ez = np.array([np.cos(a) * s, -np.sin(a), 0]); M = np.stack([np.cross(ey, ez), ey, ez], 1)
        V = np.array([[0, hr + .01, v], [s * (w + .12), hr + .01 - (w + .12) * ta, v], [s * (w + .12), hr + .01 - (w + .12) * ta, -3.4], [0, hr + .01, -3.4]]); beidseitig(b, V, Mo.ton, (1., .3))
        for i in range(n if L < 2 else 0):
            z = v - .10 - i * tz; e = b.R.uniform(-.006, .006); o = np.array([0, hr + .035, z]); 
            if L == 0 and i < 13: b.loft((hohlziegel(b, l * .54, .080, .086, 5, .012) @ M.T) + o, Mo.ton, w=50, g=(1., b.z())); b.loft((hohlziegel(b, l * .5 + e, .082, .090, 5, .013) @ M.T) + o + ez * l * .5 + ey * .012, Mo.ton, w=50, g=(1., b.z()))
            else: decke(b, hohlziegel(b, l, .082, .090, 3, 0), M, o, (1., b.z()))
    for i in range(9 if L < 2 else 1): # First
        l0 = .40 if L < 2 else 3.6; z1 = v + .02 - i * .38; S = np.array([[(np.cos(u) * r, np.sin(u) * r * .9 + hr + .02, z) for u in np.linspace(-.1, np.pi + .1, [7, 4, 3][L])] for z, r in ((z1 - l0, .098), (z1, .112))]); decke(b, S, np.eye(3), np.zeros(3), (1., b.z())) if L else b.loft(np.concatenate([S, (S * [.86, 1, 1] - [0, .015, 0])[:, ::-1]], 1), Mo.ton, w=50, g=(1., b.z()))
    if L < 2: # Ortgang vorn und Blechanschluss seitlich
        for s in (-1, 1): b.zug([(0, hr - .03, v - .02), (s * (w + .12), hr - .03 - (w + .12) * ta, v - .02)], recht(.012, .05), m, (0, b.z())); b.zug([(s * (w + .02), .03, .02), (s * (w + .02), he - .02 + .03, -(he - .02) / t)], recht(.022, .035), Mo.zink)
def schornA(b): # verputzter Schornstein, Steinplatte auf Ziegelstützen; Ursprung auf der Dachfläche, reicht 0,9 m darunter
    L = b.L; w, d, h = .39, .28, 1.22; b.bauteil(w, 9., wand=False); f = [.016, .014, 0][L]; b.q((0, (h - .9) / 2, 0), (w, (h + .9) / 2, d), f, Mo.putz)
    b.q((0, h - .03, 0), (w + .045, .05, d + .045), f * .8, Mo.putz)
    if L < 2:
        b.q((0, h - .11, 0), (w + .022, .03, d + .022), f * .6, Mo.putz); [b.q((sx * (w - .06), h + .10, sz * (d - .06)), (.055, .08, .055), .005, Mo.ton, (1., b.z())) for sx in (-1, 0, 1) for sz in (-1, 1)]; b.q((0, h + .024, 0), (w - .10, .006, d - .10), 0, Mo.schwarz)
        S = [(-t, y, z) for t, y, z in ()]; M = dx(NEIG); b.q((0, -.0, 0), (w + .10, .010, d / np.cos(NEIG) + .13), .004, Mo.zink, M=M) # Blechkragen
        for s in (-1, 1): b.q((s * .17, h + .30, 0), (.0, .0, .0), 0, Mo.ton) if False else b.saule([(.085, h + .20), (.095, h + .22), (.082, h + .25), (.076, h + .45), (.090, h + .47), (.090, h + .50), (.070, h + .50), (.066, h + .40)], 18, Mo.ton, (s * .17, 0, 0), (1., b.z()))
    b.q((0, h + .205, 0), (w + .07, .028, d + .07), f * .8, Mo.haust)
def schornB(b): # weißer Zierkamin mit durchbrochener Laterne
    L = b.L; r, h = .27, .95; b.bauteil(r, 9., wand=False); n = 24; pu = Mo.putz; b.q((0, (.12 - .8) / 2, 0), (.36, (.12 + .8) / 2, .36), [.016, .012, 0][L], pu)
    b.saule([(r + .06, .10), (r + .05, .15), (r, .20), (r, h - .10), (r + .03, h - .08), (r + .045, h - .045), (r + .045, h), (r - .02, h + .01), (0, h + .01)], n, pu); k = [14, 8, 6][L]
    for i in range(k): a = i / k * 2 * np.pi; M = dy(a); b.q(M @ np.array([0, h + .19, r - .03]), ([.030, .055, .08][L], .19, .022), .008 if L == 0 else 0, pu, M=M)
    b.saule([(r - .09, h), (r - .09, h + .38)], 12, Mo.schwarz)
    b.saule([(0, h + .37), (r + .02, h + .37), (r + .05, h + .39), (r + .05, h + .43), (r + .01, h + .46), (r * .78, h + .55), (r * .42, h + .64), (.07, h + .68), (.05, h + .73), (.065, h + .77), (.04, h + .81), (0, h + .83)], n, pu)
    if L < 2: b.q((0, 0, 0), (.44, .010, .42), .004, Mo.zink, M=dx(NEIG))
def antenne(b): # Fernsehantenne: Mast mit langer Yagi, Winkelreflektor und kurzer Zusatzantenne
    L = b.L; b.bauteil(.5, 9., wand=False); m = Mo.alu; H = 2.1; b.stab((0, -.3, 0), (0, H, 0), .017 if L < 2 else .02, Mo.zink, 8); y, z0, z1 = H - .12, -.28, .95; rs = .0055 if L == 0 else .008
    b.q((0, y, (z0 + z1) / 2), (.009, .009, (z1 - z0) / 2), 0, m)
    for i in range([13, 7, 4][L]): t = i / ([13, 7, 4][L] - 1); z = z0 + .10 + (z1 - z0 - .12) * t; l = .19 - .055 * t; b.stab((-l, y + .012, z), (l, y + .012, z), rs, m, 5)
    if L < 2:
        for s in (-1, 1): [b.stab((-.22, y + s * (.03 + .05 * i), z0 - .015 * i), (.22, y + s * (.03 + .05 * i), z0 - .015 * i), .004, m, 4) for i in range(5)]; b.stab((0, y, z0), (0, y + s * .25, z0 - .07), .006, m, 5)
        b.q((0, y + .03, z0 + .12), (.03, .02, .035), .006, Mo.schwarz); y2 = H - .72; b.q((0, y2, .12), (.008, .008, .30), 0, m); [b.stab((-l, y2 + .01, z), (l, y2 + .01, z), rs, m, 5) for z, l in ((-.14, .62), (.0, .56), (.18, .50), (.36, .47))]
        [b.q((0, q, 0), (.026, .02, .03), .004, Mo.zink) for q in (y, y2, .15)]; b.rohr([(.0, y + .02, z0 + .12), (.02, y - .12, .02), (.021, .9, .004), (.021, -.2, .004)], .004, Mo.schwarz, 5)
        for a in (.4, 2.5, 4.6): b.stab((0, H - .55, 0), (np.cos(a) * .9, -.30, np.sin(a) * .9), .0022 if L == 0 else .004, Mo.zink, 4)
def schuessel(b): # Satellitenschüssel 0,8 m auf Standrohr mit Trittplatte
    L = b.L; b.bauteil(.4, 9., wand=False); b.boden = True; b.q((0, .02, 0), (.22, .02, .22), .006 if L == 0 else 0, Mo.beton); b.stab((0, .03, 0), (0, .62, 0), .024, Mo.zink, 10); M = dx(-.62); o = np.array([0, .74, .10]); lage = (b.M, b.o); b.lage(o, M); R = .40; n = 30; q = lambda r: .22 * r * r / R
    ri = [.0, .1, .2, .3, .36, .39, R]; pr = [(r, q(r)) for r in ri] + [(R + .006, q(R) + .003), (R + .004, q(R) - .008)] + [(r, q(r) - .010) for r in ri[::-1]]; b.dr(pr if L < 2 else [(0, 0), (R, q(R)), (R, q(R) - .02), (0, -.02)], n, Mo.lack, 'z', g=(.2, .5))
    if L < 2: b.q((0, 0, -.05), (.07, .09, .035), .008, Mo.zink); b.rohr([(0, -.36, .0), (0, -.44, .06), (0, -.32, .42), (0, -.16, .50)], .010, Mo.zink, 7); b.dr([(0, .0), (.026, 0), (.03, .02), (.03, .06), (.018, .075), (.018, .13), (0, .13)], 14, Mo.kunst if False else Mo.weiss, 'z', (0, -.14, .44), M=dx(.35) @ np.diag([1., -1, -1])); [b.stab((s * .33, -.16, .06), (0, -.2, .47), .004, Mo.zink, 4) for s in (-1, 1)]
    b.M, b.o = lage
    if L == 0: b.rohr([(0, .40, .03), (.03, .2, .03), (.05, .06, .05), (.3, .045, .1)], .005, Mo.schwarz, 5)
# ---------- Dachtechnik auf Flachdächern (Ursprung auf der Dachfläche)
def tank(b): # genieteter Stahlbehälter auf Gestell
    L = b.L; b.bauteil(1.3, 9., wand=False); b.boden = True; m = Mo.lack; hs, R, h = 2.3, 1.3, 2.9; f = .003 if L == 0 else 0; a = .92
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * a, sz * a; b.q((x, hs / 2, z), (.055, hs / 2, .006), f, m); b.q((x - sx * .05, hs / 2, z + sz * 0 + .05 * -sz), (.006, hs / 2, .055), f, m)
            if L < 2: b.q((x, .015, z), (.13, .015, .13), .004, m)
    for y in (.95, hs - .04):
        for s in (-1, 1): b.q((0, y, s * a), (a, .045, .006), f, m); b.q((s * a, y, 0), (.006, .045, a), f, m)
    if L < 2:
        for s in (-1, 1):
            for u, v in ((.97, hs - .08),): b.stab((-a, u, s * a), (a, v, s * a), .012, m, 6); b.stab((a, u, s * a), (-a, v, s * a), .012, m, 6); b.stab((s * a, u, -a), (s * a, v, a), .012, m, 6); b.stab((s * a, u, a), (s * a, v, -a), .012, m, 6)
        for i in range(5): b.q((-.8 + i * .4, hs + .03, 0), (.04, .05, 1.2 * np.sqrt(max(0, 1 - ((-.8 + i * .4) / 1.45) ** 2))), f, m)
    y0 = hs + .08; b.saule([(0, y0), (R, y0), (R, y0 + h), (R + .02, y0 + h + .005), (R + .02, y0 + h + .04), (R + .06, y0 + h + .05), (.16, y0 + h + .56), (.16, y0 + h + .62), (0, y0 + h + .66)], [40, 22, 12][L] * 1, m, hart=.4)
    if L < 2:
        for i in range(4): y = y0 + .02 + i * h / 3; b.saule([(R, y - .045), (R + .008, y - .045), (R + .008, y + .045), (R, y + .045)], 40, m, hart=.4)
        for a_ in (.3, 1.87, 3.44, 5.0): M = dy(a_); b.q(M @ np.array([0, y0 + h / 2, R + .003]), (.05, h / 2, .004), .001 if L == 0 else 0, m, M=M)
        for x in (-.2, .2): b.stab((x, .1, R + .16), (x, y0 + h + .12, R + .16), .016, m, 6)
        for i in range(17 if L == 0 else 9): y = .35 + i * (.31 if L == 0 else .62); b.stab((-.2, y, R + .16), (.2, y, R + .16), .010, m, 5)
        for y in (y0 + .4, y0 + h - .3): [b.stab((x, y, R), (x, y, R + .16), .010, m, 5) for x in (-.2, .2)]
        b.rohr(bogen([(.5, y0 + .02, .3), (.5, .55, .3), (.5, .25, .3), (1.6, .25, .3)], 4, .16), .055, m, 10)
    if L == 0:
        for i in range(4):
            y = y0 + .02 + i * h / 3
            for j in range(44):
                w = j / 44 * 2 * np.pi
                for v in ((-.022, .022) if 0 < i < 3 else (0,)): M = dy(w); q = dreh([(.0105, 0), (.008, .006), (0, .008)], 5, m, 'z', hart=0); q.G[:] = (.7, .5); b.dazu(q.bewegt(M, M @ np.array([0, y + v, R + .008])))
def dachK(b): # Klimazentrale 2,1 x 1,3 m: Blechgehäuse, Lamellenregister, zwei Lüfter oben
    L = b.L; b.bauteil(1.05, 9., wand=False); b.boden = True; w, d, h, y0 = 1.05, .62, 1.05, .22; m = Mo.lack; f = .006 if L == 0 else 0
    if L == 2: b.q((0, y0 + h / 2, 0), (w, h / 2, d), 0, m); b.q((-.35, y0 + h + .05, 0), (.62, .05, .5), 0, Mo.schwarz); b.q((0, y0 / 2, 0), (w - .1, y0 / 2, d - .1), 0, Mo.zink); return
    for s in (-1, 1): b.q((0, y0 - .06, s * (d - .05)), (w + .05, .06, .03), .003, Mo.zink); [b.q((x, (y0 - .12) / 2, s * (d - .05)), (.05, (y0 - .12) / 2, .05), .004, Mo.gummi) for x in (-.8, 0, .8)]
    b.q((0, y0 + h / 2, 0), (w - .012, h / 2 - .006, d - .012), 0, Mo.schwarz)
    for s in (-1, 1): # Bleche mit Fugen
        for a, c, reg in ((-w, -.10, 1), (-.10, .48, 0), (.48, w, 0)):
            if reg: b.q(((a + c) / 2, y0 + .05, s * (d - .006)), ((c - a) / 2 - .003, .047, .006), f * .5, m); b.q(((a + c) / 2, y0 + h - .05, s * (d - .006)), ((c - a) / 2 - .003, .047, .006), f * .5, m); [b.q((x, y0 + h / 2, s * (d - .006)), (.03, h / 2 - .1, .006), f * .5, m) for x in (a + .034, c - .034)]; n = 34 if L == 0 else 9; [b.dazu(kasten(np.array([(c - a) / 2 - .06, .0022 if L == 0 else .012, .014]), Mo.alu).bewegt(dx(s * .5), ((a + c) / 2, y0 + .11 + (h - .22) * (i + .5) / n, s * (d - .010))), (.2, b.z())) for i in range(n)]
            else: b.q(((a + c) / 2, y0 + h / 2, s * (d - .006)), ((c - a) / 2 - .003, h / 2 - .003, .008), f * .5, m); b.q(((a + c) / 2 + (c - a) * .33, y0 + h * .52, s * (d + .008)), (.012, .055, .010), .004, Mo.schwarz)
        b.q((s * (w - .006), y0 + h / 2, 0), (.008, h / 2 - .003, d - .003), f * .5, m)
    b.q((0, y0 + h + .004, 0), (w + .012, .012, d + .012), .004, m)
    for x in (-.70, -.02): # Lüfterringe mit Gitter
        c = (x, y0 + h + .016, 0); b.dr([(.335, 0), (.33, .07), (.318, .085), (.300, .085), (.296, .07), (.296, .0)], 36, m, 'y', c); b.dr([(0, .004), (.296, .004)], 20, Mo.schwarz, 'y', c); b.dr([(0, .072), (.07, .07), (.085, .05), (.085, .01)], 16, Mo.schwarz, 'y', c)
        if L == 0:
            for i in range(5): a = i * 1.2566; Q = np.array([[(np.cos(a + v * .9) * r, .02 + .035 * v, np.sin(a + v * .9) * r) for v in np.linspace(0, 1, 4)] for r in (.08, .18, .285)]) + c; I = np.arange(12).reshape(3, 4); q = glatt(Q.reshape(-1, 3), np.vstack([np.stack([I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel()], 1), np.stack([I[:-1, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()], 1)]), Mo.schwarz, 60); q = q if q.N[:, 1].mean() > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (.5, .5))
        for r in ((.06, .11, .16, .21, .26) if L == 0 else (.1, .2)): torus(b, (x, y0 + h + .105, 0), r, .0026 if L == 0 else .005, Mo.zink, 'y', 36, 4)
        for i in range(8 if L == 0 else 4): a = i * np.pi / (4 if L == 0 else 2); b.stab((x + np.cos(a) * .04, y0 + h + .106, np.sin(a) * .04), (x + np.cos(a) * .31, y0 + h + .098, np.sin(a) * .31), .0032, Mo.zink, 4)
    b.q((.77, y0 + h + .13, 0), (.24, .12, .34), .012 if L == 0 else 0, Mo.zink); b.q((.77, y0 + h + .26, 0), (.27, .012, .37), .004, Mo.zink)
    for i, z in enumerate((-.2, -.08)): b.rohr(bogen([(w, y0 + .3, z), (w + .16, y0 + .3, z), (w + .16, .06, z), (w + .7, .06, z)], 4 if L == 0 else 2, .07), .028 - .008 * i, Mo.schwarz if i else Mo.weiss, 9)
    b.q((.77, y0 + h * .8, d + .012), (.07, .03, .002), 0, Mo.edel)
def kanal(b): # Lüftungskanal 3,2 m mit Flanschen, Bogen nach unten, Stützen; dehnbar
    L = b.L; hx = 1.6; b.bauteil(hx, 1.2, wand=False); b.boden = True; m = Mo.zink; y, hy, hz = .52, .22, .24; f = .004 if L == 0 else 0
    b.q((-.2, y, 0), (hx - .2, hy, hz), f, m); P = [(-hx, y - hy), (-hx + .1, y + hy)]
    S = [[(x, yy, -hz), (x, yy, hz)] for x, yy in ()]; C = np.array([hx - .4, y - hy - .10]); W_ = np.linspace(np.pi / 2, 0, [7, 4, 2][L]); R0, R1 = .10, .10 + 2 * hy; S = [[(C[0] + np.cos(w) * R0, C[1] + np.sin(w) * R0, -hz), (C[0] + np.cos(w) * R1, C[1] + np.sin(w) * R1, -hz), (C[0] + np.cos(w) * R1, C[1] + np.sin(w) * R1, hz), (C[0] + np.cos(w) * R0, C[1] + np.sin(w) * R0, hz)] for w in W_]; b.loft(np.array(S), m, w=30); b.q((C[0] + (R0 + R1) / 2, C[1] / 2, 0), ((R1 - R0) / 2, C[1] / 2, hz), f, m)
    if L < 2:
        for x in (-hx + .02, -.7, .2, C[0]): b.q((x, y, 0), (.016, hy + .028, hz + .028), .003 if L == 0 else 0, m)
        b.q((C[0] + (R0 + R1) / 2, .03, 0), ((R1 - R0) / 2 + .07, .03, hz + .07), .006, Mo.beton)
        for x in (-1.25, -.2): [b.q((x, .14, s * .2), (.014, .14, .014), 0, m) for s in (-1, 1)]; b.q((x, .285, 0), (.016, .014, .25), 0, m); b.q((x, .015, 0), (.06, .015, .28), .004, Mo.gummi)
        b.q((-hx - .004, y, 0), (.004, hy - .02, hz - .02), 0, Mo.schwarz); [b.q((-hx - .004, y - hy + .05 + i * .055, 0), (.018, .004, hz - .02), 0, m, None, dz(.5)) for i in range(7 if L == 0 else 0)]
def lueftA(b): # Entlüftungsrohr mit Hut
    L = b.L; b.bauteil(.1, 9., wand=False); b.boden = True; m = Mo.zink; b.saule([(.15, 0), (.15, .012), (.085, .05), (.062, .10), (.062, .58)], 16, m); b.saule([(.0, .60), (.062, .60), (.062, .575)][::-1], 12, Mo.schwarz)
    b.saule([(.10, .66), (.135, .645), (.139, .65), (.02, .745), (0, .75)], 18, m)
    if L == 0: [b.stab((np.cos(a) * .062, .55, np.sin(a) * .062), (np.cos(a) * .09, .67, np.sin(a) * .09), .004, m, 4) for a in (0, 2.09, 4.19)]
def lueftB(b): # Dachlüfter mit gewölbter Haube
    L = b.L; b.bauteil(.45, 9., wand=False); b.boden = True; m = Mo.alu; b.q((0, .14, 0), (.33, .14, .33), .008 if L == 0 else 0, Mo.lack); b.q((0, .29, 0), (.36, .012, .36), .004 if L == 0 else 0, m); b.saule([(.22, .30), (.22, .42)], 18, Mo.schwarz)
    b.saule([(.30, .40), (.42, .355), (.445, .36), (.45, .375), (.42, .42), (.37, .455), (.30, .475), (.28, .50), (.265, .62), (.22, .665), (.10, .685), (0, .688)], 28, m, hart=.6)
    if L == 0: [b.q((np.cos(a) * .40, .345, np.sin(a) * .40), (.012, .05, .003), .001, m, M=dy(-a)) for a in np.arange(4) * 1.5708 + .78]; b.rohr([(.33, .18, .2), (.42, .16, .24), (.55, .03, .3), (.9, .02, .4)], .010, Mo.schwarz, 6)
def oberl(b): # Lichtkuppel
    L = b.L; b.bauteil(.6, 9., wand=False); b.boden = True; f = .01 if L == 0 else 0; [b.q((s * .60, .15, 0), (.04, .15, .64), f, Mo.weiss) for s in (-1, 1)]; [b.q((0, .15, s * .60), (.57, .15, .04), f, Mo.weiss) for s in (-1, 1)]; b.q((0, .31, 0), (.66, .012, .66), f * .4, Mo.alu); n = [12, 7, 3][L]
    P = np.array([[(x, .32 + .24 * (1 - abs(x / .58) ** 2.6) * (1 - abs(z / .58) ** 2.6), z) for z in np.linspace(-.58, .58, n + 1)] for x in np.linspace(-.58, .58, n + 1)]); I = np.arange((n + 1) ** 2).reshape(n + 1, n + 1); T = np.vstack([np.stack([I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel()], 1), np.stack([I[:-1, :-1].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()], 1)]); b.dazu(glatt(P.reshape(-1, 3), T, Mo.milch, 60), (.5, .5))
def pvmodul(b, c, hx, hz, M): # Solarmodul: Zellenbild, Rahmen
    L = b.L; f = .002 if L == 0 else 0; t = .018; q = b.bild(c + M @ np.array([0, t + .0005, 0]), hx - .012, hz - .012, Mo.pv, M=M @ dx(-np.pi / 2))
    if L == 2: b.q(c, (hx, t, hz), 0, Mo.alu, M=M); return
    for s in (-1, 1): b.q(c + M @ np.array([s * (hx - .008), 0, 0]), (.008, t + .002, hz), f, Mo.alu, M=M); b.q(c + M @ np.array([0, 0, s * (hz - .008)]), (hx - .014, t + .002, .008), f, Mo.alu, M=M)
    b.q(c - M @ np.array([0, .004, 0]), (hx - .014, .003, hz - .014), 0, Mo.weiss, M=M)
def solarR(b): # Reihe aus drei Modulen auf Aluminiumgestell, 0,42 rad geneigt nach +z
    L = b.L; b.bauteil(1.6, 9., wand=False); b.boden = True; M = dx(.42); c = np.array([0, .52, 0]); hz = .86
    for i in (-1, 0, 1): pvmodul(b, c + [i * 1.065, 0, 0], .525, hz, M)
    if L < 2:
        for zz in (-.45, .45): b.q(c + M @ np.array([0, -.045, zz]), (1.62, .02, .02), .002 if L == 0 else 0, Mo.alu, M=M)
    for x in (-1.2, 0, 1.2) if L < 2 else (-1.2, 1.2):
        p, q = c + M @ np.array([x, -.075, -.75]), c + M @ np.array([x, -.075, .8]); b.flach(p, q, .02, .02, Mo.alu); b.flach((x, .03, p[2]), (x, p[1], p[2]), .02, .02, Mo.alu, hoch=(0, 0, 1)); b.flach((x, .03, -.9), (x, .03, .95), .02, .02, Mo.alu)
        if L < 2: b.flach((x, .05, .35), (x, p[1] - .1, p[2] + .02), .012, .012, Mo.alu); [b.q((x, .06, z), (.10, .04, .20), .01, Mo.beton) for z in (-.62, .62)]
def solarT(b): # Warmwasserbereiter: zwei Kollektoren mit liegendem Speicher
    L = b.L; b.bauteil(1.05, 9., wand=False); b.boden = True; M = dx(.62); c = np.array([0, .72, .12]); hz = .95; f = .004 if L == 0 else 0
    for s in (-1, 1): b.q(c + [s * .53, 0, 0], (.5, .04, hz), f, Mo.alu, M=M); b.q(c + [s * .53, 0, 0] + M @ np.array([0, .0405, 0]), (.47, .001, hz - .03), 0, Mo.scheibe, (0, .5), M)
    yt = c + M @ np.array([0, .16, -hz - .12]); r = .26; b.dr([(0, -.98), (.12, -.975), (.21, -.95), (r, -.90), (r, .90), (.21, .95), (.12, .975), (0, .98)], 28, Mo.weiss, 'x', yt, hart=.5)
    if L < 2:
        [b.dr([(r + .004, x - .02), (r + .006, x - .02), (r + .006, x + .02), (r + .004, x + .02)], 28, Mo.edel, 'x', yt) for x in (-.6, .6)]; b.q(yt + [.99, -.05, 0], (.012, .05, .06), .004, Mo.schwarz)
        for x in (-.8, .8): b.flach((x, .02, c[2] + .8), (x, .02, yt[2]), .018, .018, Mo.zink); b.flach((x, .02, yt[2]), (x, yt[1] - r, yt[2]), .018, .018, Mo.zink, hoch=(0, 0, 1)); b.flach((x, .10, c[2] + .78), (x, yt[1] - r + .02, yt[2] + .05), .018, .018, Mo.zink); b.flach((x, .05, c[2] + .2), (x, yt[1] - r - .1, yt[2] + .03), .010, .010, Mo.zink)
        for s, x in ((1, 1.06), (-1, -1.06)): b.rohr(bogen([yt + [s * .97, .1 * s, .06], [x + s * .06, yt[1] + .1 * s, yt[2] + .1], c + [x + s * .06, 0, 0] + M @ np.array([0, .0, .8 * -s]), c + [x - s * .05, 0, 0] + M @ np.array([0, .0, .84 * -s])], 4, .06), .016, Mo.schwarz, 8)
    else: b.q((0, .4, yt[2]), (.8, .4, .02), 0, Mo.zink)
# ---------- Vordächer und Eingang
def fallrohr(b, P, r, m): # Rohr aus geraden Stücken mit Muffen, auch senkrecht
    P = np.asarray(P, float)
    for a, c in zip(P[:-1], P[1:]): b.stab(a, c, r, m, 12)
    for p in P[1:-1]: b.kugel(p, r * 1.02, m, 10, 6)
    if b.L == 0: k = int(np.argmax(np.linalg.norm(np.diff(P, axis=0), axis=1))); a, c = P[k], P[k + 1]; [b.q((a[0], a[1] + (c[1] - a[1]) * t, a[2] - r * .6), (r * 1.15, .012, r * 1.3), .003, m) for t in (.12, .5, .88)]
def vordA(b): # Eingangsdach 4,2 x 2,1 m auf zwei Rundstützen, Strahler in der Untersicht. Oberkante y = 3,42
    L = b.L; hx, d, y = 2.1, 2.1, 3.24; b.bauteil(hx, 1.6, 3.36, .3, 2.5); f = [.008, .008, 0][L]; m = Mo.lack
    if L < 2:
        for z in (.03, d - .03): b.q((0, y + .06, z), (hx, .12, .03), f, m)
        for s in (-1, 1): b.q((s * (hx - .03), y + .06, d / 2), (.03, .12, d / 2 - .05), f, m)
        b.q((0, y - .02, d / 2), (hx - .05, .012, d / 2 - .05), 0, Mo.weiss); b.q((0, y + .10, d / 2), (hx - .05, .012, d / 2 - .05), 0, Mo.zink); b.q((0, y - .055, d - .03), (hx - .03, .008, .018), .002 if L == 0 else 0, m)
        for x in (-1.2, -.4, .4, 1.2): b.dr([(.075, 0), (.080, -.006), (.062, -.010), (.056, .0)], 18, Mo.edel, 'y', (x, y - .032, d * .5)); b.dr([(0, -.004), (.056, -.003)], 14, Mo.milch, 'y', (x, y - .034, d * .5), (.5, .5), M=None)
        for x in (-1.0, 0, 1.0): b.q((x, y - .032, d / 2), (.0025, .001, d / 2 - .06), 0, Mo.schwarz)
    else: b.q((0, y + .06, d / 2), (hx, .12, d / 2), 0, m)
    for s in (-1, 1): b.saule([(.12, 0), (.12, .012), (.075, .02), (.055, .022), (.055, y - .05), (.09, y - .045), (.09, y - .03)] if L < 2 else [(.055, 0), (.055, y)], 18, Mo.edel, (s * 1.85, 0, 1.85))
    if L < 2: fallrohr(b, [(hx - .12, y - .03, .16), (hx - .12, y - .20, .16), (hx - .12, y - .34, .055), (hx - .12, .10, .055), (hx - .12, .03, .11)], .030, Mo.zink)
def lampeF(b, x, y, z): # Emailschirm an kurzem Rohr
    b.stab((x, y, z), (x, y + .22, z), .010, Mo.schwarz, 6); b.dr([(.02, .02), (.035, .0), (.05, -.03), (.12, -.07), (.17, -.11), (.175, -.12), (.168, -.118), (.115, -.076), (.045, -.036), (0, -.03)], 22, Mo.lack2, 'y', (x, y, z), hart=.55); b.kugel((x, y - .07, z), .035, Mo.milch, 10, 7)
def vordB(b): # Fabrikvordach: Stahlrahmen mit Wellblech, an Zugstangen
    L = b.L; hx, d, y = 2.6, 2.1, 3.42; b.bauteil(hx, 2.); m = Mo.guss; f = .003 if L == 0 else 0
    for z in (.03, d): b.q((0, y, z), (hx, .08, .005), f, m); [b.q((0, y + s * .075, z + (.03 if z < 1 else -.03)), (hx, .005, .03), f, m) for s in (-1, 1)] if L < 2 else None
    for x in (-hx, -hx / 3, hx / 3, hx) if L < 2 else (-hx, hx): b.q((x, y, d / 2), (.005, .07, d / 2), f, m)
    b.q((0, y + .10, d / 2 + .04), (hx + .05, .006, d / 2 + .06), 0, Mo.well)
    for s in (-1, 1): x = s * (hx - .3); b.stab((x, y + 1.30, .02), (x, y + .08, d - .1), .012, m, 6); b.dr([(0, .02), (.05, .018), (.075, .010), (.08, 0)], 14, m, 'z', (x, y + 1.30, 0)) if L < 2 else None; b.q((x, y + .10, d - .1), (.02, .04, .02), f, m) if L < 2 else None
    if L < 2: [lampeF(b, x, y - .24, d * .52) for x in (-1.2, 1.2)]
def vordL(b): # Wellblechdach über dem Rolltor, Strahler, Rollladenkasten und Führungsschienen; Torhöhe 4,3 m
    L = b.L; hx, y, d = 1.95, 4.78, 1.0; b.bauteil(hx, 1.6); f = .004 if L == 0 else 0; m = Mo.lack
    M = dx(.12); b.q((0, y + .02, d / 2), (hx + .06, .006, d / 2 + .04), 0, Mo.well, M=M); b.q((0, y - .06, d + .02), (hx + .06, .05, .006), f, m); b.q((0, 4.45, .16), (hx, .17, .16), .02 if L == 0 else 0, m)
    for s in (-1, 1): b.q((s * hx, 2.2, .05), (.05, 2.2, .05), f, Mo.zink); b.q((s * hx, y - .02, d / 2), (.02, .03, d / 2), f, m) if L < 2 else None; b.zug(zy([(.01, y - .62), (d - .2, y - .06)], s * hx), recht(.02, .012), m, hoch=(1, 0, 0)) if L < 2 else None
    if L < 2: b.q((0, 4.60, .42), (.20, .05, .03), .006, Mo.schwarz, M=dx(.5)); b.q((0, 4.56, .435), (.17, .002, .035), 0, Mo.milch, (.5, .5)); b.q((0, 4.62, .30), (.02, .02, .12), 0, Mo.schwarz); b.q((hx + .22, 1.35, .04), (.07, .11, .04), .008, Mo.gelb if False else Mo.lack); [b.dr([(0, .02), (.016, .018), (.018, 0)], 10, Mo.kunst if k else Mo.schwarz, 'z', (hx + .22, 1.30 + k * .05, .08)) for k in range(3)]
def tuerG(b): # Glaseingang mit Doppeltür im Metallrahmen, Klingeltafel; Öffnung 1,5 x 2,45 m
    w, H, L = .72, 2.42, b.L; b.bauteil(w, .5, H, .4, 2.0); m = Mo.lack; f = .004 if L == 0 else 0; z = .03
    for s in (-1, 1): b.q((s * (w + .02), H / 2, .04), (.05, H / 2, .045), f, m)
    b.q((0, H - .03, .04), (w - .03, .05, .045), f, m); b.q((0, 2.06, .036), (w - .03, .03, .034), f, m); b.q((0, .012, .05), (w + .07, .012, .06), f, Mo.edel); b.q((0, 2.23, .02), (w - .03, .16, .003), 0, Mo.scheibe, (1., .5))
    for s in (-1, 1):
        c, h = s * (w - .03) / 2, (w - .03) / 2 - .004
        for x in (c - h + .032, c + h - .032): b.q((x, 1.03, z), (.032, 1.0, .022), f, m)
        for y, k in ((.10, .075), (1.99, .035)): b.q((c, y, z), (h - .06, k, .0215), f, m)
        b.q((c, 1.05, z - .004), (h - .06, .90, .004), 0, Mo.scheibe, (1., .5))
        if L < 2: x = s * .075; b.stab((x, .72, z + .075), (x, 1.42, z + .075), .013, Mo.edel, 12); [b.stab((x, y, z + .02), (x, y, z + .075), .008, Mo.edel, 8) for y in (.80, 1.34)]; b.q((c, .10, z + .0225), (h - .07, .06, .001), 0, Mo.edel)
    if L < 2: b.q((w + .32, 1.42, .012), (.09, .19, .012), .004, Mo.edel); [b.q((w + .32 + sx * .038, 1.50 - i * .045, .026), (.030, .013, .003), .001, Mo.weiss if L == 0 else Mo.weiss) for i in range(6) for sx in (-1, 1)] if L == 0 else None; b.q((w + .32, 1.565, .026), (.045, .014, .002), 0, Mo.schwarz)
    if L == 0: b.q((0, 1.95, z + .035), (.0, .0, .0), 0, m) if False else [b.q((s * .36, 1.985, z + .045), (.13, .022, .022), .005, Mo.alu) for s in (-1, 1)]
def tuerS(b): # Stahltür für Hinterhof und Dachausstieg: Zarge, Blatt mit Lüftungsgitter, Drücker, Leuchte darüber; Öffnung 0,94 x 2,06 m
    w, H, L = .47, 2.06, b.L; b.bauteil(w, .4, H, .4, 1.7); m = Mo.lack; f = .004 if L == 0 else 0
    for s in (-1, 1): b.q((s * (w + .025), H / 2 + .02, .03), (.035, H / 2 + .03, .035), f, m)
    b.q((0, H + .02, .03), (w - .01, .035, .035), f, m); b.q((0, 1.03, .022), (w - .012, 1.01, .018), f, m, (0, .3)); b.q((0, .008, .06), (w + .05, .008, .07), 0, Mo.beton)
    if L < 2:
        n = 9 if L == 0 else 4; b.q((0, .42, .041), (.24, .15, .002), 0, Mo.schwarz); [b.q((0, .30 + .24 * (i + .5) / n, .046), (.245, .10 / n + .004, .003), 0, m, (0, .3), dx(.6)) for i in range(n)]
        b.q((.39, 1.04, .043), (.022, .11, .004), .003, Mo.edel); b.stab((.39, 1.07, .045), (.39, 1.07, .095), .009, Mo.edel, 8); b.stab((.395, 1.07, .092), (.275, 1.07, .092), .009, Mo.edel, 8); [b.stab((-w + .012, y - .06, .045), (-w + .012, y + .06, .045), .010, m, 8) for y in (.30, 1.03, 1.80)]
        b.q((0, 1.62, .0415), (.15, .10, .0015), 0, Mo.gelb if hasattr(Mo, 'gelb') else Mo.weiss)
    b.q((0, H + .27, .06), (.13, .055, .06), .015 if L == 0 else 0, Mo.schwarz); b.q((0, H + .225, .075), (.105, .018, .045), .010 if L == 0 else 0, Mo.milch, (.5, .5))
def simsF(b): # Fensterbank aus Betonwerkstein mit Gefälle und Wassernase; Oberkante hinten = Ursprung, liegt unter der Öffnung
    hx, L = .85, b.L; b.bauteil(hx, 9.); P = [(0, -.052), (.074, -.052), (.076, -.044), (.086, -.044), (.088, -.052), (.106, -.052), (.110, -.048), (.110, -.014), (.106, -.010), (0, .004)] if L == 0 else [(0, -.052), (.110, -.052), (.110, -.012), (0, .004)]; strang(b, P, -hx, hx, Mo.haust, w=34)
def attika(b): # Blechabdeckung der Dachbrüstung, 6 m mit Stehfälzen; Ursprung Außenkante der Mauerkrone, Dach liegt bei -z
    hx, L = 3., b.L; b.bauteil(hx, 9.); m = Mo.lack; P = [(0, .002), (.010, .002), (.018, -.075), (.034, -.078), (.036, .020), (.030, .028), (-.300, .040), (-.326, .034), (-.328, -.062), (-.314, -.062), (-.310, .002)] if L == 0 else [(0, .002), (.018, -.075), (.036, -.075), (.036, .024), (-.326, .036), (-.328, -.062), (-.310, .002)] if L == 1 else [(0, 0), (.036, -.075), (.036, .024), (-.326, .036), (-.326, -.06)]
    strang(b, P, -hx, hx, m, (0, .3), w=30)
    if L < 2: [b.q((x, .040, -.145), (.006 if L == 0 else .012, .012, .178), 0, m, (0, .3), dx(.036)) for x in (-2., 0., 2.)]
