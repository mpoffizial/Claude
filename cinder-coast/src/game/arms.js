// Waffen: Daten und sichtbares Modell (mit Magazin und Verschluss)
import * as THREE from 'three';
import { geo, has } from '../core/assets.js';
import { weaponMaterial, WEAPON_PAINTS } from '../render/weaponMaterial.js';
import { qmul, qrot } from './human.js';
// art: Haltung · dmg Schaden · rpm Schüsse/min · mag Magazin · max Vorrat · spr Streuung (Grad) · rec Rückstoß · rl Nachladen (s) · rng Reichweite · sight Visierhöhe · muz Mündung [y,z] · sup linke Hand [y,z]
export const WEAPONS = {
  faust: { n: 'Fäuste', slot: 0, art: 'nah', dmg: 16, rate: 0.38, rng: 1.5, free: 1 },
  messer: { n: 'Messer', slot: 0, art: 'nah', m: 'w.messer', dmg: 38, rate: 0.42, rng: 1.6, price: 120, cut: 1 },
  schlaeger: { n: 'Baseballschläger', slot: 0, art: 'nah', m: 'w.schlaeger', dmg: 46, rate: 0.62, rng: 1.95, price: 180, long: 1 },
  brecheisen: { n: 'Brecheisen', slot: 0, art: 'nah', m: 'w.brecheisen', dmg: 42, rate: 0.56, rng: 1.8, price: 150, long: 1 },
  zitter: { n: 'Zitterrochen', kl: 'Elektroschocker', slot: 1, art: 'pistole', m: 'w.zitter', dmg: 4, stun: 5, rpm: 40, mag: 1, max: 12, spr: 0.4, rec: 0.35, rl: 1.5, rng: 11, sight: 0.084, muz: [0.06, 0.12], price: 900, ammo: 40, snd: 'strom' },
  korv: { n: 'KORV-9', kl: 'Pistole', slot: 1, art: 'pistole', m: 'w.korv', dmg: 27, rpm: 360, mag: 15, max: 180, spr: 0.75, rec: 0.95, rl: 1.45, rng: 75, sight: 0.0915, muz: [0.071, 0.14], price: 650, ammo: 45, snd: 'pistole', cas: 1 },
  basalt: { n: 'Basalt .44', kl: 'Revolver', slot: 1, art: 'pistole', m: 'w.basalt', dmg: 88, rpm: 128, mag: 6, max: 60, spr: 0.5, rec: 2.7, rl: 2.5, rng: 110, sight: 0.107, muz: [0.082, 0.245], price: 3200, ammo: 90, snd: 'revolver' },
  wespe: { n: 'Wespe', kl: 'Maschinenpistole', slot: 2, art: 'gewehr', auto: 1, m: 'w.wespe', dmg: 21, rpm: 880, mag: 32, max: 384, spr: 1.35, rec: 0.6, rl: 1.85, rng: 60, sight: 0.129, muz: [0.083, 0.285], sup: [0.03, 0.17], price: 2400, ammo: 80, snd: 'mp', cas: 1 },
  brandung: { n: 'Brandung 12', kl: 'Schrotflinte', slot: 3, art: 'gewehr', m: 'w.brandung', dmg: 15, pel: 9, rpm: 72, mag: 7, max: 70, spr: 4.4, rec: 3.2, rl: 0.52, shell: 1, pump: 1, rng: 34, sight: 0.0955, muz: [0.08, 0.62], sup: [0.05, 0.3], price: 2900, ammo: 90, snd: 'schrot', cas: 1.7 },
  falke: { n: 'Falke AR', kl: 'Sturmgewehr', slot: 4, art: 'gewehr', auto: 1, m: 'w.falke', dmg: 33, rpm: 700, mag: 30, max: 360, spr: 0.85, rec: 0.92, rl: 2.15, rng: 170, sight: 0.139, muz: [0.072, 0.55], sup: [0.06, 0.27], price: 6400, ammo: 110, snd: 'gewehr', cas: 1.3 },
  habicht: { n: 'Habicht LMG', kl: 'Maschinengewehr', slot: 4, art: 'gewehr', auto: 1, m: 'w.habicht', dmg: 36, rpm: 640, mag: 100, max: 600, spr: 1.7, rec: 1.05, rl: 4.1, rng: 180, sight: 0.151, muz: [0.088, 0.705], sup: [0.04, 0.29], price: 14500, ammo: 260, snd: 'lmg', cas: 1.3, heavy: 1 },
  nebel: { n: 'Nebel', kl: 'Scharfschützengewehr', slot: 5, art: 'gewehr', m: 'w.nebel', dmg: 185, rpm: 46, mag: 5, max: 50, spr: 0.05, hip: 5, rec: 4, rl: 2.7, bolt: 1, rng: 700, sight: 0.128, scope: 1, muz: [0.074, 0.86], sup: [0.03, 0.2], price: 9800, ammo: 140, snd: 'scharf', cas: 1.5 },
  krater: { n: 'Krater', kl: 'Raketenwerfer', slot: 6, art: 'rohr', m: 'w.krater', dmg: 0, rpm: 30, mag: 1, max: 12, spr: 0.4, rec: 2.4, rl: 2.8, rng: 400, sight: 0.167, sx: -0.066, muz: [0.115, 0.51], sup: [0, 0.24], price: 22000, ammo: 900, snd: 'rakete', rocket: 1 },
  granate: { n: 'Splittergranate', slot: 7, art: 'wurf', m: 'w.granate', max: 12, price: 250, fuse: 3, snd: 'wurf' }, flasche: { n: 'Brandflasche', slot: 7, art: 'wurf', m: 'w.flasche', max: 10, price: 120, impact: 1 }, rauch: { n: 'Rauchgranate', slot: 7, art: 'wurf', m: 'w.rauch', max: 10, price: 100, fuse: 1.6 }, blend: { n: 'Blendgranate', slot: 7, art: 'wurf', m: 'w.blend', max: 10, price: 160, fuse: 1.7 },
};
export const SLOTS = ['Nahkampf', 'Pistolen', 'Maschinenpistole', 'Schrotflinte', 'Gewehre', 'Scharfschütze', 'Schwer', 'Wurfwaffen']; export const ORDER = Object.keys(WEAPONS);
const mats = new Map(); const matOf = (p, fp) => { const k = p + (fp ? 'f' : ''); if (!mats.has(k)) mats.set(k, weaponMaterial(WEAPON_PAINTS[p] ?? p, { fp })); return mats.get(k); };
const V = new THREE.Vector3(), Q = new THREE.Quaternion(), O = new THREE.Vector3(1, 1, 1), M = new THREE.Matrix4(), M2 = new THREE.Matrix4();
export class GunView {
  constructor(scene, id, paint = 'oliv', layer = 0, fp = false) { this.sc = scene; this.id = id; this.w = WEAPONS[id]; const m = this.w.m, mat = matOf(paint, fp); this.p = {}; if (!m) return; for (const k of ['', '.mag', '.slide']) if (has(m + k)) { const q = new THREE.Mesh(geo(m + k), mat); q.matrixAutoUpdate = false; q.castShadow = !fp; q.receiveShadow = true; q.frustumCulled = false; if (layer) q.layers.set(layer); scene.add(q); this.p[k] = q; } this.vis = true; }
  // G: Lage im Figurenraum, mw: Figurenmatrix, o: {slide, magOff [x,y,z], noMag, q2}
  place(mw, G, o = {}) { M.compose(V.set(...G.p), Q.set(...G.q), O).premultiply(mw); for (const k in this.p) { const q = this.p[k]; if (k === '.slide' && o.slide) { const a = this.w.bolt ? 1 : 1; M2.makeTranslation(0, 0, -o.slide * a); q.matrix.multiplyMatrices(M, M2); } else if (k === '.mag' && (o.magOff || o.magRot)) { M2.makeTranslation(...(o.magOff || [0, 0, 0])); q.matrix.multiplyMatrices(M, M2); } else q.matrix.copy(M); q.matrixWorld.copy(q.matrix); q.visible = this.vis && !(k === '.mag' && o.noMag); } this.m = M.clone(); }
  muzzle(o) { const m = this.w.muz || [0, 0.3]; return o.set(0, m[0], m[1]).applyMatrix4(this.p['']?.matrix || M); }
  show(v) { this.vis = v; for (const k in this.p) this.p[k].visible = v; }
  dispose() { for (const k in this.p) this.sc.remove(this.p[k]); }
}
