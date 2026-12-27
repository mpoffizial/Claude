// Fahrzeug-Baukasten: baut aus Kurven (Silhouette, Breite, Dach, Fensterlinien) eine Karosserie als SDF.
import { curve, smin, smax, sstep, clamp, box, cylZ, cylX } from './sdf.mjs';
import { surfaceNets, project, snapEdges, cut, finish, simplify, merge, mirrorX } from './mesher.mjs';

export const M = { paint: 0, glass: 1, trim: 2, chrome: 3, lens: 4, tail: 5, turn: 6, dark: 7, paint2: 8, gap: 9, drl: 10, mirror: 11, rubber: 12, rim: 13, brake: 14, reverse: 15, housing: 16, interior: 17, plate: 18, blueLight: 19, redLight: 20, wood: 21, grille: 22, door: 23, roof: 24 };
const sq = v => v * v, ex = (d, s) => Math.exp(-(d * d) / (s * s));

export function carBody(S) {
  const top = curve(S.top), hw = curve(S.hw), bot = curve(S.bot), roof = curve(S.roof), cabW = curve(S.cabW);
  const zW = curve(S.ws), zR = curve(S.rw), belt = curve(S.beltL), [za, zb] = S.axles, Rw = S.Rw, Ra = S.Ra ?? Rw + 0.055;
  const ym = S.ym ?? 0.6, by = S.belt, zf = S.zf, zr = S.zr, w0 = S.W / 2;
  const arch = (y, z) => Math.min(Math.hypot(z - za, y - Rw), Math.hypot(z - zb, y - Rw)) - Ra;
  const N = { fA: 0.1, fB: 0.06, fY: 0.5, fP: 0.26, rA: 0.08, rB: 0.08, rY: 0.6, rP: 0.12, ...S.ends };
  const F = { f: 0.015, r: 0.02, s: 0.42, ...S.flare };
  const lineY = S.lineY ? curve(S.lineY) : null;

  function lower(ax, y, z) {
    const w = hw(z), yt0 = top(z);
    const up = Math.max(0, (y - ym) / (by - ym)), dn = Math.max(0, (ym - y) / (ym - 0.18));
    let hx = w - S.tT * up * up - S.tB * dn * dn;
    const fy = ex(y - (Rw + 0.24), 0.27);
    hx += F.f * ex(z - za, F.s) * fy + F.r * ex(z - zb, F.s) * fy;
    const mid = sstep(zb + 0.35, zb + 0.75, z) * sstep(za - 0.3, za - 0.7, z);
    if (S.scoop) hx -= S.scoop * ex(y - S.scoopY, S.scoopH ?? 0.11) * mid;
    if (lineY) hx += S.line * 0.5 * Math.tanh((lineY(z) - y) / 0.014) * sstep(zr, zr + 0.5, z) * sstep(zf - 0.1, zf - 0.8, z);
    const rf = sstep(S.cowl - 0.35, S.cowl + 0.25, z), rr = sstep(S.deck + 0.35, S.deck - 0.25, z), wf = S.ridgeZ ? ex(z - za, S.ridgeZ) : 1, wr = S.ridgeZ ? ex(z - zb, S.ridgeZ * 1.2) : 1;
    let yt = yt0 - S.crown * sq(ax / w);
    yt += (S.ridgeF ?? 0) * ex(ax - 0.8 * w, 0.15) * rf * wf + (S.ridgeR ?? 0) * ex(ax - 0.8 * w, 0.17) * rr * wr;
    if (S.hood) yt += S.hood * sstep(S.hoodX ?? 0.5, (S.hoodX ?? 0.5) - 0.12, ax) * rf * sstep(zf - 0.1, zf - 0.6, z);
    let d = smax(ax - hx, y - yt, S.rT);
    d = smax(d, bot(z) - y, S.rB ?? 0.05);
    const px = Math.pow(ax / w0, 2.6);
    const zn = zf - N.fA * sq(Math.max(0, (y - N.fY) / 0.3)) - N.fB * sq(Math.max(0, (N.fY - y) / 0.25)) - N.fP * px;
    const zm = zr + N.rA * sq(Math.max(0, (y - N.rY) / 0.3)) + N.rB * sq(Math.max(0, (N.rY - y) / 0.3)) + N.rP * px;
    d = smax(d, z - zn, S.rF ?? 0.1); d = smax(d, zm - z, S.rRe ?? 0.1);
    return d;
  }
  function cabin(ax, y, z) {
    const wc = cabW(y) - (S.cabTaper ? S.cabTaper * sq(Math.max(0, -(z - S.deck - 0.9))) : 0);
    let c = ax - wc;
    c = smax(c, z - (zW(y) - (S.wP ?? 0.16) * sq(ax / 0.75)), S.kA ?? 0.09);
    c = smax(c, zR(y) + (S.rwP ?? 0.12) * sq(ax / 0.75) - z, S.kC ?? 0.1);
    c = smax(c, y - (roof(z) - (S.rcrown ?? 0.035) * sq(ax / 0.6)), S.kR ?? 0.1);
    return Math.max(c, (S.cabBase ?? 0.62) - y);
  }
  function shell(ax, y, z) {
    let d = lower(ax, y, z);
    if (!S.noCabin) d = smin(d, cabin(ax, y, z), S.kJ ?? 0.045);
    if (S.shape) d = S.shape(d, ax, y, z, { top, hw, roof, cabW, zW, zR, belt, arch });
    return d;
  }
  const well = (ax, y, z) => Math.max(arch(y, z), hw(z) - (S.well ?? 0.36) - ax);
  function body(ax, y, z) {
    let d = Math.max(shell(ax, y, z), -well(ax, y, z));
    for (const g of S.cavities || []) d = Math.max(d, -g(ax, y, z));
    return d;
  }
  const parts = S.parts || [];
  const sdf = (x, y, z) => body(Math.abs(x), y, z);
  const all = (x, y, z) => { let d = body(Math.abs(x), y, z); for (const p of parts) d = Math.min(d, p.f(Math.abs(x), y, z)); return d; };
  const sh = (x, y, z) => shell(Math.abs(x), y, z), edges = [[sh, (x, y, z) => arch(y, z)], ...(S.cavities || []).map(g => [sh, (x, y, z) => g(Math.abs(x), y, z)])];

  // --- Bereiche ---
  const wB = S.winB ?? 0.022, wT = S.winT ?? 0.075, pA = S.pA ?? 0.085, pC = S.pC ?? 0.13;
  const s0 = S.side?.[0] ?? -99, s1 = S.side?.[1] ?? 99;
  const gSide = (x, y, z) => {
    const ax = Math.abs(x);
    const v = smax(smax(belt(z) + wB - y, y - (roof(z) - wT), 0.03), smax(Math.max(z - (zW(y) - pA), z - s1), Math.max(zR(y) + pC - z, s0 - z), 0.03), S.winK ?? 0.06);
    return Math.max(v, cabW(y) - 0.075 - ax);
  };
  const gWs = (x, y, z) => { const ax = Math.abs(x); return Math.max(smax(smax(ax - (cabW(y) - (S.pF ?? 0.05)), (S.wsY0 ?? by) - y, 0.03), y - (S.wsY1 ?? (roof(zW(S.H - 0.03)) - 0.03)), 0.05), zW(y) - 0.4 - z); };
  const gRw = (x, y, z) => { const ax = Math.abs(x); return Math.max(smax(smax(ax - (cabW(y) - (S.pR ?? 0.07)), (S.rwY0 ?? by + 0.03) - y, 0.03), y - (S.rwY1 ?? S.H - 0.075), 0.05), z - zR(y) - 0.4); };
  const T = S.trimW ?? 0.016, G = S.gapW ?? 0.0032;
  const side = (x, y, z) => Math.abs(x) > hw(z) * 0.78;
  const doorG = (S.doors || []).map(([a, b, y0 = S.sill ?? 0.3]) => (x, y, z) => side(x, y, z) ? smax(smax(z - a - (S.doorSlant ?? 0) * (y - 0.6), b - z, 0.02), y0 - y, 0.09) : 9);
  const hoodG = S.noHood ? null : (x, y, z) => y > top(z) - 0.13 ? smax(smax(Math.abs(x) - S.hoodW(z), z - S.hoodF, 0.05), S.cowl - 0.02 - z, 0.03) : 9;
  const trunkG = S.trunkW ? (x, y, z) => y > (S.trunkY ?? 0.55) ? smax(smax(Math.abs(x) - S.trunkW(z), S.trunkR - z, 0.04), z - S.deck + 0.02, 0.03) : 9 : null;
  const cuts = [(x, y, z) => arch(y, z)];
  const add = (g, ...o) => { for (const k of o.length ? o : [0]) cuts.push((x, y, z) => g(x, y, z) - k); };
  if (!S.noCabin) { if (!S.noSide) add(gSide, 0, T); if (!S.noWs) add(gWs, 0, T); if (!S.noRw) add(gRw, 0, T); }
  for (const p of S.pillars || []) add((x, y, z) => gSide(x, y, z) < 0.05 ? Math.abs(z - p) - (S.pB ?? 0.04) : 9);
  const fine = g => { for (const k of [-G, G]) cuts.push(Object.assign((x, y, z) => g(x, y, z) - k, { fine: true })); };
  for (const k of S.cutX || []) cuts.push(x => Math.abs(x) - k);
  for (const g of doorG) fine(g); if (hoodG) fine(hoodG); if (trunkG) fine(trunkG);
  const R = S.regions || []; // [{g, m, n?}] eigene Zonen (Lichter, Grill, Zierteile), erste passende gewinnt
  for (const r of R) add((x, y, z) => r.g(Math.abs(x), y, z, x));
  for (const g of S.cavities || []) add((x, y, z) => g(Math.abs(x), y, z));

  const matOf = (x, y, z, nx, ny, nz) => {
    const ax = Math.abs(x);
    if (arch(y, z) < 0.002 && ax > hw(z) - (S.well ?? 0.36) - 0.02 && y < Rw + Ra) return M.dark;
    if (ny < -0.6 && y < bot(z) + 0.06) return M.dark;
    for (const g of S.cavities || []) if (g(ax, y, z) < 0.0015) return g.m ?? M.dark;
    for (const r of R) if (r.g(ax, y, z, x) < 0 && (!r.n || r.n(nx, ny, nz))) return r.m;
    if (!S.noCabin) {
      if (!S.noSide && Math.abs(nx) > 0.5) { const g = gSide(x, y, z); if (g < 0) return (S.pillars || []).some(p => Math.abs(z - p) < (S.pB ?? 0.04)) ? M.trim : M.glass; if (g < T) return S.trimM ?? M.trim; }
      if (!S.noWs && nz > 0.12) { const g = gWs(x, y, z); if (g < 0) return M.glass; if (g < T) return M.trim; }
      if (!S.noRw && nz < -0.12) { const g = gRw(x, y, z); if (g < 0) return M.glass; if (g < T) return M.trim; }
    }
    if (doorG.length && Math.abs(nx) > 0.35 && y < belt(z) + 0.03) for (const g of doorG) if (Math.abs(g(x, y, z)) < G) return M.gap;
    if (hoodG && ny > 0.3 && Math.abs(hoodG(x, y, z)) < G) return M.gap;
    if (trunkG && Math.abs(trunkG(x, y, z)) < G && (ny > 0.3 || nz < -0.4)) return M.gap;
    const pm = S.paintOf ? S.paintOf(ax, y, z, nx, ny, nz) : -1; if (pm >= 0) return pm;
    if (Math.abs(nx) > 0.3 && y < belt(z) + 0.03) for (const g of doorG) if (g(x, y, z) < 0) return M.door;
    if (!S.noCabin && ny > 0.4 && y > S.H - 0.3 * (S.H - by) && z < zW(S.H - 0.04) + 0.12) return M.roof;
    return M.paint;
  };
  const b = [[-w0 - 0.22, 0.02, zr - 0.12], [w0 + 0.22, S.H + (S.roofExtra ?? 0.06), zf + 0.12]];
  return { sdf, all, edges, cuts, matOf, parts, min: b[0], max: b[1] };
}

// Kleinteile (Spiegel, Griffe, Spoiler ...) mit eigener, feinerer Auflösung backen
function bakePart(p, B, lod) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], st = p.scan ?? 0.02;
  for (let x = 0; x <= B.max[0] + 0.3; x += st) for (let y = -0.8; y <= B.max[1] + 0.8; y += st) for (let z = B.min[2] - 0.3; z <= B.max[2] + 0.3; z += st)
    if (p.f(x, y, z) < st) { lo[0] = Math.min(lo[0], x); lo[1] = Math.min(lo[1], y); lo[2] = Math.min(lo[2], z); hi[0] = Math.max(hi[0], x); hi[1] = Math.max(hi[1], y); hi[2] = Math.max(hi[2], z); }
  if (lo[0] > hi[0]) return null;
  const mid = lo[0] < st * 1.5, c = (p.cell ?? 0.012) * (lod ? 2.2 : 1), f = mid ? (x, y, z) => p.f(Math.abs(x), y, z) : p.f; if (mid) lo[0] = -hi[0];
  for (let a = 0; a < 3; a++) { lo[a] -= c * 2 + st; hi[a] += c * 2 + st; }
  const m = project(surfaceNets(f, lo, hi, c), f, c); for (const r of p.regions || []) cut(m, (x, y, z) => r.g(Math.abs(x), y, z, x), f, c);
  const fin = finish(m, f, (x, y, z, nx, ny, nz) => { for (const r of p.regions || []) if (r.g(Math.abs(x), y, z, x) < 0 && (!r.n || r.n(nx, ny, nz))) return r.m; return p.m; }, c, { aoSdf: B.all, aoDist: [0.02, 0.06, 0.15], ground: true });
  const s = simplify(fin, (p.tris ?? 700) / (lod ? 6 : 1), 0.02);
  return mid ? s : merge(s, mirrorX(s));
}
export function bakeCar(S, { cell = 0.025, tris = 13000, err = 0.0009, lod = 0 } = {}) {
  const B = S.custom ? S.custom() : carBody(S);
  if (!B.sdf) return { mesh: merge(...B.parts.filter(p => !lod || !p.small).map(p => bakePart(p, B, lod)).filter(Boolean)), raw: 0 };
  const m = surfaceNets(B.sdf, B.min, B.max, cell);
  snapEdges(m, B.edges, cell); project(m, B.sdf, cell);
  for (const g of lod ? B.cuts.filter(g => !g.fine) : B.cuts) cut(m, g, B.sdf, cell);
  const f = finish(m, B.sdf, B.matOf, cell, { aoSdf: B.all, ground: true, aoDist: [0.03, 0.08, 0.18, 0.4], aoScale: 1.1 });
  const raw = f.idx.length / 3, s = simplify(f, tris, err);
  return { mesh: merge(s, ...B.parts.filter(p => !lod || !p.small).map(p => bakePart(p, B, lod)).filter(Boolean)), raw };
}
