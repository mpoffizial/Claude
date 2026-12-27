# Läden hinter den Schaufenstern: 9 m breit, 3,05 m hoch, 6,5 m tief. Alle Waren sind frei erfunden und ohne Marken.
import math
from szene import Buehne, flaeche
M = (9.0, 3.05, 6.5); PI = math.pi
def kleid(b, x, y, z, a, farbe, art='hemd', gr=1.0): # Kleidungsstück, z = Schulterhöhe
    m = b.stoff(farbe, .92, schein=.3); L = dict(hemd=.66, kleid=1.02, mantel=.98, hose=.98)[art] * gr
    if art == 'hose':
        for s in (-1, 1): b.schlauch([(s * .085 * gr, 0, -t * L, (.095 - .025 * t) * gr, (.055 - .012 * t) * gr) for t in (0, .1, .25, .5, .75, 1)], m, 16, 5, .10, a, (x, y, z))
        return
    P = [(0, .055, .03), (.03, .17, .05), (.07, .205, .065), (.22, .20, .075), (.5, .185 if art == 'kleid' else .20, .07), (.75, .24 if art == 'kleid' else .205, .085), (1, .30 if art == 'kleid' else .21, .095)]; b.schlauch([(0, 0, -t * L, r * gr, q * gr) for t, r, q in P], m, 28, 9 if art == 'kleid' else 7, .16 if art == 'kleid' else .07, a, (x, y, z)); c, q = math.cos(a), math.sin(a)
    for s in (-1, 1):
        l = .24 if art == 'hemd' and b.r.random() < .6 else .52; K = [(s * (.17 + .20 * t * (l / .52 + .2)) * gr, 0, (-.045 - l * t) * gr, (.075 - .02 * t) * gr, (.06 - .015 * t) * gr) for t in (0, .3, .6, 1)]; b.schlauch(K, m, 14, 4, .06, a, (x, y, z))
    b.stab((x - .16 * c, y - .16 * q, z + .005), (x + .16 * c, y + .16 * q, z + .005), .007, b.stoff((.35, .22, .12), .5)); b.stab((x, y, z), (x, y, z + .09), .003, b.stoff((.6, .6, .6), .3, 1))
def stange(b, x, y, l, a=0, h=1.42, n=None, farben=None, stehend=True): # Kleiderstange mit Ware von der Seite
    c, q = math.cos(a), math.sin(a); m = b.stoff((.03, .03, .032), .35, .7); P = lambda u: (x + u * c, y + u * q); b.stab((*P(-l / 2), h), (*P(l / 2), h), .013, m)
    if stehend: [b.stab((*P(u), 0), (*P(u), h), .013, m) for u in (-l / 2, l / 2)]; [b.kasten(*P(u), 0, .04, .5, .02, m, .003, a) for u in (-l / 2, l / 2)]
    u = -l / 2 + .08; F = farben or [b.bunt(.55, .06, .55) for _ in range(5)] + [(.60, .57, .50), (.03, .03, .035)]
    while u < l / 2 - .06: f = b.r.choice(F); kleid(b, *P(u), h - .08, a + PI / 2 + b.r.uniform(-.12, .12), f, b.r.choice(['hemd', 'hemd', 'mantel', 'kleid']), .95); u += b.r.uniform(.055, .10)
def bueste(b, x, y, a, f, art='kleid', f2=None): # Schneiderbüste mit Ware
    m = b.stoff((.62, .55, .44), .85); h = b.stoff((.10, .06, .04), .4); b.schlauch([(0, 0, 1.52, .045, .05), (0, 0, 1.46, .055, .055), (0, 0, 1.43, .13, .075), (0, 0, 1.38, .185, .09), (0, 0, 1.2, .165, .11), (0, 0, 1.05, .125, .09), (0, 0, .88, .165, .11), (0, 0, .80, .15, .10)], m, 24, ort=(x, y, 0), dreh=a); b.stab((x, y, .03), (x, y, .82), .017, h); b.zyl(x, y, 0, .17, .03, h); b.kugel(x, y, 1.54, .03, h)
    fm = b.stoff(f, .9, schein=.35); L = [(0, .135, .08), (.03, .20, .11), (.15, .185, .125), (.38, .15, .11)] + ([(.55, .20, .14), (.85, .29, .21), (1.05, .34, .25)] if art == 'kleid' else [(.55, .185, .125), (.70, .195, .13)]); b.schlauch([(0, 0, 1.44 - t, r, q) for t, r, q in L], fm, 36, 10, .13 if art == 'kleid' else .04, a, (x, y, 0))
    if art != 'kleid' and f2: b.schlauch([(0, 0, .80 - t, .19 + t * .16, .13 + t * .10) for t in (0, .15, .35, .55)], b.stoff(f2, .9), 36, 11, .14, a, (x, y, 0))
def stapel(b, x, y, z, n, F, w=.28, d=.30, h=.032, a=0): # gefaltete Ware
    for i in range(n): b.kasten(x + b.r.uniform(-.008, .008), y, z + i * h, w, d, h * .96, b.stoff(b.r.choice(F), .92, schein=.3), .012, a + b.r.uniform(-.04, .04))
def ware(b, x0, x1, y, z, hh, F, tief=.28, w=(.06, .16), h=(.5, .92), voll=.95, reihen=1, front=None): # Packungen im Regal
    x = x0
    while x < x1 - w[0]:
        bw = b.r.uniform(*w); bh = hh * b.r.uniform(*h); f = b.r.choice(F); n = b.r.randint(1, 3); m = b.stoff(f, .5); q = b.stoff(b.r.choice(F), .5); weiss = b.stoff((.78, .77, .73), .55)
        for _ in range(n):
            if x + bw > x1: break
            if b.r.random() < voll:
                b.klein(x + bw / 2, y - .14 + tief / 2, z, bw * .93, tief, bh, m); k = b.r.random()
                if k < .6: b.klein(x + bw / 2, y - .1415, z + bh * .18, bw * .93, .002, bh * .26, weiss if k < .35 else q)
                if k > .3: b.klein(x + bw / 2, y - .1415, z + bh * .60, bw * .55, .002, bh * .16, weiss if k > .6 else q)
            x += bw
        x += .012
def tresen(b, x, y, w, d=.62, h=1.02, a=0, front=None, platte=None, glas=False): # Verkaufstisch, Front zeigt zum Fenster
    f, p = front or flaeche('wall.oak', 1.4, rau=.45), platte or b.stoff((.70, .68, .63), .3); b.kasten(x, y, 0, w - .06, d - .08, .08, b.stoff((.03, .03, .03), .6), 0, a); b.kasten(x, y, .08, w, d, h - .12, f, .006, a); b.kasten(x, y, h - .04, w + .06, d + .06, .04, p, .008, a)
def kasse(b, x, y, z, a=0): m = b.stoff((.04, .04, .045), .4); c, q = math.cos(a), math.sin(a); b.kasten(x, y, z, .36, .36, .09, m, .008, a); b.stab((x, y, z + .09), (x, y, z + .2), .02, m); b.kasten(x - .02 * q, y + .02 * c, z + .18, .32, .03, .24, m, .006, a, rx=.2)
def vitrine(b, x, y, w, d=.7, h=1.25, a=0, unten=None): # Glastheke: Unterbau, zwei Böden, Glas
    u = unten or b.stoff((.70, .69, .66), .4); st = b.stoff((.6, .6, .6), .25, 1); gl = b.stoff((.95, 1, .98), .02, durch=1); b.kasten(x, y, 0, w, d, .45, u, .006, a); b.kasten(x, y, .45, w, d, .025, st, .003, a); b.kasten(x, y + .06, .80, w - .04, d - .22, .012, gl, 0, a); b.kasten(x, y - d / 2 + .012, .475, w, .010, h - .50, gl, 0, a); b.kasten(x, y, h - .03, w, d, .012, gl, 0, a); [b.kasten(x + s * (w / 2 - .006), y, .475, .010, d, h - .5, gl, 0, a) for s in (-1, 1)]; b.kasten(x, y - d / 2 + .05, h - .055, w - .04, .03, .02, b.stoff((1, .88, .68), .5, leucht=9), 0, a); b.flaechen = getattr(b, 'flaechen', 0); b.punkt(x - w / 4, y - .1, h - .10, 7, (1, .85, .65), .05); b.punkt(x + w / 4, y - .1, h - .10, 7, (1, .85, .65), .05)
def tafel(b, x, z, w, h, seite=0, zeilen=7, grund=(.02, .022, .02), schrift=(.75, .73, .66), leucht=0): # Angebotstafel mit unlesbaren Zeilen
    y = b.T - .02; m = b.stoff((.20, .12, .06), .5); b.kasten(x, y, z, w, .03, h, m, .004); b.klein(x, y - .017, z + .03, w - .06, .004, h - .06, b.stoff(grund, .8, leucht=leucht)); s = b.stoff(schrift, .8, leucht=leucht * 1.5); dz = (h - .14) / zeilen
    for i in range(zeilen):
        zz = z + h - .10 - i * dz; k = 1.6 if i == 0 else 1; u = x - w / 2 + .09
        while u < x + w * .22: l = b.r.uniform(.03, .10) * k; b.klein(u + l / 2, y - .020, zz - .02 * k, l, .002, .028 * k * min(1, dz / .06), s); u += l + .025
        if i: b.klein(x + w / 2 - .13, y - .020, zz - .02, .09, .002, .026, s)
def brot(b, x, y, z, art): # Gebäck
    f = b.r.choice([(.42, .20, .07), (.50, .26, .10), (.34, .15, .05), (.58, .34, .14)]); m = b.stoff(f, .75)
    if art == 'laib': b.kugel(x, y, z + .055, .11, m, (1.25, .85, .62), b.r.uniform(-.3, .3)); [b.klein(x - .06 + i * .06, y - .03, z + .118, .012, .10, .006, b.stoff((.75, .58, .36), .9), .5) for i in range(3)]
    elif art == 'stange': b.kugel(x, y, z + .035, .035, m, (1, 7.5, 1), b.r.uniform(-.1, .1))
    elif art == 'horn': [b.kugel(x + .055 * math.sin(t), y + .055 * math.cos(t), z + .03, .034 - .008 * abs(t), m, (1, 1, .9)) for t in (-1.3, -.7, 0, .7, 1.3)]
    else: b.kugel(x, y, z + .032, .045, m, (1, 1, .72))
def torte(b, x, y, z, f, r=.12, h=.09): b.zyl(x, y, z, r * 1.25, .012, b.stoff((.75, .75, .73), .3)); b.dreh([(0, 0), (r, 0), (r, h * .9), (r * .93, h), (0, h)], x, y, z + .012, b.stoff(f, .5)); g = b.stoff(b.r.choice([(.6, .04, .05), (.78, .76, .7), (.10, .04, .02)]), .4); [b.kugel(x + r * .78 * math.cos(i * .7854), y + r * .78 * math.sin(i * .7854), z + h + .018, .016, g) for i in range(8)]
def mode(): # Kleidung
    b = Buehne(*M, 5); b.huelle(b.stoff((.72, .70, .66), .9), flaeche('floor.oak', 1.8, hell=.95), seite=flaeche('wall.brick-white', 1.6)); h = flaeche('wall.oak', 1.4, rau=.45); F = [(.60, .57, .50), (.05, .07, .12), (.38, .10, .07), (.28, .30, .22), (.72, .70, .66), (.03, .03, .035), (.42, .27, .14)]
    stange(b, -3.1, 6.05, 1.9, 0, 1.75, farben=F, stehend=False); stange(b, 3.1, 6.05, 1.9, 0, 1.75, farben=F, stehend=False); [b.kasten(x, 6.30, 2.02, 2.0, .36, .035, h, .004) for x in (-3.1, 3.1)]
    for x in (-3.1, 3.1): [stapel(b, x - .8 + i * .4, 6.28, 2.055, b.r.randint(3, 6), F) for i in range(5)]
    [b.kasten(0, 6.32, .35 + i * .42, 2.5, .34, .03, h, .004) for i in range(5)]; [b.kasten(x, 6.32, 0, .03, .34, 2.1, h, .004) for x in (-1.26, 0, 1.26)]; [stapel(b, -1.05 + j * .42 + (.01 if j < 3 else .03), 6.30, .38 + i * .42, b.r.randint(4, 9), F) for i in range(4) for j in range(6)]
    b.kasten(-.1, 3.7, .74, 1.7, .95, .04, h, .006); [b.kasten(-.1 + x, 3.7 + y, 0, .05, .05, .74, h, .004) for x in (-.78, .78) for y in (-.4, .4)]; [stapel(b, -.72 + i * .41, 3.52 + j * .38, .78, b.r.randint(3, 7), F) for i in range(4) for j in range(2)]
    stange(b, -2.5, 3.9, 1.5, 1.25, farben=F); stange(b, 2.2, 4.0, 1.5, -1.2, farben=F); bueste(b, -3.4, 1.5, .2, (.38, .10, .07)); bueste(b, -2.65, 1.25, .1, (.05, .07, .12), 'hemd', (.55, .50, .42)); bueste(b, 2.6, 1.3, -.15, (.72, .69, .60)); bueste(b, 3.45, 1.55, -.3, (.24, .29, .22), 'hemd', (.05, .05, .06)); b.kasten(-3.0, 1.4, 0, 1.9, 1.1, .0, h, 0) if 0 else None; tresen(b, 3.7, 5.0, 1.2, .6, 1.0, PI / 2); kasse(b, 3.7, 4.9, 1.0, PI / 2); b.kasten(-4.46, 3.0, .15, .03, .75, 1.85, b.stoff((.75, .76, .77), .02, 1), .003); b.kasten(-4.475, 3.0, .11, .03, .83, 1.93, h, .004); b.moebel('ottoman.round', -3.6, 3.0, 90, 0, .8); b.moebel('plant.floor-tall', .9, 1.2, 0, 0, .9)
    for y in (2.6, 4.6): b.strahlerschiene(y, [-3.2, -1.6, 0, 1.6, 3.2], 3.02, 70, (lambda x: (x * 1.02, 1.3, .9)) if y < 3 else (lambda x: (x, 6.2, 1.2)))
    b.strahlerschiene(.40, [-3.5, -2.6, 2.6, 3.5], 3.02, 95, lambda x: (x, 1.7, .9), (1, .88, .72)); b.punkt(0, 3.6, 2.8, 60, (1, .88, .74), .3); b.himmel(); return b
def cafe(): # Café mit Theke, Tischen
    b = Buehne(*M, 9); b.huelle(b.stoff((.17, .25, .23), .85), flaeche('floor.oak-herringbone', 1.8), (.70, .68, .62), b.stoff((.70, .65, .55), .9)); h = flaeche('floor.walnut', 1.4, rau=.4); mess = b.stoff((.70, .50, .25), .25, 1); b.kasten(0, 6.47, 0, 9, .03, 1.15, flaeche('wall.oak', 1.6), .004)
    vitrine(b, -2.05, 4.75, 1.8, unten=h); tresen(b, .15, 4.75, 2.55, .66, 1.08, 0, h, flaeche('wall.stone', 1.3, rau=.3)); [torte(b, -2.65 + i * .40, 4.72, .475, c) for i, c in enumerate(((.55, .30, .14), (.75, .72, .66), (.20, .08, .04), (.70, .38, .38)))]; [brot(b, -2.75 + i * .125, 4.85 - (i % 2) * .16, .812, 'horn' if i < 6 else 'broetchen') for i in range(12)]
    st = b.stoff((.62, .62, .62), .22, 1); b.kasten(.45, 4.80, 1.08, .78, .50, .38, st, .03); b.kasten(.45, 4.80, 1.46, .74, .46, .03, b.stoff((.03, .03, .03), .4), .004); [b.stab((.22 + i * .23, 4.55, 1.22), (.22 + i * .23, 4.40, 1.20), .018, b.stoff((.05, .03, .02), .4)) for i in range(3)]; [b.becher(.18 + (i % 6) * .10, 4.72 + (i // 6) * .11, 1.49, .07, .036) for i in range(12)]; kasse(b, 1.15, 4.8, 1.08); [b.dreh([(0, 0), (.055, 0), (.055, .16), (.05, .18), (0, .18)], -.75 + i * .15, 4.7, 1.08, b.stoff(c, .3, lack=1)) for i, c in enumerate(((.10, .05, .02), (.42, .24, .10), (.55, .42, .25)))]
    for z in (1.55, 2.02): b.kasten(-.2, 6.32, z, 4.4, .24, .035, h, .004)
    [b.becher(-2.2 + i * .115, 6.30, 1.585, .09, .042, b.r.choice([(.78, .77, .73), (.17, .32, .33), (.70, .50, .25)])) for i in range(17)]; [b.flasche(.0 + i * .105, 6.32, 1.585, b.r.uniform(.24, .32), b.r.choice([(.03, .08, .03), (.35, .16, .03), (.55, .50, .42), (.18, .03, .03)])) for i in range(19)]; [b.dreh([(0, 0), (.07, 0), (.07, .17), (.055, .20), (0, .20)], -2.1 + i * .17, 6.32, 2.055, b.stoff(b.r.choice([(.10, .05, .02), (.42, .24, .10), (.66, .63, .56), (.10, .20, .18)]), .4)) for i in range(12)]; b.moebel('plant.table', .3, 6.3, 0, 2.05, 1.3); b.moebel('plant.table', 1.7, 6.3, 60, 2.05, 1.3); tafel(b, 3.2, 1.35, 1.5, 1.1)
    for x, y, a in ((-3.3, 2.5, 20), (-1.1, 1.75, -30), (1.2, 2.2, 60), (3.3, 1.8, 10), (3.4, 3.7, -40)):
        b.moebel('table.cafe-round', x, y); [b.moebel('chair.shell-stacking' if i % 2 else 'chair.dining', x + .72 * math.cos(math.radians(a + i * 180)), y + .72 * math.sin(math.radians(a + i * 180)), a + i * 180 - 90, 0, .92) for i in range(2)]; b.becher(x + .12, y - .08, .75); b.teller(x - .13, y + .05, .75, .09); (b.moebel('decor.vase-ceramic', x, y + .16, 0, .75, .42) if x > 0 else None)
    for x in (-3.3, -1.1, 1.2, 3.3): b.haengelampe('light.pendant-modern', x, 2.3, 1.95, 1.0, 42, (1, .74, .48))
    for x in (-1.9, 0, 1.6): b.haengelampe('light.pendant-industrial', x, 4.7, 2.02, .75, 34, (1, .76, .5))
    b.moebel('plant.floor-tall', -4.0, 4.4, 30, 0, 1.15); b.moebel('plant.floor-02', 4.0, 5.9); b.punkt(0, 6.0, 2.75, 26, (1, .78, .55), .3); b.himmel(); return b
def baeck(): # Bäckerei
    b = Buehne(*M, 13); b.huelle(b.stoff((.70, .62, .48), .9), flaeche('floor.tile', 1.6), (.72, .70, .65), flaeche('wall.brick-white', 1.5)); h = flaeche('wall.oak', 1.3, rau=.5); [vitrine(b, x, 4.2, 2.1, .75, 1.28, 0, h) for x in (-2.75, -.6)]; tresen(b, 1.75, 4.2, 2.4, .7, 1.05, 0, h, flaeche('wall.stone', 1.3, rau=.3)); kasse(b, 2.4, 4.25, 1.05)
    for x0 in (-3.65, -1.5):
        [torte(b, x0 + .2 + i * .33, 4.15, .475, b.r.choice([(.55, .30, .14), (.75, .72, .66), (.20, .08, .04), (.70, .38, .38), (.72, .55, .20)]), .115) for i in range(6)]; [brot(b, x0 + .1 + (i % 14) * .135, 4.10 + (i // 14) * .15, .812, ('horn', 'broetchen')[(i % 14) > 6]) for i in range(28)]
    for z in (.95, 1.35, 1.75, 2.15):
        b.kasten(-.6, 6.24, z, 6.4, .42, .03, h, .004); b.kasten(-.6, 6.04, z + .03, 6.4, .015, .05, h, .003); x = -3.65
        while x < 2.4:
            a = b.r.choice(['laib', 'laib', 'stange', 'broetchen']); n = {'laib': 3, 'stange': 7, 'broetchen': 5}[a]; d = {'laib': .27, 'stange': .085, 'broetchen': .105}[a]
            for i in range(n):
                if x > 2.4: break
                brot(b, x + d / 2, 6.24, z + .03, a); (brot(b, x + d / 2, 6.34, z + .03, a) if a == 'broetchen' else None); x += d
            x += .10
    [b.kasten(x, 6.24, .05, .03, .42, 2.45, h, .003) for x in (-3.8, -1.67, .47, 2.6)]; b.kasten(-.6, 6.24, .05, 6.4, .42, .9, h, .005); tafel(b, 3.6, 1.4, 1.3, 1.2)
    ko = b.stoff((.42, .27, .13), .8)
    for x in (.95, 1.5): b.dreh([(0, 0), (.17, 0), (.21, .15), (.20, .15), (.16, .02), (0, .02)], x, 4.1, 1.05, ko); [brot(b, x + b.r.uniform(-.09, .09), 4.1 + b.r.uniform(-.09, .09), 1.10 + b.r.uniform(0, .05), 'broetchen') for _ in range(9)]
    for x, y in ((-3.5, 1.7), (3.4, 2.0)): b.moebel('table.cafe-round', x, y); [b.moebel('stool.bar-metal', x + s * .62, y + .1, s * 90 + 90, 0, .72) for s in (-1, 1)]; b.becher(x + .1, y, .75)
    b.dreh([(0, 0), (.22, 0), (.27, .5), (.25, .5), (.2, .03), (0, .03)], -1.5, 1.4, 0, ko); [b.kugel(-1.5 + b.r.uniform(-.12, .12), 1.4 + b.r.uniform(-.12, .12), .50, .032, b.stoff((.50, .27, .11), .75), (1, 1, 10), 0) for _ in range(12)]; b.moebel('plant.floor-02', 1.1, 1.3)
    for x in (-3.2, -1.6, 0, 1.6, 3.2): b.haengelampe('light.pendant-industrial', x, 3.9, 2.02, .72, 40, (1, .78, .52))
    [b.strahler(x, 5.0, 3.0, 85, (x, 6.3, 1.5), (1, .80, .56)) for x in (-3, -1.6, -.2, 1.2, 2.6)]; b.punkt(0, 2.2, 2.7, 55, (1, .84, .64), .3); b.himmel(); return b
def bar(): # Restaurant und Bar
    b = Buehne(*M, 19); b.huelle(b.stoff((.20, .09, .06), .8), flaeche('floor.walnut', 1.7, hell=.9), (.30, .27, .23), flaeche('wall.brick-red', 1.6, hell=.8), False); h = flaeche('wall.walnut', 1.4, rau=.35); b.kasten(0, 6.46, 0, 9, .04, 1.1, h, .004); b.kasten(-1.2, 5.0, 0, 5.2, .55, 1.06, h, .008); b.kasten(-1.2, 4.98, 1.06, 5.4, .70, .05, b.stoff((.06, .035, .02), .18, lack=1), .012); b.stab((-3.8, 4.68, .22), (1.4, 4.68, .22), .02, b.stoff((.70, .50, .25), .2, 1))
    [b.moebel('stool.bar-metal', -3.3 + i * .85, 4.35, b.r.uniform(-20, 20) + 180, 0, .82) for i in range(6)]; b.kasten(-1.2, 6.40, 1.15, 5.0, .02, 1.5, b.stoff((.42, .43, .44), .06, 1), 0); [b.kasten(-1.2, 6.27, z, 5.0, .22, .03, h, .003) for z in (1.15, 1.62, 2.09)]; [b.kasten(x, 6.27, 1.15, .04, .24, 1.5, h, .003) for x in (-3.72, -2.05, -.37, 1.32)]
    for z in (1.18, 1.65, 2.12):
        x = -3.62
        while x < 1.25:
            if min(abs(x - q) for q in (-3.72, -2.05, -.37, 1.32)) > .07: b.flasche(x, 6.25 + b.r.uniform(-.03, .03), z, b.r.uniform(.24, .36), b.r.choice([(.02, .07, .02), (.38, .16, .03), (.58, .54, .46), (.16, .02, .02), (.05, .10, .20), (.60, .40, .10)]), b.r.uniform(.03, .042))
            x += b.r.uniform(.085, .12)
    [b.punkt(x, 6.12, 2.55, 11, (1, .62, .30), .05) for x in (-2.9, -1.2, .5)]; b.kasten(-1.2, 6.15, 2.60, 5.0, .02, .02, b.stoff((1, .62, .30), .5, leucht=6), 0); [b.stab((-.2 + i * .14, 4.95, 1.11), (-.2 + i * .14, 4.95, 1.42), .012, b.stoff((.70, .50, .25), .2, 1)) for i in range(3)]
    for x, y in ((-3.2, 1.9), (-1.0, 2.5), (1.3, 1.7), (3.3, 2.6), (3.2, 4.6)):
        b.tisch(x, y, .85, .85, .75, h); [b.moebel('chair.dining', x + s * .68, y, s * -90, 0, .95) for s in (-1, 1)]; [b.teller(x + s * .24, y, .75, .12) for s in (-1, 1)]; [b.dreh([(0, 0), (.032, 0), (.004, .01), (.004, .09), (.035, .13), (.03, .20), (.028, .20), (.032, .13), (0, .095)], x + s * .22, y + .22, .75, b.stoff((.9, .95, .95), .03, durch=1), 18) for s in (-1, 1)]; b.zyl(x, y, .75, .03, .07, b.stoff((1, .55, .18), .5, leucht=7)); b.punkt(x, y, .90, 2.6, (1, .55, .22), .03); b.haengelampe('light.pendant-industrial', x, y, 1.75, .7, 20, (1, .62, .34))
    [b.bild(x, 1.45, w, hh, 0, (.25, .16, .06)) for x, w, hh in ((2.3, .5, .65), (3.0, .7, .5), (3.8, .5, .65))]; b.moebel('plant.floor-tall', 4.0, 1.0, 0, 0, 1.1); b.moebel('plant.floor-tall', -4.0, 3.4, 50, 0, 1.1); b.punkt(0, 3.4, 2.7, 24, (1, .66, .40), .4); b.himmel(); return b
def imbiss(): # Imbiss mit Leuchttafeln
    b = Buehne(*M, 27); b.huelle(b.stoff((.70, .68, .62), .6), flaeche('floor.tile', 1.3, hell=.8), (.72, .71, .68), b.stoff((.55, .10, .06), .5))
    for i in range(60):
        for j in range(8): b.klein(-4.42 + i * .15, 6.485, .05 + j * .15, .143, .012, .143, b.stoff((.74, .73, .70) if (i + j) % 2 else (.52, .07, .04), .2))
    st = b.stoff((.60, .60, .61), .25, 1); tresen(b, -.4, 4.4, 6.6, .75, 1.05, 0, b.stoff((.50, .07, .04), .35), st); b.kasten(-.4, 4.01, .12, 6.5, .01, .10, st, 0); [b.kasten(-3.3 + i * 1.9, 6.40, 2.02, 1.8, .10, .78, b.stoff((.03, .03, .03), .5), .01) for i in range(4)]
    for i in range(4):
        x = -3.3 + i * 1.9; b.klein(x, 6.345, 2.05, 1.72, .006, .72, b.stoff((.85, .52, .12) if i % 2 else (.80, .78, .70), .5, leucht=2.2))
        for j in range(3): xx = x - .56 + j * .56; b.klein(xx, 6.340, 2.42, .40, .004, .26, b.stoff((.40, .14, .04), .5, leucht=1.5)); b.klein(xx, 6.336, 2.47, .28, .004, .09, b.stoff((.80, .52, .15), .5, leucht=2)); b.klein(xx, 6.334, 2.55, .24, .004, .035, b.stoff((.18, .45, .06), .5, leucht=1.6)); [b.klein(xx - .06, 6.340, 2.32 - k * .06, .24 - k * .05, .003, .022, b.stoff((.05, .04, .03), .6)) for k in range(3)]; b.klein(xx + .15, 6.340, 2.20, .10, .003, .05, b.stoff((.55, .04, .02), .6, leucht=1.2))
    b.kasten(-1.2, 6.1, 0, 4.0, .7, .92, st, .01); [b.kasten(-2.6 + i * .95, 6.05, .92, .7, .5, .32, st, .02) for i in range(4)]; b.kasten(-1.2, 6.2, 1.72, 4.2, .55, .28, st, .02); [kasse(b, x, 4.45, 1.05) for x in (-2.4, .2)]; b.kasten(1.9, 4.45, 1.05, .9, .5, .42, b.stoff((.95, 1, .98), .02, durch=1), 0); [b.kugel(1.6 + (i % 5) * .15, 4.36 + (i // 5) * .14, 1.10, .055, b.stoff((.50, .26, .09), .7), (1, 1, .75)) for i in range(10)]; [b.dreh([(0, 0), (.035, 0), (.045, .13), (0, .13)], -1.4 + i * .11, 4.4, 1.05, b.stoff((.72, .70, .64) if i % 2 else (.55, .08, .04), .6)) for i in range(6)]
    for i, x in enumerate((-3.3, -1.2, 1.2, 3.2)):
        b.tisch(x, 2.1, 1.15, .7, .75, b.stoff((.70, .67, .58), .35), st); [b.moebel('chair.shell-stacking', x + q, 2.1 + s * .62, 0 if s > 0 else 180, 0, .95) for q in (-.28, .28) for s in (-1, 1)]; b.kasten(x + .1, 2.1, .75, .32, .24, .015, b.stoff((.45, .06, .03), .5), .004, .2); b.dreh([(0, 0), (.035, 0), (.045, .13), (0, .13)], x + .2, 2.05, .765, b.stoff((.72, .70, .64), .6))
    b.kasten(4.0, 5.4, 0, .75, .8, 2.0, b.stoff((.05, .05, .055), .4), .01); b.klein(4.0, 4.995, .35, .64, .01, 1.5, b.stoff((.55, .75, .85), .4, leucht=1.6)); [b.zyl(3.75 + (i % 6) * .10, 4.97, .42 + (i // 6) * .30, .032, .19, b.stoff(b.r.choice([(.6, .05, .03), (.65, .35, .03), (.05, .30, .12), (.06, .14, .42)]), .3), 12) for i in range(30)]
    [b.flaechenlicht(x, y, 3.04, 1.1, .28, 72, (1, .93, .82)) for x in (-2.6, 0, 2.6) for y in (1.8, 3.8)]; b.punkt(-1, 5.7, 2.6, 40, (1, .95, .88), .2); b.himmel(); return b
def buch(): # Bücher, Platten, Hefte
    b = Buehne(*M, 33); b.huelle(b.stoff((.62, .56, .44), .9), flaeche('floor.oak', 1.7, hell=.85), (.72, .70, .64)); h = b.stoff((.20, .11, .06), .45); f = lambda x0, x1, y, z, hh, i, j: b.buecher(x0, x1 - b.r.uniform(0, .1), y + .13, z, hh, .2, .97)
    b.regal(0, 6.30, 8.6, 2.62, .34, 7, h, f, True, 9)
    for s in (-1, 1): [b.kasten(s * 4.32, 1.6 + i * .95, 0, .30, .025, 2.4, h, .003) for i in range(5)]; [b.kasten(s * 4.32, 3.5, k * .395, .30, 3.8, .022, h, .003) for k in range(7)]; [b.buecher(1.62 + i * .95, 2.52 + i * .95, s * 4.32 + (.02 if s > 0 else .16), k * .395 + .022, .37, .2, .96, ux=(0, 1)) for i in range(4) for k in range(6)]
    def tisch(x, y, w, d):
        b.tisch(x, y, w, d, .78, flaeche('wall.oak', 1.3, rau=.45)); nx, ny = int(w / .26), int(d / .33)
        for i in range(nx):
            for j in range(ny):
                n = b.r.randint(1, 7); c = b.bunt(.8, .08, .7)
                for k in range(n): b.klein(x - w / 2 + (i + .5) * w / nx + b.r.uniform(-.006, .006), y - d / 2 + (j + .5) * d / ny, .78 + k * .030, .165, .24, .028, b.stoff(tuple(round(v * 10) / 10 + .02 for v in c), .5), b.r.uniform(-.05, .05))
                b.klein(x - w / 2 + (i + .5) * w / nx, y - d / 2 + (j + .5) * d / ny + .03, .78 + n * .030, .11, .06, .001, b.stoff((.78, .76, .70), .6)); b.klein(x - w / 2 + (i + .5) * w / nx, y - d / 2 + (j + .5) * d / ny - .06, .78 + n * .030, .08, .03, .001, b.stoff((.70, .45, .12), .6))
    tisch(-2.2, 3.6, 1.9, 1.0); tisch(.6, 3.2, 1.9, 1.0); tisch(-1.0, 1.3, 2.2, .8); tresen(b, 3.0, 4.4, 1.6, .6, 1.0, 0, h, flaeche('wall.oak', 1.3, rau=.4)); kasse(b, 3.4, 4.4, 1.0); b.moebel('chair.arm-classic', 2.6, 1.7, 160); b.moebel('table.side-low', 3.5, 1.9); b.tischlampe(3.5, 1.9, .55, .45, 16); b.stab((-3.0, 5.5, 0), (-3.0, 6.05, 2.4), .02, h); b.stab((-2.6, 5.5, 0), (-2.6, 6.05, 2.4), .02, h); [b.stab((-3.0, 5.5 + .055 * i, .24 * i), (-2.6, 5.5 + .055 * i, .24 * i), .014, h) for i in range(1, 10)]
    for x in (-2.8, 0, 2.8): b.haengelampe('light.pendant-industrial', x, 3.4, 1.98, .85, 50, (1, .78, .52))
    b.strahlerschiene(4.6, [-3.4, -1.7, 0, 1.7, 3.4], 3.02, 85, lambda x: (x, 6.2, 1.4), (1, .82, .6)); b.punkt(0, 1.6, 2.7, 36, (1, .82, .6), .3); b.himmel(); return b
def technik(): # Geräte, Bildschirme
    b = Buehne(*M, 39); b.huelle(b.stoff((.58, .62, .66), .85), flaeche('floor.concrete', 2.4, farbe=(.8, .85, .9), hell=1.1), (.70, .71, .72), b.stoff((.10, .13, .18), .7)); w = b.stoff((.72, .73, .74), .35); sw = b.stoff((.012, .012, .014), .25); farb = [(.10, .30, .75), (.70, .28, .10), (.12, .50, .35), (.55, .15, .45), (.75, .60, .15), (.20, .55, .70)]
    b.kasten(0, 6.44, .5, 8.4, .08, 2.2, b.stoff((.06, .07, .09), .6), .006)
    for i in range(5):
        for j in range(2): x, z = -3.35 + i * 1.68, .68 + j * 1.0; b.kasten(x, 6.36, z, 1.5, .05, .86, sw, .006); c = b.r.choice(farb); b.klein(x, 6.333, z + .03, 1.44, .002, .80, b.stoff(c, .3, leucht=1.3)); [b.klein(x + b.r.uniform(-.5, .5), 6.330 - k * .0006, z + .06 + b.r.uniform(0, .45), b.r.uniform(.15, .55), .0005, b.r.uniform(.08, .3), b.stoff(tuple(min(1, v * b.r.uniform(.4, 2.2)) for v in c), .3, leucht=1.4)) for k in range(6)]
    for x, y in ((-2.6, 3.5), (0, 3.9), (2.6, 3.5)):
        b.kasten(x, y, .86, 1.9, .85, .045, w, .008); [b.kasten(x + s * .8, y, 0, .06, .7, .86, w, .006) for s in (-1, 1)]
        for k in range(4):
            xx = x - .7 + k * .46; t = b.r.random()
            if t < .45: b.kasten(xx, y - .1, .905, .32, .22, .014, b.stoff((.55, .56, .58), .3, .9), .004); b.kasten(xx, y + .02, .915, .32, .012, .21, b.stoff((.55, .56, .58), .3, .9), .004, rx=-.25); b.kasten(xx, y + .012, .925, .30, .002, .19, b.stoff(b.r.choice(farb), .3, leucht=1.4), 0, rx=-.25)
            elif t < .8: b.kasten(xx, y, .905, .10, .07, .05, w, .004); b.kasten(xx, y - .03, .94, .075, .009, .155, sw, .004, rx=-.35); b.kasten(xx, y - .0355, .946, .068, .001, .143, b.stoff(b.r.choice(farb), .3, leucht=1.6), 0, rx=-.35)
            else: b.zyl(xx, y, .905, .05, .16, sw)
    F = [(.75, .76, .77), (.03, .03, .035), (.10, .25, .55), (.60, .10, .06), (.75, .75, .72), (.08, .35, .32)]
    for s in (-1, 1):
        [b.kasten(s * 4.25, 3.6, .25 + k * .5, .42, 3.6, .03, w, .004) for k in range(5)]
        for k in range(5):
            y = 1.9
            while y < 5.2: q, hh = b.r.uniform(.22, .5), b.r.uniform(.18, .40); b.klein(s * 4.25, y + q / 2, .28 + k * .5, .34, q * .95, hh, b.stoff(b.r.choice(F), .5)); b.klein(s * 4.078, y + q / 2, .28 + k * .5 + hh * .3, .002, q * .5, hh * .3, b.stoff(b.r.choice(F), .5)); y += q + .03
    tresen(b, 1.2, 5.6, 2.2, .6, 1.0, 0, w, sw); kasse(b, 1.7, 5.6, 1.0); [b.kasten(x, 1.2, 0, .5, .5, .85, w, .008) for x in (-3.2, -2.4, 2.4, 3.2)]; [b.kasten(x, 1.2, .85, .30, .10, .24, sw, .01) for x in (-3.2, 3.2)]; b.zyl(-2.4, 1.2, .85, .11, .26, sw); b.kasten(2.4, 1.15, .85, .32, .22, .2, b.stoff((.62, .63, .65), .3, .8), .03)
    [b.kasten(x, 3.4, 3.0, .08, 5.2, .05, b.stoff((.9, .96, 1.0), .5, leucht=8), .004) for x in (-2.6, 0, 2.6)]; [b.punkt(x, y, 2.88, 42, (.90, .96, 1.0), .15) for x in (-2.6, 0, 2.6) for y in (1.6, 3.4, 5.2)]; b.himmel(); return b
def markt(): # Lebensmittel
    b = Buehne(*M, 43); b.huelle(b.stoff((.66, .68, .60), .85), flaeche('floor.tile', 2.0, hell=1.05), (.70, .70, .68)); w = b.stoff((.66, .67, .66), .4); F = [(.62, .06, .04), (.70, .42, .04), (.08, .30, .10), (.06, .16, .42), (.72, .70, .62), (.50, .22, .08), (.62, .58, .10), (.35, .06, .20)]; h = b.stoff((.45, .30, .16), .7)
    b.regal(-.9, 6.28, 6.8, 2.35, .36, 6, w, lambda x0, x1, y, z, hh, i, j: ware(b, x0, x1, y, z, hh, F, .26, (.05, .13)), True, 5)
    for x in (-1.5, 1.25):
        b.kasten(x, 4.2, 0, .9, 2.4, .12, w, .004); b.kasten(x, 4.2, .12, .03, 2.4, 1.45, w, 0); [b.kasten(x, 4.2, .12 + k * .36, .86, 2.4, .02, w, 0) for k in range(4)]
        for k in range(4):
            for u in range(6): c = b.r.choice(F); [b.klein(x + (-.40 + v * .10) if 0 else x - .40 + v * .115, 3.04, .14 + k * .36, .10, .08, b.r.uniform(.18, .30), b.stoff(c if v % 3 else b.r.choice(F), .5)) for v in range(8)] if u == 0 else None
            for sx in (-1, 1):
                y = 3.12
                while y < 5.35: q, hh = b.r.uniform(.06, .15), b.r.uniform(.17, .30); b.klein(x + sx * .30, y + q / 2, .14 + k * .36, .24, q * .93, hh, b.stoff(b.r.choice(F), .5)); y += q
    obst = [((.60, .08, .03), .042), ((.72, .34, .03), .045), ((.35, .48, .06), .042), ((.65, .52, .06), .05), ((.10, .28, .05), .055), ((.32, .03, .06), .035), ((.62, .16, .05), .04), ((.40, .24, .10), .042)]
    for i in range(8):
        x, y = -3.55 + (i % 4) * .62, 1.55 + (i // 4) * .48; z = .50 + (i // 4) * .22; b.kasten(x, y, z, .56, .42, .16, h, .004, rx=.16); c, r = obst[i]
        for u in range(5):
            for v in range(4): b.kugel(x - .20 + u * .10 + b.r.uniform(-.01, .01), y - .15 + v * .10, z + .15 + v * .016 + b.r.uniform(0, .03), r, b.stoff(c, .4))
    b.kasten(-2.6, 1.8, 0, 2.5, .9, .46, h, .006); k = b.stoff((.05, .05, .055), .35); b.kasten(3.5, 6.1, 0, 1.75, .75, 2.2, k, .01)
    for s in (-1, 1):
        b.klein(3.5 + s * .43, 5.722, .25, .78, .01, 1.8, b.stoff((.62, .74, .80), .4, leucht=1.5))
        for q in range(5): [b.dreh([(0, 0), (.034, 0), (.034, .15), (.013, .21), (.013, .24), (0, .24)], 3.5 + s * .43 - .33 + u * .083, 5.69, .28 + q * .35, b.stoff(b.r.choice([(.62, .06, .03), (.68, .40, .05), (.08, .36, .14), (.62, .64, .62), (.08, .2, .5), (.35, .15, .04)]), .25), 12) for u in range(9)]
    tresen(b, 3.35, 2.5, 1.7, .65, .95, 0, b.stoff((.08, .28, .10), .4), b.stoff((.10, .10, .105), .5)); kasse(b, 3.5, 2.55, .95); [b.kasten(2.75 + i * .06, 2.25, .95, .05, .03, .10, b.stoff(b.r.choice(F), .5), 0) for i in range(8)]
    [b.flaechenlicht(x, 3.5, 3.04, .22, 5.2, 210, (.96, 1.0, .97)) for x in (-2.8, 0, 2.8)]; b.himmel(); return b
def apo(): # Apotheke, Optik, Schmuck
    b = Buehne(*M, 49); b.huelle(b.stoff((.74, .75, .73), .8), flaeche('floor.terrazzo', 1.6, farbe=(1.0, 1.05, 1.05), hell=1.2), (.76, .76, .75)); w = b.stoff((.76, .77, .76), .3); gr = b.stoff((.10, .34, .24), .5); F = [(.75, .76, .75), (.72, .73, .72), (.12, .35, .28), (.15, .32, .55), (.70, .45, .12), (.60, .12, .10), (.60, .70, .68)]
    b.regal(0, 6.28, 8.4, 2.3, .34, 7, w, lambda x0, x1, y, z, hh, i, j: ware(b, x0, x1, y, z, hh, F, .22, (.045, .11), (.45, .85), .93), True, 7); b.kasten(0, 6.30, 2.32, 8.4, .30, .40, gr, .006)
    [tresen(b, x, 4.55, 1.5, .62, 1.05, 0, w, b.stoff((.20, .42, .34), .25)) for x in (-1.9, 0, 1.9)]; [kasse(b, x + .35, 4.6, 1.05) for x in (-1.9, 0, 1.9)]; [b.klein(x - .45 + i * .085, 4.42, 1.05, .07, .05, .12, b.stoff(b.r.choice(F), .4)) for x in (-1.9, 0, 1.9) for i in range(5)]
    for s in (-1, 1): [b.kasten(s * 4.3, 3.2, .3 + k * .42, .32, 3.8, .02, b.stoff((.9, .95, .95), .05, durch=1) if 0 else w, .003) for k in range(6)]; [[(b.klein(s * 4.27, 1.45 + u * .125, .32 + k * .42, .2, .10, b.r.uniform(.12, .32), b.stoff(b.r.choice(F), .4))) for u in range(28)] for k in range(5)]
    for x in (-2.4, 2.4): b.kasten(x, 2.2, 0, 1.1, 1.1, .72, w, .02); [b.kasten(x, 2.2, .72 + k * .28, .9 - k * .24, .9 - k * .24, .02, w, .003) for k in range(3)]; [b.klein(x - .36 + (i % 7) * .12, 1.82 + (i // 7) * .12 if i < 14 else 2.45, .74, .08, .06, .19, b.stoff(b.r.choice(F), .35)) for i in range(21)]; [b.klein(x - .24 + i * .12, 1.98, 1.02, .08, .06, .18, b.stoff(b.r.choice(F), .35)) for i in range(5)]
    b.moebel('chair.shell-stacking', -.45, 1.7, 180); b.moebel('chair.shell-stacking', .35, 1.7, 180); b.moebel('plant.floor-tall', -3.9, 5.6); [b.flaechenlicht(x, y, 3.04, 1.17, 1.17, 105, (.97, 1.0, 1.0)) for x in (-2.6, 0, 2.6) for y in (1.7, 4.3)]; b.himmel(); return b
def friseur(): # Salon mit Spiegeln und Stühlen
    b = Buehne(*M, 57); b.huelle(b.stoff((.64, .58, .52), .9), flaeche('floor.terrazzo', 1.8), (.72, .70, .67), b.stoff((.14, .16, .18), .8)); sp, sw, st = b.stoff((.80, .82, .83), .02, 1), b.stoff((.025, .024, .024), .35, lack=.4), b.stoff((.62, .62, .63), .2, 1); h = flaeche('wall.walnut', 1.4, rau=.4)
    for i in range(5):
        x = -3.4 + i * 1.7; b.kasten(x, 6.46, .95, .86, .03, 1.45, b.stoff((.70, .50, .25), .25, 1), .01); b.kasten(x, 6.438, .98, .80, .004, 1.39, sp, 0); [b.kasten(x + s * .47, 6.44, 1.0, .03, .03, 1.3, b.stoff((1, .90, .74), .5, leucht=9), .006) for s in (-1, 1)]; [b.punkt(x + s * .47, 6.30, 1.75, 13, (1, .87, .68), .12) for s in (-1, 1)]; b.kasten(x, 6.28, .78, 1.2, .38, .05, h, .006)
        [b.dreh([(0, 0), (.028, 0), (.028, .13), (.012, .16), (.012, .19), (0, .19)], x - .45 + k * .09, 6.30, .83, b.stoff(b.r.choice([(.70, .68, .62), (.05, .05, .055), (.55, .22, .10), (.15, .30, .32)]), .3)) for k in range(4)]
        y = 5.2; b.zyl(x, y, 0, .29, .035, st); b.zyl(x, y, .03, .045, .42, st); b.kasten(x, y, .44, .56, .54, .13, sw, .05, seg=5); b.kasten(x, y - .27, .52, .52, .11, .58, sw, .05, rx=.12, seg=5); [b.kasten(x + s * .30, y + .02, .66, .07, .42, .05, sw, .02, seg=4) for s in (-1, 1)]; [b.kasten(x + s * .30, y + .02, .50, .03, .06, .16, st, .004) for s in (-1, 1)]; b.kasten(x, y + .42, .16, .34, .12, .03, st, .008)
    tresen(b, 2.9, 2.3, 1.7, .6, 1.08, 0, h, b.stoff((.70, .66, .58), .3)); kasse(b, 3.2, 2.35, 1.08); b.moebel('decor.vase-ceramic', 2.4, 2.3, 0, 1.08, .8); b.moebel('sofa.two-seat', -2.9, 2.0, 180, 0, 1.0); b.moebel('table.coffee-round', -2.8, 1.0, 0, 0, .55) if 0 else None; b.moebel('chair.arm-modern', -1.1, 1.7, 200); b.moebel('plant.floor-tall', -4.0, 3.4, 0, 0, 1.15); b.moebel('plant.floor-tall', 4.05, 4.2, 70, 0, 1.15); b.regal(.3, 6.2, .01, .01, .01, 1) if 0 else None
    for x in (-2.8, 0, 2.8): b.haengelampe('light.pendant-modern', x, 2.6, 1.98, 1.0, 46, (1, .80, .58))
    b.strahlerschiene(3.9, [-3.4, -1.7, 0, 1.7, 3.4], 3.02, 55, lambda x: (x, 5.5, .8)); b.himmel(); return b
def werk(): # Werkzeug, Räder, Bretter, Angeln
    b = Buehne(*M, 63); b.huelle(b.stoff((.46, .47, .45), .9), flaeche('floor.concrete', 2.2, hell=1.0), (.50, .50, .49), flaeche('wall.brick-white', 1.6, hell=.85), False); lo = b.stoff((.52, .38, .22), .8); st, sw = b.stoff((.55, .55, .56), .3, 1), b.stoff((.03, .03, .032), .5); F = [(.62, .10, .04), (.70, .42, .05), (.06, .20, .42), (.10, .30, .14), (.05, .05, .055), (.60, .60, .58)]
    b.kasten(-1.7, 6.46, .95, 5.2, .03, 1.7, lo, .003)
    for i in range(70): # Werkzeug an der Wand
        x, z = -4.15 + (i % 14) * .37 + b.r.uniform(-.04, .04), 1.10 + (i // 14) * .31; g = b.stoff(b.r.choice(F), .45); t = i % 5
        if t == 0: b.klein(x, 6.42, z, .03, .03, .15, g); b.klein(x, 6.42, z + .15, .012, .012, .11, st)
        elif t == 1: b.klein(x, 6.42, z, .03, .03, .22, b.stoff((.45, .28, .13), .6)); b.klein(x, 6.41, z + .20, .13, .035, .035, sw)
        elif t == 2: b.klein(x, 6.42, z, .028, .012, .24, st); b.klein(x, 6.42, z + .22, .06, .014, .05, st)
        elif t == 3: b.klein(x - .022, 6.42, z, .02, .02, .14, g, .05); b.klein(x + .022, 6.42, z, .02, .02, .14, g, -.05); b.klein(x, 6.42, z + .13, .035, .018, .08, sw)
        else: b.klein(x, 6.42, z + .04, .30, .01, .09, st); b.klein(x + .13, 6.42, z + .02, .08, .03, .12, g)
    b.kasten(-1.7, 6.15, .86, 5.2, .65, .07, lo, .006); [b.kasten(x, 6.15, 0, .09, .5, .86, lo, .004) for x in (-4.2, -1.7, .8)]; [b.kasten(-3.6 + i * .8, 6.1, .93, b.r.uniform(.25, .4), .3, b.r.uniform(.12, .28), b.stoff(b.r.choice(F), .4), .012) for i in range(6)]
    b.moebel('shelf.steel-modern', 3.0, 6.05, 0); [b.kasten(2.05 + (i % 6) * .36, 6.0, .13 + (i // 6) * .54, .30, .34, .26, b.stoff(b.r.choice(F), .45), .01) for i in range(24)]
    def rad(x, y, a, f, z=0): # Fahrrad aus Rohren
        c, q = math.cos(a), math.sin(a); P = lambda u, h: (x + u * c, y + u * q, z + h); m = b.stoff(f, .3, .2, lack=1); r = .017
        for u in (-.52, .52):
            for k in range(28): A, B = k / 28 * 2 * PI, (k + 1) / 28 * 2 * PI; b.stab(P(u + .335 * math.cos(A), .345 + .335 * math.sin(A)), P(u + .335 * math.cos(B), .345 + .335 * math.sin(B)), .017, sw, 6)
            [b.stab(P(u, .345), P(u + .32 * math.cos(k * .628), .345 + .32 * math.sin(k * .628)), .0018, st, 4) for k in range(10)]
        for A, B in (((-.52, .345), (-.08, .30)), ((-.08, .30), (-.20, .82)), ((-.08, .30), (.34, .78)), ((-.20, .78), (.34, .84)), ((-.52, .345), (-.19, .76)), ((.52, .345), (.34, .86))): b.stab(P(*A), P(*B), r, m)
        b.stab(P(.34, .84), P(.31, .98), .014, st); b.stab((x + .31 * c - .25 * q, y + .31 * q + .25 * c, z + .99), (x + .31 * c + .25 * q, y + .31 * q - .25 * c, z + .99), .013, sw); b.kasten(*P(-.22, .84)[:2], z + .84, .26, .13, .05, sw, .02, a); b.stab(P(-.20, .78), P(-.21, .86), .013, st)
    [rad(x, y, a, f) for x, y, a, f in ((-3.0, 2.0, .15, (.55, .06, .03)), (-1.0, 2.5, -.1, (.04, .16, .34)), (1.1, 1.8, .2, (.66, .56, .08)))]; [b.schlauch([(0, 0, 0, .02, .012), (0, 0, .15, .16, .03), (0, 0, .7, .255, .035), (0, 0, 1.2, .25, .035), (0, 0, 1.7, .16, .03), (0, 0, 1.95, .02, .012)], b.stoff(f, .15, lack=1), 24, ort=(x, 5.0, .05), dreh=-.35).rotation_euler[0] for x, f in ((3.95, (.72, .68, .56)), (3.45, (.10, .36, .40)), (2.95, (.70, .22, .06)))]
    b.kasten(3.2, 3.1, 0, 1.7, .7, .92, lo, .006); b.kasten(3.2, 3.1, .92, 1.8, .8, .05, st, .006); kasse(b, 3.5, 3.1, .97); [b.dreh([(0, 0), (.12, 0), (.15, .28), (.14, .28), (.11, .02), (0, .02)], 2.4 + i * .36, 1.4, 0, st) for i in range(4)]; [b.stab((2.4 + (i % 4) * .36 + b.r.uniform(-.06, .06), 1.4 + b.r.uniform(-.05, .05), .03), (2.4 + (i % 4) * .36 + b.r.uniform(-.2, .2), 1.45, 1.35 + b.r.uniform(-.1, .2)), .012, lo) for i in range(16)]
    [b.kasten(x, y, 2.90, 1.3, .16, .05, b.stoff((.93, .97, 1.0), .5, leucht=7), .01) for x in (-2.8, 0, 2.8) for y in (2.0, 4.2)]; [b.punkt(x, y, 2.78, 46, (.95, .98, 1.0), .16) for x in (-2.8, 0, 2.8) for y in (2.0, 4.2)]; [b.strahler(x, 4.9, 2.95, 65, (x, 6.4, 1.6), (1, .88, .72)) for x in (-3.4, -1.7, 0, 1.7)]; b.himmel(); return b
def blumen(): # Blumen und Pflanzen
    b = Buehne(*M, 71); b.huelle(b.stoff((.52, .58, .48), .9), flaeche('floor.stone', 1.7), (.70, .70, .66), flaeche('wall.brick-white', 1.5)); h = b.stoff((.36, .23, .12), .6); zi = b.stoff((.50, .52, .52), .35, .9); gr = [b.stoff(c, .7) for c in ((.06, .20, .04), (.10, .26, .06), (.04, .14, .05))]
    def strauss(x, y, z, f, n=16, r=.15, hh=.42):
        b.dreh([(0, 0), (.09, 0), (.115, .26), (.108, .26), (.085, .02), (0, .02)], x, y, z, zi, 24)
        for i in range(n): a, q = i * 2.4, r * math.sqrt((i + .5) / n); X, Y, Z = x + q * math.cos(a), y + q * math.sin(a), z + hh - q * .5 + b.r.uniform(-.03, .03); b.stab((x + q * .3 * math.cos(a), y + q * .3 * math.sin(a), z + .2), (X, Y, Z), .004, gr[i % 3], 5); m = b.stoff(tuple(min(1, max(0, v * w)) for v, w in zip(f, (round(b.r.uniform(.8, 1.2), 1),) * 3)), .7); [b.kugel(X + .018 * math.cos(k * 1.26), Y + .018 * math.sin(k * 1.26), Z, .019, m, (1, 1, .7)) for k in range(5)]; b.kugel(X, Y, Z + .008, .013, b.stoff((.70, .48, .06), .7)) if i % 2 else b.kugel(X, Y, Z + .01, .02, m)
        [b.kugel(x + r * 1.05 * math.cos(k * .9), y + r * 1.05 * math.sin(k * .9), z + hh * .72, .05, gr[k % 3], (1, .25, 1.6), k * .9) for k in range(7)]
    B = [(.66, .05, .06), (.72, .36, .42), (.74, .72, .66), (.72, .52, .05), (.32, .12, .48), (.70, .28, .05), (.22, .28, .62), (.60, .08, .26)]
    for r, (y, z) in enumerate(((1.6, 0), (2.05, .28), (2.5, .56))): b.kasten(-1.9, y, z - .02 if z else 0, 4.6, .42, .02 if z else .01, h, .003); [b.kasten(x, y, 0, .04, .40, max(z - .02, .01), h, .003) for x in (-4.1, -1.9, .3)]; [strauss(-3.95 + i * .46, y, z, B[(i * 3 + r * 5) % 8]) for i in range(10)]
    b.regal(-1.6, 6.24, 5.2, 2.2, .40, 4, h, lambda x0, x1, y, z, hh, i, j: [b.moebel('plant.table', x0 + .16 + k * .30, y, k * 70 + i * 40, z, b.r.uniform(1.2, 1.7)) for k in range(4)] if i % 2 else [strauss(x0 + .18 + k * .33, y - .02, z, b.r.choice(B), 9, .10, .34) for k in range(4)], False, 4)
    tresen(b, 2.6, 4.3, 2.2, .7, .98, 0, h, flaeche('wall.oak', 1.3, rau=.5)); kasse(b, 3.3, 4.3, .98); strauss(2.0, 4.25, .98, B[1], 22, .18, .46); b.stab((2.4, 4.45, 1.10), (2.95, 4.45, 1.10), .07, b.stoff((.55, .40, .24), .8), 20); b.moebel('plant.floor-tall', 3.9, 2.2, 0, 0, 1.3); b.moebel('plant.floor-tall', 1.5, 1.3, 80, 0, 1.1); b.moebel('plant.floor-02', 2.5, 1.6, 0, 0, 1.2); b.moebel('plant.floor-02', 3.2, 1.2, 130, 0, 1.0); b.moebel('plant.floor-tall', 4.0, 5.9, 200, 0, 1.4); b.moebel('plant.floor-tall', 1.7, 6.0, 20, 0, 1.4); [b.moebel('plant.table', x, 3.6, x * 90, 2.05, 2.0) for x in (-3, -1, 1, 3)]; [b.stab((x, 3.6, 2.5), (x, 3.6, 3.05), .004, h) for x in (-3, -1, 1, 3)]; tafel(b, 3.0, 1.4, 1.2, .95)
    for x in (-2.8, 0, 2.8): b.haengelampe('light.pendant-industrial', x, 3.0, 2.12, .8, 52, (1, .84, .62))
    b.strahlerschiene(4.7, [-3.6, -2.2, -.8, .6, 2.4], 3.02, 80, lambda x: (x, 6.2, 1.2), (1, .86, .68)); b.strahlerschiene(1.0, [-3.4, -1.8, -.2, 2.4], 3.02, 45, lambda x: (x, 2.2, .5), (1, .88, .72)); b.himmel(); return b
def halle(): # Empfang: Bank, Post, Hotel, Büroturm
    b = Buehne(*M, 77); b.huelle(flaeche('wall.stone', 1.8, hell=.95), flaeche('floor.stone', 1.5, hell=1.1, rau=.12), (.72, .71, .68), flaeche('wall.walnut', 1.7, rau=.35)); mess = b.stoff((.70, .50, .25), .22, 1); b.kasten(0, 5.0, 0, 3.6, .75, 1.08, flaeche('wall.walnut', 1.5, rau=.3), .01); b.kasten(0, 4.98, 1.08, 3.8, .85, .05, b.stoff((.05, .05, .052), .12, lack=1), .008); b.kasten(0, 4.62, .06, 3.6, .01, .02, mess, 0); b.kasten(0, 4.615, .98, 3.6, .01, .02, mess, 0); [b.bildschirm(x, 5.05, 1.10, .5, .3, PI) for x in (-.9, .9)]; b.moebel('decor.vase-ceramic', -1.55, 4.95, 0, 1.13, 1.0); b.kasten(0, 6.44, .9, 4.2, .06, 1.6, flaeche('wall.oak', 1.5, rau=.4), .01)
    for r in (.42, .30, .18): [b.stab((r * math.cos(k / 24 * 2 * PI), 6.38, 1.72 + r * math.sin(k / 24 * 2 * PI)), (r * math.cos((k + 1) / 24 * 2 * PI), 6.38, 1.72 + r * math.sin((k + 1) / 24 * 2 * PI)), .013, mess, 8) for k in range(24)]
    [b.kasten(s * 3.35, 6.45, 0, 1.15, .06, 2.25, b.stoff((.55, .55, .56), .22, 1), .004) for s in (-1, 1)]; [b.kasten(s * 3.35, 6.41, 0, .008, .02, 2.2, b.stoff((.02, .02, .02), .5), 0) for s in (-1, 1)]; [b.kasten(s * 3.35, 6.44, 2.25, 1.3, .08, .06, mess, .003) for s in (-1, 1)]
    b.moebel('sofa.three-seat', -3.0, 2.9, 90, 0, .9); b.moebel('chair.lounge-midcentury', -1.35, 3.4, -70, 0, .9); b.moebel('chair.lounge-midcentury', -1.35, 2.2, -110, 0, .9); b.moebel('table.coffee-rect', -2.1, 2.8, 0, 0, 1.0); b.teppich(-2.2, 2.8, 2.9, 2.6, (.55, .60, .60)); b.moebel('decor.books', -2.1, 2.9, 90, .39, .8); b.moebel('sofa.two-seat', 3.3, 2.6, -90, 0, 1.0); b.moebel('table.coffee-round', 2.1, 2.6, 0, 0, .7); [b.moebel('plant.floor-tall', x, y, a, 0, 1.45) for x, y, a in ((-4.0, 5.4, 0), (4.0, 5.4, 90), (4.0, 1.0, 40), (-4.0, 1.0, 140))]
    [b.haengelampe('light.pendant-modern', x, 4.9, 1.95, .95, 32, (1, .84, .64)) for x in (-1.2, 0, 1.2)]; [b.zyl(x, y, 3.03, .09, .02, b.stoff((1, .9, .75), .5, leucht=14)) for x in (-3.3, -1.1, 1.1, 3.3) for y in (1.4, 3.2, 5.6)]; [b.strahler(x, y, 3.0, 75, (x, y, 0), (1, .87, .70), 95) for x in (-3.3, -1.1, 1.1, 3.3) for y in (1.4, 3.2, 5.6)]; b.himmel(); return b
def spiel(): # Spielhalle, Club, Kino
    b = Buehne(*M, 83); b.huelle(b.stoff((.05, .035, .08), .7), flaeche('floor.carpet-wool', 1.6, farbe=(.24, .10, .32)), (.03, .03, .035), None, False); N = [(.95, .12, .55), (.10, .75, .95), (.98, .50, .06), (.45, .20, .98), (.15, .90, .40)]; sw = b.stoff((.015, .015, .02), .4)
    def gerat(x, y, a, f, f2): # Automat: Seitenwände, Schirm, Pult, Leuchtkopf
        c, q = math.cos(a), math.sin(a); P = lambda u, v: (x + u * c - v * q, y + u * q + v * c); [b.kasten(*P(s * .33, 0), 0, .035, .72, 1.78, b.stoff(tuple(v * .35 for v in f), .4), .006, a) for s in (-1, 1)]; b.kasten(*P(0, .12), 0, .64, .46, .82, sw, .004, a); b.kasten(*P(0, -.10), .82, .64, .34, .09, sw, .006, a, rx=0); b.kasten(*P(0, .16), .95, .62, .05, .52, sw, .004, a); b.kasten(*P(0, .130), 1.0, .54, .004, .42, b.stoff(tuple(.25 + .5 * v for v in f2), .3, leucht=2.0), 0, a)
        for k in range(7): u, w, z, hh = b.r.uniform(-.2, .15), b.r.uniform(.05, .18), 1.03 + b.r.uniform(0, .30), b.r.uniform(.02, .08); b.klein(*P(u + .02, .1275 - k * .0003), z, w, .0004, hh, b.stoff(N[(k + int(x * 3)) % 5], .3, leucht=2.6), a)
        b.kasten(*P(0, -.02), 1.56, .64, .42, .20, sw, .004, a); b.kasten(*P(0, -.234), 1.575, .60, .006, .17, b.stoff(f, .4, leucht=3.2), 0, a); b.klein(*P(0, -.239), 1.63, .36, .003, .06, b.stoff((1, .95, .85), .4, leucht=5), a); b.zyl(*P(-.16, -.14), .91, .010, .07, sw, 10); b.kugel(*P(-.16, -.14), .99, .022, b.stoff((.70, .03, .03), .3)); [b.zyl(*P(.02 + k * .065, -.14 + (k % 2) * .03), .908, .017, .012, b.stoff(N[k % 5], .3, leucht=1.2), 12) for k in range(4)]; p = P(0, -.45); b.punkt(p[0], p[1], 1.35, 5, tuple(.3 + .7 * v for v in f2), .15)
    [gerat(-3.9 + i * .86, 5.95, 0, N[i % 5], N[(i + 2) % 5]) for i in range(10)]; [gerat(-3.95, 1.9 + i * .9, PI / 2, N[(i + 1) % 5], N[(i + 3) % 5]) for i in range(4)]; [gerat(3.95, 1.9 + i * .9, -PI / 2, N[(i + 2) % 5], N[(i + 4) % 5]) for i in range(4)]; [gerat(-.8 + i * .86, 3.6, PI if 0 else 0, N[(i + 3) % 5], N[(i + 1) % 5]) for i in range(3)]
    for z, f in ((2.42, N[0]), (2.62, N[1])): b.stab((-4.4, 6.42, z), (4.4, 6.42, z), .016, b.stoff(f, .4, leucht=16), 8); [b.stab((s * 4.45, 1.0, z), (s * 4.45, 6.3, z), .016, b.stoff(f, .4, leucht=16), 8) for s in (-1, 1)]
    [b.punkt(x, 6.1, 2.5, 26, (1, .25, .65), .2) for x in (-3, 0, 3)]; [b.punkt(s * 4.1, y, 2.55, 20, (.2, .7, 1), .2) for s in (-1, 1) for y in (2.2, 4.4)]; [b.zyl(x, y, 3.02, .07, .02, b.stoff((1, .7, .4), .5, leucht=9)) for x in (-2, 0, 2) for y in (1.6, 3.0, 4.6)]; [b.strahler(x, y, 3.0, 32, (x, y, 0), (1, .62, .35), 80) for x in (-2, 0, 2) for y in (1.6, 3.0, 4.6)]; [b.moebel('stool.bar-metal', x, 1.6, 0, 0, .8) for x in (-1.2, 1.4)]; b.himmel(); return b
def sport(): # Kraftraum und Boxen
    b = Buehne(*M, 91); b.huelle(b.stoff((.58, .57, .54), .9), b.stoff((.045, .045, .05), .85), (.30, .30, .31), flaeche('wall.concrete', 2.2, hell=.9), False); sw, st, ro = b.stoff((.03, .03, .033), .5), b.stoff((.60, .60, .61), .25, 1), b.stoff((.50, .05, .03), .45); le = b.stoff((.05, .045, .045), .5, lack=.3); b.kasten(-1.6, 6.46, .35, 5.4, .02, 1.95, b.stoff((.78, .80, .80), .02, 1), 0); b.kasten(0, 6.47, 2.45, 9, .03, .22, b.stoff((.70, .52, .04), .5), 0)
    for i, (x, y) in enumerate(((-3.5, 3.3), (-2.3, 3.7), (-1.1, 3.3))): b.dreh([(0, .62), (.15, .63), (.18, .68), (.18, 1.72), (.15, 1.77), (0, 1.78)], x, y, 0, (ro, le, b.stoff((.06, .12, .28), .45))[i]); [b.stab((x + .12 * math.cos(k * 1.571), y + .12 * math.sin(k * 1.571), 1.77), (x, y, 2.05), .006, st, 6) for k in range(4)]; b.stab((x, y, 2.05), (x, y, 2.9), .008, st, 6); [b.dreh([(.1815, h), (.1815, h + .035)], x, y, 0, b.stoff((.70, .68, .62), .6)) for h in (.92, 1.45)]
    b.kasten(-2.3, 3.5, 2.88, 3.6, .10, .12, sw, .004)
    for k in range(3): # Hantelregal
        z = .30 + k * .38; b.kasten(-1.6, 6.05, z, 3.8, .36, .03, sw, .004, rx=0)
        for i in range(12): x = -3.35 + i * .318; r = .045 + .012 * (2 - k) + .002 * i; [b.stab((x, 6.05 + s * .085 - .05, z + .03 + r), (x, 6.05 + s * .085 + .05, z + .03 + r), r, sw, 14) for s in (-1, 1)]; b.stab((x, 5.98, z + .03 + r), (x, 6.12, z + .03 + r), .014, st, 8)
    [b.kasten(x, 6.05, 0, .06, .42, 1.15, sw, .004) for x in (-3.55, .35)]
    for x in (1.7, 3.3): # Bank mit Langhantel
        b.kasten(x, 4.0, .38, .30, 1.25, .09, le, .03, seg=4); b.kasten(x, 4.0, .34, .10, 1.1, .05, sw, .004); [b.kasten(x + s * .02, 4.0 + q, 0, .42, .06, .36, sw, .006) for s in (0,) for q in (-.45, .45)]; [b.kasten(x + s * .52, 4.65, 0, .06, .06, 1.12, sw, .004) for s in (-1, 1)]; b.stab((x - .95, 4.62, 1.14), (x + .95, 4.62, 1.14), .014, st); [b.stab((x + s * (.70 + k * .06), 4.62, 1.14), (x + s * (.70 + k * .06) + .045, 4.62, 1.14), .215 - .04 * k, (sw, ro, sw)[k], 26) for s in (-1, 1) for k in range(3)]
    for x in (1.2, 2.5): # Rad zum Treten
        b.kasten(x, 1.9, 0, .5, .08, .06, sw, .01); b.kasten(x, 2.9, 0, .5, .08, .06, sw, .01); b.stab((x, 1.9, .06), (x, 2.9, .06), .035, sw); b.stab((x, 2.08, .42), (x + .001, 2.081, .421), .01, sw); b.stab((x - .03, 2.1, .42), (x + .03, 2.1, .42), .25, st, 32); b.stab((x, 2.15, .10), (x, 2.05, 1.08), .035, ro); b.stab((x, 2.72, .10), (x, 2.68, .92), .035, ro); b.kasten(x, 2.68, .92, .2, .27, .06, le, .025, seg=4); b.stab((x - .22, 2.02, 1.10), (x + .22, 2.02, 1.10), .016, sw); b.kasten(x, 2.0, 1.13, .18, .03, .13, sw, .006); b.stab((x, 2.1, .42), (x, 2.7, .30), .03, ro)
    b.kasten(-2.2, 1.7, 0, 2.6, 1.6, .035, b.stoff((.05, .16, .30), .8), .008); [b.kugel(x, 1.8, .27, .24, b.stoff(c, .4)) for x, c in ((-3.0, (.60, .30, .04)), (-1.4, (.30, .32, .34)))]; [b.stab((-.5 + i * .02, 1.4 + i * .28, .07), (-.1 + i * .02, 1.4 + i * .28, .07), .06, sw) for i in range(3)]; tresen(b, 3.5, 5.9, 1.6, .55, 1.05, 0, b.stoff((.70, .52, .04), .5), sw); kasse(b, 3.6, 5.9, 1.05); [b.kasten(4.40, 2.0 + i * .42, 0, .18, .40, 1.9, b.stoff((.16, .20, .24), .4, .4), .006) for i in range(6)]
    [b.kasten(x, 3.4, 2.92, .10, 4.6, .05, b.stoff((.94, .97, 1.0), .5, leucht=8), .004) for x in (-3.2, 0, 3.2)]; [b.punkt(x, y, 2.80, 44, (.95, .98, 1.0), .15) for x in (-3.2, 0, 3.2) for y in (1.7, 3.4, 5.1)]; b.himmel(); return b
def antik(): # Möbel, Teppiche, Uhren, alte Dinge
    b = Buehne(*M, 97); b.huelle(b.stoff((.20, .16, .11), .9), flaeche('floor.oak-herringbone', 1.7, hell=.7), (.50, .46, .38), b.stoff((.26, .20, .13), .9)); h, g = b.stoff((.16, .08, .04), .35), b.stoff((.65, .46, .18), .25, 1); T = [(.42, .07, .05), (.09, .14, .26), (.40, .26, .10), (.12, .20, .13), (.30, .09, .16)]
    for i, (x, w, hh) in enumerate(((-3.6, 1.35, 2.0), (-2.05, 1.35, 2.2), (2.9, 1.5, 2.1))): # hängende Teppiche
        f = T[i]; b.kasten(x, 6.45, .55, w, .02, hh, b.stoff(f, .97, schein=.4), 0); [b.klein(x, 6.438 - k * .001, .55 + q * 1.0, w - 2 * q, .001, hh - 2 * q, b.stoff(c, .97)) for k, (q, c) in enumerate(((.07, (.62, .52, .34)), (.10, T[(i + 1) % 5]), (.20, (.60, .50, .33)), (.225, f)))]
        for r in range(int((hh - .6) / .22)):
            for c in range(int((w - .6) / .2)): b.klein(x - w / 2 + .40 + c * .2, 6.432, .95 + r * .22, .10, .001, .10, b.stoff(T[(r + c + i) % 5] if (r + c) % 2 else (.62, .52, .34), .97), .785 if 0 else 0)
    [b.stab((-.65 + i * .20, 5.95 + (i % 2) * .16, 0), (-.65 + i * .20, 6.2 + (i % 2) * .16, 1.75 + .1 * (i % 3)), .085, b.stoff(T[i % 5], .97, schein=.4), 18) for i in range(7)]
    for i in range(6): b.kasten(-3.3 + b.r.uniform(-.02, .02), 3.8, i * .022, 2.0, 1.4, .021, b.stoff(T[i % 5], .97, schein=.4), .004, b.r.uniform(-.03, .03))
    b.moebel('cabinet.wood-modern', 1.0, 6.1, 0); b.tischlampe(.1, 6.1, .68, .5, 24, (.10, .25, .22)); b.moebel('decor.vase-brass', .8, 6.1, 0, .68); b.moebel('decor.vase-tall', 1.35, 6.1, 0, .68); b.moebel('decor.books', 1.85, 6.1, 20, .68); b.moebel('chair.arm-classic', -1.1, 3.9, 25); b.moebel('chair.arm-classic', 1.4, 3.5, -30); b.moebel('sofa.three-seat', 2.6, 4.9, -15, 0, .85); b.moebel('table.side-low', -.2, 3.9); b.tischlampe(-.2, 3.9, .55, .48, 22, (.45, .10, .06)); b.moebel('chair.lounge-midcentury', -1.9, 1.7, 160); b.moebel('bench.painted', 3.2, 1.7, 0); b.moebel('table.coffee-round', .6, 1.9, 0, 0, .8); b.moebel('decor.vase-ceramic', .6, 1.9, 0, .40, 1.0); b.moebel('ottoman.round', -.6, 1.4); b.moebel('shelf.display-oak', -4.0, 5.4, 60); b.moebel('decor.books', -4.0, 5.4, 60, .82)
    b.kasten(.35, 4.95, 0, .52, .32, 2.05, h, .012); b.kasten(.35, 4.95, 2.05, .60, .38, .10, h, .02); b.stab((.35, 4.785, 1.72), (.35, 4.775, 1.72), .19, b.stoff((.72, .68, .56), .5), 40); b.kasten(.35, 4.785, .45, .30, .004, .95, b.stoff((.02, .015, .01), .1), 0); b.stab((.35, 4.77, .62), (.35, 4.765, .62), .07, g, 24); b.stab((.35, 4.775, .70), (.35, 4.775, 1.30), .005, g); b.klein(.35, 4.77, 1.72, .012, .002, .15, h); b.klein(.395, 4.77, 1.715, .10, .002, .012, h)
    for i, (x, z, r) in enumerate(((1.95, 1.75, .16), (1.45, 2.05, .12), (1.95, 2.25, .10), (1.05, 1.80, .13), (.75, 2.2, .11))): b.stab((x, 6.47, z), (x, 6.42, z), r, (h, g, sw := b.stoff((.03, .03, .03), .4))[i % 3], 36); b.stab((x, 6.421, z), (x, 6.415, z), r * .86, b.stoff((.74, .72, .64), .5), 36); b.klein(x, 6.412, z, .008, .002, r * .65, sw); b.klein(x + r * .22, 6.412, z - .004, r * .45, .002, .009, sw)
    [b.bild(x, z, w, hh, 1, (.45, .32, .12)) for x, z, w, hh in ((2.4, 1.3, .7, .9), (3.4, 1.5, .5, .65), (4.4, 1.25, .8, .6))]; b.haengelampe('light.pendant-industrial', -2.6, 3.6, 2.0, .9, 46, (1, .72, .44)); b.haengelampe('light.pendant-modern', .3, 3.4, 2.05, 1.0, 42, (1, .72, .44)); b.haengelampe('light.pendant-industrial', 2.6, 3.4, 2.0, .9, 46, (1, .72, .44)); b.stehlampe(-3.9, 2.6, 1.55, 34); b.strahlerschiene(5.0, [-3.6, -2.05, 1.0, 2.9], 3.02, 70, lambda x: (x, 6.4, 1.5), (1, .78, .54)); b.punkt(0, 1.6, 2.7, 26, (1, .76, .52), .3); b.himmel(); return b
ALLE = dict(mode=mode, cafe=cafe, baeck=baeck, bar=bar, imbiss=imbiss, buch=buch, technik=technik, markt=markt, apo=apo, friseur=friseur, werk=werk, blumen=blumen, halle=halle, spiel=spiel, sport=sport, antik=antik)
