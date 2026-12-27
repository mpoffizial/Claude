// Titelbild und Figurenwahl: Kamerafahrten durch die lebende Stadt, Figur auf dem Kai
import { castLook } from './looks.js';
import { POI, pt } from '../world/layout.js';
import { gy } from './actor.js';
import { clamp, damp, lerp, sstep, hyp, PI } from '../core/math.js';
// p,l: Anfang (Ort, Blickpunkt); p2,l2: Ende; at: wo das Straßenleben spielt; h: Uhrzeit
const SHOTS = [
  { p: [-96, 13, -398], l: [60, 26, -640], p2: [-20, 11, -404], l2: [130, 28, -640], at: [-30, -470], h: 17.9, fov: 46 },
  { p: [300, 52, 210], l: [60, 22, -120], p2: [230, 40, 160], l2: [20, 24, -160], at: [40, 70], h: 18.3, fov: 40 },
  { p: [-96, 2.1, -463], l: [-30, 6.5, -486], p2: [-78, 2.0, -466], l2: [-14, 6.5, -488], at: [-70, -470], h: 18.45, fov: 42 },
  { p: [470, 24, 20], l: [384, 9, 130], p2: [452, 16, 44], l2: [388, 9, 136], at: [430, 100], h: 17.4, fov: 44 },
  { p: [-250, 26, -300], l: [-205, 24, -400], p2: [-300, 20, -300], l2: [-190, 26, -420], at: [-250, -420], h: 19.3, fov: 46 },
];
export class Demo {
  constructor(G) { this.G = G; this.i = 0; this.t = 0; this.D = 15; G.demoOn = () => this.on(); G.demoOff = () => this.off(); G.demoFigure = v => this.fig(v); G.figure = id => this.look(id); G.figureTurn = d => { this.tw = (this.tw || 0) + d; this.idle = 0; }; G.figureView = v => this.view(v); }
  on() { const G = this.G; G.demo = true; G.ui.show(false); G.player.hidden = true; G.noDamage = true; G.noCrime = true; G.world.env.set('klar', true); G.world.env.auto = false; this.rate = G.world.env.rate; this.shot(this.i); }
  off() { const G = this.G; G.demo = false; G.player.hidden = false; G.camOverride = null; G.noDamage = G.noCrime = false; G.dofLock = false; G.eng.grade.dof = 0; G.applyGame(); this.fg = false; }
  shot(i) { const G = this.G, s = SHOTS[i % SHOTS.length]; this.s = s; this.t = 0; this.sw = false; G.world.env.setTime(s.h); G.peds.clear(true); G.begin(s.at[0], s.at[1], 0); G.player.hidden = true; const c = G.cam; G.camOverride = dt => { this.t += dt; const k = clamp(this.t / this.D), L = (a, b) => [0, 1, 2].map(q => lerp(a[q], b[q], k)), p = L(s.p, s.p2), l = L(s.l, s.l2); c.position.set(...p); c.position.y = Math.max(p[1], gy(p[0], p[2], p[1] + 1) + 0.6); c.lookAt(...l); if (c.fov !== s.fov) { c.fov = s.fov; c.updateProjectionMatrix(); } c.updateMatrixWorld(); if (this.t > this.D - 0.7 && !this.sw) { this.sw = true; G.ui.fade(true, 0.6).then(() => { if (!G.demo || this.fg) return; this.i++; this.shot(this.i); setTimeout(() => G.ui.fade(false, 0.9), 120); }); } }; }
  // ---- Figur ----
  fig(v) {
    const G = this.G, P = G.player; if (!v) { this.fg = false; return; } this.fg = true; G.demo = true; const [x, z] = pt(449, 0.075), yaw = Math.atan2(-x, -z) + 0.5; this.y0 = yaw; this.tw = 0; this.cu = 0; this.vt = 0; this.vk = 0; G.world.env.setTime(17.75); G.world.env.set('klar', true); G.peds.clear(true); G.begin(x, z, yaw); P.hidden = false; P.a.yaw = yaw; P.a.equip('faust'); const c = G.cam; G.camOverride = dt => { const wide = innerWidth / innerHeight, sm = wide < 1; this.cu = damp(this.cu, this.tw, 9, dt); this.idle = (this.idle || 0) + dt; P.a.yaw = yaw + this.cu; P.yaw = P.a.yaw; if (this.vt > 0) this.vt -= dt; this.vk = damp(this.vk, this.vt > 0 ? 1 : 0, 4.2, dt); const k = sstep(0, 1, this.vk), s = Math.sin(yaw), q = Math.cos(yaw), D = sm ? 4.6 : 3.5; const A = [P.x + s * D + Math.cos(yaw) * 0.25, P.y + 1.18, P.z + q * D - Math.sin(yaw) * 0.25], La = [P.x, P.y + (sm ? 0.55 : 0.98), P.z]; let B, Lb; if (this.vw === 'ego') { B = [P.x + s * 0.22, P.y + 1.62, P.z + q * 0.22]; Lb = [B[0] + s * 9, B[1] - 0.5, B[2] + q * 9]; } else { B = [P.x - s * 2.7 - q * 0.62, P.y + 1.72, P.z - q * 2.7 + s * 0.62]; Lb = [P.x + s * 7, P.y + 1.1, P.z + q * 7]; }
      // Die Vorschau fährt seitlich um die Figur herum
      const a0 = 0, a1 = this.vw === 'ego' ? 0 : PI; void a0; const an = lerp(0, a1, k), rd = lerp(D, this.vw === 'ego' ? 0.2 : 2.75, k), ya = yaw + an; const px = P.x + Math.sin(ya) * rd + (this.vw === 'ego' ? 0 : -q * 0.62 * k), pz = P.z + Math.cos(ya) * rd + (this.vw === 'ego' ? 0 : s * 0.62 * k), py = lerp(A[1], B[1], k); const flip = this.vw === 'ego' ? sstep(0.55, 1, k) : k; c.position.set(px, py, pz); c.lookAt(lerp(La[0], Lb[0], flip), lerp(La[1], Lb[1], flip), lerp(La[2], Lb[2], flip)); P.hidden = this.vw === 'ego' && k > 0.6; const f = lerp(sm ? 40 : 33, this.vw === 'ego' ? G.set.v.fov1 : 50, k); if (Math.abs(c.fov - f) > 0.01) { c.fov = f; c.updateProjectionMatrix(); } c.updateMatrixWorld(); const g = G.eng.grade; G.dofLock = true; g.dof = G.set.v.dof ? 0.5 * (1 - k) : 0; g.focus = D; }; }
  look(id) { const P = this.G.player; P.setLook(castLook(id)); P.a.equip('faust'); P.a.yaw = P.yaw; }
  view(v) { if (this.vw === undefined) { this.vw = v; return; } this.vw = v; this.vt = 2.6; }
}
void POI; void hyp;
