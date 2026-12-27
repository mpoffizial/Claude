# Straßenmöbel Teil 1: Bänke, Laternen, Eimer, Hydrant, Kästen, Briefkasten, Kübel, Parkuhr, Roller, Rad
from stoff import *
def B2(z, y, x=0.0): return np.stack([np.full(len(z), x), y, z], 1)
def kurve(P, x=0.0, n=5): P = spline(P, n); return B2(P[:, 0], P[:, 1], x)
# ---------------- Bänke: Sitz 0,45 m, Lehne bis 0,87 m, Blick nach +z --------------------------------------------------------------
def bank(b): # Gusseiserne Wangen mit Wellenband, Hartholzlatten
    L = b.L; sitz = [(.232, .437, .5), (.175, .452, .06), (.106, .451, 0), (.037, .448, 0), (-.032, .445, 0), (-.101, .443, -.02), (-.168, .443, -.05)]; lehne = [(-.232, .528, 1.32), (-.252, .604, 1.32), (-.274, .680, 1.28), (-.298, .755, 1.25), (-.324, .829, 1.2)]
    for z, y, w in sitz + lehne: b.latte((b.R.normal(0, .0015), y, z), (.885, .0145, .0305), .005, M=dx(w))
    wangen = (-.72, .72) if L else (-.72, 0, .72)
    for x in wangen:
        mitte = x == 0; f = recht(.0165, .009, .004, 2) if L == 0 else recht(.0165, .009); n = [6, 3, 2][L]; hx = (1, 0, 0)
        b.zug(kurve([(.262, .012), (.232, .1), (.196, .24), (.2, .36), (.236, .42)], x, n), f, Mo.guss, hoch=hx)              # Vorderbein
        b.zug(kurve([(-.33, .012), (-.292, .1), (-.226, .26), (-.205, .4), (-.236, .52), (-.292, .7), (-.35, .868)], x, n), f, Mo.guss, hoch=hx) # Hinterbein und Lehne
        b.zug(kurve([(.243, .42), (.12, .432), (-.06, .427), (-.215, .424)], x, n), f, Mo.guss, hoch=hx)                         # Sitzträger
        if not mitte: b.zug(kurve([(.222, .4), (.262, .5), (.27, .6), (.225, .655), (.08, .668), (-.1, .655), (-.27, .64)], x, n), recht(.0125, .021, .006, 2) if L == 0 else recht(.0125, .021), Mo.guss, hoch=hx) # Armlehne
        if L < 2:
            t = np.linspace(0, 1, [22, 12][L]); b.zug(B2(.205 - .42 * t, .175 + .055 * np.sin(t * 9.4) * (1 - .3 * t), x), recht(.0085, .006), Mo.guss, hoch=hx) # Wellenband
            b.zug(B2(.215 - .44 * t, .285 + .03 * np.sin(t * 9.4 + 1.2), x), recht(.007, .005), Mo.guss, hoch=hx)
        for z in (.268, -.336): b.q((x, .007, z), (.03, .007, .042), .003, Mo.guss); b.schraube((x + .016, .014, z + .02), (0, 1, 0), .007, 'mutter')
        for z, y, w in sitz + lehne: b.schraube((x, y + np.cos(w) * .0145, z + np.sin(w) * .0145), (0, np.cos(w), np.sin(w)), .0075)
def bank2(b): # moderne Bank: gebogene Stahlschwerter, breite Bohlen, Armbügel
    L = b.L
    for z in (.19, .086, -.018, -.122): b.latte((0, .445, z), (.92, .022, .047), .006)
    for z, y in ((-.262, .62), (-.3, .742)): b.latte((0, y, z), (.92, .02, .05), .006, M=dx(1.27))
    for x in (-.66, .66):
        P = bogen([(0, .012, .2), (0, .415, .2), (0, .415, -.19), (0, .8, -.345)], 6 if L < 2 else 2, [.03, .09]); b.zug(P + [x, 0, 0], recht(.006, .035) if L else recht(.006, .035, .002, 1), Mo.lack, hoch=(1, 0, 0), hochs=None) if False else b.zug(P + [x, 0, 0], recht(.022, .007, .002 if L == 0 else 0, 1), Mo.lack, hoch=(1, 0, 0))
        b.zug(np.array([[x, .012, -.24], [x, .41, -.13]]), recht(.022, .007), Mo.lack, hoch=(1, 0, 0)); b.q((x, .006, -.02), (.04, .006, .27), .002, Mo.lack)
        for z in (.2, -.24): b.schraube((x + .026, .012, z - .01), (0, 1, 0), .008, 'mutter')
        for z in (.19, .086, -.018, -.122): b.schraube((x, .4672, z), (0, 1, 0), .006, 'kopf', Mo.edel)
        for z, y in ((-.262, .62), (-.3, .742)): b.schraube((x, y + .0195 * np.cos(1.27), z + .0195 * np.sin(1.27)), (0, np.cos(1.27), np.sin(1.27)), .006, 'kopf', Mo.edel)
    for x in (-.9, .0, .9): b.zug(bogen([(x, .43, .2), (x, .665, .2), (x, .665, -.235)], 6 if L < 2 else 2, .045), recht(.019, .005), Mo.lack, hoch=(1, 0, 0))
# ---------------- Laternen ----------------------------------------------------------------------------------------------------------
def fuss(b, r, h=.02, m=Mo.lack, k=4, br=1.75): # Fußplatte mit Ankerbolzen
    b.q((0, h / 2, 0), (r * br, h / 2, r * br), .005, m)
    for i in range(k): w = np.pi / 4 + i * np.pi / 2; c = np.array([np.sin(w), 0, np.cos(w)]) * r * br * 1.13; b.schraube((c[0], h, c[2]), (0, 1, 0), .013, 'mutter'); b.stab((c[0], h, c[2]), (c[0], h + .045, c[2]), .009, Mo.zink, 6) if b.L == 0 else None
    if b.L == 0:
        for i in range(4): w = i * np.pi / 2; b.q((np.sin(w) * r * 1.35, h + .05, np.cos(w) * r * 1.35), (.005, .05, r * .42), .002, m, M=dy(w))
def klappe(b, r, y=.62, m=Mo.lack): # Masttür
    if b.L > 1: return
    w = np.linspace(-.5, .5, 7); P = np.stack([np.sin(w) * (r + .004), np.zeros(7), np.cos(w) * (r + .004)], 1); n = 2; S = []
    for yy, k in ((-.17, .97), (-.165, 1), (.165, 1), (.17, .97)): S.append(P * [k, 0, k] + [0, y + yy, 0])
    q = glatt(np.vstack(S), np.vstack([[[i * 7 + j, i * 7 + j + 1, i * 7 + j + 8], [i * 7 + j, i * 7 + j + 8, i * 7 + j + 7]] for i in range(3) for j in range(6)]).reshape(-1, 3), m); b.dazu(q, (0, .3)); b.dr([(.012, 0), (.012, .006), (0, .006)], 9, Mo.zink, 'z', (0, y - .1, r + .003))
def ledkopf(b, z0, y0, k=1.0, M=None, o=(0, 0, 0)): # flacher Leuchtenkopf: Ansatz bei z0, Lichtfläche unten
    L = b.L; M0, o0 = b.M, b.o; b.lage(o, M); n = [4, 2, 1][L]; St = [(0, .045, .032, .0), (.05, .052, .036, .002), (.11, .1, .036, .006), (.17, .128, .034, .009), (.42, .136, .03, .012), (.58, .124, .024, .014), (.655, .09, .017, .014), (.675, .06, .011, .013)]; S = []
    for z, bx, by, dy_ in St: S.append(np.column_stack([rundweg([[-bx * k, -by], [bx * k, -by], [bx * k * .86, by], [-bx * k * .86, by]], min(.018, by * .8), n), np.full(4 * (n + 1), z0 + z)]) + [0, y0 + dy_, 0])
    b.loft(np.array(S)[:, :, [0, 1, 2]], Mo.lack2); y = y0 - .0265
    b.q((0, y + .007, z0 + .395), (.108 * k, .008, .175), .004, Mo.schwarz); b.q((0, y - .0025, z0 + .395), (.099 * k, .003, .165), .002, Mo.led, (.5, .5))
    if L == 0:
        for i in range(9): b.q((0, y0 + .052 + .002 * i / 9, z0 + .2 + i * .034), (.095 * k, .012, .0032), .001, Mo.lack2)      # Kühlrippen
        for sg in (-1, 1): b.schraube((sg * .04, y0 - .026, z0 + .135), (0, -1, 0), .006, 'kopf', Mo.edel)
        b.saule([(.024, 0), (.024, .016), (.02, .03), (0, .034)], 10, Mo.schwarz, (0, y0 + .046, z0 + .13))                         # Dämmerungssensor
    b.lage(o0, M0)
def mast(b, h, r0, r1, arm): # konischer Stahlmast mit Schwanenhals bis (0, h + .36, arm)
    L = b.L; fuss(b, r0, .022); b.saule([(r0 * 1.32, .02), (r0 * 1.32, .05), (r0 * 1.08, .075), (r0 * 1.02, 1.05), (r0 * 1.12, 1.07), (r0 * 1.12, 1.11), (r0 * .97, 1.13), (r1 * 1.05, h - .9), (r1, h - .55)], 18, Mo.lack); klappe(b, r0 * 1.05)
    P = bogen([(0, h - .55, 0), (0, h + .3, 0), (0, h + .37, arm + .05)], 9 if L < 2 else 3, .55); b.rohr(P, r1, Mo.lack, 14, hoch=(1, 0, 0)); b.saule([(r1 * 1.2, 0), (r1 * 1.2, .09), (r1 * 1.02, .1)], 14, Mo.lack, (0, h - .58, 0))
    ledkopf(b, arm - .04, h + .372)
    if L == 0:
        for y in (2.55, 2.66): b.saule([(r0 * .955, 0), (r0 * .975, .002), (r0 * .975, .016), (r0 * .955, .018)], 14, Mo.edel, (0, y, 0)) # Schellen
        b.tafel((0, 2.605, r0 * .97), .045, .07, .008, Mo.tafel, (0, 0, 1, 1))                                                   # Mastnummer
def lampeA(b): mast(b, 6.8, .082, .034, 1.6)
def lampeW(b): mast(b, 8.2, .092, .037, 2.2)
def lampeP(b): mast(b, 8.0, .088, .036, 1.2)
def lampeD(b): # Doppelmast am Mittelstreifen: Arme entlang x
    L = b.L; h = 8.8; fuss(b, .1, .022); b.saule([(.132, .02), (.132, .05), (.108, .08), (.1, 1.2), (.112, 1.22), (.112, 1.26), (.096, 1.28), (.058, h - .2), (.058, h), (.045, h + .03), (0, h + .035)], 18, Mo.lack); klappe(b, .105)
    for sg in (-1, 1): P = bogen([(0, h - .75, 0), (sg * .9, h - .1, 0), (sg * 2.42, h + .185, 0)], 9 if L < 2 else 3, .9); b.rohr(P, .036, Mo.lack, 12, hoch=(0, 0, 1)); b.rohr(np.array([[0, h - .1, 0], [sg * 1.0, h - .04, 0]]), .018, Mo.lack, 8, hoch=(0, 0, 1)); ledkopf(b, 2.33, h + .19, M=dy(sg * np.pi / 2)); b.saule([(.074, 0), (.074, .13), (.064, .14)], 14, Mo.lack, (0, h - .82, 0))
def lampeB(b): # Altstadtlaterne: kannelierter Gussmast, sechseckiger Glaskorb mit Haube
    L = b.L; n = 24 if L == 0 else 12; b.saule([(.19, 0), (.19, .05), (.165, .07), (.165, .2), (.15, .22), (.128, .3), (.132, .33), (.118, .36), (.1, .5), (.106, .52), (.106, .56), (.08, .6)], 8 if L < 2 else 6, Mo.guss, hart=.8)
    # Kanneluren: Querschnitt mit Rillen
    k = [10, 0, 0][L]; hs = [.58, .9, 1.7, 2.45, 2.92]; rs = [.062, .058, .053, .048, .046]
    if k: S = []; w = np.arange(k * 6) / (k * 6) * 2 * np.pi; p = 1 - .13 * np.maximum(np.cos(w * k), -.2) ** 2; [S.append(np.stack([np.cos(w) * r * p, np.full(len(w), h), -np.sin(w) * r * p], 1)) for r, h in zip(rs, hs)]; b.loft(S, Mo.guss, w=60)
    else: b.saule(list(zip(rs, hs)), 10, Mo.guss)
    b.saule([(.05, 0), (.076, .02), (.076, .045), (.054, .06), (.05, .12), (.07, .14), (.066, .17), (.05, .19)], n, Mo.guss, (0, 2.86, 0))
    for sg in (-1, 1): b.stab((0, 2.99, 0), (sg * .3, 2.99, 0), .0125, Mo.guss, 8); b.kugel((sg * .31, 2.99, 0), .024, Mo.guss, 10, 6)            # Leitersprosse
    for i in range(4 if L < 2 else 0): w = i * np.pi / 2 + np.pi / 4; c, s = np.cos(w), np.sin(w); P = spline([(.045, 3.0), (.12, 3.06), (.165, 3.17), (.135, 3.29), (.12, 3.32)], 4 if L == 0 else 2); b.zug(np.stack([P[:, 0] * c, P[:, 1], P[:, 0] * s], 1), recht(.0065, .011), Mo.guss, hoch=(-s, 0, c))
    b.saule([(.045, 3.03), (.05, 3.05), (.03, 3.08), (.03, 3.27), (.1, 3.3), (.165, 3.315), (.165, 3.34), (.0, 3.345)], n, Mo.guss)
    ring = lambda r, y: [(r * np.sin(i * np.pi / 3), y, r * np.cos(i * np.pi / 3)) for i in range(6)]; u, o = ring(.15, 3.345), ring(.222, 3.84)
    for i in range(6): # Glaskorb
        j = (i + 1) % 6; b.stab(u[i], o[i], .0085, Mo.guss, 6)
        for R_ in (u, o): b.stab(R_[i], R_[j], .009, Mo.guss, 6)
        V = np.array([u[i], u[j], o[j], o[i]]) * [.985, 1, .985]; q = glatt(V, [[0, 1, 2], [0, 2, 3]], Mo.glas); nn = np.cross(V[1] - V[0], V[2] - V[0]); q = q if nn @ (V.mean(0) * [1, 0, 1]) > 0 else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); b.dazu(q, (0, .5))
    b.dr([(.252, 3.835), (.262, 3.85), (.25, 3.868), (.16, 3.955), (.095, 4.0), (.095, 4.045), (.115, 4.052), (.108, 4.075), (.05, 4.11), (.022, 4.13), (.03, 4.15), (.022, 4.175), (.006, 4.23), (0, 4.24)], 12 if L == 0 else 6, Mo.guss, hart=.93); b.dr([(0, 3.83), (.25, 3.834)], 12 if L == 0 else 6, Mo.weiss)
    if L == 0:
        for i in range(6): w = i * np.pi / 3; b.kugel((np.sin(w) * .252, 3.868, np.cos(w) * .252), .014, Mo.guss, 8, 5)
    b.saule([(.03, 3.35), (.03, 3.4), (.04, 3.41)], 12, Mo.edel); b.saule([(.038, 3.41), (.046, 3.44), (.046, 3.62), (.036, 3.66), (0, 3.675)], 14, Mo.milch, g=(.5, .5))
def lampeC(b): # Promenadenleuchte: Mast mit Wellenarmen und zwei Opalkugeln
    L = b.L; fuss(b, .11, .02, k=4); b.saule([(.17, .02), (.17, .06), (.15, .09), (.135, .3), (.142, .33), (.142, .37), (.11, .41), (.092, .55), (.074, .72), (.07, 2.4), (.082, 2.42), (.082, 2.47), (.066, 2.49), (.054, 4.3), (.068, 4.32), (.074, 4.38), (.074, 4.47), (.054, 4.52), (.04, 4.7), (.03, 4.8), (.03, 4.86)], 20, Mo.lack); klappe(b, .078, 1.0)
    for sg in (-1, 1):
        P = spline([(0, 4.42), (.2, 4.36), (.45, 4.4), (.68, 4.56), (.75, 4.74)], [6, 4, 2][L]); b.rohr(np.stack([sg * P[:, 0], P[:, 1], np.zeros(len(P))], 1), .021, Mo.lack, 10, hoch=(0, 0, 1)); P = spline([(.03, 4.66), (.22, 4.6), (.42, 4.52), (.56, 4.55), (.57, 4.63), (.5, 4.64), (.49, 4.6)], [5, 3, 2][L]); L < 2 and b.rohr(np.stack([sg * P[:, 0], P[:, 1], np.zeros(len(P))], 1), .0095, Mo.lack, 8, hoch=(0, 0, 1))
        b.saule([(.022, 0), (.05, .02), (.085, .05), (.1, .075), (.1, .09), (.07, .095)], 16, Mo.lack, (sg * .75, 4.73, 0)); b.kugel((sg * .75, 5.0, 0), .215, Mo.milch, 22, 14, g=(.5, .5)); b.saule([(.03, 0), (.034, .012), (.012, .03), (.0, .034)], 10, Mo.lack, (sg * .75, 5.208, 0))
    b.kugel((0, 4.93, 0), .062, Mo.lack2, 14, 10, (1, 1.25, 1)); b.saule([(.016, 0), (.004, .09), (0, .1)], 8, Mo.lack2, (0, 4.99, 0))
# ---------------- Kleines am Gehweg ----------------------------------------------------------------------------------------------------
def eimer(b): # Stabkorb mit Haube
    L = b.L; b.saule([(.16, 0), (.18, .008), (.18, .03), (.05, .035)], 18, Mo.lack); b.saule([(.195, .05), (.205, .06), (.205, .085), (.17, .09)], 22, Mo.lack); n = [22, 12, 0][L]
    for i in range(n): w = i / n * 2 * np.pi; c, s = np.sin(w), np.cos(w); b.flach((c * .2, .07, s * .2), (c * .212, .77, s * .212), .0135, .003, Mo.lack, .001, (c, 0, s))
    b.saule([(.19, .08), (.202, .76)] if L < 2 else [(.2, .08), (.215, .76)], 18, Mo.schwarz if L < 2 else Mo.lack); b.saule([(.205, 0), (.224, .004), (.226, .03), (.222, .045), (.2, .048)], 24, Mo.lack, (0, .755, 0))
    for i in range(3): w = i * 2 * np.pi / 3 + .5; b.stab((np.sin(w) * .205, .79, np.cos(w) * .205), (np.sin(w) * .205, .93, np.cos(w) * .205), .009, Mo.lack, 6)
    b.saule([(.2, .915), (.238, .918), (.243, .93), (.236, .945), (.17, .975), (.07, .99), (0, .992)], 24, Mo.lack); b.saule([(0, .914), (.2, .915)][::-1], 18, Mo.lack); b.saule([(.2155, .5), (.219, .502), (.219, .558), (.2155, .56)], 24, Mo.lack2)
    if L == 0: b.dr([(.022, 0), (.022, .01), (.015, .014), (0, .014)], 12, Mo.edel, 'z', (0, .69, .213)); b.q((.0, .95, .0), (.05, .012, .01), .004, Mo.schwarz, M=dy(.4))
    b.saule([(.19, .77), (.17, .69), (0, .67)][::-1] if False else [(.0, .7), (.196, .705)], 14, Mo.schwarz)
def eimer2(b): # Eckiger Behälter mit Einwurf auf zwei Seiten und Holzleisten
    L = b.L; b.q((0, .03, 0), (.2, .03, .2), .006, Mo.schwarz); b.q((0, .44, 0), (.205, .38, .205), .012, Mo.lack); b.q((0, .985 - .02, 0), (.225, .02, .225), .008, Mo.lack)
    for x in (-1, 1):
        for z in (-1, 1): b.q((x * .195, .88, z * .195), (.018, .07, .018), .003, Mo.lack)
    b.q((0, .83, 0), (.185, .02, .185), .003, Mo.schwarz)
    if L < 2:
        for sd in range(4):
            M = dy(sd * np.pi / 2)
            for i in range(6): b.latte(M @ np.array([-.158 + i * .0632, .44, .2125]), (.026, .355, .0085), .003, M=M)
    b.schraube((.18, .8, .206), (0, 0, 1), .01, 'kopf', Mo.edel)
def hydrant(b): # Überflurhydrant: Schaft, zwei Abgänge mit Deckelkapseln, Haube
    L = b.L; P = [(.165, 0), (.165, .035), (.105, .04), (.098, .07), (.095, .12), (.108, .13), (.108, .155), (.095, .165), (.088, .3), (.09, .42), (.112, .45), (.118, .5), (.118, .56), (.1, .59), (.128, .6), (.128, .625), (.1, .632), (.098, .66), (.08, .71), (.05, .745), (.036, .755), (.036, .785), (0, .788)]; b.saule(P, 24, Mo.lack, hart=.6)
    b.saule([(.1275, .445), (.1275, .45)], 24, Mo.lack) if False else None; b.dr([(.026, 0), (.026, .035), (.02, .04), (0, .04)], 5, Mo.lack2, 'y', (0, .785, 0))
    for i in range(8 if L == 0 else 0): w = (i + .5) / 8 * 2 * np.pi; b.schraube((np.sin(w) * .138, .035, np.cos(w) * .138), (0, 1, 0), .009, 'mutter'); b.schraube((np.sin(w) * .1175, .625, np.cos(w) * .1175), (0, 1, 0), .006, 'mutter')
    for w, r, k in ((np.pi / 2, .042, 1), (-np.pi / 2, .042, 1), (0, .058, 1.1)): M = dy(w); q = [(.0, .24)][:0] + [(r, .08), (r, .135), (r * 1.25, .138), (r * 1.25, .152), (r * 1.15, .155), (r * 1.15, .19), (r * .8, .2), (r * .35, .203), (r * .35, .222), (0, .224)]; b.dr(q, 16, Mo.lack2, 'z', (0, .505, 0), M=M)
    if L == 0:
        for w in (np.pi / 2, -np.pi / 2): P = np.array([(np.sin(w) * .16, .455, .02), (np.sin(w) * .15, .4, .05), (np.sin(w) * .1, .37, .075), (0.0, .385, .092)]) ; b.rohr(spline(P, 4), .0035, Mo.zink, 5)
    b.saule([(.0925, .24), (.0945, .242), (.0945, .278), (.0925, .28)], 24, Mo.weiss)
def kasten_(b): # Verteilerschrank aus Kunststoff: Sockel, Rippenwände, Doppeltür, Lüftung
    L = b.L; W, H, D = .42, 1.19, .175; b.q((0, .09, 0), (W - .02, .09, D - .015), .006, Mo.beton); b.q((0, .18 + (H - .18) / 2, 0), (W, (H - .18) / 2, D), .012, Mo.lack); S = [np.array([[-W - .025, y, -D - .02 * k], [W + .025, y, -D - .02 * k], [W + .025, y, D + .03 * k], [-W - .025, y, D + .03 * k]]) for y, k in ((H, 1), (H + .028, 1))] + [np.array([[-W, H + .055, -.05], [W, H + .055, -.05], [W, H + .055, .03], [-W, H + .055, .03]])]; b.loft(S, Mo.lack, w=20)
    if L < 2:
        for sg in (-1, 1): b.q((sg * W / 2, .69, D + .006), (W / 2 - .012, .455, .007), .005, Mo.lack)
        for sg in (-1, 1):
            for i in range([5, 3][L]): b.q((sg * (.06 + i * [.075, .13][L]), .62, D + .0145), (.012, .33, .003), .0025, Mo.lack)
        for i in range([7, 0][L]): b.q((0, 1.035 + i * .015, D + .015), (.33, .0035, .0045), .001, Mo.schwarz)
        for sg in (-1, 1):
            for i in range([9, 0][L]): b.q((sg * (W + .002), .25 + i * .1, 0), (.004, .012, D - .04), .003, Mo.lack)
    if L == 0:
        b.q((.03, .72, D + .02), (.012, .06, .006), .004, Mo.schwarz); b.dr([(.011, 0), (.011, .005), (0, .005)], 12, Mo.zink, 'z', (.03, .695, D + .026))
        for y in (.32, 1.05):
            for sg in (-1, 1): b.stab((sg * (W - .006), y - .035, D + .016), (sg * (W - .006), y + .035, D + .016), .007, Mo.zink, 7)
        b.tafel((-.2, .93, D + .0135), .055, .05, .006, Mo.tafel, (0, 0, 1, 1))
def brief(b): # Briefkasten der Inselpost: gewölbte Haube, Einwurfklappe, Tür
    L = b.L; fuss(b, .06, .014, Mo.lack2, br=1.9); b.q((0, .22, 0), (.032, .22, .032), .006, Mo.lack2); n = [7, 4, 2][L]; w = np.linspace(0, np.pi, 2 * n + 1); top = np.stack([.185 * np.cos(w), 1.12 + .13 * np.sin(w)], 1); U = np.vstack([[[-.185, .44], [.185, .44]], top]) # Umriss (z, y)
    b.lage((0, 0, 0), dy(np.pi / 2)); b.platte(U * [1, 1], .5, Mo.lack, (0, 0, .25), r=.008); b.lage()
    b.q((0, .43, 0), (.255, .014, .19), .005, Mo.lack2); b.q((0, 1.075, .19), (.21, .055, .008), .006, Mo.lack2); b.q((0, 1.09, .2), (.17, .012, .003), .001, Mo.schwarz); b.q((0, 1.108, .207), (.18, .02, .0035), .0025, Mo.edel, M=dx(.42))
    b.q((0, .74, .187), (.215, .255, .006), .005, Mo.lack)
    if L < 2: b.tafel((-.055, .8, .1945), .11, .14, .008, Mo.tafel, (0, 0, 1, 1)); b.dr([(.014, 0), (.014, .008), (0, .008)], 12, Mo.edel, 'z', (.17, .74, .193)); [b.stab((-.222, y - .035, .196), (-.222, y + .035, .196), .007, Mo.zink, 7) for y in (.58, .9)]
    for sg in (-1, 1): b.bild((sg * .2505, .82, 0), .13, .13, Mo.schild, M=dy(sg * np.pi / 2)) if False else None
def zeitung(b): # drei Zeitungskästen auf gemeinsamem Rahmen; Farbe über Zufallswert je Kasten
    L = b.L
    for z in (-.12, .12): b.q((0, .1, z), (.57, .016, .016), .003, Mo.zink)
    for x in (-.5, .5): [b.q((x, .05, z), (.016, .05, .016), .003, Mo.zink) for z in (-.12, .12)]; b.q((x, .006, 0), (.03, .006, .17), .002, Mo.zink)
    for i, m in enumerate((Mo.lack, Mo.lack2, Mo.kunst)):
        x = -.39 + i * .39; b.q((x, .33, -.005), (.178, .215, .175), .008, m); b.q((x, .75, -.03), (.178, .205, .15), .008, m); S = [np.array([[x - .178, y, -.18], [x + .178, y, -.18], [x + .178, y, z], [x - .178, y, z]]) for y, z in ((.95, .12), (1.02, .055), (1.035, .0))]; b.loft(S, m, w=25)
        b.q((x, .74, .125), (.165, .175, .008), .005, m); b.q((x, .75, .134), (.135, .12, .0015), .001, Mo.schwarz); b.bild((x, .745, .1362), .125, .11, Mo.papier, (i / 4, 0, (i + 1) / 4, 1)); b.bild((x, .75, .1385), .135, .12, Mo.glas)
        if L == 0: b.q((x, .905, .137), (.06, .012, .012), .004, Mo.edel); b.q((x + .1, 1.03, .03), (.045, .055, .05), .008, Mo.edel); b.q((x + .1, 1.05, .081), (.014, .002, .001), .0005, Mo.schwarz); b.tafel((x, .4, .171), .12, .075, .01, Mo.papier, (i / 4, .53, (i + 1) / 4, 1))
def kuebel(b, w): # Betonkübel mit Schattenfuge, Erde
    L = b.L; d = .4; t = .045; b.q((0, .035, 0), (w - .05, .035, d - .05), .004, Mo.schwarz); r = .02
    n = [3, 1, 1][L]; rr = lambda bx, bz, y, r: np.column_stack([rundweg([[-bx, -bz], [bx, -bz], [bx, bz], [-bx, bz]], r, n)[:, 0], np.full(4 * (n + 1), y), rundweg([[-bx, -bz], [bx, -bz], [bx, bz], [-bx, bz]], r, n)[:, 1]])
    S = [rr(w - .012, d - .012, .065, .03), rr(w, d, .08, .035), rr(w, d, .55, .035), rr(w - .006, d - .006, .558, .032), rr(w - t, d - t, .558, .02), rr(w - t - .006, d - t - .006, .55, .02), rr(w - t - .01, d - t - .01, .47, .02)]; b.loft(S, Mo.beton, kappen=False, w=30); q = b.t[-1]; a, c, e = (q.V[q.T[:, i]] for i in range(3)); X_ = np.cross(c - a, e - a); k = np.abs(a[:, 0]) > w - .001
    if (X_[k, 0] * np.sign(a[k, 0])).sum() < 0: q.T = q.T[:, ::-1]; q.N = -q.N
    b.q((0, .06, 0), (w - .014, .008, d - .014), .001, Mo.beton) if L < 2 else None; S = 9 if w > .5 else 5
    if L < 2: # unebene Erde
        gx, gz = np.meshgrid(np.linspace(-w + t, w - t, S), np.linspace(-d + t, d - t, 5), indexing='ij'); V = np.column_stack([gx.ravel(), .5 + b.R.normal(0, .012, gx.size), gz.ravel()]); I = np.arange(S * 5).reshape(S, 5); T = np.vstack([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]); b.dazu(richtig2(glatt(V, T, Mo.erde, 80)))
    else: b.q((0, .5, 0), (w - t, .004, d - t), 0, Mo.erde)
def richtig2(q): # Fläche nach oben ausrichten
    a, c, e = (q.V[q.T[:, i]] for i in range(3))
    if np.cross(c - a, e - a)[:, 1].sum() < 0: q.T = q.T[:, ::-1]; q.N = -q.N
    return q
def kuebelG(b): kuebel(b, 1.0)
def kuebelK(b): kuebel(b, .42)
def parkuhr(b): # Parkscheinsäule mit Solarfeld, Schirm, Tasten
    L = b.L; fuss(b, .034, .012, br=2.2); b.saule([(.036, .01), (.036, .92), (.044, .93), (.044, .97)], 14, Mo.lack); S = []; n = [4, 2, 1][L]
    for y, bx, bz, z in ((.94, .06, .045, 0), (.97, .082, .062, 0), (1.2, .092, .07, 0), (1.38, .092, .066, -.004), (1.44, .084, .05, -.014), (1.46, .07, .036, -.018)): p = rundweg([[-bx, -bz], [bx, -bz], [bx, bz], [-bx, bz]], .02, n); S.append(np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1] + z]))
    b.loft(S, Mo.lack); M = dx(-.12); b.q((0, 1.315, .067), (.062, .042, .006), .004, Mo.schwarz, M=M); b.bild((0, 1.316, .0742), .05, .03, Mo.schirm, M=M); b.q((0, 1.18, .0695), (.066, .07, .004), .003, Mo.lack2)
    if L == 0:
        for i in range(3): b.dr([(.0085, 0), (.0085, .005), (.006, .007), (0, .007)], 10, Mo.edel if i else Mo.gruen, 'z', (-.035 + i * .035, 1.215, .0735), g=(.5, .5))
        b.q((.03, 1.165, .0745), (.02, .0025, .001), .0005, Mo.schwarz); b.q((-.028, 1.165, .0745), (.018, .012, .002), .001, Mo.schwarz); b.q((0, 1.1, .072), (.038, .02, .004), .002, Mo.schwarz)
        b.saule([(.004, 0), (.004, .05)], 6, Mo.schwarz, (.05, 1.45, -.03))
    b.q((0, 1.467, -.016), (.06, .004, .034), .002, Mo.solar, M=dx(.1))

def trog(b): # Pflanztrog vor Läden: Stahlwanne mit Holzlatten, 1,0 x 0,4 m, Erde bei 0,45 m
    L = b.L; W, D = .5, .185; b.q((0, .255, 0), (W, .195, D), .01, Mo.lack)
    for z in (-1, 1): b.q((0, .458, z * (D - .012)), (W + .008, .013, .02), .005, Mo.lack); b.q((z * (W - .012), .458, 0), (.02, .013, D - .03), .005, Mo.lack)
    b.q((0, .449, 0), (W - .03, .004, D - .03), 0, Mo.erde)
    for x in (-.4, .4): b.q((x, .03, 0), (.028, .03, D - .02), .004, Mo.schwarz)
    for z in (-1, 1): [b.latte((0, .105 + i * .0755, z * (D + .008)), (W - .012, .033, .008), .003) for i in range(5)] if L < 2 else b.latte((0, .256, z * (D + .004)), (W - .012, .185, .006), 0)
    for x in (-1, 1): [b.latte((x * (W + .006), .105 + i * .0755, 0), (.008, .033, D - .008), .003) for i in range(5)] if L == 0 else None
    for x in (-.42, .42): [b.schraube((x, .105 + i * .0755, z * (D + .0162)), (0, 0, z), .0055, 'kopf', Mo.edel) for i in range(5) for z in (-1, 1)]
def topf(b): # Tontopf mit Wulstrand, Erde bei 0,28 m
    n = [22, 12, 7][b.L]; b.saule([(.098, 0), (.108, .004), (.148, .245), (.168, .25), (.174, .258), (.174, .306), (.168, .315), (.156, .315), (.15, .305), (.148, .28)], n, Mo.ton); b.saule([(.15, .281), (0, .287)], n, Mo.erde)
    if b.L == 0: b.saule([(.152, 0), (.172, .02), (.166, .022), (.15, .008), (0, .008)], n, Mo.ton)
