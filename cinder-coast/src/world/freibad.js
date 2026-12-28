// Freibad Lagoa: ebene Terrasse im Hang mit drei Becken, Stützmauern, Treppe, Weg zum Eingang und der ganzen Einrichtung
import * as THREE from 'three';
import { bad, cityH, polar, groundAt, CURB } from './layout.js';
import { addBox, addCyl } from './solid.js';
import { addLight } from './lamps.js';
import { noGrass } from './details.js';
import { brunnen } from './fontaene.js';
import { SIGN } from './signs.js';
import { M } from '../core/assets.js';
import { lerp, clamp, hyp, PI } from '../core/math.js';
const { sin, cos, abs, max, min, round, floor, ceil, sqrt } = Math;
export const RINNE = 0.34, TRITTE = { h: 0.155, t: 0.36, v0: 13.92, n: 0, ende: 0 };
const hang = (u, v) => { const [x, z] = bad.w(u, v), [r, t] = polar(x, z); return cityH(r, t) + CURB; };
{ const T = bad, S = TRITTE; if (T) { let i = 1; const m = (T.tr[0] + T.tr[1]) / 2; while (i < 30 && T.y - i * S.h > max(hang(T.tr[0], S.v0 + i * S.t), hang(T.tr[1], S.v0 + i * S.t), hang(m, S.v0 + i * S.t)) + 0.03) i++; S.n = i; S.ende = S.v0 + i * S.t; } }
// Rutsche: gleiche Formel wie in tools/moebel/haus4.py; s in Metern, Ergebnis in Terrassenachsen [u, Höhe über dem Umgang, v, Richtung u, Richtung v, Kurve]
export const RU = { u: 15.6, v: -7.6, r: 3.1, l0: 3.6, y0: 4.52, y1: 0.34, aus: 6 }; RU.l1 = 2.5 * PI * RU.r; RU.l = RU.l0 + RU.l1 + RU.aus;
export function rutsche(s) {
  const { r, l0, l1, l } = RU, t = clamp(s / l), k = t * t * (3 - 2 * t), y = RU.y0 + (RU.y1 - RU.y0) * (0.82 * t + 0.18 * k); let x, z, dx, dz, kr = 0;
  if (s < l0) { x = l0 - s; z = -r; dx = -1; dz = 0; } else if (s < l0 + l1) { const w = (s - l0) / r; x = -sin(w) * r; z = -cos(w) * r; dx = -cos(w); dz = sin(w); kr = 1; } else { x = -r; z = s - l0 - l1; dx = 0; dz = 1; }
  return [RU.u + x, y, RU.v + z, dx, dz, kr];
}
export const TURM = { u: RU.u + RU.l0 + 1.1, v: RU.v - RU.r, h: 4.52, w: 1.1, d: 1.0 };

// ---------------- Boden, Mauern, Stufen -------------------------------------------------------------------------------
export function buildFreibad(scene, mat, Mesher) {
  const T = bad; if (!T) return null; const m = new Mesher(), Y = T.y, H = 2;
  const V = (u, y, v, nu, ny, nv, g, h, kd, W = 0) => { const [x, z] = T.w(u, v); return m.v(x, y, z, nu * T.c + nv * T.s, ny, -nu * T.s + nv * T.c, [g, h, kd, W]); };
  const box = (u0, u1, v0, v1, y0, y1, o = { k: 'mauer' }) => { const [x, z] = T.w((u0 + u1) / 2, (v0 + v1) / 2); return addBox(x, z, T.yaw, abs(u1 - u0) / 2, abs(v1 - v0) / 2, y0, y1, o); };
  // Umgang: Fliesen, an Becken und Rinnen ausgespart
  { const e = RINNE, us = new Set([-T.hx, T.hx]), vs = new Set([-T.hz, T.hz]), k = q => +q.toFixed(4); for (const q of T.b) for (const s of [-1, 1]) { us.add(k(q.u + s * q.hx)); us.add(k(q.u + s * (q.hx + e))); vs.add(k(q.v + s * q.hz)); vs.add(k(q.v + s * (q.hz + e))); }
    const U = [...us].sort((a, b) => a - b), Q = [...vs].sort((a, b) => a - b), G = Q.map(v => U.map(u => V(u, Y, v, 0, 1, 0, u, v, 13))); for (let j = 0; j + 1 < Q.length; j++) for (let i = 0; i + 1 < U.length; i++) { const u = (U[i] + U[i + 1]) / 2, v = (Q[j] + Q[j + 1]) / 2; if (T.b.some(q => { const a = abs(u - q.u), b = abs(v - q.v); return a < q.hx + e && b < q.hz || a < q.hx && b < q.hz + e; })) continue; m.quad(G[j][i], G[j + 1][i], G[j + 1][i + 1], G[j][i + 1]); } }
  // Deckplatte aus hellem Kalkstein zwischen zwei Punkten [u, Oberkante, v]
  const platte = (p, q, w, enden = [0, 0]) => {
    const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], l = Math.hypot(...d), f = hyp(d[0], d[2]), a = [-d[2] / f, 0, d[0] / f], n = [-d[0] * d[1] / (f * l), f / l, -d[2] * d[1] / (f * l)], k = 0.035, t = 0.10, r = 0.014, e = w + k, g0 = abs(d[0]) > abs(d[2]) ? p[0] : p[2], sg = abs(d[0]) > abs(d[2]) ? Math.sign(d[0]) : Math.sign(d[2]);
    const pr = [[-w, -t, 0, -1, -0.05], [-e, -t, 0, -1, 0], [-e, -t, -1, 0, 0], [-e, -r, -1, 0.1, 0.1], [-e, -r, -0.8, 0.6, 0.1], [-e + r, 0, -0.5, 0.86, 0.12], [-e + r, 0, 0, 1, 0.12], [e - r, 0, 0, 1, 0.12 + 2 * e], [e - r, 0, 0.5, 0.86, 0.12], [e, -r, 0.8, 0.6, 0.1], [e, -r, 1, 0.1, 0.1], [e, -t, 1, 0, 0], [e, -t, 0, -1, 0], [w, -t, 0, -1, -0.05]];
    const Z = [p, q].map((c, i) => pr.map(([o, y, no, ny, g]) => V(c[0] + a[0] * o + n[0] * y, c[1] + n[1] * y, c[2] + a[2] * o + n[2] * y, a[0] * no + n[0] * ny, n[1] * ny, a[2] * no + n[2] * ny, g0 + sg * i * l, g, 0, H))); for (let i = 0; i < pr.length; i += 2) m.quad(Z[0][i], Z[1][i], Z[1][i + 1], Z[0][i + 1]);
    [p, q].forEach((c, i) => { if (!enden[i]) return; const s = (i ? 1 : -1) / l, N = d.map(x => x * s), E = [[-e, -t], [-e, 0], [e, 0], [e, -t]].map(([o, y]) => V(c[0] + a[0] * o + n[0] * y, c[1] + n[1] * y, c[2] + a[2] * o + n[2] * y, ...N, 0.1 + o, y + 0.1, 0, H)); m.quad(...E); }); };
  // Mauerstück von a nach b (u, v): Halbdicke w, unten/oben je Ende, sichtbare Stirnseiten
  const mauer = (a, b, w, un, ob, enden = [0, 0], koll = 1) => {
    const du = b[0] - a[0], dv = b[1] - a[1], l = hyp(du, dv), n = [-dv / l, du / l], lg = abs(du) > abs(dv) ? 0 : 1, y1 = [ob[0] - 0.09, ob[1] - 0.09];
    for (const s of [-1, 1]) { const P = [a, b].map(p => [p[0] + n[0] * w * s, p[1] + n[1] * w * s]); m.quad(V(P[0][0], un[0], P[0][1], n[0] * s, 0, n[1] * s, a[lg], 0, 10, H), V(P[1][0], un[1], P[1][1], n[0] * s, 0, n[1] * s, b[lg], 0, 10, H), V(P[1][0], y1[1], P[1][1], n[0] * s, 0, n[1] * s, b[lg], 1, 10, H), V(P[0][0], y1[0], P[0][1], n[0] * s, 0, n[1] * s, a[lg], 1, 10, H)); }
    [a, b].forEach((p, i) => { if (!enden[i]) return; const s = i ? 1 : -1, N = [du / l * s, 0, dv / l * s]; m.quad(...[[-w, un[i]], [w, un[i]], [w, y1[i]], [-w, y1[i]]].map(([o, y]) => V(p[0] + n[0] * o, y, p[1] + n[1] * o, ...N, p[1 - lg] + o, 0, 10, H))); });
    platte([a[0], ob[0], a[1]], [b[0], ob[1], b[1]], w, enden); if (koll) box(min(a[0], b[0]) - (lg ? w : 0), max(a[0], b[0]) + (lg ? w : 0), min(a[1], b[1]) - (lg ? 0 : w), max(a[1], b[1]) + (lg ? 0 : w), min(...un) - 0.6, max(...ob)); };
  const w = 0.19, uw = T.hx + 0.15, vw = T.hz + 0.15, stufig = y => ceil((y + 0.09 - Y) / 0.16) * 0.16 + Y, krone = (u0, v0, u1, v1) => max(stufig(max(hang(u0, v0), hang(u1, v1), Y)), Y + 0.13); T.mauern = [];
  const reihe = (n, f) => { const S = Array.from({ length: n }, (_, i) => f(i)), G = []; for (const s of S) { const g = G.at(-1); if (g && abs(g.o - s.o) < 0.01) { g.b = s.b; g.un = min(g.un, s.un); } else G.push({ ...s }); } G.forEach((g, i) => { const vor = G[i - 1], nach = G[i + 1]; mauer(g.a, g.b, w, [g.un, g.un], [g.o, g.o], [!vor || vor.o < g.o, !nach || nach.o < g.o]); T.mauern.push(g); }); };
  const stueck = (a, b, tal = 0) => ({ a, b, un: min(hang(...a), hang(...b), Y) - 0.5, o: tal ? Y + 0.13 : krone(...a, ...b) });
  { const L = 2 * (uw + w), n = 24; reihe(n, i => stueck([-uw - w + L * i / n, -vw], [-uw - w + L * (i + 1) / n, -vw])); } // bergseits
  for (const s of [-1, 1]) reihe(10, i => stueck([s * uw, lerp(-vw + w, vw - w, i / 10)], [s * uw, lerp(-vw + w, vw - w, (i + 1) / 10)])); // Seiten
  reihe(1, () => stueck([-uw - w, vw], [T.tr[0], vw], 1)); reihe(1, () => stueck([T.tr[1], vw], [uw + w, vw], 1)); // talseits
  // Treppe: Blockstufen mit gerundeter Kante, Wangen mit schräger Abdeckung
  { const { h, t, v0, n } = TRITTE, [u0, u1] = T.tr; for (let i = 0; i <= n; i++) { const va = i ? v0 + (i - 1) * t : T.hz, vb = v0 + i * t, y = Y - i * h, yu = i < n ? y - h : y - 0.3, pr = [[va, y, 0, 1, 0], [vb - 0.012, y, 0, 1, vb - va], [vb - 0.012, y, 0.5, 0.86, 0.05], [vb, y - 0.012, 0.8, 0.6, 0.04], [vb, y - 0.012, 1, 0, 0.0], [vb, yu, 1, 0, -0.10]], Z = [u0, u1].map(u => pr.map(([v, yy, nv, ny, g]) => V(u, yy, v, 0, ny, nv, u * 0.6 + i * 0.37, g, 0, H))); for (let k = 0; k < pr.length; k += 2) m.quad(Z[0][k], Z[0][k + 1], Z[1][k + 1], Z[1][k]); box(u0, u1, va, vb + 0.02, y - 1.2, y); }
    const e = v0 + n * t + 0.30, hoch = 0.17; for (const [a, b] of [[u0 - 0.28, u0], [u1, u1 + 0.28]]) { const c = (a + b) / 2; mauer([c, T.hz + 0.34], [c, v0], 0.14, [Y - 3, Y - 3], [Y + 0.13, Y + 0.13]); const N = 8; for (let i = 0; i < N; i++) { const p = lerp(v0, e, i / N), q = lerp(v0, e, (i + 1) / N), o = v => Y + 0.13 - max(0, v - v0 - 0.1) * h / t + (hoch - 0.13); mauer([c, p], [c, q], 0.14, [hang(c, p) - 0.5, hang(c, q) - 0.5], [i ? o(p) : Y + 0.13, o(q)], [0, i === N - 1]); } } }
  // Weg zum Eingang: Platten zwischen Granitkanten, folgt dem Hang
  { const a = TRITTE.ende - 0.05, b = 34.06, n = 28, [u0, u1] = T.tr; let p = null; for (let i = 0; i <= n; i++) { const v = lerp(a, b, i / n), r = [u0, (u0 + u1) / 2, u1].map(u => V(u, hang(u, v) + 0.004, v, 0, 1, 0.09, u, v, 5)); if (p) for (const k of [0, 1]) m.quad(p[k], r[k], r[k + 1], p[k + 1]); p = r; }
    for (const u of [u0 - 0.05, u1 + 0.05]) for (let i = 0; i < 12; i++) { const v = lerp(a, 33.95, i / 12), q = lerp(a, 33.95, (i + 1) / 12); platte([u, hang(u, v) + 0.035, v], [u, hang(u, q) + 0.035, q], 0.025); } platte([u0 - 0.1, hang(u0, 34.05) + 0.02, 34.05], [u1 + 0.1, hang(u1, 34.05) + 0.02, 34.05], 0.14, [1, 1]); }
  // Beckenränder als Körper: aus dem Wasser kommt man nur über Kante, Leiter oder flache Stufe
  for (const q of T.b) { const d = 0.5, u0 = q.u - q.hx, u1 = q.u + q.hx, v0 = q.v - q.hz, v1 = q.v + q.hz, y = Y - q.t - 0.5; box(u0 - d, u1 + d, v0 - d, v0, y, Y); box(u0 - d, u1 + d, v1, v1 + d, y, Y); box(u0 - d, u0, v0, v1, y, Y); box(u1, u1 + d, v0, v1, y, Y); }
  const o = new THREE.Mesh(m.geo('aG'), mat); o.receiveShadow = o.castShadow = true; o.matrixAutoUpdate = false; o.layers.enable(3); scene.add(o); return o;
}

// ---------------- Einrichtung -----------------------------------------------------------------------------------------
export function freibad({ P, F, B, bp, dim, treeSpots, lampB, lampC, bench, seats }) {
  const T = bad, Y = T.y, [W, H] = dim(B), hs = (a, b = 0) => { const s = sin(a * 12.9898 + b * 78.233 + 4.7) * 43758.5453; return s - floor(s); };
  const teil = (n, u, y, v, o = {}, dyaw = 0) => { const [x, z] = T.w(u, v), s = M.rec.get('m.' + n).s, d = o.w != null || o.h != null ? [o.w != null ? o.w - s[0] : 0, o.h != null ? o.h - s[2] : 0, 0] : null; return F.neu(n, x, y, z, T.yaw + dyaw, d ? { ...o, d } : o); };
  const box = (u, v, hu, hv, y0, y1, o = { k: 'metall' }) => { const [x, z] = T.w(u, v); return addBox(x, z, T.yaw, hu, hv, y0, y1, o); }, cyl = (u, v, r, y0, y1, o = { k: 'metall' }) => { const [x, z] = T.w(u, v); return addCyl(x, z, r, y0, y1, o); };
  const BLAU = 0x12507a, TUERKIS = 0x118f96, GELB = 0xf2c81e, HELL = 0xf4f1ea, DUNKEL = 0x20322f;
  for (const [u, v, hu, hv] of [[0, 0, T.hx + 0.5, T.hz + 0.5], [(T.tr[0] + T.tr[1]) / 2, (T.hz + 34) / 2, 2.95, (34 - T.hz) / 2]]) { const [x, z] = T.w(u, v); noGrass.push({ x, z, yaw: T.yaw, hx: hu, hz: hv }); }
  // Überlaufrinnen um alle Becken
  for (const q of T.b) for (const [l, s, dy] of [[2 * q.hx, 1, 0], [2 * q.hx, -1, PI], [2 * q.hz, 1, PI / 2], [2 * q.hz, -1, -PI / 2]]) { const n = round(l), k = l / n; for (let i = 0; i < n; i++) { const p = -l / 2 + (i + 0.5) * k, [u, v] = abs(sin(dy)) < 0.5 ? [q.u + p, q.v + s * q.hz] : [q.u + s * q.hx, q.v + p]; teil('rinneB', u, Y, v, { c1: BLAU, w: k / 2 }, dy); } }
  const G = T.b[0], S = T.b[1], K = T.b[2], yw = Y - 0.035; // großes, Rutsch- und Kinderbecken
  teil('startB', G.u - G.hx, Y, G.v, { c1: BLAU }); for (let i = 0; i < 5; i++) box(G.u - G.hx - 0.66, G.v + (i - 2) * 2.5, 0.3, 0.27, Y, Y + 0.66, { k: 'stein' });
  for (const l of [-3.75, -1.25, 1.25, 3.75]) for (let i = 0; i < 10; i++) teil('leineB', G.u - G.hx + 1.25 + i * 2.5, yw, G.v + l, { c1: 0xc8321c });
  for (const [u, v, dy] of [[G.u - G.hx + 1.5, G.v - G.hz, 0], [G.u + G.hx - 1.5, G.v - G.hz, 0], [G.u - G.hx + 1.5, G.v + G.hz, PI], [G.u + G.hx - 1.5, G.v + G.hz, PI], [S.u + S.hx, S.v + 1.6, -PI / 2]]) { teil('leiterB', u, Y, v, { c1: HELL }, dy); const n = [sin(dy), cos(dy)]; for (const s of [-0.27, 0.27]) cyl(u + n[1] * s - n[0] * 0.3, v - n[0] * s - n[1] * 0.3, 0.05, Y, Y + 0.84); }
  // Aufsicht mit Rettungsring
  teil('stuhlB', G.u, Y, G.v - G.hz - 2.25, { c1: GELB, c2: HELL }); box(G.u, G.v - G.hz - 2.25, 0.5, 0.6, Y, Y + 1.83, { k: 'metall' }); T.aufsicht = [G.u, Y + 1.40, G.v - G.hz - 2.25];
  for (const [u, v, dy] of [[5.7, -4.6, PI], [-23.6, 7.9, 0], [18.4, 6.4, 0]]) { teil('ring', u, Y, v, { c1: 0xe8532a, b: 3 }, dy); cyl(u, v, 0.08, Y, Y + 1.6); }
  // Umkleiden und Duschen an der Bergmauer
  const KF = [0x1f8f92, 0xd9482a, 0xe0b020, 0x2a5f9e]; for (let i = 0; i < 15; i++) { const u = -29.7 + i * 1.32; teil('kabineB', u, Y, -12.72, { c2: KF[i % 4] }); box(u, -12.72, 0.65, 0.68, Y, Y + 2.6, { k: 'holz' }); }
  for (const u of [-7.6, -4.6]) { teil('duscheB', u, Y, -11.6, { c1: 0xd8cbb0 }); box(u, -11.6, 0.15, 0.12, Y, Y + 2.3, { k: 'stein' }); }
  // Rutsche mit Treppenturm
  teil('rutscheB', RU.u, Y, RU.v, { c1: TUERKIS, c2: 0xc4e6e2 }); teil('rutschT', TURM.u, Y, TURM.v, { c1: GELB, c2: HELL });
  for (const a of [0.55, 2.2, 3.75, 5.3]) cyl(RU.u - sin(a) * 4.05, RU.v - cos(a) * 4.05, 0.09, Y, Y + 4.6); for (const s of [-1, 1]) for (const q of [-1, 1]) cyl(TURM.u + s * TURM.w, TURM.v + q * TURM.d, 0.07, Y, Y + 5.6);
  { const { u, v, h, w, d } = TURM, h1 = h / 2, r = 0.27, n = 12, x1 = u + w + r * n, x2 = x1 + 1, x3 = x2 + r * n; for (let i = 0; i < n; i++) { for (const [x, y] of [[x3 - (i + 0.5) * r, 0], [x1 - (i + 0.5) * r, h1]]) { const t = Y + y + h1 * (i + 0.5) / n + 0.033; box(x, v, r / 2 + 0.01, 0.5, t - 0.1, t); } }
    box((x1 + x2) / 2, v, 0.5, 0.5, Y + h1 - 0.12, Y + h1); box(u, v, w, d, Y + h - 0.16, Y + h); const zaun = { k: 'zaun' }; for (const s of [-1, 1]) { box(u, v + s * d, w, 0.03, Y + h, Y + h + 1.1, zaun); box((x1 + x2) / 2, v + s * 0.5, 0.5, 0.03, Y + h1, Y + h1 + 0.95, zaun); box(u + w, v + s * 0.78, 0.03, 0.22, Y + h, Y + h + 1.1, zaun); box(u - w, v + s * 0.81, 0.03, 0.19, Y + h, Y + h + 1.1, zaun); for (let i = 0; i < 6; i++) for (const [x, y] of [[x3 - (i + 0.5) * r * 2, 0], [x1 - (i + 0.5) * r * 2, h1]]) { const t = Y + y + h1 * (i + 0.5) / 6; box(x, v + s * 0.5, r, 0.03, t - 0.2, t + 0.95, zaun); } } box(x1 + 1, v, 0.02, 0.01, Y, Y + 0.01); }
  for (let s = 0.6; s < RU.l - 0.4; s += 1.1) { const [u, y, v, du, dv] = rutsche(s), [x, z] = T.w(u, v); addBox(x, z, T.yaw + Math.atan2(-dv, du), 0.6, 0.5, Y + y - 0.05, Y + y + 0.12, { k: 'glas', rutsche: 1 }); }
  // Wasserpilz im Kinderbecken, Zulauf am Ende der Rutsche
  teil('pilzB', K.u + 0.5, Y - K.t, K.v, { c1: 0xf2b81e }); cyl(K.u + 0.5, K.v, 0.16, Y - 1, Y + 1.5, { k: 'stein' }); { const [x, z] = T.w(K.u + 0.5, K.v), e = rutsche(RU.l), [ex, ez] = T.w(e[0], e[2]); brunnen.push({ x, y: Y - K.t, z, yaw: T.yaw, art: 'pilz', w: K.t - 0.035, r: 1.6, nurStrahl: 1 }, { x: ex, y: Y + RU.y1, z: ez, yaw: T.yaw, art: 'rutsche', w: -RU.y1 - 0.035, r: 1, nurStrahl: 1 }); }
  // Kiosk mit Sitzplätzen
  { const u = 4.0, v = -11.75; T.kiosk = [u, v]; }
  // Liegen in Paaren mit Schirm
  const lieg = (u, v, i) => { const c = [0xe8c81e, 0x0f7f86, 0xd8532e, HELL][i % 4], c2 = c === HELL ? 0x1d5f86 : HELL; teil('schirm', u, Y, v + 0.5, { c1: c, c2 }); cyl(u, v + 0.5, 0.05, Y, Y + 2.2); for (const s of [-1, 1]) { const du = (hs(u, s) - 0.5) * 0.14; teil('liege', u + s * 0.86, Y, v, { c1: c, c2 }, PI + du); box(u + s * 0.86, v, 0.34, 0.9, Y, Y + 0.36, { k: 'holz' }); (T.liegen ||= []).push([u + s * 0.86, v, PI + du, hs(u, s + 5)]); if (hs(u, s + 9) < 0.45) teil('handtuch', u + s * 0.86, Y + 0.375, v - 0.2, { c1: [0xd8532e, 0x1d7f86, 0xe8c81e, 0xd08a92][floor(hs(u, s + 3) * 4)], c2: HELL, k: 0.62 }, PI + du); } };
  for (let i = 0; i < 9; i++) lieg(-28 + i * 3.75, 10.9, i); for (let i = 0; i < 3; i++) lieg(17.5 + i * 3.9, 10.9, i + 1);
  // Glasgeländer talseits, Zaun auf den übrigen Mauern
  for (const [a, b] of [[-31.2, T.tr[0] - 0.02], [T.tr[1] + 0.02, 31.2]]) { const n = round((b - a) / 1.5), k = (b - a) / n; for (let i = 0; i < n; i++) teil('glasV', a + (i + 0.5) * k, Y + 0.13, T.hz + 0.15, { c2: 0x9fc4c0, w: k / 2 - 0.012 }); box((a + b) / 2, T.hz + 0.15, (b - a) / 2, 0.04, Y, Y + 1.18, { k: 'glas' }); }
  for (const g of T.mauern) { if (g.a[1] > 13 && g.b[1] > 13) continue; const l = hyp(g.b[0] - g.a[0], g.b[1] - g.a[1]), n = max(1, round(l / 2.5)), quer = abs(g.b[0] - g.a[0]) < 0.1; for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, u = lerp(g.a[0], g.b[0], t), v = lerp(g.a[1], g.b[1], t); teil('zaunS', u, g.o, v, { c2: DUNKEL, w: l / n / 2 }, quer ? PI / 2 : 0); } box((g.a[0] + g.b[0]) / 2, (g.a[1] + g.b[1]) / 2, quer ? 0.03 : l / 2, quer ? l / 2 : 0.03, g.o, g.o + 1.42, { k: 'zaun' }); }
  // Handläufe der Treppe
  { const { h, t, v0, n } = TRITTE, y0 = Y + 0.13, e = v0 + n * t, l = hyp(e - v0, n * h), w = Math.atan2(n * h, e - v0); for (const u of [T.tr[0] - 0.14, (T.tr[0] + T.tr[1]) / 2, T.tr[1] + 0.14]) { const mi = abs(u - 10.5) < 1, d = mi ? -0.13 : 0.04; teil('holm', u, y0 + d + 0.92 - n * h / 2, (v0 + e) / 2, { c2: 0x8d9496, w: l / 2, roll: w }, -PI / 2 + PI); for (let i = 0; i <= 6; i++) { const k = i / 6; teil('stabE', u, y0 + d - n * h * k + (mi ? -0.02 : 0), lerp(v0, e, k), { c2: 0x8d9496 }); } } }
  // Außenzaun mit Buschreihe, Eingang am unteren Gehweg
  const grund = (x, z) => groundAt(x, z), rand = (f, n, frei) => { for (let i = 0; i < n; i++) { const [x0, z0] = f(i / n), [x1, z1] = f((i + 1) / n), l = hyp(x1 - x0, z1 - z0), x = (x0 + x1) / 2, z = (z0 + z1) / 2; if (frei && frei(x, z)) continue; const g0 = grund(x0, z0), g1 = grund(x1, z1), y = min(g0, g1) + abs(g1 - g0) * 0.35 - 0.02, yaw = Math.atan2(-(z1 - z0), x1 - x0); F.neu('zaunS', x, y, z, yaw, { c2: DUNKEL, d: [l / 2 - 1.25, 0, 0] }); addBox(x, z, yaw, l / 2, 0.04, y - 0.4, y + 1.42, { k: 'zaun' }); } };
  const pol = (u, v) => { const [x, z] = bp(B, u, v); return [x, z]; }, tor = (x, z) => { const dx = x - T.x, dz = z - T.z; return abs(dx * T.c - dz * T.s - 10.5) < 3.75; }, U = W - 0.6, V = H - 0.55;
  rand(t => pol(lerp(-U, U, t), V), round(2 * U / 2.5), tor); rand(t => pol(lerp(-U, U, t), -V), round(2 * U / 2.5)); for (const s of [-1, 1]) rand(t => pol(s * U, lerp(-V, V, t)), round(2 * V / 2.5));
  const busch = (u, v, i) => { const [x, z] = pol(u, v); if (tor(x, z) && v > 0) return; const q = hs(i, v); treeSpots.push({ x, z, k: q < 0.5 ? 'lorbeer' : q < 0.72 ? 'oleander' : q < 0.9 ? 'busch' : 'hort', s: q < 0.5 ? 0.42 + 0.12 * hs(i, 3) : 0.8 + 0.35 * hs(i, 3) }); };
  for (let i = 0; i < 44; i++) busch(lerp(-U + 1.2, U - 1.2, (i + 0.5) / 44) + hs(i, 1) * 0.8, V - 1.15, i); for (let i = 0; i < 26; i++) busch(lerp(-U + 1.2, U - 1.2, (i + 0.5) / 26) + hs(i, 2), -V + 1.2, i + 50); for (const s of [-1, 1]) for (let i = 0; i < 16; i++) busch(s * (U - 1.2), lerp(-V + 3, V - 3, (i + 0.5) / 16), i + s * 100);
  { const v = 33.1, u = 10.5, y = max(hang(u - 3.3, v), hang(u + 3.3, v)) - 0.03; teil('portalB', u, y, v, { c1: 0xd8cbb0, c2: DUNKEL, a: SIGN.misc + 18, an: 1 }); for (const s of [-1, 1]) { box(u + s * 3.35, v, 0.27, 0.27, y - 1, y + 3.85, { k: 'mauer' }); box(u + s * 0.95, v, 0.14, 0.43, y - 0.4, y + 0.95); box(u + s * 2.2, v, 0.86, 0.04, y - 0.4, y + 1.05, { k: 'zaun' }); box(u + s * 2.95, v - 0.7, 0.05, 0.62, y, y + 1.9, { k: 'zaun' }); } const [x, z] = T.w(u, v + 1.2); addLight(x, z, 9, [1, 0.86, 0.62], 1.3); }
  // Licht, Bänke, Palmen am Weg
  for (const [u, v] of [[-30.1, 12.3], [-9.6, 12.4], [6.6, 12.3], [14.4, 12.3], [30.1, 12.3], [8.4, -12.2], [-9.4, -12.4]]) { const [x, z] = T.w(u, v); lampC(x, z, T.yaw + (v > 0 ? PI : 0)); } for (const [u, v] of [[7.1, 21.5], [13.9, 25.5], [7.1, 29.5]]) { const [x, z] = T.w(u, v); lampB(x, z); }
  for (const [u, v, a] of [[7.2, 25.5, PI / 2], [13.8, 21.5, -PI / 2], [13.8, 29.5, -PI / 2]]) { const [x, z] = T.w(u, v); bench(x, z, T.yaw + a, undefined, 'bank2'); }
  // Liegewiese am Hang: Handtücher und Schirme, dem Gefälle folgend
  for (let i = 0; i < 34; i++) { const u = -46 + (i % 17) * 5.6 + (hs(i, 11) - 0.5) * 2.4, v = 18.5 + floor(i / 17) * 6.2 + (hs(i, 12) - 0.5) * 2.6; if (abs(u - 10.5) < 5.4 || hs(i, 13) < 0.3) continue; const a = (hs(i, 14) - 0.5) * 0.9 + PI, g = hang(u, v), nv = (hang(u, v + 0.8) - hang(u, v - 0.8)) / 1.6, nu = (hang(u + 0.8, v) - hang(u - 0.8, v)) / 1.6, o = { pitch: -Math.atan(nv * cos(a) + nu * sin(a)), roll: Math.atan(nu * cos(a) - nv * sin(a)) }; teil('handtuch', u, g + 0.03, v, { c1: [0xd8532e, 0x1d7f86, 0xe8c81e, 0xd08a92, 0x2a5f9e][floor(hs(i, 15) * 5)], c2: HELL, ...o }, a); { const [x, z] = T.w(u, v); noGrass.push({ x, z, yaw: T.yaw + a, hx: 0.5, hz: 0.98 }); (T.tuecher ||= []).push([u, g, v, a, hs(i, 16)]); } if (hs(i, 17) < 0.35) teil('strandschirm', u + 1.0, hang(u + 1, v), v + 0.4, { c1: [0xe8c81e, 0xa8321e, 0x0f7f86][floor(hs(i, 18) * 3)], c2: HELL }); }
  addLight(...T.w(G.u, G.v), 24, [0.12, 0.8, 0.9], 1.1); addLight(...T.w(S.u, S.v), 9, [0.12, 0.8, 0.9], 1); addLight(...T.w(K.u, K.v), 8, [0.12, 0.8, 0.9], 0.9);
}
