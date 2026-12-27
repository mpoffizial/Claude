# Straßenmöbel Teil 2: Roller, Rad, Haltestelle, Schilder, Ampeln, Plakat, Hafen, Café, Strand
from stoff import *
from moebel1 import fuss, klappe, ledkopf, mast, glatt, richtig2
def rad_(b, z, y, R, r, sp, breit=.0, nabe=.02, m=Mo.edel): # Laufrad um die x-Achse
    torus(b, (0, y, z), R - r, r, Mo.gummi, 'x', 34, 8); torus(b, (0, y, z), R - 2.1 * r, r * .62, m, 'x', 34, 6, prof=recht(r * .5, r * .62)); b.dr([(0, -.045), (nabe, -.045), (nabe, -.034), (nabe * .6, -.03), (nabe * .6, .03), (nabe, .034), (nabe, .045), (0, .045)], 10, m, 'x', (0, y, z))
    if b.L == 0:
        for i in range(sp): w = i / sp * 2 * np.pi; sg = 1 if i % 2 else -1; w2 = w + (.5 if (i // 2) % 2 else -.5); b.stab((sg * .036, y + nabe * .9 * np.cos(w2), z + nabe * .9 * np.sin(w2)), (0, y + (R - 2.3 * r) * np.cos(w), z + (R - 2.3 * r) * np.sin(w)), .0013, Mo.edel, 3)
    elif b.L == 1:
        for i in range(8): w = i / 8 * 2 * np.pi; b.stab((0, y, z), (0, y + (R - 2.3 * r) * np.cos(w), z + (R - 2.3 * r) * np.sin(w)), .0016, Mo.edel, 3)
def roller(b): # E-Roller: Trittbrett, Klappgelenk, Lenker mit Griffen und Anzeige, Ständer
    L = b.L; k = [4, 2, 1][L]; S = []
    for z, w, y, h in ((-.33, .05, .145, .022), (-.3, .075, .14, .03), (.2, .078, .14, .03), (.29, .06, .15, .03), (.36, .035, .2, .03)): p = rundweg([[-w, -h], [w, -h], [w, h], [-w, h]], .014, k); S.append(np.column_stack([p[:, 0], p[:, 1] + y, np.full(len(p), z)]))
    b.loft(S, Mo.lack2); b.q((0, .1725, -.05), (.064, .0025, .235), .001, Mo.gummi)
    for i in range(9 if L == 0 else 0): b.q((0, .1755, -.25 + i * .05), (.056, .001, .004), .0005, Mo.schwarz)
    for z in (-.42, .43): torus(b, (0, .115, z), .088, .027, Mo.gummi, 'x', 26, 8); b.dr([(0, -.032), (.05, -.03), (.066, -.02), (.07, 0), (.066, .02), (.05, .03), (0, .032)], 16, Mo.schwarz if z > 0 else Mo.edel, 'x', (0, .115, z))
    for sg in (-1, 1): b.flach((sg * .045, .115, -.42), (sg * .05, .145, -.3), .016, .004, Mo.lack2, .002, (1, 0, 0)); b.flach((sg * .042, .115, .43), (sg * .036, .27, .4), .016, .005, Mo.lack2, .002, (1, 0, 0))
    for z, a0, a1 in ((-.42, -.5, 1.5), (.43, -1.3, .75)): w = np.linspace(a0, a1, [8, 5, 3][L]); P = np.stack([np.zeros(len(w)), .115 + .134 * np.cos(w), z - .134 * np.sin(w)], 1); b.zug(P, recht(.0022, .034), Mo.schwarz, hoch=(1, 0, 0))
    b.zug(np.array([(0, .27, .4), (0, .31, .385)]), recht(.036, .042, .012, 2 if L == 0 else 1), Mo.lack2, hoch=(1, 0, 0)); b.stab((0, .2, .37), (0, .3, .385), .032, Mo.lack2, 12); b.stab((0, .3, .388), (0, 1.02, .3), .021, Mo.lack, 14); b.stab((0, .33, .384), (0, .4, .376), .029, Mo.schwarz, 12); b.q((0, .37, .345), (.012, .03, .008), .004, Mo.edel)
    b.rohr(bogen([(-.24, 1.04, .275), (-.1, 1.045, .3), (.1, 1.045, .3), (.24, 1.04, .275)], [4, 2, 1][L], .1), .0125, Mo.lack2, 10); [b.stab((sg * .145, 1.0415, .291), (sg * .245, 1.04, .274), .0175, Mo.gummi, 10) for sg in (-1, 1)]; b.q((0, 1.058, .3), (.034, .012, .045), .008, Mo.schwarz, M=dx(.25)); b.bild((0, 1.0716, .2985), .024, .034, Mo.schirm, M=dx(-np.pi / 2 + .25)); b.q((0, .93, .333), (.018, .02, .01), .007, Mo.schwarz); b.q((0, .935, .344), (.012, .01, .002), .001, Mo.led, (.5, .5))
    if L < 2:
        for sg in (-1, 1): b.rohr(bogen([(sg * .13, 1.04, .3), (sg * .13, 1.028, .345), (sg * .21, 1.02, .332)], 3, .02), .0045, Mo.edel, 6)
        b.rohr(spline([(-.06, 1.04, .31), (-.04, .97, .36), (-.025, .8, .355), (-.02, .45, .39)], 4), .0035, Mo.schwarz, 5); b.stab((.07, .135, -.1), (.13, .012, -.13), .008, Mo.edel, 7); b.q((0, .17, -.5), (.02, .014, .004), .003, Mo.rot, (.5, .5), M=dx(-.5)); b.bild((0, .52, .3835 + .0105), .017, .05, Mo.tafel, M=dx(-.12))
def fahrrad(b): # Stadtrad: Rohrrahmen, Korb, Schutzbleche, Kette, Sattel
    L = b.L; H, V, T, K = np.array([0, .345, -.5]), np.array([0, .345, .57]), np.array([0, .285, -.055]), .345
    for c in (H, V): rad_(b, c[2], c[1], K, .017, 28)
    st0, st1 = np.array([0, .635, .395]), np.array([0, .85, .325]); si = np.array([0, .84, -.235]); r = .0155
    b.stab(T, si, r, Mo.lack, 12); b.stab(T, st0 + [0, .03, -.01], .0185, Mo.lack, 12); b.stab(si * [1, .93, .97] + [0, .025, 0], st1 - [0, .03, -.008], .0145, Mo.lack, 12); b.stab(st0, st1, .02, Mo.lack, 12); b.dr([(0, -.036), (.022, -.036), (.022, .036), (0, .036)], 12, Mo.lack, 'x', T)
    for sg in (-1, 1):
        b.rohr(np.array([T + [sg * .02, 0, 0], [sg * .05, .3, -.2], H + [sg * .06, 0, 0]]), .009, Mo.lack, 8); b.stab(si * [1, .92, 1] + [sg * .014, .01, 0], H + [sg * .058, .01, 0], .007, Mo.lack, 8)
        b.rohr(spline([st0 + [sg * .02, -.005, .004], st0 + [sg * .045, -.06, .02], [sg * .052, .44, .485], V + [sg * .052, 0, 0]], [4, 2, 1][L]), .0105, Mo.lack, 8, hoch=(1, 0, 0)); w = 1.1 if sg > 0 else 1.1 + np.pi; k = T + np.array([sg * .075, .165 * np.cos(w), .165 * np.sin(w)]); b.stab(T + [sg * .05, 0, 0], T + [sg * .068, .165 * np.cos(w), .165 * np.sin(w)], .0085, Mo.edel, 7); b.q(k + [sg * .05, 0, 0], (.045, .011, .032), .005, Mo.schwarz)
    b.q(st0 + [0, -.012, .003], (.045, .013, .016), .006, Mo.lack); torus(b, T + [-.045, 0, 0], .088, .004, Mo.edel, 'x', 26, 5, prof=recht(.009, .002)); torus(b, H + [-.045, 0, 0], .036, .004, Mo.edel, 'x', 16, 5, prof=recht(.006, .003))
    if L < 2:
        for i in range(5): w = i / 5 * 2 * np.pi; b.stab(T + [-.045, 0, 0], T + [-.045, .085 * np.cos(w), .085 * np.sin(w)], .006, Mo.edel, 4)
        for sg in (-1, 1): b.stab(T + [-.045, sg * .09, 0], H + [-.045, sg * .037, 0], .0042, Mo.schwarz, 4)
        for c, a0, a1 in ((H, -1.75, 1.1), (V, -1.3, .7)): w = np.linspace(a0, a1, [12, 6][L]); b.zug(np.stack([np.zeros(len(w)), c[1] + .368 * np.cos(w), c[2] - .368 * np.sin(w)], 1), [(-.001, -.026), (.001, -.026), (.007, -.012), (.007, .012), (.001, .026), (-.001, .026), (.004, .01), (.004, -.01)] if False else recht(.0015, .025), Mo.lack, hoch=(1, 0, 0)); [b.stab(c + [sg * .05, 0, 0], [sg * .025, c[1] + .366 * np.cos(q), c[2] - .366 * np.sin(q)], .002, Mo.edel, 4) for sg in (-1, 1) for q in ((a0 + .25,) if c is V else (a0 + .3, .2))]
    b.stab(si, si + [0, .1, -.03], .0125, Mo.edel, 10); S = []
    for z, bx, hy, y in ((-.375, .012, .008, .972), (-.35, .07, .02, .972), (-.3, .088, .026, .966), (-.24, .065, .024, .962), (-.17, .026, .02, .96), (-.115, .016, .014, .955), (-.105, .006, .006, .953)): p = rundweg([[-bx, -hy], [bx, -hy], [bx * .8, hy], [-bx * .8, hy]], min(bx, hy) * .8, [3, 1, 1][L]); S.append(np.column_stack([p[:, 0], p[:, 1] + y, np.full(len(p), z)]))
    b.loft(S, Mo.schwarz, w=60); b.stab(st1, st1 + [0, .13, -.042], .0125, Mo.edel, 10); l = st1 + np.array([0, .14, -.02]); P = [(-.29, l[1] + .02, l[2] - .16), (-.27, l[1] + .03, l[2] - .06), (-.13, l[1] + .02, l[2] + .02), (0, l[1], l[2] + .02), (.13, l[1] + .02, l[2] + .02), (.27, l[1] + .03, l[2] - .06), (.29, l[1] + .02, l[2] - .16)]; b.rohr(spline(P, [4, 2, 1][L]), .011, Mo.edel, 9)
    for sg in (-1, 1): b.stab((sg * .283, l[1] + .0265, l[2] - .1), (sg * .292, l[1] + .018, l[2] - .19), .0165, Mo.schwarz, 9)
    b.dr([(.012, -.03), (.03, -.02), (.034, .01), (.036, .02), (.03, .022), (0, .026)], 14, Mo.schwarz, 'z', (0, .74, .43)); b.dr([(.03, 0), (0, .006)], 12, Mo.led, 'z', (0, .74, .452), g=(.5, .5))
    # Gepäckträger und Korb
    if L < 2:
        for sg in (-1, 1): b.rohr(bogen([(sg * .035, .735, -.2), (sg * .06, .735, -.35), (sg * .06, .735, -.66), (0, .735, -.68)], 3, .03), .0048, Mo.edel, 6); b.stab((sg * .06, .735, -.6), H + [sg * .056, 0, -.0], .0045, Mo.edel, 6)
        for z in (-.38, -.48, -.58): b.stab((-.06, .735, z), (.06, .735, z), .004, Mo.edel, 5)
        b.dr([(.025, 0), (.024, .012), (0, .016)], 10, Mo.rot, 'z', (0, .69, -.695), M=dy(0), g=(.5, .5)) if False else b.q((0, .695, -.69), (.03, .02, .008), .005, Mo.reflex, (.1, .5)); b.stab(T + [.045, -.01, -.06], (.17, .012, -.16), .0085, Mo.edel, 7)
def buegel(b): # Anlehnbügel aus Edelstahl
    P = bogen([(0, 0, -.38), (0, .82, -.38), (0, .82, .38), (0, 0, .38)], 7 if b.L == 0 else 3, .1); b.rohr(P, .024, Mo.edel, 12, hoch=(1, 0, 0)); [b.saule([(.055, 0), (.055, .006), (.027, .01)], 14, Mo.edel, (0, 0, z)) for z in (-.38, .38)]; b.rohr(np.array([(0, .42, -.378), (0, .42, .378)]), .015, Mo.edel, 9)
def halt(b): # Wartehalle: Stützen, Dach mit Holzuntersicht, Glasrückwand, Leuchtkasten, Bank, Fahrplan, Haltestellenmast
    L = b.L; D = Mo.lack
    for x in (-2.1, 2.1):
        for z in (-.12, -1.5): b.q((x, 1.21, z), (.04, 1.19, .04 if z < -1 else .05), .008, D); b.q((x, .012, z), (.09, .012, .09), .003, D); [b.schraube((x + a * .065, .024, z + c * .065), (0, 1, 0), .009, 'mutter') for a in (-1, 1) for c in (-1, 1)]
        b.q((x, 2.37, -.78), (.035, .05, .8), .006, D)
    for z in (-.12, -1.5): b.q((0, 2.37, z), (2.1, .05, .035), .006, D)
    n = [7, 4, 2][L]; zz = np.linspace(.16, -1.66, n); yy = 2.475 + .055 * np.sin((zz + 1.66) / 1.82 * np.pi); P = np.stack([np.zeros(n), yy, zz], 1); b.zug(P, recht(2.28, .022, .012, 2) if L == 0 else recht(2.28, .022), D, hoch=(0, 1, 0)); b.q((0, 2.45, -1.67), (2.28, .04, .03), .008, D); b.q((0, 2.47, .17), (2.28, .036, .016), .006, D)
    for i in range([17, 9, 1][L]): s = 17 / [17, 9, 1][L]; b.latte((0, 2.435, .06 - (i + .5) * .0965 * s), (2.05, .009, .0445 * s), .002)
    b.q((0, 2.42, -.55), (1.6, .012, .028), .003, Mo.alu); b.q((0, 2.406, -.55), (1.57, .003, .02), 0, Mo.led, (.5, .5))
    for i in range(3): x = -1.38 + i * 1.38; b.q((x, 1.27, -1.5), (.665, .98, .005), .002, Mo.glas); [b.q((x + sg * .56, y, -1.5), (.03, .022, .014), .004, Mo.edel) for sg in (-1, 1) for y in ((.33, 2.2) if L < 2 else ())]; [b.q((x, y, -1.4925), (.655, .022, .0008), 0, Mo.weiss) for y in ((1.02, 1.5) if L < 2 else ())]
    b.q((-2.1, 1.27, -.95), (.005, .98, .46), .002, Mo.glas)
    for i in range(4): b.latte((0, .458, -1.27 + i * .083), (1.5, .017, .037), .005) # Bank
    for x in (-1.25, 0, 1.25): b.zug(bogen([(x, .43, -.99), (x, .425, -1.28), (x, .3, -1.47)], 4 if L == 0 else 2, .06), recht(.02, .008), D, hoch=(1, 0, 0)); [b.schraube((x, .475, -1.27 + i * .083), (0, 1, 0), .007) for i in range(4)]
    b.zug(bogen([(.42, .44, -1.0), (.42, .64, -1.0), (.42, .64, -1.28), (.42, .44, -1.28)], 4 if L == 0 else 1, .04), recht(.012, .004), D, hoch=(1, 0, 0))
    b.q((2.36, 1.27, -.78), (.075, 1.0, .66), .022, D); b.q((2.36, .14, -.78), (.05, .14, .4), .01, D) # Leuchtkasten
    for sg in (-1, 1): b.q((2.36 + sg * .072, 1.31, -.78), (.008, .885, .605), .006, Mo.schwarz); b.bild((2.36 + sg * .0815, 1.31, -.78), .56, .84, Mo.plakat if sg > 0 else Mo.plakat2, M=dy(sg * np.pi / 2)); b.bild((2.36 + sg * .0835, 1.31, -.78), .6, .88, Mo.glas, M=dy(sg * np.pi / 2))
    b.q((1.72, 1.5, -1.475), (.24, .34, .014), .006, Mo.alu); b.bild((1.72, 1.5, -1.4595), .215, .315, Mo.plan) # Fahrplan
    fuss2 = lambda x, z: (b.lage((x, 0, z)), fuss(b, .034, .014, D, br=2.0), b.saule([(.034, .01), (.034, 3.02), (.036, 3.03), (0, 3.045)], 14, D), b.lage()); fuss2(-2.7, .1)
    b.lage((-2.7, 0, .1)); b.platte(rundweg(np.array([[-.27, -.27], [.27, -.27], [.27, .27], [-.27, .27]]), .06, [5, 3, 1][L]), .024, Mo.lack2, (0, 2.74, .062)); [b.q((0, y, .01), (.045, .014, .046), .004, Mo.edel) for y in (2.58, 2.9)]
    b.q((0, 2.79, .0632), (.17, .1, .0014), .001, Mo.schwarz) # Bus als Bildzeichen
    for i in range(3 if L < 2 else 0): b.q((-.105 + i * .105, 2.815, .0652), (.043, .04, .0012), .001, Mo.lack2)
    if L < 2: b.q((0, 2.722, .0652), (.15, .006, .0012), .0005, Mo.lack2); [b.dr([(.034, 0), (.034, .002), (.014, .0021), (.014, .003), (0, .003)], 14, Mo.schwarz, 'z', (sg * .1, 2.685, .0625)) for sg in (-1, 1)]; b.q((0, 2.52, .0635), (.21, .035, .001), .0005, Mo.schwarz)
    b.q((0, 1.55, .045), (.15, .21, .012), .005, Mo.alu); b.bild((0, 1.55, .0582), .132, .19, Mo.plan); b.lage()
def strschild(b): # Straßennamen an einem Mast, zwei Tafeln über Kreuz
    b.saule([(.055, 0), (.055, .03), (.034, .04), (.034, 2.86), (.042, 2.87), (.042, 2.9), (0, 2.925)], 14, Mo.lack)
    for y, M, m in ((2.72, np.eye(3), Mo.schild), (2.39, dy(np.pi / 2), Mo.schild2)):
        P = rundweg([[-.62, -.155], [.62, -.155], [.62, .155], [-.62, .155]], .03, [4, 2, 1][b.L]); b.platte(P, .012, Mo.alu, M @ np.array([0, y, .042]), M, r=.002); b.tafel(M @ np.array([0, y, .0425]), .612, .147, .026, m, (.006, .025, .994, .975), M=M); b.tafel(M @ np.array([0, y, .0295]), .612, .147, .026, m, (.006, .025, .994, .975), M=M @ dy(np.pi)); [b.q(M @ np.array([0, y + h, .008]), (.042, .012, .04), .003, Mo.edel, M=M) for h in (-.09, .09)]
def wegweiser(b, w=1.7): # Wegweiser auf zwei Rohrpfosten mit Versteifungen
    h = w / 4; L = b.L
    for s in (-1, 1): b.lage((s * w * .72, 0, -.06)); b.saule([(.045, 0), (.045, h + 2.32), (.047, h + 2.325), (0, h + 2.34)], 12, Mo.zink); b.saule([(.12, -.05), (.12, .05), (.08, .07)], 12, Mo.beton); b.lage()
    P = rundweg([[-w, -h], [w, -h], [w, h], [-w, h]], .07, [5, 3, 1][L]); b.platte(P, .02, Mo.alu, (0, 2.27, .022), r=.003); b.tafel((0, 2.27, .0228), w - .012, h - .012, .06, Mo.schild, (.004, .014, .996, .986)); 
    if L < 2: [b.q((0, 2.27 + y, -.008), (w - .1, .018, .012), .003, Mo.alu) for y in (-.27, .27)]; [b.q((s * w * .72, 2.27 + y, -.045), (.055, .014, .05), .004, Mo.zink) for y in (-.27, .27) for s in (-1, 1)]
def plakat(b): # Plakatwand, beidseitig, beleuchtet
    L = b.L
    for x in (-.95, .95): b.q((x, .42, 0), (.05, .42, .035), .008, Mo.lack); b.q((x, .01, 0), (.13, .01, .13), .003, Mo.lack); [b.schraube((x + a * .095, .02, c * .095), (0, 1, 0), .01, 'mutter') for a in (-1, 1) for c in (-1, 1)]
    b.q((0, 1.55, 0), (1.42, .77, .095), .03, Mo.lack)
    for M, m in ((np.eye(3), Mo.plakat), (dy(np.pi), Mo.plakat2)): b.q(M @ np.array([0, 1.55, .096]), (1.345, .695, .006), .004, Mo.schwarz, M=M); b.bild(M @ np.array([0, 1.55, .1035]), 1.31, .66, m, M=M); b.bild(M @ np.array([0, 1.55, .1055]), 1.34, .69, Mo.glas, M=M)
    if L == 0: b.q((0, 2.34, 0), (.5, .02, .05), .008, Mo.lack); [b.schraube((s * 1.38, 1.55, .096), (0, 0, 1), .009, 'kopf', Mo.edel) for s in (-1, 1)]
def kopf_(b, x, y, z): # Signalgeber mit drei Kammern, Schuten, Kontrastblende
    L = b.L; b.lage((x, y, z)); P = rundweg([[-.27, -.6], [.27, -.6], [.27, .6], [-.27, .6]], .07, [5, 2, 1][L]); b.platte(P, .008, Mo.schwarz, (0, 0, -.12), r=.002)
    for i in range(3):
        c = .31 - i * .31; b.q((0, c, -.01), (.165, .153, .11), .018, Mo.schwarz); b.dr([(.142, .098), (.142, .118), (.126, .122), (.118, .112), (0, .108)], 20, Mo.schwarz, 'z', (0, c, 0)); w = np.linspace(-.25 * np.pi, 1.25 * np.pi, [13, 7, 4][L]); r = .129; A = np.stack([np.cos(w) * r, c + np.sin(w) * r, np.full(len(w), .118)], 1); tief = .085 + .085 * np.clip(np.sin(w) + .3, 0, 1); C = A + np.stack([0 * w, -.02 * tief / .17, tief], 1); m = len(w); T = np.vstack([[[j, j + 1, m + j + 1], [j, m + j + 1, m + j]] for j in range(m - 1)]).reshape(-1, 3)
        for fl in (0, 1): V = np.vstack([A, C]) if not fl else np.vstack([A, C]) * [.972, 1, 1] + [0, c * 0, 0]; q = glatt(V, T if not fl else T[:, ::-1], Mo.schwarz, 60); k = (q.N * (q.V - [0, c, .15]))[:, :2].sum(1).mean(); q = q if (k > 0) == (not fl) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (0, .5); b.dazu(q)
        if L == 0: [b.q((-.168, c + h, .06), (.008, .018, .018), .004, Mo.schwarz) for h in (-.1, .1)]; b.q((.168, c, .075), (.007, .012, .012), .003, Mo.zink)
    b.lage()
def ampel(b, wide):
    L = b.L; h = 5.9 if wide else 3.55; r = .085 if wide else .062; fuss(b, r, .02); b.saule([(r * 1.35, .018), (r * 1.35, .05), (r * 1.08, .08), (r, .95), (r * .84, h), (r * .9, h + .01), (0, h + .04)], 18, Mo.lack); klappe(b, r * 1.04, .55)
    kopf_(b, 0, 2.75, .2); [b.q((0, 2.75 + y, .06), (.022, .02, .05), .005, Mo.schwarz) for y in (-.42, .42)]
    b.q((0, 1.08, r + .035), (.045, .085, .035), .012, Mo.lack2); b.dr([(.028, 0), (.028, .01), (.02, .016), (0, .017)], 14, Mo.edel, 'z', (0, 1.06, r + .07)); b.dr([(.007, 0), (.006, .004), (0, .005)], 9, Mo.rot, 'z', (0, 1.135, r + .07), g=(.5, .5))
    if wide:
        b.rohr(bogen([(0, 5.35, 0), (.5, 5.72, 0), (5.45, 6.02, 0)], 8 if L < 2 else 3, .6), .05, Mo.lack, 14, hoch=(0, 0, 1)); b.stab((0, 5.88, 0), (2.4, 5.86, 0), .014, Mo.zink, 6); b.saule([(.1, 0), (.1, .12), (.085, .13)], 16, Mo.lack, (0, 5.28, 0))
        for x in (4.9, 2.2): kopf_(b, x, 5.7, .12); [b.q((x, 5.7 + y, .0), (.03, .02, .03), .005, Mo.zink) for y in (-.3, .22)]; b.stab((x, 5.35, -.02), (x, 6.0, -.02), .016, Mo.zink, 8)
def ampelA(b): ampel(b, False)
def ampelW(b): ampel(b, True)
# ---------------- Hafen und Promenade ------------------------------------------------------------------------------------------------------
def poller(b): b.saule([(.23, 0), (.23, .02), (.21, .035), (.165, .05), (.135, .1), (.122, .2), (.126, .3), (.15, .37), (.196, .42), (.212, .46), (.206, .51), (.17, .55), (.1, .572), (0, .578)], 26, Mo.guss, hart=.5); [b.schraube((np.sin(w) * .2, .024, np.cos(w) * .2), (0, 1, 0), .012, 'mutter') for w in np.arange(6) / 6 * 2 * np.pi]
def ring(b): # Rettungsring am Pfosten mit Dach und Leine
    L = b.L; b.q((0, .85, -.02), (.035, .85, .03), .006, Mo.lack2); b.q((0, .01, -.02), (.09, .01, .09), .003, Mo.lack2); b.q((0, 1.33, .008), (.28, .33, .008), .004, Mo.weiss); b.zug(np.array([(-.33, 1.7, .05), (0, 1.79, .05), (.33, 1.7, .05)]), recht(.13, .008), Mo.lack2, hoch=(0, 1, 0))
    for i in range(8): w = i * np.pi / 4; torus(b, (0, 1.33, .07), .31, .052, Mo.lack if i % 2 else Mo.weiss, 'z', 40, 12, w - np.pi / 8, w + np.pi / 8)
    if L < 2:
        for i in range(4): w = i * np.pi / 2 + np.pi / 4; b.rohr(spline([(np.cos(w + t) * (.36 + .035 * np.sin((t / 1.5708 + .5) * np.pi)), 1.33 + np.sin(w + t) * (.36 + .035 * np.sin((t / 1.5708 + .5) * np.pi)), .07) for t in np.linspace(-.7854, .7854, 5)], 3), .0055, Mo.seil, 5, hoch=(0, 0, 1))
        for i in range(5 if L == 0 else 0): torus(b, (.02 * (i % 2), .82, .035 + i * .012), .1 + .006 * (i % 3), .0055, Mo.seil, 'z', 22, 5)
        b.tafel((0, .52, .0115), .1, .07, .01, Mo.tafel, (0, 0, 1, 1))
# ---------------- Café ---------------------------------------------------------------------------------------------------------------------------
def tisch(b): # Bistrotisch: Steinplatte mit Metallreif, Gussfuß
    b.saule([(0, .727), (.385, .728), (.394, .732), (.4, .738), (.4, .748), (.394, .754), (.385, .7555), (0, .756)], 32, Mo.stein, hart=.5); torus(b, (0, .742, 0), .4005, .0075, Mo.edel, 'y', 34, 5, prof=recht(.0018, .0095)); b.saule([(.16, .7), (.16, .726)], 16, Mo.guss) if b.L < 2 else None; b.saule([(.05, .045), (.036, .075), (.026, .13), (.023, .4), (.03, .42), (.03, .45), (.023, .47), (.023, .64), (.05, .69), (.13, .705), (0, .706)], 14, Mo.guss)
    for i in range(4): M = dy(i * np.pi / 2 + .785); P = spline([(.02, .085), (.12, .075), (.24, .03), (.285, .012)], [4, 2, 1][b.L]); b.zug(np.stack([P[:, 0], P[:, 1], 0 * P[:, 0]], 1) @ M.T, recht(.017, .011, .004, 1) if b.L == 0 else recht(.017, .011), Mo.guss); b.saule([(.024, 0), (.026, .004), (.026, .014), (0, .016)], 10, Mo.schwarz, M @ np.array([.285, 0, 0]))
def stuhl(b): # Klappstuhl: Flachstahl mit Holzleisten, Sitz .455, Lehne bei z = -.2, Blick +z
    L = b.L; f = recht(.0095, .0045, .0015, 1) if L == 0 else recht(.0095, .0045)
    for x in (-.19, .19):
        b.zug(bogen([(x, .008, .21), (x, .43, -.13), (x, .6, -.205), (x, .865, -.255)], [5, 2, 1][L], .2), f, Mo.lack, hoch=(1, 0, 0)); b.zug(np.array([(x * .9, .008, -.235), (x * .9, .44, .16)]), f, Mo.lack, hoch=(1, 0, 0)); b.zug(np.array([(x * .95, .438, .2), (x * .95, .43, -.17)]), f, Mo.lack, hoch=(1, 0, 0)); [b.schraube((x + np.sign(x) * .006, y, z), (np.sign(x), 0, 0), .006) for y, z in ((.24, .0215), (.432, -.125))]
    for z, y in ((.17, .055), (-.19, .055)): b.stab((-.185, y, z), (.185, y, z), .006, Mo.lack, 7)
    for i in range(6): b.latte((0, .451 - .002 * abs(i - 2.5), .19 - i * .068), (.215, .0085, .029), .003, Mo.holzlack)
    for y, z in ((.7, -.2165), (.79, -.234)): b.latte((0, y, z), (.2, .032, .007), .003, Mo.holzlack, M=dx(-.19))
def sessel(b): # Geflechtsessel mit Rundlehne, Rattanrohr
    L = b.L; n = [16, 9, 5][L]; w = np.linspace(-.15, np.pi + .15, n); rad = lambda y, k=1.0: np.stack([np.cos(w) * .235 * k, np.full(n, y), .02 - np.sin(w) * .215 * k], 1); S = [rad(.44, .97), rad(.6, 1.0), rad(.74, 1.02), rad(.8, 1.03) + np.stack([0 * w, .065 * np.maximum(np.sin(w), 0) ** 2, 0 * w], 1)]
    m = n; T = np.vstack([[[r * m + j, r * m + j + 1, r * m + m + j + 1], [r * m + j, r * m + m + j + 1, r * m + m + j]] for r in range(3) for j in range(m - 1)]).reshape(-1, 3); V = np.vstack(S)
    for sg in (1, -1): q = glatt(V * [1 + .012 * sg, 1, 1 + .012 * sg], T, Mo.geflecht, 70); k = (q.N * (q.V - [0, .6, .02]))[:, [0, 2]].sum(1).mean(); q = q if (k > 0) == (sg > 0) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); u = np.arctan2(.02 - q.V[:, 2], q.V[:, 0]); q.G[:, 0] = np.clip(u / 3.6 + .06, 0, 1); q.G[:, 1] = (q.V[:, 1] - .4) / .6; b.dazu(q)
    b.rohr(S[-1] + [0, .008, 0], .0135, Mo.holzlack, 8); b.rohr(np.vstack([rad(.44)]), .0115, Mo.holzlack, 8)
    P = rundweg([[-.225, -.19], [.225, -.19], [.225, .2], [-.225, .2]], .09, [4, 2, 1][L]); k = len(P); b.loft([np.column_stack([P[:, 0], np.full(k, .425), P[:, 1]]), np.column_stack([P[:, 0], np.full(k, .452), P[:, 1]]), np.column_stack([P[:, 0] * .95, np.full(k, .462), P[:, 1] * .95])], Mo.geflecht, w=50, g=(.5, .5))
    for x in (-.2, .2):
        for z in (-.17, .18): b.stab((x, .44, z), (x * 1.08, .005, z * 1.08), .0125, Mo.holzlack, 8); L == 0 and [torus(b, (x * (1 + .08 * (1 - y / .44)), y, z * (1 + .08 * (1 - y / .44))), .0135, .003, Mo.weiss, 'y', 9, 4) for y in (.4, .1)]
        L < 2 and b.stab((x, .2, -.17), (x, .2, .18), .008, Mo.holzlack, 6)
    if L < 2: [b.stab((-.2, .22, z), (.2, .22, z), .008, Mo.holzlack, 6) for z in (-.17, .18)]
def tuch(b, R, y0, y1, n=8, vol=.16, m=Mo.stoff, durch=.05): # Schirmbespannung: n Bahnen, zwischen den Streben durchhängend, mit Volant
    L = b.L; ka, kr = [(4, 5), (2, 3), (1, 1)][L]
    for i in range(n):
        S = []
        for j in range(kr + 1):
            t = j / kr; r = .035 + (R - .035) * t; Z = []
            for a in range(ka + 1): u = a / ka; w = (i + u) / n * 2 * np.pi; h = 4 * u * (1 - u); rr = r * (1 - .055 * h * t); Z.append((np.sin(w) * rr, y1 + (y0 - y1) * (t ** 1.12) - durch * h * np.sin(t * np.pi * .8), np.cos(w) * rr))
            S.append(Z)
        if vol:
            for q in (.5, 1.0): S.append([(p[0] * (1 + .012 * q), p[1] - vol * q * (1 - .22 * abs(2 * (a / ka) - 1) ** 2 if L < 2 else 1), p[2] * (1 + .012 * q)) for a, p in enumerate(S[kr])])
        S = np.array(S); m1, k1 = S.shape[:2]; T = np.vstack([[[r * k1 + j, r * k1 + j + 1, r * k1 + k1 + j + 1], [r * k1 + j, r * k1 + k1 + j + 1, r * k1 + k1 + j]] for r in range(m1 - 1) for j in range(k1 - 1)]).reshape(-1, 3)
        for sg in (1, -1): q = glatt(S.reshape(-1, 3) - [0, .004 if sg < 0 else 0, 0], T, m, 50); a, c, d = (q.V[q.T[:, e]] for e in range(3)); k = np.cross(c - a, d - a)[:, 1].sum(); q = q if (k > 0) == (sg > 0) else Netz(q.V, -q.N, q.T[:, ::-1], q.m, q.G, q.b); q.G[:] = (i % 2, .5 if sg > 0 else 0); b.dazu(q)
def schirm(b): # Sonnenschirm mit Kurbel, Streben und Plattenfuß
    L = b.L; tuch(b, 1.52, 2.26, 2.68); b.saule([(.024, .03), (.024, 1.3), (.0205, 1.31), (.0205, 2.66), (.034, 2.68), (.034, 2.71), (.012, 2.735), (.02, 2.76), (0, 2.79)], 12, Mo.holzlack); b.q((0, .025, 0), (.27, .025, .27), .012, Mo.beton); b.saule([(.045, .05), (.032, .06), (.032, .34), (.028, .35)], 12, Mo.zink); b.saule([(.034, 1.86), (.04, 1.87), (.04, 1.94), (.034, 1.95)], 12, Mo.schwarz)
    if L < 2:
        for i in range(8): w = i / 8 * 2 * np.pi; c, s = np.sin(w), np.cos(w); b.zug(np.array([(c * .03, 2.655, s * .03), (c * .8, 2.455, s * .8), (c * 1.49, 2.245, s * 1.49)]), recht(.007, .009), Mo.holz, (Y, .3)); b.zug(np.array([(c * .035, 1.9, s * .035), (c * .8, 2.445, s * .8)]), recht(.006, .007), Mo.holz, (Y, .6))
        b.stab((.03, 1.25, 0), (.07, 1.25, 0), .007, Mo.edel, 7); b.stab((.07, 1.25, 0), (.07, 1.18, 0), .006, Mo.edel, 6); b.stab((.07, 1.18, 0), (.11, 1.18, 0), .009, Mo.schwarz, 7)
def strandschirm(b): # Strandschirm mit Strohdach-Rand? Nein: Tuch mit Fransen, Holzstock im Sand
    b.lage((0, 0, 0), dx(.07)); tuch(b, 1.28, 2.02, 2.42, 8, .11, durch=.045); b.saule([(.021, -.1), (.021, 2.42), (.014, 2.46), (.006, 2.54), (0, 2.55)], 10, Mo.holzlack)
    if b.L < 2:
        for i in range(8): w = i / 8 * 2 * np.pi; c, s = np.sin(w), np.cos(w); b.rohr(np.array([(c * .02, 2.4, s * .02), (c * .7, 2.225, s * .7), (c * 1.26, 2.012, s * 1.26)]), .0035, Mo.edel, 5); b.stab((c * .025, 1.75, s * .025), (c * .7, 2.22, s * .7), .003, Mo.edel, 4)
    b.lage()
def liege(b): # Sonnenliege mit Stoffbahn, Lehne geklappt; Kopf bei -z
    L = b.L; f = recht(.016, .028, .006, 2) if L == 0 else recht(.016, .028)
    for x in (-.3, .3): b.zug(np.array([(x, .3, -.42), (x, .3, .95)]), f, Mo.holz, (Z, .3)); b.zug(np.array([(x * .93, .31, -.12), (x * .93, .68, -.72)]), f, Mo.holz, (Z, .7)); [b.zug(np.array([(x, .3, z), (x, .0, z + .02)]), recht(.018, .026), Mo.holz, (Y, .4)) for z in (-.3, .8)]; b.stab((x * .93, .5, -.43), (x * .93, .3, -.36), .008, Mo.edel, 6)
    for z, y in ((.94, .3), (-.41, .3)): b.latte((0, y, z), (.3, .024, .016), .004)
    b.latte((0, .67, -.71), (.28, .018, .02), .004)
    for (z0, y0, z1, y1, n) in ((-.12, .33, .93, .322, 10), (-.13, .335, -.7, .69, 6)):
        for i in range(n if L < 2 else 1): k = n if L < 2 else 1; t = (i + .5) / k; dz_ = (z1 - z0) / k * .44; b.latte((0, y0 + (y1 - y0) * t + .006, z0 + (z1 - z0) * t), (.28, .007, abs(dz_) if abs(y1 - y0) < .05 else np.hypot(z1 - z0, y1 - y0) / k * .44), .003, M=np.eye(3) if abs(y1 - y0) < .05 else dx(.56))
    S = []; k = [4, 2, 1][L]
    for z, y in ((.9, .345), (.88, .385), (-.08, .39), (-.14, .4), (-.62, .7), (-.68, .7), (-.7, .675)): p = rundweg([[-.265, -.026], [.265, -.026], [.265, .026], [-.265, .026]], .022, k); S.append(np.column_stack([p[:, 0], p[:, 1] + y, np.full(len(p), z)]))
    b.loft(S, Mo.stoff, w=50, g=(0, .5))
def handtuch(b):
    S = []; n = [9, 4, 1][b.L]; x = np.linspace(-.42, .42, n + 1)
    for i, z in enumerate(np.linspace(-.88, .88, 2 * n + 1)): S.append(np.column_stack([x + .008 * np.sin(z * 9), .018 + (.006 * np.sin(x * 14 + z * 5) + .008 * np.sin(z * 11 + x * 4) if n > 1 else 0 * x), np.full(n + 1, z)]))
    S = np.array(S); m1, k1 = S.shape[:2]
    T = np.vstack([[[r * k1 + j, r * k1 + j + 1, r * k1 + k1 + j + 1], [r * k1 + j, r * k1 + k1 + j + 1, r * k1 + k1 + j]] for r in range(m1 - 1) for j in range(k1 - 1)]).reshape(-1, 3); q = richtig2(glatt(S.reshape(-1, 3), T, Mo.stoff, 60)); r = np.minimum((np.abs(q.V[:, 2]) // .125).astype(int), 7); f = q.V[q.T].mean(1); q.G[:, 0] = np.repeat(((np.floor((f[:, 2] + .88) / .22)).astype(int) % 2), 3)[np.argsort(q.T.ravel())]; q.G[:, 1] = .5; b.dazu(q)
def brett(b): # Surfbrett, hochkant im Sand
    n = [16, 9, 5][b.L]; S = []
    for t in np.linspace(0, 1, n): w = .26 * np.sin(np.pi * min(t * 1.03 + .0, 1) ** .82) ** .62 + .004; d = .032 * np.sin(np.pi * np.clip(t, .02, .98)) ** .4 + .003; k = [12, 8, 6][b.L]; a = np.arange(k) / k * 2 * np.pi; z = .1 * (2 * t - 1) ** 2 * (1 if t > .5 else .4); S.append(np.stack([np.cos(a) * w, np.full(k, t * 1.95 - .12), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .7 * d + z], 1))
    b.loft(S, Mo.lack, w=60); b.q((0, .9, .035), (.004, .82, .0015), .0005, Mo.holz, (Y, .5)) if b.L == 0 else None
    for x in (-.09, 0, .09): b.platte(np.array([[-.05, 0], [.05, 0], [.075, .085], [.03, .06]]) if False else np.array([[0, 0], [.09, .01], [.11, .1], [.05, .07]]), .008, Mo.schwarz, (x, .05 + (.1 if x == 0 else 0) * -1 + .1, -.02), M=dy(np.pi / 2), r=0) if b.L < 2 else None
