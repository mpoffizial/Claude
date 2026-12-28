# Hausteile IV: Freibad – Überlaufrinne, Startblöcke, Schwimmleine, Leiter, Aufsichtsstuhl, Dusche, Umkleide, Eingang, Zaun, Rutsche mit Treppenturm, Wasserpilz
from stoff import *
from haus2 import lauf, rost
from haus3 import umlauf, ring_, bretter, RT
ARTEN = 'rinneB startB leineB leiterB stuhlB duscheB kabineB portalB zaunS rutscheB rutschT pilzB'.split()
def schrift(b, t, h, m, M=None, c=(0, 0, 0), dick=.004): # Ziffern und Wörter als flache Körper, mittig
    import schrift as sc
    V, T = sc.text(t, h, 'breit', dick if b.L == 0 else 0); V = V - [np.ptp(V[:, 0]) / 2, h / 2, 0]; q = glatt(V, T, m, 20); q.G[:] = (0, .5); b.dazu(q.bewegt(np.eye(3) if M is None else M, c))
def rinneB(b): # Beckenkopf mit Überlaufrinne, 1 m, dehnbar; Beckenkante bei z = 0, Umgang auf y = 0
    L = b.L; b.runden, b.stufe = 1, .5; b.bauteil(.5, .48, wand=False)
    b.q((0, -.034, .038), (.4985, .030, .038), .012, Mo.weiss); b.q((0, -.0035, .046), (.4985, .0012, .012), 0, Mo.lack); b.q((0, -.085, .205), (.5, .004, .13), 0, Mo.schwarz)
    if L == 0:
        for x in reihe(-.5, .5, .025): b.dazu(kasten(np.array([.0078, .011, .120]), Mo.weiss).bewegt(np.eye(3), (x, -.013, .205)), (0, b.z()))
        for z in (.115, .205, .295): b.q((0, -.026, z), (.5, .003, .006), 0, Mo.weiss)
    else: b.q((0, -.014, .205), (.5, .010, .120), 0, Mo.weiss)
    b.q((0, -.012, .3345), (.5, .013, .0055), 0, Mo.edel)
def reihe(a, c, t): n = max(1, round((c - a) / t)); return a + (np.arange(n) + .5) * (c - a) / n
def startB(b): # fünf Startblöcke im Abstand von 2,5 m entlang z; Beckenkante bei x = 0, Blick nach +x
    L = b.L; f = [.012, .010, 0][L]
    for i in range(5):
        z = (i - 2) * 2.5; b.q((-.70, .012, z), (.26, .012, .24), .004, Mo.edel) if L < 2 else None
        b.loft([[(-.70 + sx * w + dx_, y, z + sz * d) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, dx_ in ((.02, .17, .20, 0), (.30, .15, .18, .02), (.56, .22, .23, .06))], Mo.weiss)
        M = dz(-.14); b.q((-.62, .605, z), (.32, .035, .27), f, Mo.weiss, M=M); b.q((-.62, .643, z), (.305, .005, .255), .003, Mo.gummi, M=M); b.q((-.875, .725, z), (.045, .055, .24), .012, Mo.gummi, M=dz(-.62)) if L < 2 else None
        if L < 2:
            for s in (-1, 1): b.rohr(bogen([(-.36, .55, z + s * .20), (-.27, .50, z + s * .20), (-.27, .34, z + s * .20), (-.36, .34, z + s * .20)], [4, 2][L], .05), .013, Mo.edel, 9)
            b.rohr(bogen([(-.30, .43, z - .22), (-.265, .43, z - .22), (-.265, .43, z + .22), (-.30, .43, z + .22)], 3, .02), .013, Mo.edel, 9)
            for s in (-1, 1): b.q((-.655, .43, z + s * .205), (.11, .10, .006), .004, Mo.lack, M=dx(s * .10)); schrift(b, str(i + 1), .145, Mo.weiss, dy(0 if s > 0 else np.pi) @ dx(-.10), (-.655, .43, z + s * .2125))
            b.q((-.525, .42, z), (.006, .10, .11), .004, Mo.lack, M=dz(.10)); schrift(b, str(i + 1), .145, Mo.weiss, dy(np.pi / 2), (-.517, .42, z))
def leineB(b): # Schwimmleine, 2,5 m entlang x; Scheiben, y = 0 am Wasserspiegel
    L = b.L; b.boden = False; b.runden, b.stufe = 1, .4
    for i in range(25):
        x = -1.25 + (i + .5) * .1; m = Mo.lack if (i // 5) % 2 == 0 else Mo.weiss
        if L == 0: b.dr([(.014, -.047), (.040, -.046), (.053, -.034), (.056, -.012), (.050, 0), (.056, .012), (.053, .034), (.040, .046), (.014, .047)], 13, m, 'x', (x, .012, 0), hart=.4)
        elif L == 1: b.dazu(rohr(np.array([[x - .046, .012, 0], [x + .046, .012, 0]]), .053, m, 6), (0, .5))
    if L == 0: b.stab((-1.25, .012, 0), (1.25, .012, 0), .006, Mo.seil, 5)
    if L == 2: [b.q((-1.25 + (i + .5) * .5, .012, 0), (.25, .038, .045), 0, Mo.lack if i % 2 == 0 else Mo.weiss) for i in range(5)]
def leiterB(b): # Einstiegsleiter: zwei Holme, vier Stufen; Beckenkante bei z = 0, Wasser bei +z
    L = b.L
    for x in (-.27, .27):
        b.rohr(bogen([(x, .02, -.52), (x, .84, -.52), (x, .84, .11), (x, -1.18, .11)], [7, 4, 2][L], .20), .0215, Mo.edel, [14, 8, 4][L], hoch=(1, 0, 0)); b.saule([(.060, 0), (.060, .010), (.030, .018), (.0225, .030)], 18, Mo.edel, (x, 0, -.52)) if L < 2 else None
        b.stab((x, -.98, .10), (x, -.98, .01), .011, Mo.edel, 8) if L < 2 else None
    for y in (-.20, -.48, -.76, -1.04): b.q((0, y, .115), (.25, .011, .045), .004, Mo.edel); [b.q((0, y + .012, .115 + k * .022), (.235, .002, .003), 0, Mo.schwarz) for k in (-1, 0, 1)] if L == 0 else None
def stuhlB(b): # Aufsichtsstuhl: weißes Rohrgestell mit Leiter vorn, Sitz auf 1,85 m, Sonnendach, Rettungsboje; Blick nach +z
    L = b.L; r = .021; m = Mo.weiss; n = [12, 7, 4][L]; zug = lambda *P: b.rohr(np.array(P, float), r, m, n, hoch=(1, 0, 0))
    for s in (-1, 1):
        zug((s * .52, 0, .62), (s * .36, 1.80, .30)); b.rohr(bogen([(s * .52, 0, -.62), (s * .36, 1.80, -.30), (s * .36, 3.05, -.36)], [4, 2, 1][L], .3), r, m, n, hoch=(1, 0, 0)); b.stab((s * .36, 2.05, .30), (s * .36, 3.05, .34), .016, m, 9); b.stab((s * .36, 1.80, .30), (s * .36, 2.05, .30), .016, m, 9)
        b.stab((s * .47, .55, -.53), (s * .47, .55, .53), .014, m, 8); b.stab((s * .365, 1.80, -.31), (s * .365, 1.80, .31), .018, m, 8); b.latte((s * .36, 2.085, 0), (.035, .012, .30), .004, Mo.holz)
        for z in (-.62, .62): b.saule([(.045, 0), (.045, .008), (.024, .02), (.022, .06)], 12, Mo.gummi, (s * .52, 0, z)) if L < 2 else None
    for k in range(6): y = .28 + k * .27; w = .52 - .16 * y / 1.8; z = .62 - .32 * y / 1.8; b.latte((0, y, z), (w, .012, .045), .004, Mo.holz)
    for z in (-.30, .30): b.stab((-.36, 1.80, z), (.36, 1.80, z), .018, m, 8); b.stab((-.36, 3.05, z * 1.17), (.36, 3.05, z * 1.17), .014, m, 8)
    b.stab((-.47, .55, -.53), (.47, .55, -.53), .014, m, 8)
    for i in range(6): b.latte((0, 1.832, -.255 + i * .102), (.345, .011, .044), .004, Mo.holz)
    for i in range(4): b.latte((0, 2.02 + i * .125, -.318 - i * .004), (.345, .050, .010), .004, Mo.holz)
    b.latte((0, 1.42, .46), (.40, .012, .15), .004, Mo.holz)
    P = np.array([(z, y) for z, y in ((-.62, 2.98), (-.38, 3.09), (0, 3.15), (.40, 3.09), (.66, 2.96))]); b.zug(np.array([(0, y, z) for z, y in P]), recht(.58, .004), Mo.streif, hoch=(0, 1, 0), g=(.5, .4))
    for z, y in ((-.62, 2.98), (.66, 2.96)): b.q((0, y - .07, z), (.58, .07, .003), 0, Mo.streif, (.5, .4)); b.stab((-.58, y, z), (.58, y, z), .010, m, 7)
    b.kugel((-.47, 1.38, .02), 1, Mo.rot, 14, 10, (.075, .30, .075)); [b.rohr(spline([(-.40, 1.62 - i * .02, .02), (-.50, 1.72, .06), (-.42, 1.80, .02)], 4), .006, Mo.seil, 5) for i in range(1 if L < 2 else 0)]
def duscheB(b): # Freiduschen: Säule mit zwei Brausen, Druckknöpfen, Fußbrause, Bodenwanne mit Rost
    L = b.L; f = [.010, .008, 0][L]; b.q((0, .02, 0), (.95, .02, .55), f, Mo.beton); b.q((0, .042, 0), (.80, .003, .42), 0, Mo.lochblech if L else Mo.edel) if L else None
    if L == 0:
        for x in reihe(-.80, .80, .032): b.dazu(kasten(np.array([.0095, .004, .42]), Mo.edel).bewegt(np.eye(3), (x, .043, 0)), (0, b.z()))
        b.q((0, .0405, 0), (.80, .0004, .42), 0, Mo.schwarz)
    b.loft([[(sx * w, y, sz * d) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((.03, .15, .12), (2.05, .12, .10), (2.30, .12, .10))], Mo.haust); b.q((0, 2.315, 0), (.135, .018, .115), f, Mo.lack)
    for s in (-1, 1):
        b.rohr(bogen([(s * .10, 2.12, 0), (s * .52, 2.20, 0), (s * .56, 2.07, 0)], [6, 3, 1][L], .06), .016, Mo.edel, [12, 7, 4][L], hoch=(0, 0, 1)); b.saule([(.015, 2.09), (.03, 2.07), (.085, 2.045), (.088, 2.035), (.080, 2.032), (0, 2.032)], 20, Mo.edel, (s * .565, 0, 0))
        b.dr([(.040, 0), (.040, .012), (.026, .016), (.026, .034), (.020, .040), (0, .041)], 18, Mo.edel, 'x', (.137, 1.15, 0), M=dy(0 if s > 0 else np.pi)) if L < 2 else None
        b.rohr(bogen([(s * .13, .42, .03), (s * .22, .42, .03), (s * .22, .30, .03)], 3, .04), .012, Mo.edel, 9, hoch=(0, 0, 1)) if L < 2 else None
def kabineB(b): # Umkleidekabine 1,30 x 1,34 m: senkrechte Bretter im Wechsel, Lamellentür, Satteldach mit Zierblende; Tür nach +z
    L = b.L; b.runden, b.stufe = 1, .4; f = [.004, .003, 0][L]; W, D, H = .63, .67, 2.02; fa = lambda i: Mo.holzlack if i % 2 == 0 else Mo.weiss
    b.q((0, .05, 0), (W + .02, .05, D + .02), f, Mo.beton)
    def wand(M, c, w, h, loch=None): # Bretter in der Ebene z = 0 der Lage
        n = 10; lage = (b.M, b.o); b.lage(c, M)
        if L == 2 and not loch: [b.q((-w + (i + .5) * w / 2.5, h / 2, 0), (w / 5, h / 2, .010), 0, fa(i), (.5, .5)) for i in range(5)]
        else:
            for i in range(n):
                x = -w + (i + .5) * w / 5
                if loch and abs(x) < loch: b.q((x, h - .06, 0), (w / 10 - .0025, .06, .010), 0, fa(i), (.5, b.z()))
                else: b.q((x, h / 2, 0), (w / 10 - .0025, h / 2, .010), f if L == 0 else 0, fa(i), (.5, b.z()))
        b.M, b.o = lage
    for s in (-1, 1): wand(dy(s * np.pi / 2), (s * (W - .012), .10, 0), D - .02, H)
    wand(dy(np.pi), (0, .10, -D + .012), W, H); wand(np.eye(3), (0, .10, D - .012), W, H, .375); b.q((0, 1.1, .1), (.36, .96, .004), 0, Mo.schwarz) if L == 2 else None
    for s in (-1, 1): [b.q((s * (W - .02), .10 + H / 2, z), (.035, H / 2, .035), f, Mo.weiss, (.5, b.z())) for z in (-D + .02, D - .02)]
    # Tür: Rahmen, Lamellen oben, Füllung unten
    for s in (-1, 1): b.q((s * .345, 1.06, D + .004), (.030, .92, .016), f, Mo.weiss, (.5, b.z())); b.q((s * .395, 1.05, D + .006), (.022, .97, .022), f, Mo.weiss, (.5, b.z()))
    for y in (.17, 1.00, 1.95): b.q((0, y, D + .004), (.315, .032, .015), f, Mo.weiss, (0, b.z()))
    b.q((0, 2.045, D + .006), (.417, .025, .022), f, Mo.weiss, (0, b.z())); b.q((0, .585, D + .002), (.315, .385, .008), 0, Mo.holzlack, (.5, .3))
    if L == 0: [b.q((0, y, D + .002), (.315, .026, .004), 0, Mo.holzlack, (0, b.z()), M=dx(-.62)) for y in reihe(1.035, 1.915, .044)]
    else: b.q((0, 1.475, D), (.315, .44, .004), 0, Mo.lamelle, (0, .5))
    b.kugel((.30, 1.0, D + .046), .022, Mo.messing, 12, 8); b.stab((.30, 1.0, D + .015), (.30, 1.0, D + .04), .009, Mo.messing, 8) if L < 2 else None
    # Dach: zwei Flächen aus Brettern, Giebelfelder, Zierblende
    st = .52; yo, xo = .10 + H, W + .10; hf = xo * st
    for s in (-1, 1):
        l = np.hypot(xo, hf); M = dz(-s * np.arctan(st)); k = [6, 3, 1][L]
        for i in range(k): t = (i + .5) / k; b.q((s * xo * t, yo + hf * (1 - t) + .014 + (.006 if i % 2 else 0), .04), (l / k / 2 + (.012 if L < 2 else 0), .009, D + .17), f if L == 0 else 0, Mo.holz, (1, b.z()), M=M)
        for z in (D + .20, -D - .12): b.q((s * xo / 2, yo + hf / 2 - .025, z), (l / 2 + .01, .055, .011), f, Mo.weiss, (0, b.z()), M=M)
    for z, sg in ((D - .012, 1), (-D + .012, -1)):
        q = Netz(np.array([[-W, yo, z], [W, yo, z], [0, yo + W * st + .05, z]]), np.tile([0., 0, sg], (3, 1)), [[0, 1, 2] if sg > 0 else [0, 2, 1]], Mo.weiss, np.full((3, 2), (.5, .4))); b.dazu(q)
    b.q((0, yo + hf + .028, .04), (.045, .010, D + .18), f, Mo.weiss, (1, .5)); b.saule([(.0, 0), (.022, .01), (.016, .05), (.034, .09), (.030, .125), (0, .15)], 12, Mo.weiss, (0, yo + hf + .03, D + .20)) if L < 2 else None
    b.dr([(.085, 0), (.085, .012), (.070, .016), (0, .016)], 22, Mo.messing, 'z', (0, yo + .13, D - .002)) if L < 2 else None
    b.q((0, .055, D + .16), (.42, .030, .14), f, Mo.holz, (0, b.z()))
def portalB(b): # Eingang 7 m breit: zwei Pfeiler, Träger mit Schild, Lichtleiste, zwei Drehkreuze, offene Torflügel; Blick nach +z
    L = b.L; f = [.016, .012, 0][L]
    for s in (-1, 1):
        b.q((s * 3.35, .10, 0), (.32, .10, .32), f, Mo.basalt); b.q((s * 3.35, 1.95, 0), (.25, 1.85, .25), f, Mo.haust); b.q((s * 3.35, 3.83, 0), (.29, .035, .29), f, Mo.basalt)
        for y in ((.75, 1.35, 1.95, 2.55, 3.15) if L < 2 else ()): b.q((s * 3.35, y, 0), (.2515, .006, .2515), 0, Mo.schwarz)
        b.lage((s * 3.06, 0, -.05), dy(s * 1.45)); w = 1.25; x0 = s * -w / 2 # geöffneter Torflügel
        for y in (.10, 1.85): b.q((x0, y, 0), (w / 2, .022, .022), .003 if L == 0 else 0, Mo.lack2)
        for x in (x0 - w / 2, x0 + w / 2): b.q((x, .98, 0), (.022, .90, .022), .003 if L == 0 else 0, Mo.lack2)
        [b.q((x, .98, 0), (.008, .86, .008), 0, Mo.lack2) for x in reihe(x0 - w / 2 + .05, x0 + w / 2 - .05, .105 if L == 0 else .21)] if L < 2 else b.bild((x0, .98, 0), w / 2, .87, Mo.gitter, (1, 0, 1, 1))
        b.lage()
    for y in (2.72, 3.52): b.q((0, y, 0), (3.10, .045, .07), .006 if L == 0 else 0, Mo.lack2)
    b.q((0, 3.12, 0), (2.62, .34, .045), .006 if L == 0 else 0, Mo.lack2); [b.bild((0, 3.12, s * .0475), 2.58, .31, Mo.schild, M=np.eye(3) if s > 0 else dy(np.pi)) for s in (-1, 1)]
    b.q((0, 2.668, .03), (2.9, .008, .02), 0, Mo.led)
    for x in (-.95, .95): # Drehkreuz: Gehäuse und drei Arme
        b.q((x, .46, 0), (.13, .46, .42), .02 if L < 2 else 0, Mo.edel); b.q((x, .935, 0), (.14, .015, .43), .006 if L == 0 else 0, Mo.schwarz)
        for k in range(3 if L < 2 else 1): w = k * 2 * np.pi / 3 + np.pi / 2; b.stab((x + (.13 if x < 0 else -.13), .78, 0), (x + (.50 if x < 0 else -.50), .78 + .30 * np.cos(w) * .5 - .15 + .15 * (k == 0), .30 * np.sin(w) * .8), .019, Mo.edel, 9)
        b.q((x, .80, .425), (.05, .05, .006), .003 if L == 0 else 0, Mo.gruen)
    for a, c in ((-3.05, -1.35), (1.35, 3.05)): # feste Felder neben den Drehkreuzen
        for y in (.12, 1.02): b.q(((a + c) / 2, y, 0), ((c - a) / 2, .020, .020), .003 if L == 0 else 0, Mo.lack2)
        [b.q((x, .57, 0), (.008, .45, .008), 0, Mo.lack2) for x in reihe(a, c, .11 if L == 0 else .22)] if L < 2 else b.bild(((a + c) / 2, .57, 0), (c - a) / 2, .45, Mo.gitter, (1, 0, 1, 1)); b.q((a if a > 0 else c, .56, 0), (.03, .56, .03), .004 if L == 0 else 0, Mo.lack2)
def zaunS(b): # Stabmattenzaun 2,5 x 1,4 m mit einem Pfosten links (Ursprung in der Mitte, dehnbar)
    L = b.L; b.runden, b.stufe = 0, 9.; b.bauteil(1.25, 1.20, 1.42, .2, 1.2, wand=False); b.boden = True; m = Mo.lack2
    b.q((-1.25, .72, 0), (.030, .72, .020), .003 if L == 0 else 0, m); b.q((-1.25, 1.445, 0), (.033, .006, .023), 0, Mo.schwarz)
    if L == 0:
        for x in reihe(-1.25, 1.25, .0625): b.dazu(kasten(np.array([.003, .68, .003]), m).bewegt(np.eye(3), (x, .74, .012)), (0, .5))
        for y in (.10, .30, .50, .70, .90, 1.10, 1.30, 1.38): b.dazu(kasten(np.array([1.25, .004, .009]), m).bewegt(np.eye(3), (0, y, .012)), (0, .5))
        for y in (.30, .90, 1.30): b.q((-1.25, y, .028), (.020, .022, .008), .003, Mo.edel)
    else:
        for x in reihe(-1.25, 1.25, .125 if L == 1 else .3125): b.dazu(kasten(np.array([.0032, .68, .003]), m).bewegt(np.eye(3), (x, .74, .012)), (0, .5))
        for y in ((.10, .50, .90, 1.38) if L == 1 else (.10, 1.38)): b.dazu(kasten(np.array([1.25, .006, .006]), m).bewegt(np.eye(3), (0, y, .012)), (0, .5))
# ---------- Rutsche: Verlauf wie in src/world/freibad.js (gleiche Formel)
RU = dict(x0=6.7, z0=-3.1, r=3.1, y0=4.52, y1=.34, aus=6.0) # Anfang links der Plattform, Kreismitte (0, 0), Auslauf nach +z
def rutschweg(n=1.): # Mittelpunkte des Rinnenbodens; Ursprung in der Kreismitte auf Umgangshöhe
    l0, l1, l2 = RU['x0'] - 3.1, 2.5 * np.pi * RU['r'], RU['aus']; l = l0 + l1 + l2; k = int(l * n); P, Q = [], []
    for s in np.linspace(0, l, k + 1):
        if s < l0: x, z, kr = 3.1 + l0 - s - 3.1 + 0., -RU['r'], 0.
        elif s < l0 + l1: w = (s - l0) / RU['r']; x, z, kr = -np.sin(w) * RU['r'], -np.cos(w) * RU['r'], 1.
        else: x, z, kr = -RU['r'], s - l0 - l1, 0.
        t = s / l; u = t * t * (3 - 2 * t); y = RU['y0'] + (RU['y1'] - RU['y0']) * (.82 * t + .18 * u); P.append((x, y, z)); Q.append(kr)
    Q = np.convolve(np.pad(Q, 3 * int(max(n, 1)), 'edge'), np.ones(6 * int(max(n, 1)) + 1) / (6 * int(max(n, 1)) + 1), 'valid'); return np.array(P), Q
def rutscheB(b): # offene Wasserrutsche: eineinviertel Windungen, Flansche, Rohrstützen mit Auslegern
    L = b.L; b.runden, b.stufe = 1, .6; P, K = rutschweg([4., 2., 1.][L]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; R = np.cross(T, (0, 1, 0)); R /= np.linalg.norm(R, axis=1)[:, None]; U = np.cross(R, T)
    n = [18, 10, 5][L]; w = np.linspace(-1.75, 1.75, n)
    def schale(r, w=w, d=0, a=0, e=None): # Querschnitt: Rinne, in der Kurve nach innen geneigt (Innenseite links)
        o = [];
        for i in range(a, len(P) if e is None else e):
            k = K[i] * .42; q = [(np.sin(v + k) * r * 1.04, .52 - np.cos(v + k) * r) for v in w]; o.append([P[i] + R[i] * x + U[i] * y for x, y in q])
        return np.array(o)
    def flaeche(S, m, aussen): I = np.arange(S.shape[0] * S.shape[1]).reshape(S.shape[:2]); T_ = np.vstack([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); q = glatt(S.reshape(-1, 3), T_, m, 60); mi = np.repeat(P[:S.shape[0]] + U[:S.shape[0]] * .52, S.shape[1], 0); g = ((q.V - mi[:len(q.V)]) * q.N).sum(1).mean() if len(q.V) == len(mi) else 1; q = q if (g > 0) == aussen else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (0, .5); b.dazu(q)
    flaeche(schale(.50), Mo.lack2, False); flaeche(schale(.52), Mo.lack, True)
    for s in (0, -1): b.rohr(schale(.512)[:, s], .030, Mo.lack, [8, 5, 3][L], hoch=(0, 1, 0))
    if L < 2:
        m = max(1, int(1.5 * [4., 2.][L]));
        for i in range(m, len(P) - 2, m): # Flansch: schmaler Ring außen
            k = K[i] * .42; pr = [(np.sin(v + k) * 1.04, -np.cos(v + k)) for v in np.linspace(-1.70, 1.70, [15, 8][L])]; b.zug(np.array([P[i] + R[i] * x * .535 + U[i] * (.52 + y * .535) for x, y in pr]), recht(.020, .022), Mo.lack, hoch=T[i])
    # Stützen außerhalb des Kreises, je Höhe ein Ausleger
    for a in (.55, 2.2, 3.75, 5.3): 
        q = np.array([-np.sin(a), 0, -np.cos(a)]); f = q * 4.05; hs = [P[i][1] for i in range(len(P)) if K[i] > .9 and np.hypot(*(P[i] - q * RU['r'])[[0, 2]]) < .32 * [1, 1.4, 2][L]]; hs = sorted(hs); g = [h for j, h in enumerate(hs) if j == 0 or h - hs[j - 1] > .6]; 
        if not g: continue
        top = g[-1] + .35; b.saule([(.16, 0), (.16, .015), (.080, .020), (.080, top), (0, top + .01)], [18, 9, 5][L], Mo.zink, tuple(f)); [b.schraube((f[0] + np.cos(j * 1.57 + .4) * .125, .016, f[2] + np.sin(j * 1.57 + .4) * .125), (0, 1, 0), .012, 'mutter') for j in range(4)]
        for h in g: b.flach(tuple(f + [0, h + .02, 0]), tuple(q * RU['r'] + [0, h - .03, 0]), .045, .05, Mo.zink); b.stab(tuple(f + [0, h - .55, 0]), tuple(q * 3.35 + [0, h - .06, 0]), .028, Mo.zink, 8)
    for z in (2.2, 4.4):
        i = int(np.argmin(np.linalg.norm(P - [-RU['r'], RU['y1'] + .3, z], axis=1))); h = P[i][1] - .02
        if h > .25: b.saule([(.10, 0), (.10, .012), (.055, .016), (.055, h)], [14, 8, 4][L], Mo.zink, (-RU['r'], 0, z))
def rutschT(b): # Treppenturm zur Rutsche: Plattform auf 4,52 m, zwei Läufe mit Podest, Geländer, Sonnensegel; Ursprung unter der Plattformmitte, Treppe nach +x
    L = b.L; b.runden, b.stufe = 1, .5; H, w, d = 4.52, 1.10, 1.0; m = Mo.zink; f = .004 if L == 0 else 0
    for x in (-w, w):
        for z in (-d, d): b.q((x, (H + 1.1) / 2, z), (.05, (H + 1.1) / 2, .05), f, m); b.q((x, .01, z), (.13, .01, .13), f, m); [b.schraube((x + i * .09, .02, z + j * .09), (0, 1, 0), .011, 'mutter') for i in (-1, 1) for j in (-1, 1)]; b.stab((x, H + 1.1, z), (x * 1.02, H + 2.55, z * 1.02), .028, m, 8)
    for y in (H - .10,): [b.q((0, y, z), (w, .08, .035), f, m) for z in (-d, d)]; [b.q((x, y, 0), (.035, .08, d), f, m) for x in (-w, w)]
    for z in (-d, d): b.stab((-w, .25, z), (w, H - .35, z), .018, m, 6); b.stab((w, .25, z), (-w, H - .35, z), .018, m, 6)
    rost(b, -w, w, -d, d, H - .015, m); b.dazu(kasten(np.array([w, .002, d]), Mo.lochblech), (0, .5)).V[:, 1] += H - .032
    def gel(a, c, n=None): # Geländer von a nach c (x, z) auf der Plattform
        a, c = np.array(a, float), np.array(c, float); l = np.linalg.norm(c - a)
        for y in (.12, 1.10): b.flach((a[0], H + y, a[1]), (c[0], H + y, c[1]), .020, .020, m) if y < 1 else b.stab((a[0], H + y, a[1]), (c[0], H + y, c[1]), .024, Mo.edel, 9)
        [b.stab((*(a + (c - a) * t)[[0]], H + .12, (a + (c - a) * t)[1]), ((a + (c - a) * t)[0], H + 1.08, (a + (c - a) * t)[1]), .0085, m, 5) for t in reihe(0, 1, .115 / l if L == 0 else .25 / l)] if L < 2 else None
    gel((-w, d), (w, d)); gel((-w, -d), (w, -d)); gel((-w, .62), (-w, d)); gel((-w, -d), (-w, -.62)); gel((w, -d), (w, -.55)); gel((w, .55), (w, d))
    h1 = H * .5; n = 12; r = .27 * n; x0, x1, x2, x3 = w, w + r, w + r + 1.0, w + 2 * r + 1.0
    lauf(b, (x3, 0.), (x2, h1), 0, 1.0, n, m); lauf(b, (x1, h1), (x0, H), 0, 1.0, n, m); rost(b, x1, x2, -.5, .5, h1 - .015, m); [b.q(((x1 + x2) / 2, h1 - .08, z), (.5, .07, .02), f, m) for z in (-.5, .5)]
    for x in (x1, x2):
        for z in (-.5, .5): b.q((x, (h1 + .95) / 2, z), (.035, (h1 + .95) / 2, .035), f, m); b.q((x, .008, z), (.09, .008, .09), 0, m)
    for z in (-.5, .5): b.stab((x1, h1 + .92, z), (x2, h1 + .92, z), .014, m, 7); [b.stab((x, h1, z), (x, h1 + .92, z), .0085, m, 5) for x in reihe(x1, x2, .115)] if L == 0 else None
    # Sonnensegel: vierseitige Haube mit Volant
    k = [10, 5, 1][L]; S = []; o = 1.32
    for t in np.linspace(0, 1, [7, 4, 2][L]): h = H + 2.52 + 1.0 * (1 - t) ** 1.0 - .16 * np.sin(t * np.pi); r_ = o * t + .03; S.append([(x * r_, h - .10 * t * (1 - abs(u) ** 2) * 0, z * r_) for x, z, u in [((-1 + 2 * j / k), -1, -1 + 2 * j / k) for j in range(k)] + [(1, (-1 + 2 * j / k), -1 + 2 * j / k) for j in range(k)] + [((1 - 2 * j / k), 1, 1 - 2 * j / k) for j in range(k)] + [(-1, (1 - 2 * j / k), 1 - 2 * j / k) for j in range(k)]])
    b.loft(S, Mo.streif, kappen=False, w=50, g=(.5, .4)); S2 = [S[-1], [(x * 1.005, y - .24, z * 1.005) for x, y, z in S[-1]]]; b.loft(S2, Mo.streif, kappen=False, w=20, g=(.5, .4)); b.kugel((0, H + 3.56, 0), .07, Mo.messing, 14, 10)
def pilzB(b): # Wasserpilz im Kinderbecken: Säule und Haube mit Punkten, 2,1 m hoch; Ursprung am Beckenboden
    L = b.L; b.saule([(.30, 0), (.30, .03), (.18, .07), (.13, .25), (.115, .9), (.125, 1.55), (.20, 1.78), (.34, 1.86)], 26, Mo.weiss, hart=.4)
    b.saule([(.30, 1.855), (.85, 1.80), (1.10, 1.76), (1.16, 1.77), (1.165, 1.80), (1.13, 1.88), (1.0, 2.01), (.78, 2.125), (.50, 2.205), (.22, 2.245), (0, 2.25)], 40, Mo.lack, hart=.5)
    for r, n, a in ((.42, 5, .3), (.86, 9, .1)):
        for i in range(n):
            w = i / n * 2 * np.pi + a; y = np.interp(r, [0, .22, .50, .78, 1.0, 1.13], [2.25, 2.245, 2.205, 2.125, 2.01, 1.88]); e = np.interp(r, [0, .5, .86, 1.1], [0, .18, .42, .9]); nr = np.array([np.sin(w) * np.sin(e), np.cos(e), np.cos(w) * np.sin(e)]); b.dr([(.105, .0), (.100, .006), (0, .009)], 18, Mo.weiss, 'z', M=achse(nr), c=(np.sin(w) * r, y - .002, np.cos(w) * r)) if L < 2 else None
