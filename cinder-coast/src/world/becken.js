// Öffnungen im Stadtboden: Decks und Schwimmbecken mit eigenem Boden und Wasserstand
import { Grid } from '../core/math.js';
export const loecher = [], lochGrid = new Grid(16);
// { x, z, yaw, hx, hz, b: Boden, b1: Boden am +x-Ende, w: Wasserspiegel, r: rund, netz: Loch ins Bodennetz schneiden, art, saat }
export function loch(o) { const q = { w: -1e9, b1: o.b, ...o, c: Math.cos(o.yaw), s: Math.sin(o.yaw) }, ex = Math.abs(q.hx * q.c) + Math.abs(q.hz * q.s), ez = Math.abs(q.hx * q.s) + Math.abs(q.hz * q.c); loecher.push(q); if (!q.nurBild) lochGrid.add(q, q.x - ex, q.z - ez, q.x + ex, q.z + ez); return q; }
export function lochAt(x, z) { const a = lochGrid.cell(x, z); if (!a) return null; let b = null; for (const q of a) { const dx = x - q.x, dz = z - q.z, u = dx * q.c - dz * q.s, v = dx * q.s + dz * q.c; if (q.r ? u * u + v * v < q.r * q.r : Math.abs(u) < q.hx && Math.abs(v) < q.hz) if (!b || q.w > b.w) { b = q; lochAt.y = q.b + (q.b1 - q.b) * (u / q.hx + 1) / 2; } } return b; }
