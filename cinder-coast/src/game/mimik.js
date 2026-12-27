// Gesicht: Blinzeln, Blicksprünge, Sprechen und Gefühle. Alle Werte laufen weich ineinander.
import { damp, clamp } from '../core/math.js';
const Z = ['kiefer', 'laecheln', 'spitz', 'trauer', 'braueI', 'braueA', 'zorn', 'auf', 'kneif'];
export const GEFUEHL = {
  ruhig: { laecheln: 0.1, braueI: 0.2, braueA: 0.04 }, ernst: { zorn: 0.12 }, froh: { laecheln: 0.85, braueA: 0.2, kneif: 0.5 }, freundlich: { laecheln: 0.4, braueA: 0.12, kneif: 0.2 }, wuetend: { zorn: 1, trauer: 0.35, kneif: 0.7, spitz: 0.15 }, angst: { braueI: 1, braueA: 0.5, auf: 1, kiefer: 0.1, trauer: 0.4 }, staunen: { braueI: 0.8, braueA: 0.9, auf: 0.8, kiefer: 0.16 },
  traurig: { braueI: 0.8, trauer: 0.9, kneif: 0.2 }, konzentriert: { zorn: 0.45, kneif: 0.45 }, schmerz: { zorn: 0.8, braueI: 0.6, kneif: 1, kiefer: 0.12, laecheln: -0.2 }, spoettisch: { laecheln: 0.35, braueA: 0.6, kneif: 0.35 }, muede: { auf: -1, trauer: 0.2 }, anstrengung: { kiefer: 0.1, zorn: 0.35, kneif: 0.35 },
  gaehnen: { kiefer: 0.45, kneif: 0.9, auf: -1, braueI: 0.5 }, lachen: { laecheln: 1, kiefer: 0.14, kneif: 0.75, braueA: 0.3 }, schlaf: { auf: -2.9, laecheln: 0.02, kiefer: 0.03 },
};
export class Mimik {
  constructor(seed = 0) { this.s = seed; this.t = seed % 7; for (const k of Z) this[k] = 0; this.zuL = this.zuR = 0; this.bx = this.by = 0; this.schiel = 0; this.zx = this.zy = 0; this.sx = this.sy = 0; this.bT = 1 + (seed % 3); this.bl = 0; this.gT = 0; this.rede = 0; this.gef = 'ruhig'; this.grund = 'ruhig'; this.gK = 1; this.gefT = 0; this.tot = 0; this.lx = null; this.ly = 0; }
  // Gefühl für eine Weile zeigen, danach zurück zur Grundstimmung
  fuehl(n, t = 3, k = 1) { this.gef = n; this.gefT = t; this.gK = k; }
  sprich(t) { this.rede = Math.max(this.rede, t); }
  // Blickziel relativ zum Kopf (rechts/links, hoch/runter im Bogenmaß) oder null = umherschauen
  blick(x, y) { this.lx = x; this.ly = y || 0; }
  lauf(dt, lod) {
    if (dt <= 0) return; this.t += dt; if (lod > 0) { this.zuL = this.zuR = 0; return; } const r = Math.random;
    if (this.tot) { this.kiefer = damp(this.kiefer, 0.09, 5, dt); this.zuL = damp(this.zuL, 0.72, 6, dt); this.zuR = damp(this.zuR, 0.78, 6, dt); this.zorn = damp(this.zorn, 0, 5, dt); this.laecheln = damp(this.laecheln, 0, 5, dt); return; }
    if (this.gefT > 0 && (this.gefT -= dt) <= 0) { this.gef = this.grund; this.gK = 1; } const G = GEFUEHL[this.gef] || {}, sp = dt > 0.06 ? 9 : 7; for (const k of Z) if (k !== 'kiefer') this[k] = damp(this[k], (G[k] || 0) * this.gK, sp, dt);
    // Sprechen: Silben aus überlagerten Schwingungen, dazwischen kurze Pausen
    let kf = (G.kiefer || 0) * this.gK; if (this.rede > 0) { this.rede -= dt; const t = this.t, sil = Math.max(0, Math.sin(t * 17.3 + Math.sin(t * 5.1) * 2)) * (0.45 + 0.55 * Math.sin(t * 3.7 + 1) ** 2), pa = Math.sin(t * 1.9 + this.s) > -0.75 ? 1 : 0; kf += sil * pa * 0.2; this.spitz = damp(this.spitz, pa * Math.max(0, Math.sin(t * 9.1 + 2)) * 0.6, 16, dt); this.braueA = damp(this.braueA, (G.braueA || 0) + Math.max(0, Math.sin(t * 1.3)) * 0.35, 6, dt); } this.kiefer = damp(this.kiefer, kf, 20, dt);
    // Blinzeln
    if (this.bl > 0) { this.bl -= dt; const u = clamp(1 - this.bl / 0.19), k = u < 0.35 ? u / 0.35 : 1 - (u - 0.35) / 0.65; this.zuL = this.zuR = clamp(k); if (this.bl <= 0) { this.zuL = this.zuR = 0; this.bT = r() < 0.14 ? 0.18 : 1.6 + r() * 4.2; } } else if ((this.bT -= dt) <= 0) this.bl = 0.19; const halb = G.auf < 0 ? -G.auf * 0.35 : 0; if (this.bl <= 0) this.zuL = this.zuR = halb;
    // Blicksprünge
    if ((this.gT -= dt) <= 0) { const ziel = this.lx !== null; this.gT = ziel ? 0.25 + r() * 1.1 : 0.5 + r() * 2.2; this.sx = ziel ? (r() - 0.5) * 0.07 : (r() - 0.5) * 0.7; this.sy = ziel ? (r() - 0.5) * 0.05 : (r() - 0.55) * 0.22; if (Math.abs(this.sx) > 0.26 && r() < 0.5 && this.bl <= 0) this.bl = 0.19; } const X = clamp((this.lx ?? 0) + this.sx, -0.62, 0.62), Y = clamp((this.lx !== null ? this.ly : 0) + this.sy, -0.42, 0.36); this.bx = damp(this.bx, X, 34, dt); this.by = damp(this.by, Y, 34, dt); }
}
