// Räder: Reifen + Felge als SDF (Achse = x, Außenseite +x), Normmaß Radius 0.335, Breite 0.216
import { M } from './carkit.mjs';
import { surfaceNets, project, cut, finish, simplify, snapEdges } from './mesher.mjs';
import { box2, smin, smax, cylX, clamp } from './sdf.mjs';
const { abs, max, min, hypot: hyp, atan2, cos, sin, PI } = Math;
const sector = (y, z, n, off = 0) => { const a = atan2(z, y) + off, s = 2 * PI / n, b = ((a % s) + s * 1.5) % s - s / 2, r = hyp(y, z); return [r * cos(b), r * sin(b)]; };
const tire = (x, r, y, z, lug) => {
  let d = box2(r, x, 0.2835, 0, 0.0515, 0.108, 0.034);
  if (lug) { const a = atan2(z, y); const p = sin(a * 20 + (x > 0 ? 0 : PI)) * 0.5 + 0.5; d += r > 0.31 ? (p > 0.55 ? 0 : 0.011) * clamp((abs(x) - 0.012) / 0.01, 0, 1) : 0; }
  else for (const g of [0.02, 0.062]) d = max(d, -box2(r, abs(x), 0.336, g, 0.0075, 0.0042));
  return d;
};
const barrel = (x, r) => max(box2(r, x, 0.226, 0.004, 0.0165, 0.1, 0.006), -box2(r, x, 0.2, 0.09, 0.02, 0.07));
const RIMS = {
  sport: (x, y, z, r) => { const [u, v] = sector(y, z, 5); const xs = 0.074 - 0.03 * (1 - r / 0.22) ** 2; const f = max(abs(abs(v) - (0.008 + u * 0.13)) - (0.0125 - r * 0.014), abs(x - xs) - 0.013, r - 0.226); return smin(f, max(r - 0.05, abs(x - 0.045) - 0.024), 0.018); },
  multi: (x, y, z, r) => { const [u, v] = sector(y, z, 10); const xs = 0.08 - 0.025 * (1 - r / 0.22); const f = max(abs(v) - (0.0085 + 0.004 * r / 0.2), abs(x - xs) - 0.011, r - 0.226); return smin(f, max(r - 0.052, abs(x - 0.055) - 0.024), 0.014); },
  steel: (x, y, z, r) => { const [u, v] = sector(y, z, 9); const xs = 0.062 - 0.022 * cos(r * 24); let f = max(abs(x - xs) - 0.007, r - 0.226); f = smax(f, 0.021 - hyp(u - 0.168, v), 0.008); return smin(f, max(r - 0.062, abs(x - 0.05) - 0.03 * (1 - (r / 0.09) ** 2)), 0.012); },
  offroad: (x, y, z, r) => { const [u, v] = sector(y, z, 6); const xs = 0.052 + 0.04 * (r / 0.22) ** 2; const f = max(abs(v) - (0.034 - 0.05 * abs(u - 0.12)), abs(x - xs) - 0.016, r - 0.226); return smin(f, max(r - 0.055, abs(x - 0.05) - 0.034), 0.015); },
  truck: (x, y, z, r) => { const [u, v] = sector(y, z, 10); let f = max(abs(x - (0.02 + 0.06 * (r > 0.12 ? 0 : 1))) - 0.012, r - 0.226); f = smin(f, max(abs(r - 0.12) - 0.012, abs(x - 0.05) - 0.04), 0.01); f = min(f, max(hyp(u - 0.09, v) - 0.011, abs(x - 0.095) - 0.014)); return smin(f, max(r - 0.045, abs(x - 0.09) - 0.03), 0.008); },
  mag: (x, y, z, r) => { const [u, v] = sector(y, z, 5); const xs = 0.075 - 0.025 * (1 - r / 0.2); const f = max(abs(v) - (0.02 + 0.09 * u * u * 4), abs(x - xs) - 0.014, r - 0.226); return smin(f, max(r - 0.058, abs(x - 0.055) - 0.03), 0.02); },
};
export function bakeWheel(kind, lod = 0) {
  const c = lod ? 0.02 : 0.0088, lug = kind === 'offroad', rim = RIMS[kind];
  const T = (x, y, z) => tire(x, hyp(y, z), y, z, lug), R = (x, y, z) => { const r = hyp(y, z); return min(barrel(x, r), rim(x, y, z, r)); }, B = (x, y, z) => { const r = hyp(y, z); return min(box2(r, x, 0.09, -0.012, 0.075, 0.011, 0.002), max(r - 0.226, abs(x + 0.07) - 0.008)); };
  const f = (x, y, z) => min(T(x, y, z), R(x, y, z), B(x, y, z));
  const m = surfaceNets(f, [-0.125, -0.35, -0.35], [0.125, 0.35, 0.35], c);
  if (!lod) snapEdges(m, [[T, R], [R, B]], c); project(m, f, c); cut(m, (x, y, z) => T(x, y, z) - R(x, y, z), f, c); cut(m, (x, y, z) => R(x, y, z) - B(x, y, z), f, c);
  const mat = kind === 'mag' ? M.chrome : M.rim;
  const g = finish(m, f, (x, y, z, nx) => { const t = T(x, y, z), r = R(x, y, z), b = B(x, y, z); return t < r && t < b ? M.rubber : r < b ? mat : (x < -0.05 ? M.dark : M.brake); }, c, { aoDist: [0.012, 0.03, 0.07] });
  return simplify(g, lod ? 340 : 2400, lod ? 0.08 : 0.02, 0.12);
}
export const WHEELS = Object.keys(RIMS);
