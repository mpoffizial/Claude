// Pflanzen-Atlas: in Blender fotografierte Zweige, Blätter und Blüten (tools/pflanzen). Farbe + Deckung, Normale + Lichtdurchlass
import * as THREE from 'three';
import { bildQuelle } from '../game/leute.js';
// Felder [u0, v0, u1, v1], v nach oben; 8 × 4 Felder
const R = (x, y, w = 1, h = 1) => [x / 8 + 0.0004, 1 - (y + h) / 4 + 0.0008, (x + w) / 8 - 0.0004, 1 - y / 4 - 0.0008];
export const LEAF = { laub: R(0, 0), laub2: R(1, 0), lorbeer: R(2, 0), lorbeer2: R(3, 0), jaca: R(4, 0), jaca2: R(5, 0), jacl: R(6, 0), hort: R(7, 0), feige: R(0, 1), feige2: R(1, 1), busch: R(2, 1), oleander: R(3, 1), boug: R(4, 1), rosette: R(5, 1), farn: R(6, 1), efeu: R(7, 1), palme: R(0, 2, 2, 0.5), palme2: R(0, 2.5, 2, 0.5), phoenix: R(2, 2, 2, 0.5), pinie: R(2, 2.5, 2, 0.5), banane: R(4, 2, 2, 0.5), agave: R(4, 2.5, 2, 0.5), blueten: R(6, 2), falllaub: R(7, 2), gras: R(0, 3), gras2: R(1, 3), wiese: R(2, 3), wiese2: R(3, 3), duene: R(4, 3), rebe: R(5, 3), busch2: R(6, 3), fieder8: R(7, 3) };
export const GRAS_HELL = 0.19; // mittlere Helligkeit des Grasfelds (linear)
export const uLaub = { tLf: { value: null }, tLn: { value: null } };
export async function ladeLaub(eng, q, onP) {
  const lade = async (n, srgb, w) => { const o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: 'flipY' }; if (w !== 4096) Object.assign(o, { resizeWidth: w, resizeHeight: w / 2, resizeQuality: 'high' }); const t = new THREE.Texture(await createImageBitmap(await bildQuelle(n), o)); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; onP?.(srgb ? 0.6 : 1); return t; };
  const [a, n] = await Promise.all([lade('laub_a', true, q === 'niedrig' ? 2048 : 4096), lade('laub_n', false, q === 'niedrig' || q === 'mittel' ? 2048 : 4096)]); uLaub.tLf.value = a; uLaub.tLn.value = n;
}
