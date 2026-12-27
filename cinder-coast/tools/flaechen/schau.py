# Probebild: Oberflächen im Streiflicht nebeneinander (eigene kleine Beleuchtung)
import sys, os, numpy as np, cv2
from PIL import Image
AUS = os.environ.get('AUS_FL', '/tmp/flaechen/'); aus, namen = sys.argv[1], sys.argv[2:]; Z = 640; o = []
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
for n in namen:
    k = 1.0
    if ':' in n: n, k = n.split(':'); k = float(k)
    a = np.asarray(Image.open(AUS + n + '_a.webp').convert('RGBA')).astype(np.float32) / 255; m = np.asarray(Image.open(AUS + n + '_n.webp').convert('RGBA')).astype(np.float32) / 255; F = lin(a[..., :3]); N = np.dstack([m[..., 0] * 2 - 1, m[..., 1] * 2 - 1]); z = np.sqrt(np.clip(1 - (N ** 2).sum(-1), 0, 1)); N = np.dstack([N, z]); L = np.array([-.55, .45, .7]); L /= np.linalg.norm(L); V = np.array([0, -.35, .94]); H = L + V; H /= np.linalg.norm(H)
    d = np.clip((N * L).sum(-1), 0, 1); r = np.clip(m[..., 2], .05, 1) ** 2; nh = np.clip((N * H).sum(-1), 0, 1); s = r * r / (3.14 * ((nh * nh * (r * r - 1) + 1) ** 2) + 1e-6) * .04 * .25; I = F * (d * 3.0 + .85 * m[..., 3])[..., None] + (s * d * 3)[..., None]
    I = 1 - np.exp(-I * 1.15); I = np.tile(I, (2, 2, 1)) if k < 1 else I; I = cv2.resize(I.astype(np.float32), (Z, Z), interpolation=cv2.INTER_AREA) if k <= 1 else I[:int(I.shape[0] / k), :int(I.shape[1] / k)]; I = cv2.resize(I, (Z, Z), interpolation=cv2.INTER_AREA); I = np.uint8(srgb(I) * 255); I = cv2.putText(I.copy(), n, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, .8, (255, 255, 0), 2); o.append(I)
w = min(3, len(o)); 
while len(o) % w: o.append(np.zeros_like(o[0]))
Image.fromarray(np.vstack([np.hstack(o[i:i + w]) for i in range(0, len(o), w)])).save(aus, quality=90)
