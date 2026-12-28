// Waffen: Daten und sichtbares Modell (mit Magazin und Verschluss)
import * as THREE from 'three';
import { geo, has } from '../core/assets.js';
import { weaponMaterial, WEAPON_PAINTS } from '../render/weaponMaterial.js';
import { qmul, qrot } from './human.js';
// art: Haltung · dmg Schaden · rpm Schüsse/min · mag Magazin · max Vorrat · spr Streuung (Grad) · rec Rückstoß · rl Nachladen (s) · rng Reichweite · sight Visierhöhe · muz Mündung [y,z] · sup linke Hand [y,z] · ra Griffneigung (Grad) · mg Hand am Magazin [y,z,Neigung] · tr Trommelachse y und Kranachse [x,y] · hahn Drehpunkt [y,z] · kh Spannhebel [x,y,z,Weg,Seite] · ks Kugel am Kammerstängel · fang Schlitten bleibt offen · gr Griffhalbmesser · lk feste Farbe
export const WEAPONS = {
  faust: { n: 'Fäuste', slot: 0, art: 'nah', dmg: 16, rate: 0.38, rng: 1.5, free: 1 },
  messer: { n: 'Messer', slot: 0, art: 'nah', m: 'w.messer', dmg: 38, rate: 0.42, rng: 1.6, price: 120, cut: 1, gr: 0.0115 },
  schlaeger: { n: 'Baseballschläger', slot: 0, art: 'nah', m: 'w.schlaeger', dmg: 46, rate: 0.62, rng: 1.95, price: 180, long: 1, gr: 0.0135 },
  brecheisen: { n: 'Brecheisen', slot: 0, art: 'nah', m: 'w.brecheisen', dmg: 42, rate: 0.56, rng: 1.8, price: 150, long: 1, gr: 0.01, lk: 0x8a1f14 },
  zitter: { n: 'Zitterrochen', kl: 'Elektroschocker', slot: 1, art: 'pistole', m: 'w.zitter', dmg: 4, stun: 5, rpm: 40, mag: 1, max: 12, spr: 0.4, rec: 0.35, rl: 1.5, rng: 11, sight: 0.0838, muz: [0.061, 0.119], price: 900, ammo: 40, snd: 'strom', ra: 15 },
  korv: { n: 'KORV-9', kl: 'Pistole', slot: 1, art: 'pistole', m: 'w.korv', dmg: 27, rpm: 360, mag: 15, max: 180, spr: 0.75, rec: 0.95, rl: 1.45, rng: 75, sight: 0.092, muz: [0.071, 0.141], fb: 'basalt', price: 650, ammo: 45, snd: 'pistole', cas: 1, ra: 17, mg: [-0.066, -0.018, 17], fang: 1 },
  basalt: { n: 'Basalt .44', kl: 'Revolver', slot: 1, art: 'pistole', m: 'w.basalt', dmg: 88, rpm: 128, mag: 6, max: 60, spr: 0.5, rec: 2.7, rl: 2.5, rng: 110, sight: 0.1036, muz: [0.08, 0.245], price: 3200, ammo: 90, snd: 'revolver', ra: 21, tr: [0.066, 0.012, 0.043], hahn: [0.065, 0.012] },
  wespe: { n: 'Wespe', kl: 'Maschinenpistole', slot: 2, art: 'gewehr', auto: 1, m: 'w.wespe', dmg: 21, rpm: 880, mag: 32, max: 384, spr: 1.35, rec: 0.6, rl: 1.85, rng: 60, sight: 0.1295, lens: [0.1295, 0.03, 0.0154, 0.014, 1], muz: [0.083, 0.285], sup: [0.032, 0.172], price: 2400, ammo: 80, snd: 'mp', cas: 1, ra: 15, mg: [-0.075, 0.128, 0], kh: [0.0265, 0.0886, 0.148, 0.07, 1] },
  brandung: { n: 'Brandung 12', kl: 'Schrotflinte', slot: 3, art: 'gewehr', m: 'w.brandung', dmg: 15, pel: 9, rpm: 72, mag: 7, max: 70, spr: 4.4, rec: 3.2, rl: 0.52, shell: 1, pump: 1, rng: 34, sight: 0.1045, muz: [0.08, 0.62], sup: [0.051, 0.315], price: 2900, ammo: 90, snd: 'schrot', cas: 1.7, ra: 30 },
  falke: { n: 'Falke AR', kl: 'Sturmgewehr', slot: 4, art: 'gewehr', auto: 1, m: 'w.falke', fb: 'sand', dmg: 33, rpm: 700, mag: 30, max: 360, spr: 0.85, rec: 0.92, rl: 2.15, rng: 170, sight: 0.14, lens: [0.14, 0.05, 0.0173, 0.0173, 0], muz: [0.072, 0.55], sup: [0.0685, 0.25], price: 6400, ammo: 110, snd: 'gewehr', cas: 1.3, ra: 22, mg: [-0.055, 0.132, 6], kh: [0.027, 0.081, 0.138, 0.062, 1] },
  habicht: { n: 'Habicht LMG', kl: 'Maschinengewehr', slot: 4, art: 'gewehr', auto: 1, m: 'w.habicht', fb: 'oliv', dmg: 36, rpm: 640, mag: 100, max: 600, spr: 1.7, rec: 1.05, rl: 4.1, rng: 180, sight: 0.1503, muz: [0.088, 0.705], sup: [0.0635, 0.275], price: 14500, ammo: 260, snd: 'lmg', cas: 1.3, heavy: 1, ra: 20, mg: [-0.02, 0.12, 0], kh: [-0.036, 0.082, 0.118, 0.07, -1] },
  nebel: { n: 'Nebel', kl: 'Scharfschützengewehr', slot: 5, art: 'gewehr', m: 'w.nebel', fb: 'oliv', dmg: 185, rpm: 46, mag: 5, max: 50, spr: 0.05, hip: 5, rec: 4, rl: 2.7, bolt: 1, rng: 700, sight: 0.128, scope: 1, muz: [0.074, 0.861], sup: [0.0535, 0.255], price: 9800, ammo: 140, snd: 'scharf', cas: 1.5, ra: 14, mg: [-0.016, 0.1, 0], ks: [-0.057, 0.037, -0.001] },
  krater: { n: 'Krater', kl: 'Raketenwerfer', slot: 6, art: 'rohr', m: 'w.krater', fb: 'oliv', dmg: 0, rpm: 30, mag: 1, max: 12, spr: 0.4, rec: 2.4, rl: 2.8, rng: 400, sight: 0.167, sx: 0.066, muz: [0.115, 0.503], sup: [0.002, 0.24], price: 22000, ammo: 900, snd: 'rakete', rocket: 1, ra: 14, lens: [0.167, 0.034, 0.0154, 0.0126, 1, 0.066] },
  granate: { n: 'Splittergranate', slot: 7, art: 'wurf', m: 'w.granate', fb: 'oliv', max: 12, price: 250, fuse: 3, snd: 'wurf' }, flasche: { n: 'Brandflasche', slot: 7, art: 'wurf', m: 'w.flasche', max: 10, price: 120, impact: 1 }, rauch: { n: 'Rauchgranate', slot: 7, art: 'wurf', m: 'w.rauch', fb: 'lagune', max: 10, price: 100, fuse: 1.6 }, blend: { n: 'Blendgranate', slot: 7, art: 'wurf', m: 'w.blend', max: 10, price: 160, fuse: 1.7 },
};
// Farbe ab Werk
export const grundfarbe = id => WEAPONS[id]?.fb || 'basalt';
export const SLOTS = ['Nahkampf', 'Pistolen', 'Maschinenpistole', 'Schrotflinte', 'Gewehre', 'Scharfschütze', 'Schwer', 'Wurfwaffen']; export const ORDER = Object.keys(WEAPONS);
const mats = new Map(); const matOf = (p, fp) => { const k = p + (fp ? 'f' : ''); if (!mats.has(k)) mats.set(k, weaponMaterial(WEAPON_PAINTS[p] ?? p, { fp })); return mats.get(k); };
const V = new THREE.Vector3(), Q = new THREE.Quaternion(), O = new THREE.Vector3(1, 1, 1), M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), M3 = new THREE.Matrix4(), ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// Drehung um eine Achse durch (x, y, z): dreh(A, 'Z', w, x, y, z) hängt sie rechts an A an
const dreh = (A, ach, w, x, y, z) => A.multiply(M3.makeTranslation(x, y, z)).multiply(M3['makeRotation' + ach](w)).multiply(M3.makeTranslation(-x, -y, -z));
// Glas des Leuchtpunktvisiers: leicht getönt, spiegelt am Rand; der Punkt liegt optisch in der Ferne und wandert mit dem Lauf
const lensMat = kind => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uKind: { value: kind }, uC: { value: new THREE.Color(kind ? 0x2dffb0 : 0xff2a12) } },
  vertexShader: 'varying vec2 vU; varying vec3 vP, vF, vR, vT; void main() { vU = uv * 2.0 - 1.0; vec4 p = modelViewMatrix * vec4( position, 1.0 ); vP = p.xyz; mat3 m = mat3( modelViewMatrix ); vF = m * vec3( 0.0, 0.0, 1.0 ); vR = m * vec3( 1.0, 0.0, 0.0 ); vT = m * vec3( 0.0, 1.0, 0.0 ); gl_Position = projectionMatrix * p; }',
  fragmentShader: `uniform float uKind; uniform vec3 uC; varying vec2 vU; varying vec3 vP, vF, vR, vT; void main() { float r = uKind > 0.5 ? max( abs( vU.x ), abs( vU.y ) ) : length( vU ); if ( uKind < 0.5 && r > 1.0 ) discard; vec3 d = normalize( vP ); float z = dot( d, normalize( vF ) ); vec2 a = vec2( dot( d, normalize( vR ) ), dot( d, normalize( vT ) ) ) / max( z, 0.01 ); float px = fwidth( a.x ) * 0.75 + 1e-5, l = length( a ), k; if ( uKind > 0.5 ) { k = 1.0 - smoothstep( 0.0024 - px, 0.0024 + px, l ); float t = abs( l - 0.0165 ); k = max( k, ( 1.0 - smoothstep( 0.0011 - px, 0.0011 + px, t ) ) * step( 0.004, min( abs( a.x ), abs( a.y ) ) ) ); } else k = 1.0 - smoothstep( 0.0027 - px, 0.0027 + px, l ); if ( z < 0.0 ) k = 0.0; float g = exp( -l * l * 9000.0 ) * 0.25 * step( 0.0, z ); vec3 tint = mix( vec3( 0.05, 0.09, 0.12 ), vec3( 0.16, 0.1, 0.05 ), 0.5 + 0.5 * vU.y ); float e = smoothstep( 0.72, 1.0, r ); gl_FragColor = vec4( tint * ( 0.35 + e ) + uC * ( k * 6.0 + g ), clamp( 0.1 + 0.4 * e + k + g, 0.0, 1.0 ) ); }` });
export class GunView {
  // nah: volle Feinheit (Ich-Sicht, eigene Figur), sonst die Stufe für Personen in der Umgebung
  constructor(scene, id, paint = grundfarbe(id), layer = 0, fp = false, nah = fp) {
    this.sc = scene; this.id = id; const w = this.w = WEAPONS[id], m = w.m; this.p = {}; this.vis = true; this.u = 9; this.nr = 0; if (!m) return; const mat = matOf(w.lk ?? paint, fp);
    for (const k of ['', '.mag', '.slide', '.hahn']) { const i = !nah && has(m + k + '@1') ? m + k + '@1' : m + k; if (!has(i)) continue; const q = new THREE.Mesh(geo(i), mat); q.matrixAutoUpdate = false; q.castShadow = !fp; q.receiveShadow = true; q.frustumCulled = false; if (layer) q.layers.set(layer); scene.add(q); this.p[k] = q; }
    const L = w.lens; if (L && fp) { const q = new THREE.Mesh(new THREE.PlaneGeometry(L[2] * 2, L[3] * 2), lensMat(L[4])); q.geometry.translate(L[5] || 0, L[0], L[1]); q.matrixAutoUpdate = false; q.frustumCulled = false; q.renderOrder = 5; if (layer) q.layers.set(layer); scene.add(q); this.p.glas = q; } }
  // ein Schuss ist gefallen: Hahn und Trommel laufen von hier an weiter
  schuss() { this.u = 0; this.nr++; }
  rueck() { const w = this.w, u = this.u; if (!w.cas || w.pump || w.bolt || u > 0.09) return 0; return (w.art === 'pistole' ? 0.034 : 0.046) * (u < 0.024 ? u / 0.024 : Math.max(0, 1 - (u - 0.024) / 0.055)); }
  // Lage der beweglichen Teile im Waffenraum; o: {slide Weg nach hinten, auf Kammerstängel oben, aus Trommel ausgeschwenkt, magOff [x,y,z], magDreh}
  teil(k, o) {
    const w = this.w, A = M2.identity(); if (k === '.hahn') return dreh(A, 'X', -0.75 * ss(0.1, 0.3, this.u) * (1 - ss(0.36, 0.4, this.u)), 0, w.hahn[0], w.hahn[1]);
    if (w.tr && (k === '.slide' || k === '.mag')) { if (o.aus) dreh(A, 'Z', -1.45 * o.aus, w.tr[1], w.tr[2], 0); if (k === '.mag' && o.magOff) A.multiply(M3.makeTranslation(...o.magOff)); return dreh(A, 'Z', -(this.nr - 1 + ss(0.08, 0.3, this.u)) * Math.PI / 3, 0, w.tr[0], 0); }
    if (k === '.slide') { if (o.slide) A.makeTranslation(0, 0, -o.slide); if (o.auf) dreh(A, 'Z', -1.05 * o.auf, 0, w.muz[0], 0); return A; }
    if (k === '.mag' && o.magOff) { A.makeTranslation(...o.magOff); if (o.magDreh) dreh(A, 'X', o.magDreh, 0, 0, 0); } return A; }
  // G: Lage im Figurenraum, mw: Figurenmatrix, o: Lage der Teile, noMag, dt
  place(mw, G, o = {}) { const w = this.w; this.u += o.dt || 0; M.compose(V.set(...G.p), Q.set(...G.q), O).premultiply(mw); for (const k in this.p) { const q = this.p[k]; if (k && k !== 'glas') q.matrix.multiplyMatrices(M, this.teil(k, o)); else q.matrix.copy(M); q.matrixWorld.copy(q.matrix); q.visible = this.vis && !(k === '.mag' && (o.noMag || w.shell && !o.magOff)); } (this.m ||= new THREE.Matrix4()).copy(M); }
  muzzle(o) { const m = this.w.muz || [0, 0.3]; return o.set(0, m[0], m[1]).applyMatrix4(this.p['']?.matrix || M); }
  show(v) { this.vis = v; for (const k in this.p) this.p[k].visible = v; }
  dispose() { for (const k in this.p) this.sc.remove(this.p[k]); }
}
