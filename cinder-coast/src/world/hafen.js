// Segelyachten: feste Liegeplätze in der Marina mit Leinen, Klampen und Versorgungssäulen, dazu Boote vor Anker und unter Segeln
import * as THREE from 'three';
import { geo } from '../core/assets.js';
import { CarPool, carMaterial, schattennetz, GLAS } from '../render/carMaterial.js';
import { patch, U } from '../render/mat.js';
import { Schein } from '../render/schein.js';
import { waterH } from './water.js';
import { terrainH } from './layout.js';
import { addBox, addCyl } from './solid.js';
import { rng, clamp, lerp, hyp, PI, TAU } from '../core/math.js';
const WEISS = [0.80, 0.79, 0.76], FARBEN = [[WEISS, [0.016, 0.040, 0.105]], [WEISS, [0.13, 0.012, 0.018]], [[0.70, 0.66, 0.55], [0.018, 0.062, 0.042]], [[0.010, 0.020, 0.052], [0.52, 0.47, 0.37]], [[0.42, 0.44, 0.45], [0.028, 0.030, 0.034]], [WEISS, [0.018, 0.18, 0.19]], [[0.095, 0.008, 0.012], [0.50, 0.46, 0.38]], [WEISS, [0.20, 0.20, 0.20]], [[0.018, 0.055, 0.040], [0.55, 0.50, 0.40]], [WEISS, [0.42, 0.10, 0.012]]];
// Festmacher: Stelle an der Fußreling (linke Seite, Bootsmaß) und Lage der Klampe am Steg längs des Boots; aus tools/autos/segel.py
const FEST = [[[0.807, 1.334, 4.27], 5.3], [[1.434, 1.084, -5.07], -5.6], [[1.754, 1.144, -0.41], 2.3], [[1.754, 1.144, -0.59], -3.1]], STEG = 0.95;
// Trittflächen und Aufbauten: Mitte x/z, halbe Maße, Oberkante
const FLAECHEN = [[0, 1.0, 1.60, 2.3, 1.11], [0, 3.85, 0.95, 0.55, 1.27], [0, 4.85, 0.42, 0.45, 1.35], [1.44, -3.2, 0.23, 1.9, 1.07], [-1.44, -3.2, 0.23, 1.9, 1.07], [1.03, -2.16, 0.15, 0.96, 1.32], [-1.03, -2.16, 0.15, 0.96, 1.32], [1.15, -4.05, 0.08, 0.93, 1.24], [-1.15, -4.05, 0.08, 0.93, 1.24], [0.61, -2.2, 0.26, 0.91, 0.92], [-0.61, -2.2, 0.26, 0.91, 0.92], [0, -3.3, 1.07, 2.0, 0.62], [0, 0.5, 0.80, 1.79, 1.53], [0, 2.65, 0.45, 0.36, 1.40], [0, -2.35, 0.12, 0.5, 1.27]];
const BRISE = [0.25, -0.968], QUER = [0.968, 0.25]; // Seewind und Halbwindkurs
const KURSE = [[0, 528, 190, 40, 2.9], [-160, 790, 330, 70, 3.2], [300, 1010, 400, 90, 3.4], [-560, 1180, 360, 80, 3.1], [90, 1430, 480, 110, 3.5], [660, 930, 230, 60, 3.0], [-1790, -430, 250, 70, 3.2]], ANKER = [[-352, 96], [-376, 158], [-322, 176]];
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _k = new THREE.Sphere(new THREE.Vector3(), 9.5), _f = new THREE.Frustum(), V = new THREE.Vector3();
// Geometrie an der Längsebene spiegeln (für die andere Bootsseite und den anderen Bug)
function gespiegelt(g) { const o = new THREE.BufferGeometry(); for (const k in g.attributes) { const a = g.attributes[k]; if (k === 'position' || k === 'normal') { const b = a.array.slice(); for (let i = 0; i < b.length; i += 3) b[i] = -b[i]; o.setAttribute(k, new THREE.BufferAttribute(b, 3, a.normalized)); } else o.setAttribute(k, a); } const I = g.index.array.slice(); for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } o.setIndex(new THREE.BufferAttribute(I, 1)); return o; }
// Leinen: durchhängende Seile zwischen zwei Punkten, ein Rohr je Instanz
class Leinen {
  constructor(scene, cap) {
    const n = 22, k = 7, P = [], I = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= k; j++) { const a = j / k * TAU; P.push(Math.cos(a), Math.sin(a), i / n); } for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const a = i * (k + 1) + j, b = a + k + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); this.cap = cap; this.n = 0; const at = (q, s) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(q, a); return a; }; this.A = at('iA', 4); this.B = at('iB', 4); this.C = at('iC', 4); g.instanceCount = 0;
    const m = patch(new THREE.MeshStandardMaterial({ roughness: 0.86, side: THREE.DoubleSide }), { key: 'leine', vPars: 'attribute vec4 iA; attribute vec4 iB; attribute vec4 iC; varying vec4 vC; varying vec2 vT;', vNormal: 'vec3 lnD = iB.xyz - iA.xyz, lnT = normalize( lnD - vec3( 0.0, 4.0 * iB.w * ( 1.0 - 2.0 * position.z ), 0.0 ) ), lnS = normalize( cross( lnT, vec3( 0.0, 1.0, 0.0 ) ) + 1e-5 ), lnU = cross( lnS, lnT ); objectNormal = lnS * position.x + lnU * position.y;', vMain: 'vC = iC; vT = vec2( atan( position.y, position.x ) / 6.2831853, position.z * length( lnD ) ); transformed = iA.xyz + lnD * position.z - vec3( 0.0, 4.0 * iB.w * position.z * ( 1.0 - position.z ), 0.0 ) + objectNormal * iA.w;', fPars: 'varying vec4 vC; varying vec2 vT;', fColor: 'float lw = vT.y / 0.052, lf = abs( fract( lw + vT.x * 3.0 ) - 0.5 ) * 2.0, lk = 1.0 - smoothstep( 0.35, 0.9, fwidth( lw ) ); diffuseColor.rgb = vC.rgb * mix( 1.0, 0.62 + 0.46 * smoothstep( 1.0, 0.5, lf ), lk * vC.w ); ccAO = mix( 1.0, 0.72 + 0.28 * smoothstep( 1.0, 0.7, lf ), lk * vC.w );' });
    const o = this.m = new THREE.Mesh(g, m); o.frustumCulled = false; o.receiveShadow = true; o.layers.enable(2); scene.add(o);
  }
  begin() { this.n = 0; }
  add(a, b, haengt, r, c, seil = 1) { if (this.n >= this.cap) return; const i = this.n++; this.A.setXYZW(i, a.x, a.y, a.z, r); this.B.setXYZW(i, b.x, b.y, b.z, haengt); this.C.setXYZW(i, c[0], c[1], c[2], seil); }
  end() { const n = this.n; this.g.instanceCount = n; this.m.visible = n > 0; if (n) for (const a of [this.A, this.B, this.C]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } }
}
// Heckflaggen: kleine Inselflagge am schrägen Stock, hängt bei wenig Wind
class Heckflaggen {
  constructor(scene, cap) {
    const c = new THREE.PlaneGeometry(1, 1, 12, 5).translate(0.5, 0, 0), g = this.g = new THREE.InstancedBufferGeometry(); g.index = c.index; for (const k of ['position', 'uv', 'normal']) g.setAttribute(k, c.attributes[k]); this.cap = cap; this.n = 0; const at = q => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(q, a); return a; }; this.A = at('iA'); this.B = at('iB'); g.instanceCount = 0;
    const m = patch(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.82 }), { key: 'heckflagge', vPars: 'attribute vec4 iA; attribute vec4 iB; varying vec2 vF;', vMain: 'vF = uv; float fx = position.x, wk = clamp( length( uWind ) * 0.42, 0.12, 1.0 ), ne = mix( 1.35, 0.16, wk ), w = ( sin( fx * 6.0 - uTime * 7.5 + iA.w ) * 0.10 + sin( fx * 13.0 - uTime * 11.0 + position.y * 2.0 ) * 0.035 ) * fx * ( 0.4 + wk ); vec2 wd = normalize( uWind + vec2( 0.001 ) ); transformed = iA.xyz + iB.xyz * ( ( position.y - 0.5 ) * 0.50 - 0.03 ) + vec3( wd.x * cos( ne ), - sin( ne ), wd.y * cos( ne ) ) * fx * 0.76 + vec3( - wd.y, 0.0, wd.x ) * w; objectNormal = normalize( vec3( - wd.y, 0.15, wd.x ) );', fPars: 'varying vec2 vF;', fColor: 'vec2 q = vF * vec2( 1.55, 1.0 ); float tri = step( q.y, 0.28 + 0.42 * max( 0.0, 1.0 - abs( q.x - 0.78 ) * 2.1 ) ); diffuseColor.rgb = mix( mix( vec3( 0.03, 0.28, 0.31 ), vec3( 0.86, 0.84, 0.78 ), tri ), vec3( 0.88, 0.76, 0.02 ), step( length( q - vec2( 0.78, 0.76 ) ), 0.12 ) ); diffuseColor.rgb *= 0.9 + 0.1 * smoothstep( 0.0, 0.03, vF.x );' });
    const o = this.m = new THREE.Mesh(g, m); o.frustumCulled = false; o.receiveShadow = true; o.layers.enable(2); scene.add(o);
  }
  begin() { this.n = 0; }
  add(M, ph) { if (this.n >= this.cap) return; const i = this.n++, e = M.elements; V.set(-1.129, 2.22, -5.413).applyMatrix4(M); this.A.setXYZW(i, V.x, V.y, V.z, ph); V.set(-0.042, 0.98, -0.193).transformDirection(M); this.B.setXYZW(i, V.x, V.y, V.z, e[0]); }
  end() { const n = this.n; this.g.instanceCount = n; this.m.visible = n > 0; if (n) for (const a of [this.A, this.B]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }
}
export class Hafen {
  constructor(scene) { this.sc = scene; this.L = []; this.klampen = []; this.saeulen = []; this.kabel = []; this.nr = 0; this.R = rng(911); this.fahrer = []; }
  neu(x, z, yaw, s, o) { const R = this.R, i = this.nr++, F = FARBEN[i % FARBEN.length], b = { x, z, yaw, s, ph: R() * 40, M: new THREE.Matrix4(), n: Math.floor(R() * 6), heel: 0, seite: 0, art: 'steg', ...o, v: { uid: 700 + i, col: [F[0][0], F[0][1], F[0][2]], col2: F[1], st: [0, 0, 0, 0], st2: [0.04 + 0.16 * R(), 0, 0, 0], dents: [0, 0, 0, 0].map(() => [0, 0, 0, 0]) }, licht: R() < 0.35 }; this.L.push(b); return b; }
  // Liegeplatz am Schwimmsteg: q = Stegmitte neben dem Boot, seite +1 = Steg liegt links vom Boot
  liegeplatz(x, z, yaw, s, seite, richt) {
    const b = this.neu(x, z, yaw, s, { seite, richt }), cs = Math.cos(yaw), sn = Math.sin(yaw), ab = 0.26 + 1.745 * s + 0.15; b.fest = FEST.map(([p, k]) => { const lx = seite * ab, lz = k * s, q = { x: x + lx * cs + lz * sn, y: STEG, z: z - lx * sn + lz * cs, yaw: yaw + (seite > 0 ? PI : 0) }; this.klampen.push(q); return { p: [p[0] * seite, p[1], p[2]], q: new THREE.Vector3(q.x, STEG + 0.04, q.z), l: 0 }; });
    for (const [lx, lz, hx, hz, top] of FLAECHEN) addBox(x + (lx * cs + lz * sn) * s, z + (-lx * sn + lz * cs) * s, yaw, hx * s, hz * s, -1, top * s, { k: 'holz', walk: 1 }); addCyl(x + 0.9 * s * sn, z + 0.9 * s * cs, 0.11 * s, 1.4, 15 * s, { k: 'metall' }); for (const k of [0.69, -0.69]) addCyl(x + (k * cs - 3.56 * sn) * s, z + (-k * sn - 3.56 * cs) * s, 0.12 * s, 0.5, 1.36 * s, { k: 'metall' }); return b;
  }
  saeule(x, y, z, yaw) { this.saeulen.push({ x, y, z, yaw }); addBox(x, z, yaw, 0.12, 0.1, y - 0.2, y + 1.15, { k: 'metall' }); }
  bauen() {
    const sc = this.sc, body = m => !GLAS(m), mb = this.mb = carMaterial(), mv = carMaterial(), mg = carMaterial({ glass: true }), re = { cast: false, refl: 1 }, gl = { cast: false, order: 2 }, sch = (q, t) => [schattennetz(q, t), mb, { schatten: true }], S = {}; mv.side = THREE.FrontSide; const sp = id => S[id] ||= gespiegelt(geo(id)), T = (n, cap, ...t) => new CarPool(sc, t, cap);
    this.a = T('a', 6, [geo('segel', 'b', body), mb, re], [geo('segel', 'g', GLAS), mg, gl], [geo('segel.r'), mb, re]); this.p = T('p', 6, [geo('segel.p'), mb, re], sch(geo('segel@1', 'k', body), 0.02)); this.g = T('g', 3, [geo('segel.s'), mb, re], sch(geo('segel.f@1', 'k', body), 0.01)); this.gs = T('gs', 3, [sp('segel.s'), mb, re], sch(gespiegelt(geo('segel.f@1', 'k', body)), 0.01));
    this.l = T('l', 6, [geo('segel.l'), mb, { cast: false }]); this.ls = T('ls', 6, [sp('segel.l'), mb, { cast: false }]); this.na = [0, 1, 2, 3, 4, 5].map(i => T('n', 6, [geo('segel.n' + i), mb, re]));
    this.m = T('m', 14, [geo('segel@1', 'b', body), mb, re], [geo('segel@1', 'g', GLAS), mg, gl], sch(geo('segel@2'), 0.03)); this.mf = T('mf', 6, [geo('segel.f@1', 'b', body), mv, re], [geo('segel.f@1', 'g', GLAS), mg, gl], sch(geo('segel.f@2'), 0.02)); this.mfs = T('mfs', 6, [gespiegelt(geo('segel.f@1', 'b', body)), mv, re], [gespiegelt(geo('segel.f@1', 'g', GLAS)), mg, gl], sch(sp('segel.f@2'), 0.02));
    this.w = T('w', 34, [geo('segel@2'), mv, { refl: 1 }]); this.wf = T('wf', 10, [geo('segel.f@2'), mv, re]); this.wfs = T('wfs', 10, [sp('segel.f@2'), mv, re]); this.k = T('k', 30, [geo('segel.k'), mb, { refl: 0 }]); this.k1 = T('k1', 90, [geo('segel.k@1'), mb, { cast: false }]); this.z = T('z', 5, [geo('segel.z'), mb, { refl: 1 }]); this.z1 = T('z1', 14, [geo('segel.z@1'), mb, { refl: 1 }]);
    this.alle = [this.a, this.p, this.g, this.gs, this.l, this.ls, ...this.na, this.m, this.mf, this.mfs, this.w, this.wf, this.wfs, this.k, this.k1, this.z, this.z1]; this.leinen = new Leinen(sc, 160); this.flaggen = new Heckflaggen(sc, 40); this.hof = new Schein(sc, 60, { refl: 1 });
    const grau = [0.62, 0.60, 0.55], d = [0, 0, 0, 0]; this.vk = { uid: 0, col: grau, col2: grau, st: [0, 0, 0, 0], st2: [0, 0, 0, 0], dents: [d, d, d, d] };
    for (const [x, z] of ANKER) if (terrainH(x, z) < -2.6) this.neu(x, z, Math.atan2(-BRISE[0], -BRISE[1]) + (this.R() - 0.5) * 0.5, 0.94 + this.R() * 0.14, { art: 'anker' });
    for (const k of KURSE) { let ok = true; for (let i = 0; i < 40 && ok; i++) { this.kurs(k, i / 40 * this.laenge(k), V); if (terrainH(V.x, V.z) > -3.2) ok = false; } if (!ok) { console.warn('Segelkurs zu flach', k); continue; } this.neu(0, 0, 0, 0.96 + this.R() * 0.12, { art: 'segel', k, s0: this.R() * this.laenge(k) }); }
  }
  laenge(k) { return 4 * k[2] + TAU * k[3]; }
  // Rundkurs aus zwei Halbwindschlägen und zwei Bögen; liefert Ort und Kurswinkel (in y)
  kurs(k, s, o) {
    const [cx, cz, a, b] = k; s %= this.laenge(k); let u, w, hx, hz; const [ex, ez] = QUER, [wx, wz] = BRISE;
    if (s < 2 * a) { u = s - a; w = -b; hx = ex; hz = ez; } else if (s < 2 * a + PI * b) { const t = (s - 2 * a) / b; u = a + b * Math.sin(t); w = -b * Math.cos(t); hx = ex * Math.cos(t) + wx * Math.sin(t); hz = ez * Math.cos(t) + wz * Math.sin(t); } else if (s < 4 * a + PI * b) { u = a - (s - 2 * a - PI * b); w = b; hx = -ex; hz = -ez; } else { const t = (s - 4 * a - PI * b) / b; u = -a - b * Math.sin(t); w = b * Math.cos(t); hx = -ex * Math.cos(t) - wx * Math.sin(t); hz = -ez * Math.cos(t) - wz * Math.sin(t); }
    return o.set(cx + ex * u + wx * w, Math.atan2(hx, hz), cz + ez * u + wz * w);
  }
  lage(b, t, d) {
    const cs = Math.cos(b.yaw), sn = Math.sin(b.yaw); let h = 0, nick = 0, roll = 0;
    if (b.art === 'segel') { this.kurs(b.k, b.s0 + t * b.k[4], V); b.x = V.x; b.z = V.z; b.yaw = V.y; const c = Math.cos(b.yaw), s = Math.sin(b.yaw), quer = BRISE[0] * c - BRISE[1] * s, ha = waterH(b.x + s * 3.6, b.z + c * 3.6, t), hb = waterH(b.x - s * 3.6, b.z - c * 3.6, t); h = (ha + hb) * 0.42 - 0.04; nick = -Math.atan((ha - hb) / 7.2) * 0.75; b.lee = quer > 0 ? 1 : -1; b.quer = Math.abs(quer); b.heel = quer * (0.21 + 0.045 * Math.sin(t * 0.31 + b.ph) + 0.02 * Math.sin(t * 0.83 + b.ph * 2)); roll = -b.heel + 0.02 * Math.sin(t * 1.3 + b.ph); }
    else { const k = b.art === 'anker' ? 1 : 0.45; if (d < 420) { h = waterH(b.x, b.z, t) * 0.6 * k; if (d < 130) { nick = -(waterH(b.x + sn * 3.6, b.z + cs * 3.6, t) - waterH(b.x - sn * 3.6, b.z - cs * 3.6, t)) / 7.2 * 0.6 * k; } } roll = (0.012 * Math.sin(t * 1.12 + b.ph) + 0.008 * Math.sin(t * 0.71 + b.ph * 1.7)) * (0.4 + k); nick += 0.004 * Math.sin(t * 0.9 + b.ph); }
    let ox = 0, oz = 0; if (b.o) { roll += b.o[4]; if (b.art === 'segel') { b.x += b.o[0]; b.z += b.o[1]; } else { ox = b.o[0]; oz = b.o[1]; } }
    b.M.compose(_p.set(b.x + ox, h, b.z + oz), _q.setFromEuler(_e.set(nick, b.yaw + (b.art === 'anker' ? 0.12 * Math.sin(t * 0.05 + b.ph) : 0), roll, 'YXZ')), _s.setScalar(b.s));
  }
  // Boot des Spielers gegen Yachten auf See: beide als Kapseln, das leichtere Motorboot wird abgedrängt, die Yacht weicht etwas aus und richtet sich wieder ein
  stoss(L, dt) {
    for (const b of this.L) { const o = b.o; if (!o) continue; o[2] *= 1 - dt * 0.9; o[3] *= 1 - dt * 0.9; o[0] = (o[0] + o[2] * dt) * (1 - dt * 0.12); o[1] = (o[1] + o[3] * dt) * (1 - dt * 0.12); o[5] += (-o[4] * 5 - o[5] * 1.6) * dt; o[4] += o[5] * dt; if (Math.abs(o[0]) + Math.abs(o[1]) + Math.abs(o[4]) < 0.004 && Math.abs(o[2]) + Math.abs(o[3]) < 0.004) b.o = null; }
    for (const v of L) { if (!v.s?.boat || v.mode === 'park' && !v.driver) continue; const r = v.rb, fx = r.f[0], fz = r.f[2]; for (const b of this.L) { if (b.art === 'steg') continue; const X = b.x + (b.art === 'segel' ? 0 : b.o ? b.o[0] : 0), Z = b.z + (b.art === 'segel' ? 0 : b.o ? b.o[1] : 0), dx = v.x - X, dz = v.z - Z; if (dx * dx + dz * dz > 100) continue;
      const s = Math.sin(b.yaw), c = Math.cos(b.yaw); let be = 1e9, nx = 0, nz = 0, zb = 0, zv = 0; for (const q of [-2.2, -0.9, 0.5, 1.9]) { const px = dx + fx * q, pz = dz + fz * q, u = clamp(px * s + pz * c, -4.3 * b.s, 3.9 * b.s), ex = px - s * u, ez = pz - c * u, d = hyp(ex, ez) - (q > 1 ? 0.55 : 1.0) - (u > 1.5 ? lerp(1.6, 0.5, (u - 1.5) / 2.4) : 1.6) * b.s; if (d < be) { be = d; const l = hyp(ex, ez) || 1; nx = ex / l; nz = ez / l; zb = u; zv = q; } } if (be >= 0) continue;
      const sp = b.k ? b.k[4] : 0, wx = s * sp + (b.o?.[2] || 0), wz = c * sp + (b.o?.[3] || 0), rx = fx * zv, rz = fz * zv, vx = r.v[0] + r.w[1] * rz - wx, vz = r.v[2] - r.w[1] * rx - wz, vn = vx * nx + vz * nz; r.p[0] -= nx * be * 0.8; r.p[2] -= nz * be * 0.8; b.o ||= [0, 0, 0, 0, 0, 0]; b.o[0] += nx * be * 0.2; b.o[1] += nz * be * 0.2; if (vn >= 0) continue;
      const J = -1.25 * vn; r.v[0] += nx * J * 0.75; r.v[2] += nz * J * 0.75; const tx = vx - vn * nx, tz = vz - vn * nz; r.v[0] -= tx * 0.05; r.v[2] -= tz * 0.05; r.w[1] += (rz * nx - rx * nz) * J * 0.16; b.o[2] -= nx * J * 0.2; b.o[3] -= nz * J * 0.2; b.o[5] += (nx * c - nz * s) * J * 0.05; if (-vn > 1.2) r.hits.push([0, 0.1, zv, -vn, 'holz']); if (-vn > 2 && b.v.st2[0] < 0.6) b.v.st2[0] += 0.03; b.schreck = 3; } }
  }
  update(dt, cam, night, view = 1) {
    if (!this.a) return; cam.updateMatrixWorld(); const c = cam.position, t = U.uTime.value, q = clamp(view, 0.5, 1.3), W = this.alle; for (const p of W) p.begin(); this.leinen.begin(); this.flaggen.begin(); this.hof.begin(); this.fahrer.length = 0; _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const b of this.L) { if (b.art === 'segel') { this.kurs(b.k, b.s0 + t * b.k[4], V); b.x = V.x; b.z = V.z; } b.d = hyp(hyp(b.x - c.x, b.z - c.z), Math.max(0, c.y - 8)); } this.L.sort((a, b) => a.d - b.d); let stufe = 0;
    for (const b of this.L) {
      while (stufe < 2 && b.d > [15, 78][stufe] + 6) { for (const p of W) p.mark(stufe); stufe++; } if (b.d > (b.art === 'segel' ? 2600 : 1300) * q) continue; _k.center.set(b.x, 7, b.z); const da = b.d < 46 || _f.intersectsSphere(_k); if (!da) continue; this.lage(b, t, b.d); const v = b.v, fahrt = b.art === 'segel', an = night > 0.35 ? 1 : 0; v.st[0] = fahrt ? an : b.licht && an ? -1 : 0; v.st[1] = 0;
      if (b.d < 21 * q && this.a.n < this.a.cap) { this.a.add(b.M, v); this.na[b.n].add(b.M, v); if (fahrt) (b.lee > 0 ? this.g : this.gs).add(b.M, v); else { this.p.add(b.M, v); if (b.seite) (b.seite > 0 ? this.l : this.ls).add(b.M, v); } } else if (b.d < 115 * q) (fahrt ? b.lee > 0 ? this.mf : this.mfs : this.m).add(b.M, v); else (fahrt ? b.lee > 0 ? this.wf : this.wfs : this.w).add(b.M, v);
      if (b.d < 150 * q) this.flaggen.add(b.M, b.ph); if (b.fest && b.d < 95 * q) for (const f of b.fest) { V.set(f.p[0], f.p[1], f.p[2]).applyMatrix4(b.M); const l = V.distanceTo(f.q); f.l ||= l * 1.018 + 0.012; this.leinen.add(V, f.q, Math.sqrt(Math.max(0.0004, 0.375 * l * (f.l - l))), 0.0085, [0.60, 0.57, 0.49]); }
      if (fahrt && b.d < 110) this.fahrer.push({ id: 'segel' + v.uid, x: b.x, z: b.z, y: -0.08, yaw: b.yaw, l: 0, f: 0, sp: b.k[4], gas: 0.022, segel: 1 }); if (an && (fahrt || b.art === 'anker') && b.d < 1500) { const e = b.M.elements, li = (x, y, z, r, g, bl, k, dx, dz) => { V.set(x, y, z).applyMatrix4(b.M); this.hof.add(V.x, V.y, V.z, k * clamp(b.d / 140, 0.35, 2.2), 0, -1, 0, 0, r, g, bl); }; void e; if (fahrt) { li(0.2, 2.1, 5.19, 2.6, 0.08, 0.04, 0.5); li(-0.2, 2.1, 5.19, 0.08, 2.4, 0.7, 0.5); li(0, 1.75, -5.2, 2.2, 2.1, 1.9, 0.45); } else li(0, 15.2, 0.85, 2.6, 2.4, 2.1, 0.6); }
    }
    while (stufe < 2) { for (const p of W) p.mark(stufe); stufe++; }
    this.vk.st[0] = night; if (this.saeulen.length && hyp(c.x - this.saeulen[0].x, c.z - this.saeulen[0].z) < 260) {
      for (const k of this.klampen) { const d = hyp(k.x - c.x, k.z - c.z); if (d > 70) continue; (d < 14 && this.k.n < this.k.cap ? this.k : this.k1).add(_m.compose(_p.set(k.x, k.y, k.z), _q.setFromEuler(_e.set(0, k.yaw, 0)), _s.setScalar(1)), this.vk); }
      for (const k of this.saeulen) { const d = hyp(k.x - c.x, k.z - c.z); (d < 20 && this.z.n < this.z.cap ? this.z : this.z1).add(_m.compose(_p.set(k.x, k.y, k.z), _q.setFromEuler(_e.set(0, k.yaw, 0)), _s.setScalar(1)), this.vk); if (night > 0.05) this.hof.add(k.x, k.y + 1.07, k.z, 0.7, 0, -1, 0, 0, 1.5 * night, 1.7 * night, 2.0 * night); }
      for (const [a, b, h] of this.kabel) this.leinen.add(a, b.boot ? V.set(b.x, b.y, b.z).applyMatrix4(b.boot.M) : b, h, 0.0085, [0.012, 0.045, 0.16], 0); }
    for (const p of W) p.end(); this.leinen.end(); this.flaggen.end(); this.hof.end();
  }
}
