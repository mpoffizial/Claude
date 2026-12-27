// Kleine Mathe-Helfer (ohne Three.js, damit Welt und Physik auch in Tests laufen)
export const PI = Math.PI, TAU = PI * 2, RAD = PI / 180;
export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const sstep = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
export const hyp = (a, b) => Math.sqrt(a * a + b * b);
export const hyp3 = (a, b, c) => Math.sqrt(a * a + b * b + c * c);
export const wrap = a => { a = (a + PI) % TAU; return a < 0 ? a + PI : a - PI; };
export const damp = (a, b, k, dt) => b + (a - b) * Math.exp(-k * dt);
export const dampA = (a, b, k, dt) => a + wrap(b - a) * (1 - Math.exp(-k * dt));
export const approach = (a, b, d) => (a < b ? Math.min(a + d, b) : Math.max(a - d, b));
export const sq = v => v * v;
export function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; const f = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; for (let i = 0; i < 6; i++) f(); f.r = (a, b) => a + f() * (b - a); f.i = (a, b) => Math.floor(a + f() * (b - a + 1)); f.pick = a => a[Math.floor(f() * a.length)]; f.chance = p => f() < p; return f; }
export const hash2 = (x, y) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function vnoise(x, y) { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return lerp(lerp(hash2(i, j), hash2(i + 1, j), a), lerp(hash2(i, j + 1), hash2(i + 1, j + 1), a), b) * 2 - 1; }
export function fbm(x, y, o = 4, g = 0.5) { let s = 0, a = 1, n = 0; for (let i = 0; i < o; i++) { s += a * vnoise(x, y); n += a; a *= g; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; } return s / n; }
export function ridge(x, y, o = 4) { let s = 0, a = 1, n = 0; for (let i = 0; i < o; i++) { s += a * (1 - Math.abs(vnoise(x, y))); n += a; a *= 0.5; x = x * 2.07 + 31.3; y = y * 2.07 + 5.1; } return s / n; }
export const pick = a => a[Math.floor(Math.random() * a.length)];
export const rnd = (a = 0, b = 1) => a + Math.random() * (b - a);
// Räumliches Raster für schnelle Umkreissuche
export class Grid { constructor(size) { this.s = size; this.m = new Map(); } key(i, j) { return (i + 5000) * 10007 + j + 5000; }
  add(o, x0, z0, x1 = x0, z1 = z0) { const s = this.s; for (let i = Math.floor(x0 / s); i <= Math.floor(x1 / s); i++) for (let j = Math.floor(z0 / s); j <= Math.floor(z1 / s); j++) { const k = this.key(i, j); let a = this.m.get(k); if (!a) this.m.set(k, a = []); a.push(o); } }
  remove(o, x0, z0, x1 = x0, z1 = z0) { const s = this.s; for (let i = Math.floor(x0 / s); i <= Math.floor(x1 / s); i++) for (let j = Math.floor(z0 / s); j <= Math.floor(z1 / s); j++) { const a = this.m.get(this.key(i, j)); if (a) { const q = a.indexOf(o); if (q >= 0) a.splice(q, 1); } } }
  cell(x, z) { return this.m.get(this.key(Math.floor(x / this.s), Math.floor(z / this.s))); }
  each(x0, z0, x1, z1, f) { const s = this.s; for (let i = Math.floor(x0 / s); i <= Math.floor(x1 / s); i++) for (let j = Math.floor(z0 / s); j <= Math.floor(z1 / s); j++) { const a = this.m.get(this.key(i, j)); if (a) for (const o of a) f(o); } }
}
