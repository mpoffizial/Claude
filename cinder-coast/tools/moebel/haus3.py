# Hausteile III: Treppen und Handläufe, Villenmauern und Tore, Becken, Pergola, Rathaus, Zapfsäulen, Brunnen, Pavillon.
# Ursprung an der Wand (z = 0) bzw. auf dem Boden; Nennmaße werden im Spiel gedehnt (Bau.bauteil)
from stoff import *
from netz import sst
from haus1 import strang, ohren, aussen, viertel, schnecke, zy, bahn, beidseitig, gelaender, F_
ARTEN = 'stufe holm stabE'.split()
# ---------- Treppe: Blockstufe, Handlauf, Stab
def stufe(b): # Block bis ins Gelände mit überstehender Trittplatte; Ursprung unten hinten, Oberkante y = H
    w, H, D, L = .8, 1., .34, b.L; b.bauteil(w, .6, H, .2, .7, D, .06, .26); f = [.010, .008, 0][L]
    b.q((0, (H - .05) / 2, D / 2), (w - .025, (H - .05) / 2, D / 2 - .001), f, Mo.putz); b.q((0, H - .025, D / 2 + .012), (w, .025, D / 2 + .013), f, Mo.haust)
def holm(b): # Handlauf aus Rundstahl, 1 m, dehnbar entlang x
    b.bauteil(.5, .4); L = b.L; b.rohr([(-.5, 0, 0), (.5, 0, 0)], .019, Mo.lack2, [12, 8, 4][L]) if L < 2 else b.q((0, 0, 0), (.5, .017, .017), 0, Mo.lack2)
def stabE(b): # Vierkantstab mit Fußplatte und Zierknoten, 0,92 m
    H, L = .92, b.L; b.bauteil(.02, 9., H, .62, .84); b.q((0, H / 2, 0), (.0065, H / 2, .0065), 0, Mo.lack2)
    if L == 0: b.q((0, .004, 0), (.024, .004, .024), .002, Mo.lack2); b.kugel((0, .50, 0), .016, Mo.lack2, 8, 6, (1, 1.5, 1)); [b.q((0, y, 0), (.010, .005, .010), .002, Mo.lack2) for y in (.465, .535)]
