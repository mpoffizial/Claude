# Setzt alle Felder zum Pflanzen-Atlas zusammen: laub_a (Farbe + Deckung) und laub_n (Normale x, y, Lichtdurchlass)
# Aufruf: atlas.py rechne <Felder…>   rechnet Einzelbilder;   atlas.py binde   fügt zusammen
import arten; from bau import *; import cv2
from PIL import Image
AUS = os.environ['AUS_PF']; C = 512
# Name: (Funktion, Saat, Spalte, Zeile, Breite in Feldern, Höhe in Feldern)
FELD = {'laub': ('laub', 3, 0, 0, 1, 1), 'laub2': ('laub', 8, 1, 0, 1, 1), 'lorbeer': ('lorbeer', 4, 2, 0, 1, 1), 'lorbeer2': ('lorbeer', 9, 3, 0, 1, 1), 'jaca': ('jaca', 5, 4, 0, 1, 1), 'jaca2': ('jaca', 6, 5, 0, 1, 1), 'jacl': ('jacl', 7, 6, 0, 1, 1), 'hort': ('hort', 2, 7, 0, 1, 1),
 'feige': ('feige', 3, 0, 1, 1, 1), 'feige2': ('feige', 5, 1, 1, 1, 1), 'busch': ('busch', 3, 2, 1, 1, 1), 'oleander': ('oleander', 3, 3, 1, 1, 1), 'boug': ('boug', 3, 4, 1, 1, 1), 'rosette': ('rosette', 3, 5, 1, 1, 1), 'farn': ('farn', 3, 6, 1, 1, 1), 'efeu': ('efeu', 3, 7, 1, 1, 1),
 'palme': ('palme', 3, 0, 2, 2, .5), 'palme2': ('palme', 7, 0, 2.5, 2, .5), 'phoenix': ('phoenix', 3, 2, 2, 2, .5), 'pinie': ('pinie', 3, 2, 2.5, 2, .5), 'banane': ('banane', 3, 4, 2, 2, .5), 'agave': ('agave', 3, 4, 2.5, 2, .5), 'blueten': ('blueten', 3, 6, 2, 1, 1), 'falllaub': ('falllaub', 3, 7, 2, 1, 1),
 'gras': ('gras', 3, 0, 3, 1, 1), 'gras2': ('gras', 9, 1, 3, 1, 1), 'wiese': ('wiese', 3, 2, 3, 1, 1), 'wiese2': ('wiese', 6, 3, 3, 1, 1), 'duene': ('duene', 3, 4, 3, 1, 1), 'rebe': ('rebe', 3, 5, 3, 1, 1), 'busch2': ('busch', 8, 6, 3, 1, 1), 'fieder8': ('fieder8', 3, 7, 3, 1, 1)}
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def fuelle(F, a, n=9): # Farbe in durchsichtige Stellen ziehen
    w = np.clip(a, 0, 1)[..., None] ** 1.5; P = [(F * w, w)]
    for _ in range(n): f, g = P[-1]; h = (max(1, f.shape[0] // 2), max(1, f.shape[1] // 2)); P.append((cv2.resize(f, h[::-1], interpolation=cv2.INTER_AREA).reshape(*h, -1), cv2.resize(g, h[::-1], interpolation=cv2.INTER_AREA).reshape(*h, 1)))
    x = P[-1][0] / np.maximum(P[-1][1], 1e-6)
    for f, g in P[-2::-1]: x = cv2.resize(x, f.shape[1::-1], interpolation=cv2.INTER_LINEAR).reshape(f.shape); k = np.clip(g * 1.2, 0, 1); x = np.where(g > 1e-5, f / np.maximum(g, 1e-6), 0) * k + x * (1 - k)
    return x
if sys.argv[1] == 'rechne':
    s = szene(); M = {k: werkstoff(k, k) for k in ('farbe', 'normale', 'schatten', 'dicke')}
    for n in sys.argv[2:]:
        if n == 'hecke': fn, sa, w, h = 'hecke', 3, 2, 2
        else: fn, sa, _, _, w, h = FELD[n]
        z, bw, bh = getattr(arten, fn)(sa); px, py = int(C * w), int(C * h); r = rechne(s, M, z, bw, bw * py / px, px, py, f'{AUS}{n}_'); np.savez_compressed(f'{AUS}{n}.npz', f=r[0].astype(np.float16), a=r[1].astype(np.float16), n=r[2].astype(np.float16), o=r[3].astype(np.float16), d=r[4].astype(np.float16)); print(n, 'Flächen', z.n, 'Deckung', round(float((r[1] > .5).mean()), 3), 'Farbe', (r[0][r[1] > .5] * (r[3][r[1] > .5] ** .7)[:, None]).mean(0).round(3), flush=True)
else:
    W, H = 8 * C, 4 * C; A = np.zeros((H, W, 4), np.uint8); N = np.zeros((H, W, 3), np.uint8); mittel = {}
    for n, (_, _, x, y, w, h) in FELD.items():
        f = AUS + n + '.npz'
        if not os.path.exists(f): print('fehlt', n); continue
        q = np.load(f); a = q['a'].astype(np.float32); o = q['o'].astype(np.float32); f = q['f'].astype(np.float32) * (.18 + .82 * o[..., None] ** .9); m = f[a > .5].mean(0); mittel[n] = m; F = fuelle(f, a); K = fuelle(q['n'].astype(np.float32), a); K /= np.linalg.norm(K, axis=-1, keepdims=True); D = fuelle(q['d'].astype(np.float32)[..., None], a)[..., 0]; X, Y = int(x * C), int(y * C); ph, pw = a.shape; b = 0 if n == 'fieder8' else 2
        if b: a[:b] = a[-b:] = 0; a[:, :b] = a[:, -b:] = 0
        A[Y:Y + ph, X:X + pw] = np.dstack([np.round(srgb(np.clip(F, 0, 1)) * 255), np.round(np.clip(a, 0, 1) * 255)]); N[Y:Y + ph, X:X + pw] = np.dstack([np.round((K[..., 0] * .5 + .5) * 255), np.round((K[..., 1] * .5 + .5) * 255), np.round(np.clip(D, 0, 1) * 255)])
    Image.fromarray(A, 'RGBA').save(AUS + 'laub_a.webp', quality=84, method=6, exact=True, alpha_quality=90); Image.fromarray(N, 'RGB').save(AUS + 'laub_n.webp', quality=80, method=6); print({k: (os.path.getsize(AUS + k) // 1024) for k in ('laub_a.webp', 'laub_n.webp')}); print({k: v.round(3).tolist() for k, v in mittel.items()})
    bg = np.array([200, 205, 210]); a = A[..., 3:] / 255; Image.fromarray((A[..., :3] * a + bg * (1 - a)).astype(np.uint8)).resize((2048, 1024), Image.LANCZOS).save(AUS + 'schau.jpg', quality=90)
