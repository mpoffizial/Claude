// Porto Cinza: Grundriss der Insel. Reine Daten (Höhen, Straßennetz, Blöcke, Gebäude, Orte), ohne Three.js.
import { lochAt, loch } from './becken.js';
import { PI, RAD, clamp, lerp, sstep, hyp, rng, fbm, ridge, vnoise, wrap, sq, Grid } from '../core/math.js';
const { sin, cos, atan2, abs, max, min, floor, round, sqrt } = Math;

// ---------------- Stadt in Polarkoordinaten um den Kratersee ----------------------------------------------
export const BAY = 430, AEND = 125 * RAD, ALAND = 128.2 * RAD, CITY_R = 957, CURB = 0.14;
export const RINGS = [
  { r: 478, w: 19, l: 2, med: 4, name: 'Kraterkai' }, { r: 566, w: 12, l: 1, med: 0, park: 1, name: 'Rua da Cinza' }, { r: 654, w: 12, l: 1, med: 0, park: 1, name: 'Rua dos Fornos' },
  { r: 742, w: 15, l: 2, med: 0, name: 'Avenida Vulcão' }, { r: 836, w: 12, l: 1, med: 0, park: 1, name: 'Rua do Farol' }, { r: 936, w: 15, l: 2, med: 0, name: 'Anel Exterior' },
];
export const NJ = 41, DJ = 6.25 * RAD, angJ = j => -AEND + j * DJ; // 41 Radialen, innen nur jede zweite
const RADNAME = ['Travessa', 'Ladeira', 'Escada', 'Calçada', 'Rampa'], RADW = ['do Mirante', 'do Enxofre', 'da Espuma', 'dos Pescadores', 'do Basalto', 'da Lapa', 'das Andorinhas', 'do Sal', 'da Névoa', 'do Vento', 'da Brasa', 'dos Loureiros', 'da Figueira', 'do Moinho', 'da Aurora', 'do Cais', 'das Redes', 'da Obsidiana', 'do Relógio', 'das Vinhas', 'do Trovão'];
export const radName = j => `${RADNAME[(j * 7) % 5]} ${RADW[j % 21]}`;
export const radial = j => (j % 4 === 0 ? { w: 15, l: 2 } : { w: 12, l: 1, park: 1 });
const STEP = [0, 6, 14, 23, 33, 43], PLAT = RINGS.map(R => R.w / 2 + 6.5);
const ramp = t => { const e = 0.14; t = clamp(t); return t < e ? t * t / (2 * e * (1 - e)) : t > 1 - e ? 1 - sq(1 - t) / (2 * e * (1 - e)) : (t - e / 2) / (1 - e); };
export function rise(r) { if (r <= RINGS[0].r + PLAT[0]) return 0; for (let i = 0; i < 5; i++) { const a = RINGS[i].r + PLAT[i], b = RINGS[i + 1].r - PLAT[i + 1]; if (r < a) return STEP[i]; if (r < b) return lerp(STEP[i], STEP[i + 1], ramp((r - a) / (b - a))); } return STEP[5]; }
export const slopeK = t => { const d = t / RAD; return lerp(1, 0.5, sstep(-84, -122, d)) * lerp(1, 0.34, sstep(70, 104, d)); };
export const cityH = (r, t) => 2.4 + rise(r) * slopeK(clamp(t, -ALAND, ALAND));
export const polar = (x, z) => [hyp(x, z), atan2(x, -z)];
export const pt = (r, t) => [r * sin(t), -r * cos(t)];

// ---------------- Natürliches Gelände --------------------------------------------------------------------
export const VOLC = { x: -60, z: -1430, R: 560, H: 335, rim: 62 }, CX = 0, CZ = -650;
export const AIR = { x: 1078, z: -745, yaw: 0.17, hw: 95, hl: 330, y: 33 };
export const ISLET = { x: 40, z: 70, r: 44 };
const airLocal = (x, z) => { const dx = x - AIR.x, dz = z - AIR.z, c = cos(AIR.yaw), s = sin(AIR.yaw); return [dx * c - dz * s, dx * s + dz * c]; };
export const airPt = (u, v) => { const c = cos(AIR.yaw), s = sin(AIR.yaw); return [AIR.x + u * c + v * s, AIR.z - u * s + v * c]; };
export const beachK = a => max(sstep(-128, -112, a) * sstep(-62, -78, a), 0.7 * sstep(38, 46, a) * sstep(64, 56, a), 0.8 * sstep(-26, -20, a) * sstep(-6, -12, a)); // a in Grad um die Inselmitte
export function coastD(x, z) { const dx = x - CX, dz = z - CZ, a = atan2(dx, -dz); return 1395 + 55 * vnoise(a * 2.2 + 4, 1.5) + 34 * vnoise(a * 6 + 9, 7.5) + 14 * vnoise(a * 17, 3.1) + 5 * vnoise(a * 45, 8.3) - hyp(dx, dz); }
export function volcano(x, z) { const d = hyp(x - VOLC.x, z - VOLC.z); if (d > VOLC.R) return 0; const f = Math.pow(1 - d / VOLC.R, 1.55) * VOLC.H; const top = Math.pow(1 - VOLC.rim / VOLC.R, 1.55) * VOLC.H; return d < VOLC.rim ? top - 58 * (1 - Math.pow(d / VOLC.rim, 2.6)) : f; }
export function natural(x, z) {
  // Strände laufen flach ins Wasser, damit Wellen darauf ausrollen können; Felsküsten fallen steil ab
  const c = coastD(x, z), a = atan2(x - CX, -(z - CZ)) / RAD, b = beachK(a), saum = b > 0 && abs(c) < 45 ? b * sstep(45, 20, abs(c)) * (0.08 * vnoise(x * 0.045, z * 0.045) + 0.04 * vnoise(x * 0.13, z * 0.13)) : 0;
  if (c < 0) return max(-16, lerp(c * 0.16 - 0.4 - sstep(0, -8, c) * 0.6, c > -28 ? 0.055 * c : -1.54 + (c + 28) * 0.14, b) + saum);
  const cliff = 9 + 9 * vnoise(a * 0.09, 5) + 5 * vnoise(a * 0.4, 2);
  let h = lerp(cliff * sstep(-2, 26, c + 4 * vnoise(x * 0.06, z * 0.06)) + 0.02 * c, min(0.055 * c, 0.4 + 0.045 * min(c, 90) + 0.05 * max(0, c - 70)) + saum, b);
  const inl = sstep(70, 420, c); h += inl * (16 + 26 * fbm(x * 0.0032 + 7, z * 0.0032, 4) + 15 * ridge(x * 0.006, z * 0.006, 4)) + sstep(20, 90, c) * 2.2 * fbm(x * 0.022, z * 0.022, 3);
  const v = volcano(x, z), dv = hyp(x - VOLC.x, z - VOLC.z); if (v > 0) h = h * lerp(0.25, 1, sstep(VOLC.R * 0.35, VOLC.R, dv)) + v + (dv > VOLC.rim + 12 ? 9 * (ridge(atan2(x - VOLC.x, z - VOLC.z) * 5.5, dv * 0.004, 3) - 0.6) * sstep(VOLC.R, VOLC.R * 0.5, dv) : 0);
  const [u, w] = airLocal(x, z), q = max(abs(u) - AIR.hw, abs(w) - AIR.hl); if (q < 75) h = lerp(AIR.y, h, sstep(4, 75, q));
  return max(h, 0.3 * sstep(0, 6, c) * (1 - b));
}
export function base(x, z) { // Gelände vor dem Straßenbau
  const [r, t] = polar(x, z), at = abs(t);
  if (r < BAY + 0.5) { const d = hyp(x - ISLET.x, z - ISLET.z) + 6 * vnoise(x * 0.09, z * 0.09) + 3 * vnoise(x * 0.3, z * 0.3); const i = 8.5 * (1 - Math.pow(d / ISLET.r, 1.6)); return max(i > 6 ? 6 + (i - 6) * 0.25 : i, r > BAY - 8 ? -5 : -9 - 3 * vnoise(x * 0.02, z * 0.02)); }
  const edge = (ALAND - at) * r;
  if (edge < 0) { const s = max(-9 - 3 * vnoise(x * 0.02, z * 0.02), -3.5 + edge * 0.25); return r < CITY_R ? s : max(lerp(s, -13, sstep(CITY_R, CITY_R + 160, r)), natural(x, z)); }
  if (r < CITY_R) return cityH(r, t);
  const c = cityH(CITY_R, t); return lerp(c, natural(x, z), sstep(CITY_R + 1, CITY_R + 105, r)) ;
}

// ---------------- Straßennetz -----------------------------------------------------------------------------
// Kante: { id, a, b, pts: [[x, y, z, s]...], len, w, l (Spuren je Richtung), med, park, speed, type, name }
export const nodes = [], edges = [];
const node = (x, z, y, o = {}) => { const n = { id: nodes.length, x, y, z, e: [], ...o }; nodes.push(n); return n; };
export const cityNode = Array.from({ length: 6 }, () => []);
for (let i = 0; i < 6; i++) for (let j = 0; j < NJ; j++) { if (i < 3 && j % 2) continue; const t = angJ(j), [x, z] = pt(RINGS[i].r, t); cityNode[i][j] = node(x, z, cityH(RINGS[i].r, t), { ring: i, j, t, hw: RINGS[i].w / 2, rw: radial(j).w / 2 }); }
function addEdge(a, b, pts, o) { let s = 0; const P = pts.map((p, i) => { if (i) s += hyp(p[0] - pts[i - 1][0], p[2] - pts[i - 1][2]); return [p[0], p[1], p[2], s]; }); const e = { id: edges.length, a, b, pts: P, len: s, med: 0, park: 0, ...o }; edges.push(e); a.e.push(e); b.e.push(e); return e; }
for (let i = 0; i < 6; i++) { const st = i < 3 ? 2 : 1, R = RINGS[i]; for (let j = 0; j + st < NJ; j += st) { const t0 = angJ(j), t1 = angJ(j + st), n = Math.ceil(R.r * (t1 - t0) / 7), P = []; for (let k = 0; k <= n; k++) { const t = lerp(t0, t1, k / n), [x, z] = pt(R.r, t); P.push([x, cityH(R.r, t), z]); } addEdge(cityNode[i][j], cityNode[i][j + st], P, { w: R.w, l: R.l, med: R.med, park: R.park || 0, speed: R.l > 1 ? 15.5 : 11.5, type: 'ring', ring: i, name: R.name }); } }
for (let j = 0; j < NJ; j++) for (let i = j % 2 ? 3 : 0; i < 5; i++) { const q = radial(j), t = angJ(j), r0 = RINGS[i].r, r1 = RINGS[i + 1].r, n = 18, P = []; for (let k = 0; k <= n; k++) { const r = lerp(r0, r1, k / n), [x, z] = pt(r, t); P.push([x, cityH(r, t), z]); } addEdge(cityNode[i][j], cityNode[i + 1][j], P, { w: q.w, l: q.l, park: q.park || 0, speed: q.l > 1 ? 14 : 11, type: 'rad', j, seg: i, name: radName(j) }); }

// Landstraßen: weiche Kurven durch Stützpunkte
export function spline(c, step = 6) {
  const P = [], n = c.length, g = i => c[clamp(i, 0, n - 1)];
  for (let i = 0; i < n - 1; i++) { const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2), m = Math.ceil(hyp(p2[0] - p1[0], p2[1] - p1[1]) / 2); for (let k = 0; k < m; k++) { const t = k / m, t2 = t * t, t3 = t2 * t; P.push([0, 1].map(a => 0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2 + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t3))); } }
  P.push(c[n - 1].slice()); const o = [P[0]]; let acc = 0, tot = 0; for (let i = 1; i < P.length; i++) tot += hyp(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); const m = round(tot / step), d = tot / m; let next = d;
  for (let i = 1; i < P.length; i++) { const l = hyp(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); while (acc + l >= next - 1e-6 && o.length < m) { const t = (next - acc) / l; o.push([lerp(P[i - 1][0], P[i][0], t), lerp(P[i - 1][1], P[i][1], t)]); next += d; } acc += l; } o.push(P[P.length - 1]); return o;
}
export const country = [];
function countryRoad(a, b, mid, o) {
  const xz = spline([[a.x, a.z], ...mid, [b.x, b.z]]), n = xz.length; let y = xz.map(([x, z]) => max(3.2, base(x, z))); y[0] = a.y; if (b.y !== undefined) y[n - 1] = b.y;
  for (let p = 0; p < 14; p++) { const q = y.slice(); for (let i = 1; i < n - 1; i++) { let s = 0, w = 0; for (let k = -5; k <= 5; k++) { const j = clamp(i + k, 0, n - 1); s += y[j]; w++; } q[i] = s / w; } y = q; }
  const g = (o.grade || 0.1) * 6; for (let p = 0; p < 30; p++) { for (let i = 1; i < n; i++) y[i] = i === n - 1 && b.y !== undefined ? y[i] : clamp(y[i], y[i - 1] - g, y[i - 1] + g); for (let i = n - 2; i > 0; i--) y[i] = clamp(y[i], y[i + 1] - g, y[i + 1] + g); }
  if (b.y === undefined) b.y = y[n - 1]; for (let p = 0; p < 3; p++) for (let i = 1; i < n - 1; i++) y[i] = (y[i - 1] + y[i] * 2 + y[i + 1]) / 4;
  const e = addEdge(a, b, xz.map(([x, z], i) => [x, y[i], z]), { w: 9, l: 1, speed: 19, type: 'land', ...o }); country.push(e); return e;
}
const R5 = d => cityNode[5][round((d + 125) / 6.25)];
export const J = { west: node(-1255, -590), nw: node(-1012, -1395), nord: node(20, -1972), no: node(1035, -1385), ost: node(1292, -520), gipfel: node(0, 0), wein: node(705, -985), wald: node(-690, -1120), flug: node(1012, -372) };
{ // Kraterstraße: Spirale um den Vulkan
  const P = [[34, -1010], [118, -1075]]; const turns = 1.62, n = 46, a0 = 0.62; let last; for (let k = 0; k <= n; k++) { const t = k / n, a = a0 + turns * 2 * PI * t, r = lerp(432, 84, Math.pow(t, 0.86)); last = [VOLC.x + r * sin(a), VOLC.z + r * cos(a)]; P.push(last); }
  const end = P.pop(); Object.assign(J.gipfel, { x: end[0], z: end[1] }); countryRoad(R5(0), J.gipfel, P, { name: 'Estrada da Cratera', grade: 0.115, w: 8.4, speed: 14, dead: 1, spiral: 1 });
}
countryRoad(R5(-112.5), J.west, [[-985, 342], [-1082, 190], [-1150, -40], [-1208, -310]], { name: 'Estrada da Praia Preta' });
countryRoad(J.west, J.nw, [[-1240, -860], [-1155, -1130]], { name: 'Estrada da Praia Preta' });
countryRoad(J.nw, J.nord, [[-850, -1600], [-600, -1800], [-300, -1935]], { name: 'Estrada do Norte' });
countryRoad(J.nord, J.no, [[330, -1922], [610, -1795], [860, -1600]], { name: 'Estrada do Norte' });
countryRoad(J.no, J.ost, [[1175, -1180], [1268, -900]], { name: 'Estrada do Vento' });
countryRoad(J.ost, R5(112.5), [[1262, -250], [1178, -10], [1080, 190], [972, 332]], { name: 'Estrada do Vento' });
countryRoad(R5(-62.5), J.west, [[-955, -488], [-1100, -560]], { name: 'Caminho do Oeste' });
countryRoad(R5(-31.25), J.wald, [[-560, -930], [-610, -1030]], { name: 'Caminho dos Loureiros' });
countryRoad(J.wald, J.nw, [[-745, -1215], [-880, -1300]], { name: 'Caminho dos Loureiros' });
countryRoad(R5(37.5), J.wein, [[640, -850]], { name: 'Caminho das Vinhas' });
countryRoad(J.wein, J.no, [[790, -1110], [900, -1260]], { name: 'Caminho das Vinhas' });
countryRoad(R5(75), J.flug, [[962, -300]], { name: 'Estrada do Aeródromo' });
countryRoad(J.flug, J.ost, [[1110, -360], [1215, -420]], { name: 'Estrada do Aeródromo' });
// Kraterbrücke über die Hafeneinfahrt
export const BRIDGE = { z: 512, py: 262, h: 118, top: 41 };
{ const a = cityNode[3][0], b = cityNode[3][40], xz = spline([[a.x, a.z], [-566, 474], [-492, 507], [-420, 512], [0, 512], [420, 512], [492, 507], [566, 474], [b.x, b.z]], 8); const y = xz.map(([x], i) => { const t = i / (xz.length - 1); return lerp(lerp(a.y, b.y, t), BRIDGE.top, ramp(clamp(t < 0.5 ? t / 0.5 : (1 - t) / 0.5) * 1.02)); }); BRIDGE.edge = addEdge(a, b, xz.map(([x, z], i) => [x, y[i], z]), { w: 16, l: 2, speed: 20, type: 'bridge', name: 'Kraterbrücke' }); }

// ---------------- Geländeraster mit eingearbeiteten Straßen --------------------------------------------------
export const GRID = { x0: -1664, z0: -2300, c: 4, nx: 833, nz: 833 };
export const roadGrid = new Grid(24); // Landstraßen- und Brückensegmente
for (const e of [...country, BRIDGE.edge]) for (let i = 1; i < e.pts.length; i++) { const p = e.pts[i - 1], q = e.pts[i], m = e.w / 2 + 6; roadGrid.add({ e, i, p, q }, min(p[0], q[0]) - m, min(p[2], q[2]) - m, max(p[0], q[0]) + m, max(p[2], q[2]) + m); }
export function buildHeight() {
  const { x0, z0, c, nx, nz } = GRID, H = new Float32Array(nx * nz), D = new Float32Array(nx * nz).fill(1e3), Y = new Float32Array(nx * nz);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) H[j * nx + i] = base(x0 + i * c, z0 + j * c);
  for (const e of country) for (let k = 1; k < e.pts.length; k++) { const p = e.pts[k - 1], q = e.pts[k], m = 42, dx = q[0] - p[0], dz = q[2] - p[2], l2 = dx * dx + dz * dz;
    for (let j = max(0, floor((min(p[2], q[2]) - m - z0) / c)); j <= min(nz - 1, (max(p[2], q[2]) + m - z0) / c); j++) for (let i = max(0, floor((min(p[0], q[0]) - m - x0) / c)); i <= min(nx - 1, (max(p[0], q[0]) + m - x0) / c); i++) { const x = x0 + i * c, z = z0 + j * c, t = clamp(((x - p[0]) * dx + (z - p[2]) * dz) / l2), d = hyp(x - p[0] - dx * t, z - p[2] - dz * t) - e.w / 2, o = j * nx + i; if (d < D[o]) { D[o] = d; Y[o] = lerp(p[1], q[1], t); } } }
  const V = new Float32Array(nx * nz);
  for (let o = 0; o < H.length; o++) { if (D[o] < 44) { const x = x0 + (o % nx) * c, z = z0 + floor(o / nx) * c, [r, t] = polar(x, z); if (r > CITY_R - 14 || abs(t) > ALAND) { const w = clamp(abs(Y[o] - H[o]) * 1.25, 6, 34); H[o] = lerp(Y[o] - 0.04, H[o], sstep(3.2, 3.2 + w, D[o])); V[o] = D[o] < 3.4 ? -0.45 : 0; } } }
  return { H, V, D };
}
export const T = buildHeight();
export function terrainH(x, z) { const { x0, z0, c, nx, nz } = GRID, u = clamp((x - x0) / c, 0, nx - 1.001), v = clamp((z - z0) / c, 0, nz - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, o = j * nx + i, H = T.H; return a + b < 1 ? H[o] + (H[o + 1] - H[o]) * a + (H[o + nx] - H[o]) * b : H[o + nx + 1] + (H[o + nx] - H[o + nx + 1]) * (1 - a) + (H[o + 1] - H[o + nx + 1]) * (1 - b); }

// ---------------- Straßenabfrage: liegt der Punkt auf Asphalt? ---------------------------------------------------
export function cityRoad(r, t) { // Abstand zum Fahrbahnrand (<0 = auf der Straße)
  let d = 1e3, k = -1; for (let i = 0; i < 6; i++) { const q = abs(r - RINGS[i].r) - RINGS[i].w / 2; if (q < d) { d = q; k = i; } }
  const ringD = d; if (abs(t) <= AEND + 0.02 && r > RINGS[0].r - 4 && r < RINGS[5].r + 4) { const f = (t + AEND) / DJ, outer = r > RINGS[3].r - 2; let j = round(f); if (!outer) j = round(f / 2) * 2; j = clamp(j, 0, NJ - 1); const q = abs(r * sin(t - angJ(j))) - radial(j).w / 2; if (q < d) d = q; const c = 5.5; if (q > 0 && ringD > 0 && q < c && ringD < c) d = min(d, c - hyp(c - q, c - ringD)); }
  return d;
}
const STREET = { type: 'stadt' }, PAVE = { type: 'gehweg' }; // Asphalt und Pflaster der Stadt
// Terrassen: ebene Rundplätze im Hang (Brunnen, Musikpavillons), bergseits Stützmauer, talseits runde Stufen
export const terrassen = [], TRITT = 0.36, STUFE = 0.155;
export function groundAt(x, z, y = 1e4) { // Bodenhöhe inkl. Bordstein, Landstraße, Brücke (nur wenn y nahe/über dem Deck)
  const [r, t] = polar(x, z); let h, road = null;
  if (r > BAY && r < CITY_R && abs(t) < ALAND) { const d = cityRoad(r, t); h = cityH(r, t) + CURB * sstep(-0.12, 0.1, d); road = d < 0.1 ? STREET : PAVE; if (road === PAVE) { const q = lochAt(x, z); if (q) { groundAt.road = null; return lochAt.y; } } if (road === PAVE) for (const q of terrassen) { const dx = x - q.x, dz = z - q.z, w = dx * dx + dz * dz; if (w < q.w2) { h = w < q.R * q.R ? q.y : max(h, q.y - Math.ceil((sqrt(w) - q.R) / TRITT) * STUFE); break; } } } else h = terrainH(x, z);
  const c = roadGrid.cell(x, z); if (c) { let best = 1e3, bh = 0, bw = 0, br = null; for (const s of c) { const dx = s.q[0] - s.p[0], dz = s.q[2] - s.p[2], tt = clamp(((x - s.p[0]) * dx + (z - s.p[2]) * dz) / (dx * dx + dz * dz)), d = hyp(x - s.p[0] - dx * tt, z - s.p[2] - dz * tt) - s.e.w / 2, hh = lerp(s.p[1], s.q[1], tt); if (s.e.type === 'bridge' && (d > 1.4 || y < hh - 3)) continue; if (d < best) { best = d; bh = hh; bw = s.e.type === 'bridge' ? 1.5 : 1.0; br = s.e; } }
    if (best < bw + 3) { if (br.type === 'bridge') h = max(h, bh + CURB * sstep(-0.1, 0.1, best)); else if (r > RINGS[5].r + RINGS[5].w / 2 || abs(t) > ALAND) h = lerp(bh, h, sstep(bw, bw + 3, best)); if (best < 0.2) road = br; } }
  groundAt.road = road; return h;
}

// ---------------- Stadtteile -----------------------------------------------------------------------------------
export const DISTRICTS = { kai: 'Kraterkai', fin: 'Finanzterrassen', alt: 'Altstadt Sankt Elmo', dock: 'Lavadocks', neu: 'Neustadt Mirante', praia: 'Strandviertel Praia', villa: 'Alto Vista', werk: 'Werkviertel' };
export function district(r, t) { const d = t / RAD; if (d < -82) return 'praia'; if (d > 94) return 'dock'; if (r > RINGS[3].r) return d < 22 ? (d < -24 ? 'villa' : 'neu') : d < 58 ? 'alt' : 'werk'; if (d < -34) return 'neu'; if (d < 22) return 'fin'; if (d < 70) return 'alt'; return 'werk'; }
export function placeName(x, z) { const [r, t] = polar(x, z); if (r < BAY) return hyp(x - ISLET.x, z - ISLET.z) < 60 ? 'Leuchtturminsel' : 'Kraterbucht'; if (r < CITY_R + 20 && abs(t) < ALAND + 0.01) return r < RINGS[0].r + 12 ? DISTRICTS.kai : DISTRICTS[district(r, t)]; const c = coastD(x, z); if (c < -30) return 'Offener Atlantik'; const dv = hyp(x - VOLC.x, z - VOLC.z); if (dv < 95) return 'Pico da Cinza'; if (dv < 430) return 'Vulkanhang'; const [u, w] = airLocal(x, z); if (abs(u) < AIR.hw + 30 && abs(w) < AIR.hl + 40) return 'Aeródromo Cinza'; if (z < -1640) return x < -250 ? 'Fajã do Norte' : x > 350 ? 'Costa dos Ventos' : 'Vila do Norte'; if (x < -980) return 'Praia Preta'; if (x < -250) return 'Lorbeerwald'; if (x > 1150) return 'Ostklippen'; return x > 250 ? 'Weinterrassen' : 'Hochland'; }

// ---------------- Blöcke, Grundstücke, Gebäude ------------------------------------------------------------------
export const blocks = [], buildings = [], lots = [];
const SPECIAL = { '0:20': 'platz', '1:26': 'park', '1:20': 'rathaus', '2:18': 'polizei', '3:22': 'klinik', '2:8': 'park', '3:6': 'park', '0:30': 'markt', '4:29': 'park', '1:36': 'container', '0:36': 'container', '0:38': 'container', '1:38': 'container', '2:34': 'parken', '2:14': 'parken', '4:36': 'tank', '1:12': 'tank', '3:30': 'tank', '4:10': 'tank', '1:4': 'pool', '0:12': 'sport' };
let bid = 0;
const NAMEB = { fin: ['Obsidian Trust', 'Sirokko Holding', 'Banco da Cinza', 'Meridian Haus', 'Vulkan Re', 'Atlantis Data', 'Passat Capital', 'Kaldera Plaza'], praia: ['Hotel Espuma', 'Hotel Meerfeuer', 'Residencial Praia', 'Hotel Schwarzer Sand'] };
export function addBuilding(b) { b.id = bid++; b.top = b.y + b.h; buildings.push(b); return b; }
for (let i = 0; i < 5; i++) { const st = i < 3 ? 2 : 1; for (let j = 0; j + st < NJ; j += st) {
  const t0 = angJ(j), t1 = angJ(j + st), a = RINGS[i].r + RINGS[i].w / 2, b = RINGS[i + 1].r - RINGS[i + 1].w / 2, w0 = radial(j).w / 2, w1 = radial(j + st).w / 2, tm = (t0 + t1) / 2, rm = (a + b) / 2, R = rng(1000 + i * 97 + j), D = district(rm, tm), sw = D === 'villa' ? 2.6 : D === 'alt' ? 3 : 4, kind = SPECIAL[i + ':' + j] || 'haus';
  const B = { id: blocks.length, i, j, t0, t1, a, b, w0, w1, sw, d: D, kind, tm, rm, lots: [] }; blocks.push(B); if (kind !== 'haus') continue;
  const depth = (b - a) / 2 - sw - (D === 'alt' ? 1.5 : 3);
  for (const row of [0, 1]) {
    const rf = row ? b - sw : a + sw, rc = row ? rf - depth / 2 : rf + depth / 2, rin = min(rc - depth / 2, rc + depth / 2); // Reihe zur inneren / äußeren Straße
    const s0 = t0 + (w0 + sw) / rin, s1 = t1 - (w1 + sw) / rin, W = (s1 - s0) * rin, tw = { fin: R.r(27, 40), alt: R.r(11.5, 16), praia: R.r(20, 31), neu: R.r(18, 28), villa: R.r(21, 27), werk: R.r(24, 40), dock: R.r(32, 52) }[D], n = max(1, round(W / tw));
    for (let k = 0; k < n; k++) {
      const u0 = lerp(s0, s1, k / n), u1 = lerp(s0, s1, (k + 1) / n), tc = (u0 + u1) / 2, width = (u1 - u0) * rin, gap = { fin: 1.5, alt: 0, praia: 3, neu: 1.2, villa: 7, werk: 1, dock: 5 }[D], corner = k === 0 || k === n - 1;
      const L = { b: B, row, tc, rc, rf, depth, width, k, n, corner }; lots.push(L); B.lots.push(L); if (R.chance({ fin: 0.05, alt: 0.03, praia: 0.12, neu: 0.07, villa: 0.05, werk: 0.14, dock: 0.22 }[D])) { L.empty = 1; continue; }
      const hx = (width - gap) / 2, back = { fin: 1, alt: 0.5, praia: 5, neu: 3, villa: 9, werk: 2, dock: 3 }[D], front = { villa: 5, praia: R.chance(0.5) ? 0 : 3, dock: 2 }[D] || 0, dd = depth - back - front, rr = row ? rf - front - dd / 2 : rf + front + dd / 2, hz = dd / 2, [x, z] = pt(rr, tc), yaw = row ? PI - tc : -tc;
      const g0 = cityH(row ? rf : rf, tc), hmin = min(cityH(rr - hz, tc), cityH(rr + hz, tc)), y0 = cityH(rf, tc) + CURB, foot = hmin - 1.2; // Eingangshöhe an der Straße
      const near = 1 - clamp(hyp((tc / RAD + 8) / 26, (rm - 610) / 150)); let h, style, tiers = null, col, roof = 'flach', shop = 0;
      if (D === 'fin') { h = 24 + 34 * R() + 105 * Math.pow(near, 1.4) * (0.45 + 0.75 * R()); style = R.pick([0, 0, 1, 1, 8]); shop = R.chance(0.72); if (h > 55) { const pod = R.r(9, 17), ix = hx * R.r(0.72, 0.92), iz = hz * R.r(0.62, 0.86); tiers = [{ hx, hz, y: 0, h: pod }, { hx: ix, hz: iz, y: pod, h: h - pod, st: style }]; if (h > 90 && R.chance(0.7)) { const q = h * R.r(0.62, 0.8); tiers[1].h = q - pod; tiers.push({ hx: ix * 0.8, hz: iz * 0.8, y: q, h: h - q }); } } }
      else if (D === 'alt') { h = R.r(7.5, 14.5); style = 2; roof = R.chance(0.78) ? 'ziegel' : 'flach'; shop = R.chance(row === 0 || corner ? 0.5 : 0.25); }
      else if (D === 'praia') { h = i < 2 ? R.r(18, 44) : R.r(9, 22); style = 3; shop = R.chance(i === 0 ? 0.8 : 0.35); }
      else if (D === 'neu') { h = R.r(15, 34) + (R.chance(0.15) ? 16 : 0); style = R.pick([5, 5, 1, 9]); shop = R.chance(0.5); }
      else if (D === 'villa') { h = R.r(5.8, 8.5); style = 6; tiers = [{ hx: hx * R.r(0.7, 0.95), hz: hz * 0.62, y: 0, h: 3.4, oz: -hz * 0.1 }, { hx: hx * R.r(0.45, 0.65), hz: hz * 0.5, y: 3.4, h: h - 3.4, ox: hx * R.r(-0.3, 0.3), oz: -hz * 0.12 }]; }
      else if (D === 'werk') { h = R.r(8, 19); style = R.pick([7, 7, 4]); roof = style === 4 ? 'shed' : 'flach'; shop = style === 7 && R.chance(0.35); }
      else { h = R.r(8, 13); style = 4; roof = R.chance(0.6) ? 'giebel' : 'flach'; }
      const ty = tiers ? null : [{ hx, hz, y: 0, h }]; const nm = NAMEB[D] && h > 60 ? NAMEB[D][floor(R() * NAMEB[D].length)] : null;
      L.bld = addBuilding({ x, z, yaw, hx, hz, y: y0, foot, h, d: D, style, seed: floor(R() * 1e6), roof, shop: shop ? 1 : 0, tiers: tiers || ty, row, front: hz, lot: L, name: nm, corner });
    } } } }

// ---------------- Besondere Orte --------------------------------------------------------------------------------
export const at = (r, d) => { const t = d * RAD, [x, z] = pt(r, t); return { x, z, y: cityH(r, t) + CURB, t, yaw: -t }; };
for (const B of blocks) if (B.kind === 'platz' || B.kind === 'park') { const [x, z] = pt(B.rm, B.tm), R = B.kind === 'platz' || B.i === 1 ? 10.4 : 6.4, y = cityH(B.rm, B.tm) + CURB; let n = 0; while (n < 24 && y - n * STUFE > cityH(B.rm - R - n * TRITT, B.tm) + CURB) n++; terrassen.push({ x, z, R, y, B, n, w2: (R + n * TRITT) ** 2, yaw: -B.tm }); }
// Freibad: ebene Terrasse im Hang; lokale Achsen u am Ring entlang, v hangabwärts. Becken: Mitte, halbe Maße, Tiefe an beiden Enden
export const bad = (() => { const B = blocks.find(q => q.kind === 'pool'); if (!B) return null; const [x, z] = pt(B.rm, B.tm), yaw = -B.tm, c = cos(yaw), s = sin(yaw), y = cityH(B.rm, B.tm) + CURB, w = (u, v) => [x + u * c + v * s, z - u * s + v * c], T = { B, x, z, yaw, c, s, y, w, hx: 31, hz: 13.5, tr: [8, 13], b: [{ u: -8.5, v: 0.6, hx: 12.5, hz: 6.25, t: 2.0, t1: 1.3, art: 2, saat: 0.5 }, { u: 12.2, v: 1.4, hx: 4.5, hz: 3.4, t: 1.15, t1: 1.15, art: 1, saat: 0.2 }, { u: 25.3, v: 2.6, hx: 3.6, hz: 3.0, t: 0.35, t1: 0.35, art: 1, saat: 0.75 }] }; loch({ x, z, yaw, hx: T.hx, hz: T.hz, b: y, netz: 1 }); { const [X, Z] = w(10.5, 26.1); loch({ x: X, z: Z, yaw, hx: 2.5, hz: 7.95, b: 0, netz: 1, nurBild: 1 }); } for (const q of T.b) { const [X, Z] = w(q.u, q.v); loch({ x: X, z: Z, yaw, hx: q.hx, hz: q.hz, b: y - q.t, b1: y - q.t1, w: y - 0.035, rand: 0.03, art: q.art, saat: q.saat }); } return T; })();
export const blockCenter = k => { const [i, j] = k.split(':').map(Number), B = blocks.find(b => b.i === i && b.j === j); return B; };
{ // Sonderbauten in Blöcken
  const sp = (k, o, lx = 0, lz = 0) => { const B = blockCenter(k), t = B.tm + lx / B.rm, r = B.rm + lz, [x, z] = pt(r, t), v = r - o.hz - 1.5, q = o.hx / v; return addBuilding({ x, z, yaw: -t, y: max(cityH(v, t), cityH(v, t - q), cityH(v, t + q)) + CURB + (o.auf || 0), foot: cityH(r - o.hz, t) - 1.2, d: B.d, seed: 77 + bid, roof: 'flach', shop: 0, special: k, front: o.hz, tiers: [{ hx: o.hx, hz: o.hz, y: 0, h: o.h }], ...o }); };
  sp('1:20', { auf: 1.12, hx: 34, hz: 15, h: 19, style: 10, role: 'rathaus', name: 'Câmara de Porto Cinza', tiers: [{ hx: 34, hz: 15, y: 0, h: 19 }, { hx: 6, hz: 6, y: 19, h: 22 }] }, 0, 12);
  sp('2:18', { hx: 36, hz: 14, h: 21, style: 1, role: 'polizei', name: 'Inselpolizei' }, 0, 10); sp('3:22', { hx: 30, hz: 17, h: 30, style: 1, role: 'klinik', name: 'Klinik Santa Elma' }, 0, 8);
  for (const k of ['4:36', '1:12', '3:30', '4:10']) sp(k, { hx: 11, hz: 7, h: 4.6, style: 11, role: 'tank', name: 'Lava Oil' }, 0, 14);
}
export const POI = {
  spawn: at(456, -4), riesenrad: at(446, -27), platz: blockCenter('0:20'), markt: blockCenter('0:30'), leuchtturm: { x: ISLET.x, z: ISLET.z }, observatorium: J.gipfel,
  marina: at(420, -48), hafen: at(446, 108), pier: at(410, 62), helipad: at(446, 34),
};
