// SDF -> Dreiecksnetz: Surface Nets, exakte Projektion, saubere Materialgrenzen, Vereinfachung, Verpackung.
import { MeshoptSimplifier } from 'meshoptimizer';
await MeshoptSimplifier.ready;

export function surfaceNets(sdf, min, max, cell) {
  const nx = Math.ceil((max[0] - min[0]) / cell) + 1, ny = Math.ceil((max[1] - min[1]) / cell) + 1, nz = Math.ceil((max[2] - min[2]) / cell) + 1;
  const val = new Float32Array(nx * ny * nz).fill(1e3);
  const B = 6, reach = B * cell * 0.5 * Math.sqrt(3) * 2.4 + cell; // Blöcke weit weg von der Oberfläche überspringen
  const id = (i, j, k) => i + nx * (j + ny * k);
  for (let bk = 0; bk < nz; bk += B) for (let bj = 0; bj < ny; bj += B) for (let bi = 0; bi < nx; bi += B) {
    const c = sdf(min[0] + (bi + B / 2) * cell, min[1] + (bj + B / 2) * cell, min[2] + (bk + B / 2) * cell);
    const skip = Math.abs(c) > reach, fill = c < 0 ? -1e3 : 1e3;
    for (let k = bk; k < Math.min(bk + B, nz); k++) for (let j = bj; j < Math.min(bj + B, ny); j++) for (let i = bi; i < Math.min(bi + B, nx); i++)
      val[id(i, j, k)] = skip ? fill : sdf(min[0] + i * cell, min[1] + j * cell, min[2] + k * cell);
  }
  const vid = new Int32Array(nx * ny * nz).fill(-1), pos = [], idx = [], org = [];
  const C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]];
  const E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  const v = new Float64Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let m = 0;
    for (let c = 0; c < 8; c++) { v[c] = val[id(i + C[c][0], j + C[c][1], k + C[c][2])]; if (v[c] < 0) m |= 1 << c; }
    if (m === 0 || m === 255) continue;
    let x = 0, y = 0, z = 0, n = 0;
    for (const [a, b] of E) {
      if ((v[a] < 0) === (v[b] < 0)) continue;
      const t = v[a] / (v[a] - v[b]);
      x += C[a][0] + (C[b][0] - C[a][0]) * t; y += C[a][1] + (C[b][1] - C[a][1]) * t; z += C[a][2] + (C[b][2] - C[a][2]) * t; n++;
    }
    vid[id(i, j, k)] = pos.length / 3; org.push(min[0] + i * cell, min[1] + j * cell, min[2] + k * cell);
    pos.push(min[0] + (i + x / n) * cell, min[1] + (j + y / n) * cell, min[2] + (k + z / n) * cell);
  }
  const quad = (a, b, c, d, flip) => {
    if (a < 0 || b < 0 || c < 0 || d < 0) return;
    const D = (p, q) => (pos[p * 3] - pos[q * 3]) ** 2 + (pos[p * 3 + 1] - pos[q * 3 + 1]) ** 2 + (pos[p * 3 + 2] - pos[q * 3 + 2]) ** 2;
    if (flip) [b, d] = [d, b];
    if (D(a, c) < D(b, d)) idx.push(a, b, c, a, c, d); else idx.push(a, b, d, b, c, d);
  };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = val[id(i, j, k)] < 0;
    if (s !== val[id(i + 1, j, k)] < 0) quad(vid[id(i, j - 1, k - 1)], vid[id(i, j, k - 1)], vid[id(i, j, k)], vid[id(i, j - 1, k)], !s);
    if (s !== val[id(i, j + 1, k)] < 0) quad(vid[id(i - 1, j, k - 1)], vid[id(i - 1, j, k)], vid[id(i, j, k)], vid[id(i, j, k - 1)], !s);
    if (s !== val[id(i, j, k + 1)] < 0) quad(vid[id(i - 1, j - 1, k)], vid[id(i, j - 1, k)], vid[id(i, j, k)], vid[id(i - 1, j, k)], !s);
  }
  return { pos, idx, org };
}

const g3 = [0, 0, 0];
export function grad(f, x, y, z, e, out = g3) {
  out[0] = f(x + e, y, z) - f(x - e, y, z); out[1] = f(x, y + e, z) - f(x, y - e, z); out[2] = f(x, y, z + e) - f(x, y, z - e);
  return out;
}
// Punkte exakt auf die Oberfläche ziehen (gedämpftes Newton-Verfahren)
export function project(m, sdf, cell, it = 4) {
  const p = m.pos, e = cell * 0.12;
  for (let i = 0; i < p.length; i += 3) for (let n = 0; n < it; n++) {
    if (m.fix && m.fix[i / 3]) break;
    const d = sdf(p[i], p[i + 1], p[i + 2]);
    if (Math.abs(d) < 1e-5) break;
    const g = grad(sdf, p[i], p[i + 1], p[i + 2], e), l2 = (g[0] ** 2 + g[1] ** 2 + g[2] ** 2) / (4 * e * e);
    if (l2 < 1e-4) break;
    const s = Math.max(-cell * 0.5, Math.min(cell * 0.5, d / Math.sqrt(l2))) / (Math.sqrt(l2) * 2 * e);
    p[i] -= g[0] * s; p[i + 1] -= g[1] * s; p[i + 2] -= g[2] * s;
  }
  return m;
}
// Enthält die Zelle eines Punktes eine scharfe Kante (Schnitt der Flächen A = 0 und B = 0), kommt der Punkt exakt auf die Kante
export function snapEdges(m, edges, cell, tol = 0.12) {
  const p = m.pos, n = p.length / 3, e = cell * 0.05; m.fix = new Uint8Array(n);
  for (const [A, B] of edges) for (let i = 0; i < n; i++) {
    if (m.fix[i]) continue;
    let x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2];
    if (Math.abs(A(x, y, z)) > cell * 1.8 || Math.abs(B(x, y, z)) > cell * 1.8) continue;
    for (let q = 0; q < 7; q++) {
      const a = A(x, y, z), b = B(x, y, z), g = grad(A, x, y, z, e, [0, 0, 0]).map(v => v / (2 * e)), h = grad(B, x, y, z, e, [0, 0, 0]).map(v => v / (2 * e));
      const gg = g[0] ** 2 + g[1] ** 2 + g[2] ** 2, hh = h[0] ** 2 + h[1] ** 2 + h[2] ** 2, gh = g[0] * h[0] + g[1] * h[1] + g[2] * h[2], D = gg * hh - gh * gh;
      if (!(D > 0.01 * gg * hh)) { x = NaN; break; }
      const s = (a * hh - b * gh) / D, t = (b * gg - a * gh) / D;
      x -= g[0] * s + h[0] * t; y -= g[1] * s + h[1] * t; z -= g[2] * s + h[2] * t;
    }
    const o = m.org, k = cell * tol;
    if (x >= o[i * 3] - k && x <= o[i * 3] + cell + k && y >= o[i * 3 + 1] - k && y <= o[i * 3 + 1] + cell + k && z >= o[i * 3 + 2] - k && z <= o[i * 3 + 2] + cell + k) { p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; m.fix[i] = 1; }
  }
  return m;
}
// Netz entlang g = 0 sauber auftrennen (für scharfe Materialgrenzen wie Fensterkanten)
export function cut(m, g, sdf, cell, snap = 0.22) {
  const p = m.pos, n = p.length / 3, gv = new Array(n), out = []; m.ex = m.ex || []; // ex: Punkt liegt exakt auf einer Schnittlinie
  for (let i = 0; i < n; i++) {
    let v = g(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]);
    if (m.fix && m.fix[i] && Math.abs(v) < cell * 0.04) v = 0;
    if (Math.abs(v) < cell * snap && Math.abs(v) > 1e-7 && !(m.fix && m.fix[i])) { // nahe Punkte direkt auf die Grenze schieben
      let x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2], ok = true;
      for (let q = 0; q < 3; q++) {
        const e = cell * 0.05, a = grad(g, x, y, z, e, [0, 0, 0]), b = grad(sdf, x, y, z, e, [0, 0, 0]);
        const bl = Math.hypot(...b) || 1; const dn = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (bl * bl);
        const t = [a[0] - b[0] * dn, a[1] - b[1] * dn, a[2] - b[2] * dn], tl = t[0] ** 2 + t[1] ** 2 + t[2] ** 2;
        if (tl < 1e-12) { ok = false; break; }
        const s = g(x, y, z) * 2 * e / tl;
        x -= t[0] * s; y -= t[1] * s; z -= t[2] * s;
      }
      if (ok && Math.hypot(x - p[i * 3], y - p[i * 3 + 1], z - p[i * 3 + 2]) < cell * 0.4) { p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = z; v = 0; }
    }
    gv[i] = Math.abs(v) < 1e-7 ? 0 : v;
  }
  const cache = new Map();
  const mid = (a, b) => {
    const key = a < b ? a * 4294967 + b : b * 4294967 + a; let r = cache.get(key); if (r !== undefined) return r;
    let lo = 0, hi = 1; const sa = gv[a] > 0;
    const P = t => [p[a * 3] + (p[b * 3] - p[a * 3]) * t, p[a * 3 + 1] + (p[b * 3 + 1] - p[a * 3 + 1]) * t, p[a * 3 + 2] + (p[b * 3 + 2] - p[a * 3 + 2]) * t];
    for (let q = 0; q < 14; q++) { const t = (lo + hi) / 2; if (g(...P(t)) > 0 === sa) lo = t; else hi = t; }
    r = p.length / 3; p.push(...P((lo + hi) / 2)); gv.push(0); cache.set(key, r); return r;
  };
  for (let i = 0; i < m.idx.length; i += 3) {
    let a = m.idx[i], b = m.idx[i + 1], c = m.idx[i + 2];
    const sg = v => (gv[v] > 0 ? 1 : gv[v] < 0 ? -1 : 0);
    if (Math.max(sg(a), sg(b), sg(c)) - Math.min(sg(a), sg(b), sg(c)) < 2) { out.push(a, b, c); continue; }
    if (sg(a) === 0 || sg(b) === 0 || sg(c) === 0) {
      while (sg(a) !== 0) [a, b, c] = [b, c, a];
      const q = mid(b, c); out.push(a, b, q, a, q, c); continue;
    }
    while (!(sg(b) === sg(c) && sg(a) !== sg(b))) [a, b, c] = [b, c, a];
    const q = mid(a, b), r = mid(a, c); out.push(a, q, r, q, b, c, q, c, r);
  }
  for (let i = 0; i < gv.length; i++) if (gv[i] === 0) m.ex[i] = 1; m.idx = out; return m;
}
// Materialgrenzen ohne exakten Schnitt glätten: Randpunkte wandern auf der Oberfläche zur Mitte ihrer beiden Nachbarn (Taubin, schrumpft nicht)
function smoothBorders(m, tm, sdf, cell, it = 14) {
  const p = m.pos, E = new Map(), N = new Map();
  for (let i = 0; i < m.idx.length; i += 3) for (let k = 0; k < 3; k++) { const a = m.idx[i + k], b = m.idx[i + (k + 1) % 3], key = a < b ? a * 16777216 + b : b * 16777216 + a, e = E.get(key); if (e === undefined) E.set(key, tm[i / 3]); else if (e !== tm[i / 3] && e >= 0 && tm[i / 3] >= 0) { if (!N.has(a)) N.set(a, []); if (!N.has(b)) N.set(b, []); N.get(a).push(b); N.get(b).push(a); } }
  const V = [...N.keys()].filter(v => N.get(v).length === 2 && !(m.fix && m.fix[v]) && !(m.ex && m.ex[v])); if (!V.length) return; const o = new Map(V.map(v => [v, [p[v * 3], p[v * 3 + 1], p[v * 3 + 2]]])), e = cell * 0.12;
  for (let s = 0; s < it; s++) for (const k of [0.5, -0.52]) { const q = V.map(v => { const [a, b] = N.get(v); return [0, 1, 2].map(c => p[v * 3 + c] + k * ((p[a * 3 + c] + p[b * 3 + c]) / 2 - p[v * 3 + c])); }); V.forEach((v, i) => { for (let c = 0; c < 3; c++) p[v * 3 + c] = q[i][c]; }); }
  for (const v of V) { const a = o.get(v); let d = [0, 1, 2].map(c => p[v * 3 + c] - a[c]); const l = Math.hypot(...d), M = cell * 0.75; if (l > M) d = d.map(c => c * M / l); for (let c = 0; c < 3; c++) p[v * 3 + c] = a[c] + d[c]; for (let n = 0; n < 3; n++) { const f = sdf(p[v * 3], p[v * 3 + 1], p[v * 3 + 2]), g = grad(sdf, p[v * 3], p[v * 3 + 1], p[v * 3 + 2], e, [0, 0, 0]), l2 = (g[0] ** 2 + g[1] ** 2 + g[2] ** 2) / (4 * e * e); if (l2 < 1e-4) break; const s = Math.max(-cell * 0.4, Math.min(cell * 0.4, f / Math.sqrt(l2))) / (Math.sqrt(l2) * 2 * e); for (let c = 0; c < 3; c++) p[v * 3 + c] -= g[c] * s; } }
}
// Endgültiges Netz: Normalen + Umgebungsverdeckung aus dem SDF, Material je Dreieck, Punkte an Materialkanten verdoppelt
export function finish(m, sdf, matOf, cell, { ne = null, aoSdf = sdf, aoScale = 1, aoDist = [0.02, 0.05, 0.11, 0.22], ground = false, smooth = true } = {}) {
  const p = m.pos, map = new Map(), P = [], N = [], M = [], A = [], I = []; const e = ne || cell * 0.25;
  const nrm = (x, y, z) => { const g = grad(sdf, x, y, z, e, [0, 0, 0]), l = Math.hypot(...g) || 1; return [g[0] / l, g[1] / l, g[2] / l]; };
  const tm = new Int16Array(m.idx.length / 3).fill(-1);
  for (let i = 0; i < m.idx.length; i += 3) {
    const t = [m.idx[i], m.idx[i + 1], m.idx[i + 2]];
    const ax = p[t[1] * 3] - p[t[0] * 3], ay = p[t[1] * 3 + 1] - p[t[0] * 3 + 1], az = p[t[1] * 3 + 2] - p[t[0] * 3 + 2];
    const bx = p[t[2] * 3] - p[t[0] * 3], by = p[t[2] * 3 + 1] - p[t[0] * 3 + 1], bz = p[t[2] * 3 + 2] - p[t[0] * 3 + 2];
    const X = ay * bz - az * by, Y = az * bx - ax * bz, Z = ax * by - ay * bx, L = Math.hypot(X, Y, Z);
    if (L < 1e-9) continue;
    const cx = (p[t[0] * 3] + p[t[1] * 3] + p[t[2] * 3]) / 3, cy = (p[t[0] * 3 + 1] + p[t[1] * 3 + 1] + p[t[2] * 3 + 1]) / 3, cz = (p[t[0] * 3 + 2] + p[t[1] * 3 + 2] + p[t[2] * 3 + 2]) / 3;
    tm[i / 3] = matOf(cx, cy, cz, X / L, Y / L, Z / L);
  }
  if (smooth) smoothBorders(m, tm, sdf, cell);
  for (let i = 0; i < m.idx.length; i += 3) {
    const t = [m.idx[i], m.idx[i + 1], m.idx[i + 2]], mat = tm[i / 3];
    if (mat < 0) continue;
    for (const v of t) {
      const key = v * 64 + mat; let q = map.get(key);
      if (q === undefined) {
        q = P.length / 3; map.set(key, q);
        const x = p[v * 3], y = p[v * 3 + 1], z = p[v * 3 + 2], n = nrm(x, y, z);
        let ao = 0, w = 1, W = 0;
        for (const h of aoDist) { let d = aoSdf(x + n[0] * h, y + n[1] * h, z + n[2] * h); if (ground) d = Math.min(d, y + n[1] * h); ao += w * clamp01((h - d) / h); W += w; w *= 0.8; }
        P.push(x, y, z); N.push(...n); M.push(mat); A.push(1 - clamp01(ao / W * aoScale));
      }
      I.push(q);
    }
  }
  // Punkte an Materialkanten: Normale ein Stück ins eigene Material hinein auswerten -> scharfe Kanten
  const cnt = new Map(); for (const k of map.keys()) { const v = Math.floor(k / 64); cnt.set(v, (cnt.get(v) || 0) + 1); }
  const border = new Map(); for (const [k, q] of map) if (cnt.get(Math.floor(k / 64)) > 1) border.set(q, [0, 0, 0, 0]);
  for (let i = 0; i < I.length; i += 3) {
    const c = [0, 1, 2].map(a => (P[I[i] * 3 + a] + P[I[i + 1] * 3 + a] + P[I[i + 2] * 3 + a]) / 3);
    for (let j = 0; j < 3; j++) { const b = border.get(I[i + j]); if (b) { b[0] += c[0]; b[1] += c[1]; b[2] += c[2]; b[3]++; } }
  }
  for (const [q, b] of border) {
    if (!b[3]) continue;
    const d = [0, 1, 2].map(a => b[a] / b[3] - P[q * 3 + a]), l = Math.hypot(...d); if (l < 1e-6) continue;
    const s = Math.min(l, cell * 0.5) / l, n = nrm(P[q * 3] + d[0] * s, P[q * 3 + 1] + d[1] * s, P[q * 3 + 2] + d[2] * s);
    N[q * 3] = n[0]; N[q * 3 + 1] = n[1]; N[q * 3 + 2] = n[2];
  }
  return { pos: P, nrm: N, mat: M, ao: A, idx: I };
}
const clamp01 = v => (v < 0 ? 0 : v > 1 ? 1 : v);

export function simplify(m, tris, err = 0.02, nw = 0.35) {
  if (m.idx.length < 3) return m; // Teil ist feiner als das Raster (nur bei groben Detailstufen)
  const pos = new Float32Array(m.pos), n = m.pos.length / 3, at = new Float32Array(n * 5);
  for (let i = 0; i < n; i++) { at[i * 5] = m.nrm[i * 3]; at[i * 5 + 1] = m.nrm[i * 3 + 1]; at[i * 5 + 2] = m.nrm[i * 3 + 2]; at[i * 5 + 3] = m.mat[i]; at[i * 5 + 4] = m.ao[i]; }
  let [idx] = MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(m.idx), pos, 3, at, 5, [nw, nw, nw, 1.0, 0.08], null, Math.min(Math.max(4, Math.round(tris)), m.idx.length / 3) * 3, err, []);
  return compact(m, idx);
}
export function compact(m, idx) {
  const map = new Map(), o = { pos: [], nrm: [], mat: [], ao: [], idx: [] };
  if (m.skin) { o.skin = []; }
  for (const v of idx) {
    let q = map.get(v);
    if (q === undefined) {
      q = o.pos.length / 3; map.set(v, q);
      o.pos.push(m.pos[v * 3], m.pos[v * 3 + 1], m.pos[v * 3 + 2]); o.nrm.push(m.nrm[v * 3], m.nrm[v * 3 + 1], m.nrm[v * 3 + 2]); o.mat.push(m.mat[v]); o.ao.push(m.ao[v]);
      if (m.skin) o.skin.push(m.skin[v]);
    }
    o.idx.push(q);
  }
  return o;
}
// Netz an der x-Ebene spiegeln
export function mirrorX(m) { const o = { ...m, pos: m.pos.slice(), nrm: m.nrm.slice(), idx: m.idx.slice() }; for (let i = 0; i < o.pos.length; i += 3) { o.pos[i] *= -1; o.nrm[i] *= -1; } for (let i = 0; i < o.idx.length; i += 3) [o.idx[i + 1], o.idx[i + 2]] = [o.idx[i + 2], o.idx[i + 1]]; return o; }
export function merge(...ms) {
  const o = { pos: [], nrm: [], mat: [], ao: [], idx: [] }; if (ms.some(m => m.gl)) o.gl = [];
  for (const m of ms) { if (o.gl) for (let i = 0; i < m.pos.length / 3 * 2; i++) o.gl.push(m.gl ? m.gl[i] : 0); const b = o.pos.length / 3; for (const k of ['pos', 'nrm', 'mat', 'ao']) for (const v of m[k]) o[k].push(v); for (const i of m.idx) o.idx.push(i + b); }
  return o;
}
// Kompakte Binärform: Position int16 (Box-quantisiert), Normale oct int16x2, Material u8, AO u8, [Skin 4xu8 + 4xu8], Index u16/u32
export function pack(m) {
  const n = m.pos.length / 3, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n * 3; i++) { const a = i % 3; lo[a] = Math.min(lo[a], m.pos[i]); hi[a] = Math.max(hi[a], m.pos[i]); }
  const wide = n > 65535, parts = [];
  const P = new Uint16Array(n * 3); for (let i = 0; i < n * 3; i++) { const a = i % 3; P[i] = Math.round((m.pos[i] - lo[a]) / (hi[a] - lo[a] || 1) * 65535); }
  const N = new Int16Array(n * 2);
  for (let i = 0; i < n; i++) {
    let x = m.nrm[i * 3], y = m.nrm[i * 3 + 1], z = m.nrm[i * 3 + 2]; const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= s; y /= s; z /= s;
    if (z < 0) { const ox = x; x = (1 - Math.abs(y)) * (ox >= 0 ? 1 : -1); y = (1 - Math.abs(ox)) * (y >= 0 ? 1 : -1); }
    N[i * 2] = Math.round(x * 32767); N[i * 2 + 1] = Math.round(y * 32767);
  }
  const M = new Uint8Array(m.mat), A = new Uint8Array(m.ao.map(v => Math.round(v * 255)));
  parts.push(P, N, M, A);
  if (m.skin) { const S = new Uint8Array(n * 8); for (let i = 0; i < n; i++) for (let k = 0; k < 8; k++) S[i * 8 + k] = m.skin[i][k]; parts.push(S); }
  if (m.gl) parts.push(new Uint8Array(m.gl));
  parts.push(wide ? new Uint32Array(m.idx) : new Uint16Array(m.idx));
  return { ...(m.gl ? { gl: 1 } : {}), n, t: m.idx.length / 3, lo: lo.map(v => +v.toFixed(5)), hi: hi.map(v => +v.toFixed(5)), wide: wide ? 1 : 0, skin: m.skin ? 1 : 0, bytes: Buffer.concat(parts.map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength))) };
}
