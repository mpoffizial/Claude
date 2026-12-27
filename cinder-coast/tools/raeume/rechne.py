# Rechnet Räume: rechne.py <vorschau|gut|hinten> <Namen…>; Ergebnis je Raum: $AUS_RA/<name>.npz (Tageslicht, Lampenlicht, Tiefe)
# hinten = halbe Größe ohne frei stehende Möbel, für die Stellen, die sie im Hauptbild verdecken
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zimmer
try: import laeden
except ImportError: laeden = None
from PIL import Image
AUS = os.environ['AUS_RA']; art = sys.argv[1]; A = dict(zimmer.ALLE); L = dict(laeden.ALLE) if laeden else {}
for n in sys.argv[2:]:
    t = time.time(); b = (A | L)[n](); breit = n in L; px, py = {'gut': ((1024 if breit else 512), 512), 'hinten': ((512 if breit else 256), 256)}.get(art, ((720 if breit else 420), (244 if breit else 275))); E = b.aufnahme(AUS + n + art[0], px, py, int(os.environ.get('PROBEN', {'gut': 44 if breit else 60, 'hinten': 40}.get(art, 14))), art == 'hinten')
    np.savez_compressed(f'{AUS}{n}{dict(gut="", hinten="_h").get(art, "_v")}.npz', **{k: v.astype(np.float16) for k, v in E.items()}); q = lambda x, k: (np.clip(1 - np.exp(-x * k), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); m = np.concatenate([q(E['tag'], 1.6), q(E['lampe'], 2.2)] + ([] if breit else [np.repeat((E['tiefe'] * 255).astype(np.uint8)[..., None], 3, 2)]), 0 if breit else 1); Image.fromarray(m).save(f'{AUS}{n}{"_h" if art == "hinten" else ""}.jpg', quality=88); print(n, round(time.time() - t, 1), 's  Tag', E['tag'].mean().round(3), 'Lampe', E['lampe'].mean().round(3), 'Objekte', len(b.sc.collection.objects), flush=True)
