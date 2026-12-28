// Spielkern: verbindet Welt, Spieler, Fahrzeuge, Leute, Polizei, Aufträge, Ton und Anzeige
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { PRESETS } from '../render/engine.js';
import { Rueck } from '../render/spiegel.js';
import { spiegelmitten, KEINHECK } from './carview.js';
import { FX } from './fx.js';
import { Gischt } from './gischt.js';
import { Requisiten } from '../render/requisiten.js';
import { gy } from './actor.js';
import { Vehicles } from './vehicles.js';
import { Combat, explode } from './combat.js';
import { Player } from './player.js';
import { Peds } from './peds.js';
import { CAST, castLook } from './looks.js';
import { POI, placeName } from '../world/layout.js';
import { clamp, damp, lerp, sstep, hyp, rnd } from '../core/math.js';
const V = new THREE.Vector3();
export class Game {
  constructor(eng, world, set, input) {
    Object.assign(this, { eng, world, set, input, scene: eng.scene, cam: eng.cam, paused: false, cut: null, frozen: false, hurt: 0, flashed: 0, lookDx: 0, lookDy: 0, clock: 0, money: 500, trafficK: 1, extraLights: [], sheltered: 0, slow: 1, who: 'nika', stats: { km: 0, foot: 0, arrests: 0, deaths: 0, wrecks: 0, jumps: 0, best: 0, missions: 0, play: 0 } });
    this.rueck = new Rueck(); this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.diff = { in: 0.42, car: 0.8 };
    this.req = new Requisiten(this.scene, gy); this.peds = new Peds(this); this.fx = new FX(this); this.gischt = new Gischt(this); this.veh = new Vehicles(this); this.combat = new Combat(this); this.player = new Player(this, castLook(this.who)); this.world.spieler = this.player; this.player.perk = CAST[this.who].perk; this.focus = new THREE.Vector3(); world.focus = this.focus; this.applySettings(); set.on(id => this.applySettings(id)); this.mods = [];
  }
  use(k, m) { this[k] = m; this.mods.push(m); return m; }
  sees(x, y, z) { return this.fr.containsPoint(V.set(x, y, z)); }
  explode(x, y, z, o) { explode(this, x, y, z, o); }
  crime(k, o, s) { this.police?.crime(k, o, s); }
  crimeShot(w) { this.police?.shot(w); }
  camShake(k) { this.player.shakeAdd(k); }
  pay(n, why) { this.money = Math.max(0, Math.round(this.money + n)); (this.ledger ||= []).unshift({ n: Math.round(n), w: why, t: this.world.env.time }); if (this.ledger.length > 40) this.ledger.pop(); this.ui?.money?.(n, why); this.audio?.ui(n > 0 ? 'geld' : 'klick'); }
  // Einstellungen auf Grafik, Kamera und Spiel anwenden
  applySettings(id) {
    const v = this.set.v, e = this.eng, aa = { aus: [0, 0], fxaa: [0, 1], msaa2: [2, 0], msaa4: [4, 0], msaa8: [8, 0] }[v.aa] || [4, 0]; const p = v.preset === 'auto' ? this.autoP || 'mittel' : v.preset; if (id === 'preset' || (!id && v.preset !== 'eigen')) { const P = PRESETS[p]; if (P) Object.assign(v, { scale: P.scale, aa: P.fxaa ? 'fxaa' : 'msaa' + P.msaa, shadow: P.shadow, ao: P.ao, water: P.water, view: P.view, veg: P.veg, rays: !!P.rays }); return this.applyGfx(PRESETS[p]?.dpr || 1.5); }
    if (!id || ['scale', 'aa', 'shadow', 'ao', 'water', 'view', 'veg', 'rays', 'bloom', 'mblur'].includes(id)) this.applyGfx(v.preset === 'eigen' ? 2 : PRESETS[p]?.dpr || 1.5); void aa; void e; this.applyGame(); }
  applyGfx(dpr) { const v = this.set.v, Q = PRESETS[v.preset === 'auto' ? this.autoP || 'mittel' : v.preset] || PRESETS.hoch, aa = { aus: [0, 0], fxaa: [0, 1], msaa2: [2, 0], msaa4: [4, 0], msaa8: [8, 0] }[v.aa] || [4, 0]; this.eng.setQuality({ scale: v.scale, msaa: aa[0], fxaa: aa[1], shadow: +v.shadow, ao: +v.ao, water: +v.water, view: v.view, veg: v.veg, rays: v.rays ? 1 : 0, bloom: v.bloom, mblur: v.mblur ? 1 : 0, probe: Q.probe, mir: Q.mir, wolken: Q.wolken, nass: Q.nass, dpr }); this.applyGame(); }
  applyGame() { const v = this.set.v, env = this.world.env; if (env) { env.rate = 24 / (+v.dayLen * 60); env.auto = v.wxAuto && !this.wxLock; } this.diff = { leicht: { in: 0.26, car: 0.55, acc: 0.6 }, normal: { in: 0.42, car: 0.8, acc: 0.85 }, schwer: { in: 0.68, car: 1, acc: 1.15 } }[v.diff] || { in: 0.42, car: 0.8, acc: 0.85 }; }
  // Startpunkt laden, Umgebung füllen
  begin(x, z, yaw) { this.player.teleport(x, z, yaw); this.focus.set(this.player.x, this.player.y, this.player.z); this.cam.position.set(x, this.player.y + 2, z); this.player.camera(0.016); this.cull(); this.veh.parked(this.focus); this.veh.traffic(this.focus, true); this.peds.fill?.(true); this.leben?.neu(); }
  cull() { this.pm.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm); }
  // Bewegung und Verhalten; bei wenigen Bildern pro Sekunde in zwei Schritten
  sim(dt) {
    const P = this.player; this.dt = dt; this.clock += dt; this.stats.play += dt; P.update(dt); this.veh.update(dt); if (P.veh) { P.x = P.veh.x; P.z = P.veh.z; P.y = P.veh.y - P.veh.s.y; if (P.a.seat) P.a.pose(0); this.stats.km += Math.abs(P.veh.speed) * dt / 1000; } else this.stats.foot += P.v * dt / 1000;
    this.peds.update(dt); this.req.update(dt, p => this.sees(p.x, p.y, p.z)); this.combat.update(dt); for (const m of this.mods) m.update?.(dt); }
  // ein Bild weiterrechnen
  update(dt0) {
    this.rawDt = dt0; if (this.photo) { this.still(dt0); return; } const n = dt0 > 0.045 ? 2 : 1, dt = Math.min(dt0, 0.1) / n * this.slow, P = this.player; this.cull(); for (let i = 0; i < n; i++) this.sim(dt);
    const T = dt * n; if (!this.camOverride) P.camera(T); else { this.bare(); this.camOverride(T); } this.cull(); { const v = P.veh, e = v && P.spiegelT > 0 && !this.camOverride && !v.burnt ? v : null; P.spiegelT = (P.spiegelT || 0) - 1; this.rueck.stell(this, e, e?.meta.auge, e && spiegelmitten(e.id), e && !KEINHECK.has(e.id)); } this.torchLight(); this.fx.update(T); this.focus.set(P.x, P.y, P.z); this.world.focus = this.camOverride ? this.cam.position : this.focus; this.world.update(T, this.cam); this.veh.draw(); this.gischt.update(this.world.water.boote(this.veh.list, this.cam.position, T, this.world.focus, this.world.eng.q.water)); this.look(T); }
  // Kamera außerhalb der Figur: ganzer Körper sichtbar, kein Arm-Modell
  bare() { const P = this.player; P.a.b.m[0].visible = P.a.nah = !P.hidden; P.a.gun?.show(!P.hidden && !P.veh); P.vm.hide(); P.body1.visible = P.body2.visible = P.sh.visible = false; }
  // Fotomodus: nur Kamera und Licht laufen weiter
  still(dt) { this.bare(); this.camOverride?.(dt); this.cull(); this.world.focus = this.cam.position; this.world.update(0, this.cam); this.veh.draw(); this.look(0.0001); this.photoFx?.(); }
  torchLight() { const P = this.player; this.torch = null; if (this.torchOn && !P.veh && !P.dead) { const d = P.aimDir(V); this.torch = { x: P.x + d.x * 0.3, y: P.y + 1.45, z: P.z + d.z * 0.3, dx: d.x, dy: d.y, dz: d.z }; } }
  // Bildwirkung: Verletzung, Blendung, Tiefenunschärfe
  look(dt) {
    const g = this.eng.grade, v = this.set.v, P = this.player, k = v.calm ? 0.35 : 1; this.hurt = damp(this.hurt, P.hp < 30 && !P.dead ? 0.28 : 0, 1.8, dt); this.flashed = Math.max(0, this.flashed - dt * 0.34); g.red = clamp(this.hurt) * 0.9; g.flash = sstep(0, 0.55, this.flashed) * k; g.sat0 = g.sat; g.satK = damp(g.satK ?? 1, P.dead ? 0.15 : 1, 2.5, dt); g.sat = g.sat * v.sat / 1.05 * g.satK; g.con = v.con; g.vig = v.vig * 0.56 + (P.scoped ? 0.5 : 0); g.grain = v.grain * 0.08; g.blur = v.mblur ? 1 : 0; this.eng.exposureK = v.bright; const ads = v.dof && P.aimK > 0.05 && !P.veh && !P.scoped && !this.camOverride; if (!this.dofLock) { g.dof = damp(g.dof, ads ? 0.26 * P.aimK : 0, 10, dt); if (g.dof < 0.02 && !ads) g.dof = 0; if (ads) { const d = P.aimDir(V), c = this.cam.position; let t = 60; const h = this.aimProbe; if (h) t = h; g.focus = damp(g.focus, t, 8, dt); if ((this.apT = (this.apT || 0) - dt) < 0) { this.apT = 0.08; const r = this.combat.ray(c.x, c.y, c.z, d.x, d.y, d.z, 140, {}); this.aimProbe = r ? Math.max(1.5, r.t) : 140; } } } }
  render(dt) { this.rueck.render(this.eng); this.world.preRender(this.rueck.gerade); const e = this.eng, x = e.exposure, s = e.grade.sat; e.exposure = x * (e.exposureK || 1); e.render(dt); e.exposure = x; e.grade.sat = e.grade.sat0 ?? s; if (e.grade.warm0 !== undefined) { e.grade.warm = e.grade.warm0; e.grade.warm0 = undefined; } }
  place() { return placeName(this.player.x, this.player.z); }
}
