// Figuren-Baukasten: Körper + Kleidung (Lagen), Hände, Schuhe, Köpfe, Frisuren. A-Pose, 1.80 m, Blick nach +z, links = +x.
import { surfaceNets, project, snapEdges, cut, finish, simplify, merge, mirrorX, compact } from './mesher.mjs';
import { box, box2, smin, smax, cone, ellipsoid, sphere, curve, sstep, clamp, noise3, lerp, cylY, torusY } from './sdf.mjs';
const { abs, max, min, hypot: hyp, sin, cos, PI } = Math, sq = v => v * v;
export const H = { skin: 0, lip: 1, hair: 2, eye: 3, iris: 4, pupil: 5, top: 6, top2: 7, pants: 8, shoe: 9, sole: 10, belt: 11, metal: 12, accent: 13, brow: 14, lash: 15, stubble: 16, glass: 17, inner: 18, reflect: 19 };
export const BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'fingL', 'clavR', 'armR', 'foreR', 'handR', 'fingR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR'];
const B = Object.fromEntries(BONES.map((b, i) => [b, i]));
const A40 = 40 * PI / 180, AD = [sin(A40), -cos(A40), 0], add = (p, d, l) => [p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l];

export function rig(f) { // Gelenkpositionen (linke Seite), f = weiblich
  const S = [f ? 0.158 : 0.18, 1.42, -0.02], E = add(S, AD, 0.282), W = add(E, [AD[0], AD[1], 0.06], 0.252), F = add(W, AD, 0.088);
  return { hips: [0, 0.97, 0], spine: [0, 1.08, -0.005], chest: [0, 1.24, -0.012], neck: [0, 1.475, -0.024], head: [0, 1.565, -0.004], clav: [0.03, 1.425, -0.012], arm: S, fore: E, hand: W, fing: F, thigh: [f ? 0.092 : 0.09, 0.93, 0], shin: [0.105, 0.515, 0.01], foot: [0.11, 0.09, -0.02], toe: [0.112, 0.028, 0.105] };
}
function anatomy(f, heavy = 0) {
  const R = rig(f), S = R.arm, E = R.fore, W = R.hand, T = R.thigh, K = R.shin, A = R.foot, h = heavy;
  const torso = f ? (x, y, z) => {
    let d = ellipsoid(x, y, z, 0, 1.28, -0.014, 0.136, 0.2, 0.097);
    d = smin(d, ellipsoid(x, y, z, 0.066, 1.288, 0.068, 0.06, 0.058, 0.05), 0.045); d = smin(d, ellipsoid(x, y, z, 0, 1.4, -0.035, 0.125, 0.055, 0.06), 0.06);
    d = smin(d, ellipsoid(x, y, z, 0, 1.1, -0.004, 0.108, 0.15, 0.08), 0.08); d = smin(d, ellipsoid(x, y, z, 0, 0.965, -0.005, 0.163, 0.118, 0.108), 0.08); d = smin(d, ellipsoid(x, y, z, 0.075, 0.925, -0.06, 0.088, 0.088, 0.078), 0.05);
    d = smin(d, cone(x, y, z, 0, 1.42, -0.03, 0, 1.57, -0.008, 0.05, 0.026), 0.03); return smin(d, cone(x, y, z, 0.028, 1.474, -0.03, S[0] - 0.018, 1.418, -0.022, 0.036, 0.038), 0.05);
  } : (x, y, z) => {
    let d = ellipsoid(x, y, z, 0, 1.275, -0.014, 0.16 + 0.03 * h, 0.21, 0.112 + 0.03 * h);
    d = smin(d, ellipsoid(x, y, z, 0.075, 1.335, 0.05 + 0.02 * h, 0.085, 0.06, 0.046), 0.06); d = smin(d, ellipsoid(x, y, z, 0, 1.402, -0.038, 0.155, 0.058, 0.068), 0.06);
    d = smin(d, ellipsoid(x, y, z, 0, 1.1 - 0.01 * h, 0.075 * h, 0.132 + 0.055 * h, 0.155, 0.092 + 0.07 * h), 0.09); d = smin(d, ellipsoid(x, y, z, 0, 0.965, 0.01 * h, 0.164 + 0.03 * h, 0.125, 0.108 + 0.025 * h), 0.07); d = smin(d, ellipsoid(x, y, z, 0.07, 0.925, -0.052, 0.082, 0.085, 0.072), 0.05);
    d = smin(d, cone(x, y, z, 0, 1.42, -0.032, 0, 1.57, -0.008, 0.06 + 0.012 * h, 0.034 + 0.008 * h), 0.03); return smin(d, cone(x, y, z, 0.03, 1.482, -0.036, S[0] - 0.022, 1.424, -0.022, 0.044, 0.046), 0.05);
  };
  const k = f ? 0.84 : 1 + 0.18 * h, L = f ? 0.98 : 1 + 0.14 * h;
  const upper = (x, y, z, o = 0) => smin(sphere(x, y, z, S[0] - 0.008, S[1] - 0.014, S[2], 0.059 * k + o), cone(x, y, z, ...S, ...E, 0.053 * k + o, 0.0415 * k + o), 0.04);
  const M1 = add(E, AD, 0.055), fore = (x, y, z, o = 0) => smin(cone(x, y, z, ...E, ...W, 0.041 * k + o, 0.028 * k + o), sphere(x, y, z, ...M1, 0.043 * k + o), 0.05);
  const arm = (x, y, z, o = 0) => smin(upper(x, y, z, o), fore(x, y, z, o), 0.03);
  const thigh = (x, y, z, o = 0) => cone(x, y, z, ...T, ...K, 0.083 * L + o, 0.056 * L + o);
  const calf = (x, y, z, o = 0) => smin(cone(x, y, z, K[0], K[1] - 0.01, K[2], ...A, 0.053 * L + o, 0.037 * L + o), ellipsoid(x, y, z, 0.107, 0.375, -0.025, 0.05 * L + o, 0.115, 0.05 * L + o), 0.05);
  const leg = (x, y, z, o = 0) => smin(thigh(x, y, z, o), calf(x, y, z, o), 0.05);
  const along = (x, y, z) => (x - S[0]) * AD[0] + (y - S[1]) * AD[1]; // Strecke entlang des Arms ab Schulter
  return { R, S, E, W, torso, upper, fore, arm, thigh, calf, leg, along, f };
}
// Stofffalten: grobes Rauschen, an Gelenken stärker
const fold = (x, y, z, a = 0.0045, s = 1) => a * (noise3(x * 19 * s, y * 11 * s + z * 6, z * 19 * s) + 0.5 * noise3(x * 34 * s + 9, y * 26 * s, z * 34 * s));

// ---------------- Kleidung: jede Lage {f(x,y,z,sx), m}; außen gewinnt ------------------------
const neckHole = (r, y0 = 1.505, z0 = 0.0, d = 0.055) => (x, y, z) => ellipsoid(x, y, z, 0, y0, z0, r, d, r * 1.05);
function shirt(a, { o = 0.013, sleeve = 0.15, hem = 0.92, m = H.top, neck = 0.078, neckY = 1.51, cuff = 0.012, w = 0.012, flare = 0.01, amt = 0.0045, rim = 0.3 } = {}) {
  const hole = neckHole(neck, neckY), hip = a.f ? 0.166 : 0.172;
  const outer = (x, y, z) => {
    const t = rim + (1 - rim) * sstep(0, 0.045, hole(x, y, z)); let d = a.torso(x, y, z) - o * t - flare * sstep(1.12, 0.92, y) - fold(x, y, z, amt) * t; const s = a.along(x, y, z);
    if (hem < 0.965 && y < 1.12) d = smin(d, ellipsoid(x, y, z, 0, 0.92, -0.006, hip + o + flare, 0.2, 0.118 + o + flare), 0.05);
    if (sleeve > 0) d = smin(d, (sleeve > 0.3 ? a.arm(x, y, z, o + w * 0.6) : a.upper(x, y, z, o + w * sstep(0, 0.16, s))) - fold(x, y, z, amt * 1.2), 0.045);
    return d; };
  const lim = (x, y, z) => { const s = a.along(x, y, z); let l = max(hem - y, -hole(x, y, z), y - 1.53); if (sleeve > 0) { if (x > a.S[0] - 0.02 && a.arm(x, y, z) < 0.07) l = max(l, s - sleeve); } else l = max(l, 0.088 - hyp(x - a.S[0] - 0.012, y - a.S[1] + 0.01)); return l; };
  return { m, f: (x, y, z) => max(outer(x, y, z), lim(x, y, z)), edges: [[outer, lim]] };
}
function trousers(a, { o = 0.016, hem = 0.075, m = H.pants, wide = 0.006, top = 1.035, amt = 0.005 } = {}) {
  return { m, f: (x, y, z) => { let d = max(a.torso(x, y, z) - o * 0.8, y - top); const g = o * 0.85 + wide * sstep(0.6, 0.15, y); d = smin(d, max(a.leg(x, y, z, g), y - 0.98), 0.045); d -= fold(x, y, z, amt * (1 + 0.9 * sstep(0.2, 0.09, y) + 0.5 * Math.exp(-sq((y - 0.52) / 0.07)))); return max(d, hem - y, y - top); } };
}
const belt = (a, y0 = 1.0, m = H.belt) => ({ m, f: (x, y, z) => max(a.torso(x, y, z) - 0.021, abs(y - y0) - 0.017), cuts: [] });
const open = (w0, w1, y0 = 0.9, y1 = 1.45) => (x, y, z) => max(x - lerp(w0, w1, clamp((y - y0) / (y1 - y0), 0, 1)), -z); // Jackenöffnung vorn
const minus = (L, g) => ({ ...L, edges: [...(L.edges || []), [L.f, (x, y, z) => -g(x, y, z)]], f: (x, y, z, s) => max(L.f(x, y, z, s), -g(x, y, z, s)) });
const skinL = a => ({ m: H.skin, f: (x, y, z) => min(max(a.torso(x, y, z), y - 1.535), max(a.arm(x, y, z), a.along(x, y, z) - 0.531), a.leg(x, y, z)) });
const collar = (a, r = 0.074, h = 0.03, m = H.top, y0 = 1.468) => ({ m, own: { cell: 0.0062, tris: 420, lo: [-0.14, 1.41, -0.15], hi: [0.14, 1.56, 0.15] }, f: (x, y, z) => (z > 0.02 && x < 0.01 + 0.3 * max(0, y - y0 + 0.03) ? 1 : 0) * 0.02 + smax(abs(hyp(x, (z + 0.012) * 0.97) - r - 0.3 * (y - y0)) - 0.0062, abs(y - y0 - 0.1 * (z < 0 ? -z : -z * 1.5) - 0.004) - h * 0.7, 0.004) });

function outfits() {
  const m = anatomy(false), mh = anatomy(false, 1), w = anatomy(true);
  const pocket = (x0, y0, hx, hy) => (x, y, z) => max(box2(x, y, x0, y0, hx, hy, 0.01), -z);
  const O = {
    tee: { a: m, shoes: 'sneaker', L: [skinL(m), trousers(m), belt(m), shirt(m, { sleeve: 0.17, hem: 0.915 })] },
    jacke: { a: m, shoes: 'boot', L: [skinL(m), trousers(m, { o: 0.014 }), belt(m), shirt(m, { sleeve: 0.1, hem: 0.95, m: H.top2 }), minus(shirt(m, { o: 0.032, sleeve: 0.515, hem: 0.93, neck: 0.086, neckY: 1.5, flare: 0.004, amt: 0.006 }), open(0.075, 0.05)), collar(m, 0.082, 0.034)] },
    anzug: { a: m, shoes: 'dress', L: [skinL(m), trousers(m, { o: 0.017, amt: 0.0025, wide: 0.012 }), shirt(m, { sleeve: 0.52, hem: 0.98, m: H.top2, neck: 0.064, neckY: 1.52, amt: 0.002 }), minus(shirt(m, { o: 0.03, sleeve: 0.5, hem: 0.835, neck: 0.082, neckY: 1.51, flare: 0.012, amt: 0.0022, cuff: 0 }), (x, y, z) => max(x - max(0.004, (y - 1.12) * 0.27) + max(0, 0.95 - y) * -0.25, -z)), collar(m, 0.066, 0.02, H.top2, 1.477), { m: H.accent, f: (x, y, z) => max(m.torso(x, y, z) - 0.022, x - (y > 1.42 ? 0.016 : 0.018 + (1.42 - y) * 0.06), -z, 1.1 - y, y - 1.455) }], reg: [{ m: H.inner, mid: (x, y, z) => (z > 0 && y > 1.1 ? x - max(0.004, (y - 1.12) * 0.27) - 0.03 * sstep(1.12, 1.3, y) : 1), g: (x, y, z) => max(abs(x - max(0.004, (y - 1.12) * 0.27) - 0.03 * sstep(1.12, 1.3, y)) - 0.0022, 1.12 - y, y - 1.42, -z), on: H.top }] },
    hoodie: { a: m, shoes: 'sneaker', L: [skinL(m), trousers(m, { o: 0.02, wide: 0.0, hem: 0.085, amt: 0.007 }), shirt(m, { o: 0.028, sleeve: 0.51, hem: 0.9, neck: 0.08, neckY: 1.515, flare: 0, amt: 0.007 }), { m: H.top, f: (x, y, z) => smin(torusY(x, (y - 1.468) * 1.1 - 0.5 * z * (z < 0 ? 0.35 : 0.2), z, 0, 0, -0.015, 0.088, 0.026), ellipsoid(x, y, z, 0, 1.42, -0.125, 0.095, 0.085, 0.05), 0.05) - fold(x, y, z, 0.004) }], reg: [{ m: H.inner, mid: (x, y, z) => (z > 0 ? box2(x, y, 0, 1.03, 0.115 - 0.3 * max(0, y - 1.02), 0.07, 0.01) : 1), g: (x, y, z) => max(abs(box2(x, y, 0, 1.03, 0.115 - 0.3 * max(0, y - 1.02), 0.07, 0.01)) - 0.002, -z), on: H.top }, { m: H.top2, g: (x, y) => y - 0.935, on: H.top }] },
    sport: { a: m, shoes: 'sneaker', L: [skinL(m), trousers(m, { o: 0.02, hem: 0.56, wide: 0.004, amt: 0.007, top: 0.99 }), shirt(m, { sleeve: 0, hem: 0.9, neck: 0.092, neckY: 1.5, o: 0.016, flare: 0.014 })], reg: [{ m: H.accent, g: (x, y, z) => max(abs(z + 0.005) - 0.014, 0.1 - x), on: H.pants }] },
    strand: { a: m, shoes: null, L: [skinL(m), trousers(m, { o: 0.022, hem: 0.6, wide: 0, amt: 0.008, top: 1.0 })], reg: [{ m: H.accent, g: (x, y) => abs(y - 0.985) - 0.008, on: H.pants }] },
    polizei: { a: m, shoes: 'boot', L: [skinL(m), trousers(m, { o: 0.018, wide: 0.004 }), shirt(m, { o: 0.016, sleeve: 0.18, hem: 0.97, neck: 0.07, neckY: 1.515, amt: 0.003 }), collar(m, 0.07, 0.02, H.top, 1.472), { m: H.top2, f: (x, y, z) => max(m.torso(x, y, z) - 0.034, 1.06 - y, y - 1.4 + 2.5 * sq(max(0, x - 0.08)), x - 0.145, -neckHole(0.1, 1.5)(x, y, z)) }, { m: H.belt, f: (x, y, z, s) => min(max(m.torso(x, y, z) - 0.03, abs(y - 0.995) - 0.026), s > 0 ? box(x, y, z, 0.178, 0.95, 0.0, 0.02, 0.07, 0.04, 0.01) : box(x, y, z, 0.176, 0.97, 0.02, 0.018, 0.045, 0.035, 0.01), box(x, y, z, 0.09, 0.985, -0.135, 0.03, 0.04, 0.02, 0.008)) }],
      reg: [{ m: H.metal, g: (x, y, z, s) => max(hyp(s - 0.08, y - 1.34) - 0.02, -z), on: H.top2 }, { m: H.reflect, g: (x, y, z) => max(abs(y - 1.24) - 0.022, -9), on: H.top2 }, { m: H.accent, g: (x, y, z) => max(abs(m.along(x, y, z) - 0.09) - 0.025, 0.15 - x), on: H.top }] },
    arbeiter: { a: m, shoes: 'boot', L: [skinL(m), trousers(m, { o: 0.022, amt: 0.008 }), shirt(m, { o: 0.014, sleeve: 0.16, hem: 0.95, m: H.top2 }), minus({ m: H.top, f: (x, y, z) => max(m.torso(x, y, z) - 0.03 - fold(x, y, z, 0.005), 0.92 - y, x - 0.178, -neckHole(0.1, 1.5)(x, y, z)) }, open(0.012, 0.045))], reg: [{ m: H.reflect, g: (x, y, z) => min(abs(y - 1.02) - 0.024, abs(y - 1.17) - 0.024, max(abs(x - 0.105) - 0.02, 1.17 - y)), on: H.top }, { m: H.inner, mid: (x, y, z) => (x > 0.1 ? box2(z, y, 0.0, 0.66, 0.05, 0.065, 0.01) : 1), g: (x, y, z) => max(abs(box2(z, y, 0.0, 0.66, 0.05, 0.065, 0.01)) - 0.002, 0.1 - x), on: H.pants }] },
    kraeftig: { a: mh, shoes: 'sneaker', L: [skinL(mh), trousers(mh, { o: 0.016 }), belt(mh, 0.985), shirt(mh, { o: 0.015, sleeve: 0.18, hem: 0.9, neck: 0.076, flare: 0 }), collar(mh, 0.078, 0.022, H.top, 1.472)], reg: [{ m: H.top2, g: (x, y, z) => max(x - 0.012, 1.3 - y, -z), on: H.top }] },
    top: { a: w, shoes: 'sneaker', L: [skinL(w), trousers(w, { o: 0.009, wide: -0.002, amt: 0.003 }), belt(w, 1.0), shirt(w, { o: 0.009, sleeve: 0.12, hem: 0.955, neck: 0.088, neckY: 1.485, amt: 0.003 })] },
    lederjacke: { a: w, shoes: 'boot', L: [skinL(w), trousers(w, { o: 0.009, wide: -0.003, amt: 0.003 }), shirt(w, { o: 0.007, sleeve: 0.06, hem: 0.94, m: H.top2, neck: 0.084, neckY: 1.485, amt: 0.002 }), minus(shirt(w, { o: 0.024, sleeve: 0.51, hem: 1.005, neck: 0.082, neckY: 1.495, flare: 0, amt: 0.006 }), open(0.06, 0.055, 1)), collar(w, 0.078, 0.034)] },
    kleid: { a: w, shoes: 'flat', L: [skinL(w), { m: H.top, f: (x, y, z) => { let d = w.torso(x, y, z) - 0.009; const t = clamp((1.06 - y) / 0.52, 0, 1), an = Math.atan2(x, z), r = 0.12 + 0.125 * t + 0.012 * t * sin(an * 9 + 1) + 0.006 * t * sin(an * 17); d = smin(d, max(hyp(x * 0.93, z + 0.005) - r, y - 1.1), 0.06); return max(d, 0.53 - y, smax(y - 1.36, 0.03 - x + (y - 1.36) * 9, 0.01) > 0 && y > 1.36 ? abs(x - 0.095) - 0.016 : -9, -neckHole(0.105, 1.47, 0.02, 0.09)(x, y, z)); } }], reg: [{ m: H.top2, g: (x, y) => abs(y - 1.115) - 0.016, on: H.top }] },
    lauf: { a: w, shoes: 'sneaker', L: [skinL(w), trousers(w, { o: 0.0045, wide: -0.002, amt: 0.0008, hem: 0.16 }), shirt(w, { o: 0.006, sleeve: 0, hem: 1.09, neck: 0.095, neckY: 1.475, amt: 0.001 })], reg: [{ m: H.accent, g: (x, y, z) => max(abs(z + 0.005) - 0.012, 0.08 - x), on: H.pants }] },
    blazer: { a: w, shoes: 'flat', L: [skinL(w), trousers(w, { o: 0.013, wide: 0.014, amt: 0.0025 }), shirt(w, { o: 0.007, sleeve: 0.06, hem: 0.97, m: H.top2, neck: 0.088, neckY: 1.485, amt: 0.002 }), minus(shirt(w, { o: 0.023, sleeve: 0.5, hem: 0.86, neck: 0.082, neckY: 1.5, flare: 0.012, amt: 0.0025, cuff: 0 }), (x, y, z) => max(x - max(0.004, (y - 1.13) * 0.26) + max(0, 0.98 - y) * -0.2, -z))], reg: [{ m: H.inner, mid: (x, y, z) => (z > 0 && y > 1.1 ? x - max(0.004, (y - 1.13) * 0.26) - 0.028 * sstep(1.13, 1.3, y) : 1), g: (x, y, z) => max(abs(x - max(0.004, (y - 1.13) * 0.26) - 0.028 * sstep(1.13, 1.3, y)) - 0.002, 1.13 - y, y - 1.42, -z), on: H.top }] },
    polizistin: { a: w, shoes: 'boot', L: [skinL(w), trousers(w, { o: 0.013, wide: 0.004 }), shirt(w, { o: 0.013, sleeve: 0.17, hem: 0.97, neck: 0.066, neckY: 1.515, amt: 0.003 }), collar(w, 0.064, 0.02, H.top, 1.472), { m: H.top2, f: (x, y, z) => max(w.torso(x, y, z) - 0.028, 1.06 - y, y - 1.4 + 2.5 * sq(max(0, x - 0.08)), x - 0.13, -neckHole(0.1, 1.5)(x, y, z)) }, { m: H.belt, f: (x, y, z, s) => min(max(w.torso(x, y, z) - 0.024, abs(y - 0.995) - 0.026), s > 0 ? box(x, y, z, 0.172, 0.95, 0.0, 0.02, 0.07, 0.04, 0.01) : box(x, y, z, 0.17, 0.97, 0.02, 0.018, 0.045, 0.035, 0.01)) }],
      reg: [{ m: H.metal, g: (x, y, z, s) => max(hyp(s - 0.07, y - 1.35) - 0.018, -z), on: H.top2 }, { m: H.reflect, g: (x, y) => abs(y - 1.17) - 0.022, on: H.top2 }, { m: H.accent, g: (x, y, z) => max(abs(w.along(x, y, z) - 0.09) - 0.025, 0.13 - x), on: H.top }] },
  };
  return O;
}
export const OUTFITS = outfits();

// ---------------- Skinning: analytische Gewichte entlang der Glieder --------------------------
function skinWeights(a, skirt) {
  const R = a.R; return (x, y, z, part) => {
    const L = x >= 0, s = L ? 'L' : 'R', ax = abs(x), w = {}; const put = (b, v) => { if (v > 0.002) w[b] = (w[b] || 0) + v; };
    if (part === 'head') { const t = sstep(1.5, 1.585, y + 0.25 * z); put('head', t); put('neck', (1 - t) * sstep(1.42, 1.48, y)); put('chest', (1 - t) * (1 - sstep(1.42, 1.48, y))); return w; }
    const al = a.along(ax, y, z), px = R.arm[0] + AD[0] * al, py = R.arm[1] + AD[1] * al, da = hyp(ax - px, y - py, z - R.arm[2]);
    let arm = sstep(-0.05, 0.075, al) * sstep(0.13, 0.085, da); if (al > 0.16 && ax > 0.24) arm = 1;
    if (part === 'hand') arm = 1;
    const rest = 1 - arm;
    if (arm > 0) { const e = sstep(0.245, 0.322, al), h = sstep(0.515, 0.553, al), f = part === 'hand' ? sstep(0.612, 0.634, al) : 0; put('arm' + s, arm * (1 - e)); put('fore' + s, arm * e * (1 - h)); put('hand' + s, arm * h * (1 - f)); put('fing' + s, arm * h * f); }
    if (rest > 0) {
      const leg = sstep(1.0, 0.845, y + 0.12 * (0.095 - ax) * (skirt ? 0 : 1)), t = rest * (1 - leg), c = sstep(0.06, 0.15, ax) * sstep(1.33, 1.42, y) * 0.75;
      const s1 = sstep(1.0, 1.13, y), s2 = sstep(1.14, 1.3, y), n = sstep(1.445, 1.505, y) * sstep(0.1, 0.07, ax);
      put('hips', t * (1 - s1)); put('spine', t * s1 * (1 - s2)); put('chest', t * s2 * (1 - n) * (1 - c)); put('clav' + s, t * s2 * (1 - n) * c); put('neck', t * n);
      if (leg > 0) {
        const lr = skirt && y > 0.5 && a.leg(ax, y, z) > 0.004 ? sstep(-0.11, 0.11, x) : (L ? 1 : 0), q = rest * leg, sk = skirt && y > 0.5 && a.leg(ax, y, z) > 0.004;
        const k = sk ? 0 : sstep(0.575, 0.455, y), f = sk ? 0 : sstep(0.125, 0.07, y - 0.25 * max(0, z)), to = f * sstep(0.085, 0.125, z);
        for (const [q2, S] of [[lr, 'L'], [1 - lr, 'R']]) { const v = q * q2 * (sk ? 0.8 : 1); put('thigh' + S, v * (1 - k)); put('shin' + S, v * k * (1 - f)); put('foot' + S, v * k * f * (1 - to)); put('toe' + S, v * k * to); } if (sk) put('hips', q * 0.2);
      }
    }
    return w;
  };
}
function attach(m, wf, part) {
  m.skin = []; for (let i = 0; i < m.pos.length; i += 3) {
    const e = Object.entries(wf(m.pos[i], m.pos[i + 1], m.pos[i + 2], part)).sort((p, q) => q[1] - p[1]).slice(0, 4), t = e.reduce((q, v) => q + v[1], 0) || 1, r = [0, 0, 0, 0, 0, 0, 0, 0]; let sum = 0;
    e.forEach(([b, v], k) => { r[k] = B[b]; r[4 + k] = Math.round(v / t * 255); sum += r[4 + k]; }); r[4] += 255 - sum; m.skin.push(r);
  } return m;
}
const joinSkin = (...ms) => { const o = merge(...ms); o.skin = ms.flatMap(m => m.skin); return o; };

// ---------------- Hände und Schuhe -------------------------------------------------------------
function handSDF(R, k) {
  const W = R.hand, n = [-cos(A40), -sin(A40), 0], F = [];
  for (let i = 0; i < 4; i++) { let u = 0.086 - abs(i - 1.2) * 0.003, wv = 0, an = 0.18; const v = 0.0295 - i * 0.0193, len = [0.033, 0.024, 0.018].map(l => l * [0.98, 1.08, 1, 0.8][i]), r = [0.0092, 0.0085, 0.0078, 0.0068]; for (let j = 0; j < 3; j++) { const u2 = u + cos(an) * len[j], w2 = wv + sin(an) * len[j]; F.push([u, v, wv, u2, v - j * 0.0006, w2, r[j] * (i === 3 ? 0.86 : 1), r[j + 1] * (i === 3 ? 0.86 : 1)]); u = u2; wv = w2; an += 0.42; } }
  return (x, y, z) => {
    const dx = (x - W[0]) / k, dy = (y - W[1]) / k, dz = (z - W[2]) / k, u = dx * AD[0] + dy * AD[1], v = dz, w = dx * n[0] + dy * n[1];
    let d = box(u, v, w, 0.047, 0.0005 + 0.05 * (u - 0.04) * 0.1, 0.002 + 6 * sq(v) * 0.6, 0.045, 0.0385, 0.0125, 0.012); d = smin(d, cone(u, v, w, -0.02, 0, 0, 0.02, 0, 0, 0.0265, 0.024), 0.02); d = smin(d, ellipsoid(u, v, w, 0.035, 0.026, 0.01, 0.032, 0.016, 0.014), 0.012);
    let f = 9; for (const c of F) f = min(f, cone(u, v, w, ...c)); d = smin(d, f, 0.008);
    d = smin(d, min(cone(u, v, w, 0.022, 0.032, 0.008, 0.055, 0.054, 0.02, 0.0125, 0.0102), cone(u, v, w, 0.055, 0.054, 0.02, 0.085, 0.055, 0.032, 0.0102, 0.0078)), 0.012); return d * k; };
}
const foot = curve([[-0.095, 0.012], [-0.075, 0.03], [-0.03, 0.036], [0.05, 0.043], [0.12, 0.048], [0.165, 0.04], [0.192, 0.02], [0.2, 0.004]]);
const SHOES = {
  sneaker: { f: (x, y, z) => { const x0 = x - 0.112 - 0.1 * max(0, z - 0.05), w = foot(z); let u = smax(abs(x0) - w - 0.004, y - (0.09 - 0.2 * max(0, z - 0.0) + 0.02 * sstep(-0.05, -0.09, z)), 0.02); u = smin(u, cone(x, y, z, 0.11, 0.07, -0.025, 0.11, 0.125, -0.022, 0.045, 0.049), 0.03); u = max(u, 0.02 - y); return min(u, smax(abs(x0) - w - 0.006, abs(y - 0.017) - 0.0165, 0.006)); }, m: (x, y, z) => (y < 0.033 ? H.sole : y > 0.05 && abs(x - 0.115) < 0.02 && z > 0.0 && z < 0.1 ? H.accent : H.shoe), cuts: [(x, y) => y - 0.033, (x, y, z) => max(abs(x - 0.115) - 0.02, -z, z - 0.1)] },
  boot: { f: (x, y, z) => { const x0 = x - 0.112 - 0.08 * max(0, z - 0.05), w = foot(z * 0.98); let u = smax(abs(x0) - w - 0.007, y - (0.1 - 0.2 * max(0, z - 0.02)), 0.022); u = smin(u, max(cone(x, y, z, 0.11, 0.07, -0.025, 0.109, 0.23, -0.022, 0.052, 0.062), y - 0.225), 0.03); u = max(u, 0.02 - y); return min(u, smax(abs(x0) - w - 0.009, abs(y - 0.018) - 0.0175, 0.006)); }, m: (x, y) => (y < 0.0355 ? H.sole : H.shoe), cuts: [(x, y) => y - 0.0355] },
  dress: { f: (x, y, z) => { const x0 = x - 0.112 - 0.1 * max(0, z - 0.05), w = foot(z * 0.96) * (1 - 0.8 * max(0, z - 0.11)); let u = smax(abs(x0) - w - 0.002, y - (0.078 - 0.24 * max(0, z - 0.0)), 0.03); u = smin(u, cone(x, y, z, 0.11, 0.06, -0.025, 0.11, 0.095, -0.022, 0.042, 0.043), 0.02); u = max(u, 0.012 - y); return min(u, max(abs(x0) - w - 0.005, abs(y - 0.009) - 0.0085, z > -0.02 && z < 0.05 ? 0.012 - y : -9)); }, m: (x, y) => (y < 0.0175 ? H.sole : H.shoe), cuts: [(x, y) => y - 0.0175] },
  flat: { f: (x, y, z) => { const x0 = x - 0.112 - 0.1 * max(0, z - 0.05), w = foot(z) * 0.92; const body = smax(smax(abs(x0) - w, y - (0.07 - 0.23 * max(0, z - 0.02)), 0.03), 0.01 - y, 0.004); const skin = smin(body, cone(x, y, z, 0.11, 0.06, -0.025, 0.11, 0.12, -0.022, 0.034, 0.037), 0.03); const shell = max(body - 0.004, y - (0.05 + 0.1 * max(0, -z - 0.02)) + (z > 0.02 && z < 0.12 ? 0 : -0.01), -box(x, y, z, 0.114, 0.075, 0.035, 0.03, 0.04, 0.055, 0.02)); return min(skin, shell); }, m: (x, y, z) => (y < 0.052 && !(abs(x - 0.114) < 0.03 && abs(z - 0.035) < 0.055 && y > 0.036) ? H.shoe : H.skin), cuts: [(x, y) => y - 0.052, (x, y, z) => box(x, y, z, 0.114, 0.075, 0.035, 0.03, 0.04, 0.055, 0.02)] },
  bare: { f: (x, y, z) => { const x0 = x - 0.112 - 0.1 * max(0, z - 0.05), w = foot(z) * 0.9; return smin(smax(smax(abs(x0) - w, y - (0.066 - 0.23 * max(0, z - 0.02)), 0.03), 0.002 - y, 0.01), cone(x, y, z, 0.11, 0.055, -0.025, 0.11, 0.12, -0.022, 0.034, 0.037), 0.03); }, m: () => H.skin, cuts: [] },
};
function bakeOutfit(n, lod) {
  const o = OUTFITS[n], a = o.a, c = lod ? 0.021 : 0.0125, LL = o.L.filter(l => !l.own), own = o.L.filter(l => l.own), fs = LL.map(l => l.f), F = (x, y, z) => { const ax = abs(x); let d = 9; for (const f of fs) d = min(d, f(ax, y, z, x)); return d; };
  const hd = handSDF(a.R, a.f ? 0.88 : 1.02), sh = SHOES[o.shoes || 'bare'], full = (x, y, z) => min(F(x, y, z), hd(abs(x), y, z), sh.f(abs(x), y, z));
  const clip = (x, y, z) => max(F(x, y, z), 0.06 - y), m = surfaceNets(clip, [-0.62, 0.03, -0.26], [0.62, 1.57, 0.26], c), pair = [];
  fs.forEach((f, i) => { if (i) pair.push([(x, y, z) => f(abs(x), y, z, x), (x, y, z) => { let d = 9; for (let j = 0; j < fs.length; j++) if (j !== i) d = min(d, fs[j](abs(x), y, z, x)); return d; }]); });
  const ed = LL.flatMap(l => (l.edges || []).map(([f, g]) => [(x, y, z) => f(abs(x), y, z), (x, y, z) => g(abs(x), y, z)])); snapEdges(m, [...ed, ...pair], c, 0.2); project(m, clip, c, 5); for (const [f, g] of pair) cut(m, (x, y, z) => f(x, y, z) - g(x, y, z), clip, c); if (!lod) for (const r of o.reg || []) { if (r.mid) cut(m, (x, y, z) => r.mid(abs(x), y, z, x), clip, c, 0.05); cut(m, (x, y, z) => r.g(abs(x), y, z, x), clip, c, r.mid ? 0.05 : 0.22); }
  const mat = (x, y, z) => { if (y < 0.064) return -1; const ax = abs(x); let b = 9, k = 0; LL.forEach(l => { const d = l.f(ax, y, z, x); if (d < b) { b = d; k = l.m; } }); if (y > 1.533) return -1; if (a.along(ax, y, z) > 0.527 && ax > 0.4) return -1; for (const r of o.reg || []) if (r.on === k && r.g(ax, y, z, x) < 0) return r.m; return k; };
  const wf = skinWeights(a, n === 'kleid'), body = attach(simplify(finish(m, clip, mat, c, { aoSdf: full, aoDist: [0.012, 0.03, 0.07, 0.14], aoScale: 1.15 }), lod ? 1300 : 5200, 0.012, 0.25), wf);
  const parts = []; const side = (f, mt, cuts, lo, hi, cell, tris, part) => { const q = project(surfaceNets(f, lo, hi, cell), f, cell); for (const g of cuts) cut(q, g, f, cell); const s = simplify(finish(q, f, mt, cell, { aoSdf: full, aoDist: [0.006, 0.015, 0.035] }), tris, 0.03, 0.2); parts.push(attach(s, wf, part), attach(mirrorX(s), wf, part)); };
  for (const l of own) { const { cell, tris, lo, hi } = l.own, g = (x, y, z) => l.f(abs(x), y, z, x), cl = lod ? cell * 2 : cell, q = project(surfaceNets(g, lo, hi, cl), g, cl); parts.push(attach(simplify(finish(q, g, () => l.m, cl, { aoSdf: full, aoDist: [0.006, 0.015, 0.035] }), lod ? tris / 4 : tris, 0.03, 0.2), wf)); }
  const W = a.R.hand; side(hd, () => H.skin, [], [W[0] - 0.07, W[1] - 0.22, W[2] - 0.08], [W[0] + 0.19, W[1] + 0.05, W[2] + 0.1], lod ? 0.011 : 0.0052, lod ? 120 : 900, 'hand');
  side(sh.f, sh.m, sh.cuts, [0.02, -0.01, -0.13], [0.21, 0.25, 0.22], lod ? 0.014 : 0.0075, lod ? 110 : 520, 'foot');
  return joinSkin(body, ...parts);
}

// ---------------- Köpfe --------------------------------------------------------------------------
const FACES = {
  m1: { f: 0, jaw: 1, nose: 1, lip: 1, brow: 1, eye: 1, chin: 1, cheek: 1 }, m2: { f: 0, jaw: 1.12, nose: 1.18, lip: 0.85, brow: 1.25, eye: 0.94, chin: 1.2, cheek: 0.8 }, m3: { f: 0, jaw: 0.92, nose: 0.92, lip: 1.35, brow: 0.9, eye: 1.02, chin: 0.9, cheek: 1.15 },
  w1: { f: 1, jaw: 0.82, nose: 0.78, lip: 1.3, brow: 0.6, eye: 1.12, chin: 0.72, cheek: 1.1 }, w2: { f: 1, jaw: 0.88, nose: 0.86, lip: 1.5, brow: 0.7, eye: 1.08, chin: 0.8, cheek: 1.3 }, w3: { f: 1, jaw: 0.78, nose: 0.7, lip: 1.15, brow: 0.55, eye: 1.15, chin: 0.68, cheek: 0.95 },
};
export function faceSDF(P) {
  const f = P.f, ex = 0.0312, ey = 1.6885, ez = 0.0672 + (f ? 0.001 : 0), er = 0.0128, nz = 0.0125 * P.nose, eo = 0.0053 * P.eye;
  const almond = (x, y) => { const u = (x - ex - 0.0004) / 0.0152, v = (y - ey - 0.0014 * u); return v > 0 ? v - eo * (1 - u * u) : -v - eo * 0.74 * (1 - u * u); };
  const skin = (x, y, z) => {
    let d = ellipsoid(x, y, z, 0, 1.718, -0.01, 0.0755 - 0.002 * f, 0.0865, 0.0965); d = smin(d, ellipsoid(x, y, z, 0, 1.669, 0.0265, 0.0595, 0.083, 0.0635), 0.035);
    d = smin(d, ellipsoid(x, y, z, 0.034, 1.642, 0.043 + 0.002 * f, 0.026, 0.032, 0.0305), 0.026); // Wangen
    d = smin(d, cone(x, y, z, 0.0425 * P.jaw, 1.637, 0.002, 0.0165 * P.jaw, 1.5965, 0.066, 0.0255, 0.0185), 0.03); d = smin(d, ellipsoid(x, y, z, 0, 1.5925, 0.0765 + 0.002 * P.chin, 0.018 * P.chin, 0.0155, 0.0155), 0.02);
    d = smin(d, ellipsoid(x, y, z, 0.0435, 1.6675, 0.0555, 0.0205, 0.0135, 0.0155 + 0.002 * P.cheek), 0.026); d = smin(d, cone(x, y, z, 0.01, 1.7065, 0.0865, 0.047, 1.7085, 0.0655, 0.0082 + 0.0014 * P.brow, 0.0072), 0.018);
    d = smax(d, -ellipsoid(x, y, z, ex, ey + 0.0012, 0.0962, 0.0182, 0.0112, 0.0148), 0.014);
    d = smin(d, cone(x, y, z, 0, 1.704, 0.0855, 0, 1.6635, 0.0985 + nz * 0.55, 0.0062, 0.0083 * (0.6 + 0.4 * P.nose)), 0.011); d = smin(d, sphere(x, y, z, 0, 1.6575, 0.0985 + nz * 0.72, 0.0096 * (0.55 + 0.45 * P.nose)), 0.008); d = smin(d, ellipsoid(x, y, z, 0.0108 * (0.7 + 0.3 * P.nose), 1.654, 0.0965 + nz * 0.25, 0.0058, 0.006, 0.0085), 0.008);
    d = smax(d, -ellipsoid(x, y, z, 0.0055, 1.6493, 0.1015 + nz * 0.25, 0.003, 0.0028, 0.005), 0.003);
    d = smin(d, ellipsoid(x, y, z, 0, 1.6242, 0.0795, 0.0285, 0.0185, 0.0185), 0.016); // Mundpartie
    const l = 0.75 + 0.25 * P.lip; d = smin(d, ellipsoid(x, y, z, 0.0055, 1.6283, 0.0945, 0.013, 0.0036 * l, 0.0055 * l), 0.005); d = smin(d, ellipsoid(x, y, z, 0.0145, 1.627, 0.0885, 0.0092, 0.0026 * l, 0.0046), 0.005); d = smin(d, ellipsoid(x, y, z, 0, 1.6203, 0.0935, 0.0165, 0.0043 * l, 0.0058 * l), 0.005); d = smax(d, -ellipsoid(x, y, z, 0, 1.6246 + 7 * x * x * 0.4, 0.1035, 0.0245, 0.0011, 0.0085), 0.0035);
    { const zz = z + 0.007 - 0.18 * (y - 1.684), r = hyp((y - 1.685 - 0.004 * sstep(0, 0.02, y - 1.685)) / (0.0285), zz / (0.0165 + 0.12 * (y - 1.685))), xc = 0.0785 + 0.3 * max(0, -zz + 0.004); let e = smax((r - 1) * 0.016, abs(x - xc) - 0.0042, 0.004); e = smax(e, -ellipsoid(x, y, z, xc + 0.0072, 1.687, -0.0062, 0.0075, 0.0175, 0.0088), 0.004); d = smin(d, e, 0.006); }
    d = smin(d, cone(x, y, z, 0, 1.47, -0.03, 0, 1.61, -0.008, 0.062 - 0.013 * f, 0.054 - 0.01 * f), 0.028);
    const lid = max(sphere(x, y, z, ex, ey, ez, er + 0.0021 + 0.0008 * sstep(0.002, 0.007, y - ey)), -max(almond(x, y), 0.07 - z)); d = smin(d, max(lid, 0.066 - z), 0.0028); d = max(d, -sphere(x, y, z, ex, ey, ez, er + 0.0004)); return max(d, -max(almond(x, y), ez - z));
  };
  const eye = (x, y, z) => sphere(x, y, z, ex, ey, ez, er); return { skin, eye, ex, ey, ez, er, almond };
}
function bakeHead(n, lod) {
  const P = FACES[n], F = faceSDF(P), c = lod ? 0.0072 : 0.0033, f = (x, y, z) => { const ax = abs(x); return min(F.skin(ax, y, z), F.eye(ax, y, z)); }, clip = (x, y, z) => max(f(x, y, z), 1.478 - y);
  const m = surfaceNets(clip, [-0.105, 1.465, -0.125], [0.105, 1.82, 0.135], c); if (!lod) snapEdges(m, [[(x, y, z) => F.skin(abs(x), y, z), (x, y, z) => F.eye(abs(x), y, z)]], c, 0.2); project(m, clip, c);
  const lipY = x => 1.6247, lipG = (x, y, z) => max(hyp(x / 0.0236, (y - 1.6244) / (y > 1.6244 ? 0.0048 + 0.0022 * P.lip - 0.0011 * Math.exp(-sq(x / 0.004)) : 0.005 + 0.0027 * P.lip)) - 1, 0.02 - z) * 0.006;
  const browG = (x, y, z) => { const u = (x - 0.011) / 0.041, yc = 1.7078 + 0.0062 * sin(clamp(u, 0, 1) * 2.3) - 0.003 * u + (P.f ? 0.0022 : 0), t = (0.0036 + 0.0008 * P.brow) * (1.05 - 0.75 * clamp(u, 0, 1)); return max(abs(y - yc) - t, 0.0105 - x, x - 0.0515, 0.03 - z); };
  const E = [F.ex, F.ey], iris = (x, y, z) => max(hyp(x - E[0] + 0.0004, y - E[1] - 0.0006) - 0.0061, 0.05 - z), pup = (x, y, z) => max(hyp(x - E[0] + 0.0004, y - E[1] - 0.0006) - 0.0025, 0.05 - z), lash = (x, y, z) => max(abs(F.almond(x, y) - 0.0004) - (P.f ? 0.0011 : 0.0006), F.ey - (P.f ? 0.001 : 0) - y, F.ez - z), mouth = (x, y, z) => max(abs(y - 1.6246 - 2.8 * x * x) - 0.00065, x - 0.0235, 0.04 - z), stub = (x, y, z) => max(1.0 * (y - 1.652 + 0.9 * max(0, 0.045 - z) * 0.2) + 0.12 * max(0, 0.02 - x), 0.002 - z, 1.555 - y);
  const midM = (x, y, z) => (x < 0.03 && z > 0.05 && abs(y - 1.6246) < 0.01 ? y - 1.6246 - 2.8 * x * x : 1), midL = (x, y, z) => (z > F.ez - 0.004 && abs(y - F.ey) < 0.014 && abs(x - F.ex) < 0.024 ? F.almond(x, y) - 0.0004 : 1);
  const cuts = [(x, y, z) => F.skin(x, y, z) - F.eye(x, y, z), lipG, browG, iris, pup, midL, lash, midM, mouth]; for (const g of lod ? cuts.slice(0, 5) : cuts) cut(m, (x, y, z) => g(abs(x), y, z), clip, c, g === midL || g === midM || g === lash || g === mouth ? 0.08 : 0.18);
  const g = finish(m, clip, (x, y, z) => { const ax = abs(x); if (y < 1.48) return -1; if (F.eye(ax, y, z) < F.skin(ax, y, z)) return pup(ax, y, z) < 0 ? H.pupil : iris(ax, y, z) < 0 ? H.iris : H.eye; if (lash(ax, y, z) < 0) return H.lash; if (!lod && mouth(ax, y, z) < 0) return H.inner; if (lipG(ax, y, z) < 0) return H.lip; if (browG(ax, y, z) < 0) return H.brow; if (!P.f && stub(ax, y, z) < 0) return H.stubble; return H.skin; }, c, { aoDist: [0.003, 0.008, 0.018, 0.035], aoScale: 0.85 });
  return attach(simplify(g, lod ? 1100 : 7000, lod ? 0.02 : 0.004, 0.3), skinWeights(anatomy(!!P.f)), 'head');
}
// ---------------- Frisuren und Kopfbedeckungen ----------------------------------------------------
const skull = (x, y, z, o = 0) => smin(ellipsoid(x, y, z, 0, 1.718, -0.01, 0.0755 + o, 0.0865 + o, 0.0965 + o), ellipsoid(x, y, z, 0, 1.655, -0.03, 0.055 + o, 0.05 + o, 0.055 + o), 0.03);
const strand = (x, y, z, a, f = 1) => a * (noise3(x * 46 * f + 3, y * 9, z * 9) * (0.35 + 0.65 * sstep(1.74, 1.79, y)) + noise3(z * 44 * f + 3, y * 7, x * 9) * (0.8 - 0.6 * sstep(1.74, 1.79, y)));
// weicher Haaransatz: 0 im Gesicht, am Ohr und im Nacken, 1 im vollen Haar
const zone = (x, y, z, hl = 1.76, nape = 1.622, ear = 1) => {
  const g = smax(y - (hl - 2.6 * sq(x) - 26 * sq(x) * x), 0.03 + 0.12 * (y - 1.7) - z, 0.016), face = sstep(-0.002, 0.016, g) * (0.3 + 0.7 * sstep(0.004, 0.055, g)), back = sstep(nape, nape + 0.03, y + 0.35 * max(0, z + 0.05) * -1), e = ear ? sstep(0, 0.011, hyp((y - 1.686) / 1.55, z + 0.004) - 0.0215 + (x < 0.05 ? 1 : 0)) : 1;
  return face * back * e; };
const crop = (x, y, z, T, hl, nape, str = 0.0022, ear = 1) => { const k = zone(x, y, z, hl, nape, ear); return skull(x, y, z, -0.0028 + (T + 0.0028) * k) - strand(x, y, z, str * k); };
const HAIR = {
  kurz: { t: 1900, z: 1, f: (x, y, z) => crop(x, y, z, 0.009 + 0.011 * sstep(1.735, 1.8, y) + 0.012 * sstep(0.0, 0.075, z) * sstep(1.74, 1.785, y), 1.762, 1.63, 0.0032) },
  scheitel: { t: 2100, z: 1, f: (x, y, z, s) => { const p = s - 0.032; return crop(x, y, z, 0.011 + 0.017 * Math.exp(-sq((p + 0.05) / 0.055)) * sstep(1.735, 1.79, y) + 0.012 * sstep(-0.01, 0.075, z) * sstep(1.735, 1.785, y) - 0.007 * Math.exp(-sq(p / 0.005)) * sstep(1.755, 1.775, y), 1.764, 1.628, 0.0034); } },
  stoppel: { t: 900, z: 1, f: (x, y, z) => crop(x, y, z, 0.0035, 1.758, 1.632, 0.0004) },
  locken: { t: 2600, z: 1, f: (x, y, z) => { const k = zone(x, y, z, 1.766, 1.635, 0), n = 0.0085 * noise3(x * 62, y * 62, z * 62) + 0.005 * noise3(x * 120, y * 120, z * 120); return skull(x, y, z, -0.003 + (0.036 + n) * Math.sqrt(k)); } },
  lang: { t: 3200, z: 1, f: (x, y, z, s) => { const p = s - 0.012, wav = 0.007 * sin(y * 38 + 1.5 * (s > 0 ? 1 : 0)) * sstep(1.7, 1.55, y); let d = crop(x, y, z, 0.015 + 0.01 * sstep(1.72, 1.79, y) - 0.007 * Math.exp(-sq(p / 0.005)) * sstep(1.755, 1.775, y), 1.77, 1.5, 0.002, 0); const t = clamp((1.7 - y) / 0.3, 0, 1), w = 0.0024 * sin((x + wav) * 150 + y * 16) + strand(x, y, z, 0.003); d = smin(d, max(ellipsoid(x + wav, y, z, 0, 1.57, -0.054 - 0.02 * t, 0.092 + 0.02 * t, 0.205, 0.047 + 0.01 * t) - w, y - 1.76), 0.045); d = smin(d, cone(x + wav, y, z + wav, 0.069, 1.752, 0.012, 0.0835, 1.62, 0.028, 0.0125, 0.02) - w, 0.03); return max(smin(d, cone(x + wav, y, z + wav, 0.0835, 1.62, 0.028, 0.085, 1.46, 0.03, 0.02, 0.016) - w, 0.02), 1.415 - y + 0.014 * sin(x * 70)); } },
  bob: { t: 2600, z: 1, f: (x, y, z, s) => { const p = s + 0.022; let d = crop(x, y, z, 0.016 + 0.011 * sstep(1.72, 1.79, y) - 0.008 * Math.exp(-sq(p / 0.005)) * sstep(1.755, 1.775, y), 1.768, 1.56, 0.002, 0); const w = 0.002 * sin(x * 150 + y * 14) + strand(x, y, z, 0.0025); d = smin(d, max(ellipsoid(x, y, z, 0, 1.665, -0.03, 0.094, 0.095, 0.082) - w, z - 0.012 - 0.25 * (1.72 - y)), 0.025); d = smin(d, cone(x, y, z, 0.066, 1.756, 0.018, 0.0815, 1.65, 0.03, 0.012, 0.017) - w, 0.028); return max(smin(d, cone(x, y, z, 0.0815, 1.65, 0.03, 0.079, 1.595, 0.042, 0.017, 0.012) - w, 0.02), 1.585 - y - 0.1 * max(0, z)); } },
  zopf: { t: 2500, z: 1, f: (x, y, z) => { let d = crop(x, y, z, 0.0085, 1.766, 1.632, 0.0018); d = smin(d, sphere(x, y, z, 0, 1.752, -0.115, 0.018), 0.015); return smin(d, min(cone(x, y, z, 0, 1.752, -0.122, 0, 1.69, -0.16, 0.02, 0.028), cone(x, y, z, 0, 1.69, -0.16, 0, 1.51, -0.135, 0.028, 0.009)) - 0.0022 * sin(x * 170 + y * 14), 0.012); } },
  dutt: { t: 2200, z: 1, f: (x, y, z) => { const d = crop(x, y, z, 0.0085, 1.766, 1.632, 0.0018); return smin(d, ellipsoid(x, y, z, 0, 1.812, -0.066, 0.042, 0.038, 0.042) - 0.003 * noise3(x * 70, y * 70, z * 70), 0.012); } },
  kappe: { t: 1500, m: (x, y, z, F) => (abs(x) < 0.028 && z > 0.05 && y > 1.755 && y < 1.79 ? H.accent : F ? H.hair : H.top2), f: (x, y, z) => min(smax(skull(x, y, z, 0.014), 1.742 + 0.06 * (z < 0 ? -z * 0.2 : 0) - y, 0.004), smax(max(abs(y - 1.748 + 1.1 * sq(x) * 2 + 0.12 * (z - 0.08)) - 0.0035, hyp(x * 1.05, z - 0.085) - 0.082), 0.05 - z, 0.01), max(crop(x, y, z, 0.006, 1.7, 1.632, 0.001), y - 1.743)), under: (x, y) => y < 1.7415 },
  muetze: { t: 1500, m: (x, y, z, F) => (F ? H.hair : H.top2), f: (x, y, z) => min(smax(skull(x, y, z, 0.016 + 0.004 * sstep(1.765, 1.76, y)) - 0.0016 * sin(Math.atan2(x, z) * 46), 1.728 - y - 0.12 * min(0, z), 0.006), max(crop(x, y, z, 0.006, 1.7, 1.632, 0.001), y - 1.743)), under: (x, y, z) => skull(abs(x), y, z, 0.009) < 0 },
  polizeikappe: { t: 1600, m: (x, y, z, F) => (F ? H.hair : hyp(x, y - 1.777) < 0.014 && z > 0.08 ? H.metal : y < 1.757 && y > 1.742 && z < 0.1 ? H.accent : z > 0.088 && y < 1.752 ? H.sole : H.top), f: (x, y, z) => min(smax(skull(x, y, z, 0.012), 1.738 - y, 0.004), smax(ellipsoid(x, y - 0.12 * z, z, 0, 1.794, -0.005, 0.118, 0.034, 0.128), -9, 0.01), smax(max(abs(y - 1.742 + 1.8 * sq(x) + 0.35 * (z - 0.09)) - 0.004, hyp(x * 1.1, z - 0.075) - 0.075), 0.06 - z, 0.01), max(crop(x, y, z, 0.006, 1.7, 1.632, 0.001), y - 1.743)), under: (x, y) => y < 1.7375 },
  helm: { t: 1400, m: (x, y, z, F) => (F ? H.hair : H.accent), f: (x, y, z) => min(smax(skull(x, y, z, 0.026 + 0.004 * (abs(x) < 0.014 ? 1 : 0)), 1.748 - y, 0.005), max(abs(y - 1.75 - 0.05 * z * 0.4) - 0.005, hyp(x, (z - 0.012) * 0.86) - 0.114), max(crop(x, y, z, 0.006, 1.7, 1.632, 0.001), y - 1.743)), under: (x, y) => y < 1.7445 },
  brille: { t: 700, c: 0.0024, m: (x, y, z) => (max(box2(abs(x), y, 0.0318, 1.688, 0.0215, 0.0155, 0.009), 0.07 - z) < 0 ? H.glass : H.sole), cuts: [(x, y, z) => max(box2(abs(x), y, 0.0318, 1.688, 0.0215, 0.0155, 0.009), 0.07 - z)], f: (x, y, z) => { const zc = 0.0985 - 2.4 * sq(x) * 1.6; return min(max(box2(x, y, 0.0318, 1.688, 0.0245, 0.0185, 0.011), abs(z - zc) - 0.0032), max(abs(y - 1.6945) - 0.0028, abs(z - zc) - 0.0026, x - 0.012), max(abs(y - 1.696) - 0.0034, abs(x - 0.0785 - 0.02 * (0.02 - z) * 0.2) - 0.0024, z - 0.088, -0.02 - z), max(abs(y - 1.696) - 0.0034, abs(z - zc) - 0.0026, 0.05 - x, x - 0.081)); } },
  bart: { t: 1200, f: (x, y, z) => { const d = min(cone(x, y, z, 0.05, 1.655, 0.0, 0.047, 1.632, 0.006, 0.02, 0.03), 9); let q = smin(cone(x, y, z, 0.049, 1.65, 0.0, 0.021, 1.596, 0.066, 0.022, 0.0265), ellipsoid(x, y, z, 0, 1.592, 0.079, 0.026, 0.024, 0.0225), 0.025); q = smin(q, cone(x, y, z, 0, 1.6385, 0.094, 0.024, 1.63, 0.0855, 0.0062, 0.0058), 0.008); q = min(q, d + 0.004) - 0.0022 * noise3(x * 150, y * 60, z * 150); return max(q, -ellipsoid(x, y, z, 0, 1.6235, 0.1, 0.0235, 0.0082, 0.03), y - 1.665 + 0.3 * max(0, z - 0.02) * 0.6, z < 0.0 ? -z - 0.005 : -9); } },
};
function bakeHair(n, lod) {
  const h = HAIR[n], c = (h.c ?? 0.0045) * (lod ? 2 : 1), f = (x, y, z) => h.f(abs(x), y, z, x), m = project(surfaceNets(f, [-0.15, 1.36, -0.21], [0.15, 1.9, 0.185], c), f, c); for (const g of h.cuts || []) cut(m, g, f, c);
  const mat = (x, y, z) => { const ax = abs(x); if (skull(ax, y, z) < -0.0004 && y > 1.6) return -1; return h.m ? h.m(x, y, z, h.under && h.under(x, y, z)) : H.hair; };
  return attach(simplify(finish(m, f, mat, c, { aoDist: [0.004, 0.012, 0.03], aoScale: 0.6 }), lod ? h.t / 4 : h.t, 0.02, 0.2), () => ({ head: 1 }), 'head');
}
export function bakeOne(n, lod) { const [k, v] = n.split('.'); return k === 'o' ? bakeOutfit(v, lod) : k === 'k' ? bakeHead(v, lod) : bakeHair(v, lod); }
export const PEOPLE = [...Object.keys(OUTFITS).map(k => 'o.' + k), ...Object.keys(FACES).map(k => 'k.' + k), ...Object.keys(HAIR).map(k => 'h.' + k)];
