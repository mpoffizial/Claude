// Prozedurale Grundtexturen (kachelbar), beim Laden berechnet.
import * as THREE from 'three';
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// kachelbares Gradientenrauschen
function gridNoise(period, seed) {
  const r = rng(seed), gx = new Float32Array(period * period), gy = new Float32Array(period * period);
  for (let i = 0; i < period * period; i++) { const a = r() * 6.2831853; gx[i] = Math.cos(a); gy[i] = Math.sin(a); }
  return (x, y) => {
    const X = Math.floor(x), Y = Math.floor(y), fx = x - X, fy = y - Y, x0 = ((X % period) + period) % period, y0 = ((Y % period) + period) % period, x1 = (x0 + 1) % period, y1 = (y0 + 1) % period;
    const u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
    const a = gx[y0 * period + x0] * fx + gy[y0 * period + x0] * fy, b = gx[y0 * period + x1] * (fx - 1) + gy[y0 * period + x1] * fy;
    const c = gx[y1 * period + x0] * fx + gy[y1 * period + x0] * (fy - 1), d = gx[y1 * period + x1] * (fx - 1) + gy[y1 * period + x1] * (fy - 1);
    return (a + (b - a) * u) + ((c + (d - c) * u) - (a + (b - a) * u)) * v;
  };
}
export function noiseTexture(size = 512) {
  const oct = [4, 8, 16, 32, 64, 128].map((p, i) => gridNoise(p, 11 + i * 7)), data = new Uint8Array(size * size * 4);
  const cell = 18, r = rng(5), pts = Array.from({ length: cell * cell }, () => [r(), r()]);
  for (let y = 0, k = 0; y < size; y++) for (let x = 0; x < size; x++, k += 4) {
    const u = x / size, v = y / size, n = i => oct[i](u * (4 << i), v * (4 << i));
    const a = n(0) * .52 + n(1) * .27 + n(2) * .13 + n(3) * .07 + n(4) * .035, b = n(2) * .5 + n(3) * .3 + n(4) * .2, c = n(4) * .55 + n(5) * .45;
    let w = 9; const cx = u * cell, cy = v * cell, ix = Math.floor(cx), iy = Math.floor(cy);
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const p = pts[((iy + j + cell) % cell) * cell + (ix + i + cell) % cell]; w = Math.min(w, Math.hypot(ix + i + p[0] - cx, iy + j + p[1] - cy)); }
    data[k] = Math.max(0, Math.min(255, 127.5 + a * 235)); data[k + 1] = Math.max(0, Math.min(255, 127.5 + b * 210)); data[k + 2] = Math.max(0, Math.min(255, 127.5 + c * 200)); data[k + 3] = Math.min(255, w * 230);
  }
  const t = new THREE.DataTexture(data, size, size, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}
