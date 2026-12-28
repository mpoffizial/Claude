// Ich-Sicht: Arme und Waffe vor dem Auge (Ebene 1, eigene Kamera eng.vmCam). Rückstoß, Trägheit, Gehen, Rennen, Zielen, Nachladen, Nahkampf und Werfen.
import * as THREE from 'three';
import { Body, gunFrame, qlerp, qrot } from './human.js';
import { GunView, WEAPONS } from './arms.js';
import { ablauf, anlegen, stab, misch, halt, ausHand, griffR, werIst } from './griffe.js';
import { raySolids } from '../world/solid.js';
import { clamp, lerp, sstep, damp, PI, TAU, rnd } from '../core/math.js';
const M = new THREE.Matrix4(), D = new THREE.Vector3(), nrm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, AUGE = [0, 1.62, 0.1];
// gedämpfte Feder: schlägt aus und schwingt weich zurück
class Feder { constructor(k, c) { this.k = k; this.c = c; this.x = 0; this.v = 0; } tick(dt) { for (let n = Math.max(1, Math.ceil(dt / 0.006)), h = dt / n; n--;) { this.v -= (this.k * this.x + this.c * this.v) * h; this.x += this.v * h; } return this.x; } }
// Bahnen für Nahkampf: [Zeit, Ort zum Auge x y z, Klingenrichtung x y z, Rücken der Klinge x y z]
const RUHE = { messer: [-0.16, -0.155, 0.38, 0.3, 0.6, 0.74, 0, 0.6, -0.8], lang: [-0.14, -0.15, 0.38, -0.02, 0.88, 0.47, 0, 0.5, -0.9] };
const HIEB = {
  messer: [
    [[0.2, -0.3, -0.03, 0.3, -0.55, 0.45, 0.7, -0.9, 0.4, 0], [0.4, -0.02, -0.1, 0.48, 0.3, 0.1, 0.95, -0.9, 0.4, 0], [0.56, 0.2, -0.17, 0.36, 0.95, -0.1, 0.3, -0.3, 0.5, 0.8]],
    [[0.2, 0.15, -0.05, 0.3, 0.85, 0.35, 0.4, 0.4, 0.4, -0.8], [0.4, -0.04, -0.1, 0.48, 0, 0.1, 1, 0.9, 0.4, 0], [0.58, -0.32, -0.15, 0.34, -0.85, 0, 0.5, 0.6, 0.5, 0.6]],
    [[0.22, -0.2, -0.13, 0.16, 0.1, 0.12, 1, 0, 1, 0], [0.4, -0.04, -0.09, 0.56, 0.05, 0.05, 1, 0, 1, 0], [0.56, -0.05, -0.1, 0.52, 0.05, 0.03, 1, 0, 1, 0]]],
  lang: [
    [[0.24, -0.25, -0.1, 0.2, -0.75, 0.55, -0.36, 0, 0.6, 0.8], [0.42, 0, -0.15, 0.44, -0.02, 0.06, 1, -0.8, 0.5, 0], [0.57, 0.19, -0.11, 0.33, 0.94, 0.25, 0.12, 0, 0.5, 0.9]],
    [[0.24, -0.08, 0.05, 0.18, -0.1, 0.78, -0.62, 0, 0.62, 0.78], [0.42, -0.03, -0.13, 0.46, 0, 0.12, 1, 0, 1, -0.1], [0.55, 0, -0.26, 0.4, 0.02, -0.5, 0.86, 0, 0.86, 0.5]]] };
const bahn = (u, K, z) => { let a = [0, ...z]; for (const b of [...K, [1, ...z]]) { if (u < b[0]) { const t = sstep(a[0], b[0], u); return a.slice(1).map((v, i) => lerp(v, b[i + 1], t)); } a = b; } return z; };
export class ViewModel {
  constructor(G) { this.G = G; const T = () => ({ q: [0, 0, 0, 1], p: [0, 0, 0] }); this.T = T(); this.A = T(); this.R = T(); this.m = new THREE.Matrix4(); this.mg = new THREE.Matrix4(); this.sw = [0, 0]; this.t = 0; this.eq = 1; this.id = null; this.land = 0; this.run = 0; this.wand = 0; this.zr = new Feder(430, 30); this.pr = new Feder(230, 19); this.yr = new Feder(210, 17); this.rr = new Feder(190, 15); this.l = this.r = null; this.k = { kurz: [0.79, 0, 0.16, 0.26, [-0.7, -1, -0.1], [0.7, -1, -0.1]], lang: [0.79, 0.02, 0.16, 0.42, null, [0.45, -1, -0.05]] }; }
  look(look) { this.wer = werIst(look); if (this.b) this.b.dispose(); const b = this.b = new Body(this.G.scene, look, { vm: 1, jetzt: 1 }); for (const m of b.m) { m.frustumCulled = false; m.castShadow = false; } b.show = v => { for (const m of b.m) m.visible = v; }; }
  gun(id, paint) { if (id === this.id && paint === this.paint) return; this.g?.dispose(); this.g = null; this.id = id; this.paint = paint; if (WEAPONS[id].m) this.g = new GunView(this.G.scene, id, paint, 1, true); this.eq = 0; this.l = this.r = null; }
  hide() { this.b?.show(false); this.g?.show(false); this.G.eng.vmOn = false; }
  // Schuss: Stoß nach hinten, Mündung hoch, etwas zur Seite
  schuss(w, zielt) { const k = zielt ? 0.55 : 1, n = Math.pow(w.rec, 0.62); this.zr.v -= 1.75 * n * k; this.pr.v += 2.3 * n * k; this.yr.v += rnd(-1, 1) * 0.75 * n * k; this.rr.v += rnd(-1, 1) * 1.3 * n * k; this.g?.schuss(); }
  stoss() { this.zr.v += 3.2; this.pr.v += 1.2; this.rr.v -= 2.5; }
  update(dt, P) {
    const G = this.G, b = this.b, w = WEAPONS[this.id], cam = G.cam; if (!b) return; G.eng.vmOn = true; if (this.obj !== this.g || G.eng.vmVon !== b) { this.obj = this.g; G.eng.vmVon = b; G.eng.vmObj = [...b.m, ...(this.g ? Object.entries(this.g.p).filter(e => e[0] !== 'glas').map(e => e[1]) : [])]; } b.show(true); this.t += dt; this.eq = Math.min(1, this.eq + dt * 3); const s = this.sw, sc = b.sc || 1, p = b.pose, T = this.T, A = this.A, R = this.R;
    s[0] = damp(s[0], clamp(-G.lookDx * 2.2, -0.09, 0.09), 9, dt); s[1] = damp(s[1], clamp(-G.lookDy * 2.2, -0.07, 0.07), 9, dt); this.run = damp(this.run, P.sprinting ? 1 : 0, 8, dt); this.land = damp(this.land, 0, 8, dt);
    const ak = P.aimK * (P.rel > 0 ? 0.2 : 1), bobA = sstep(0.3, 3, P.v) * (1 - ak * 0.84) * (P.onG ? 1 : 0) * (0.4 + 0.6 * G.set.v.bob), ph = P.a.ph * TAU, bx = Math.sin(ph) * 0.017 * bobA, by = -Math.abs(Math.cos(ph)) * 0.021 * bobA, vy = clamp(P.vy * 0.008, -0.05, 0.05) * (P.onG ? 0 : 1), atem = Math.sin(this.t * 1.5) * 0.0025 * (1 - ak * 0.6), dn = (1 - sstep(0, 1, this.eq)) * 0.34;
    const zr = this.zr.tick(dt), pr = this.pr.tick(dt), yr = this.yr.tick(dt), rr = this.rr.tick(dt);
    // Figurenraum: Auge bei AUGE, Blick +z. Der Rumpf ist unsichtbar und darf tiefer stehen, damit die Arme von unten ins Bild kommen
    M.makeRotationY(PI); this.m.copy(cam.matrixWorld).multiply(M); this.mg.copy(this.m).scale(D.set(sc, sc, sc)).multiply(M.makeTranslation(-AUGE[0], -AUGE[1], -AUGE[2])); this.m.multiply(M.makeTranslation(-AUGE[0] * sc, -AUGE[1] * sc, -AUGE[2] * sc));
    if (w.art === 'nah' || w.art === 'wurf') { const o = w.art === 'wurf' ? this.werfen(p, w, P, bx, by, dn, ph) : w.m ? this.klinge(p, w, P, bx, by, dn) : this.faust(p, P, bx, by, dn, ph); b.flush(this.m, dt); if (this.g) { this.g.show(!(o && o.weg)); this.g.place(this.mg, T, { dt }); } return; }
    const lang = w.art !== 'pistole', rohr = w.art === 'rohr', g = this.g, i = P.inv[this.id] || {};
    // Wand direkt vor der Mündung: Waffe hochnehmen
    { const c = Math.cos(P.cp), l = (w.muz?.[1] || 0.2) + (lang ? 0.32 : 0.5), h = raySolids(cam.position.x, cam.position.y - 0.08, cam.position.z, Math.sin(P.cy) * c, Math.sin(P.cp), Math.cos(P.cy) * c, l, o => o.soft); this.wand = damp(this.wand, h ? sstep(l, l * 0.45, h.t) : 0, 10, dt); } const wd = this.wand * (1 - ak * 0.5);
    const K = this.k[lang ? 'lang' : 'kurz']; p.torso(0, K[0] - this.land * 0.4, K[1], 0, 0, 0, 0.02, lang ? -0.72 : -0.1, 0, 0, 0, 0);
    const u = P.rel > 0 ? 1 - P.rel / P.relD : -1, d = g.u, S = { rel: u, leer: P.relLeer, pump: w.pump ? (d < 0.42 ? d / 0.42 : -1) : w.bolt ? (d < 0.75 ? d / 0.75 : -1) : -1, ab: ak > 0.4 || d < 0.6 ? 1 : 0, rueck: g.rueck(), auf: w.fang && i.mag <= 0, aus: i.mag <= 0, wer: this.wer }, H = ablauf(w, S);
    // Hüfte ↔ Visier
    const rn = this.run, hip = rohr ? [-0.2, -0.12, 0.18] : lang ? [-0.122, -0.15, 0.225] : [-0.095, -0.125, 0.385]; if (lang) gunFrame(A, nrm([0.03 + rn * 0.75, 0.012 - rn * 0.3 + wd * 1.1, 1]), nrm([0.05 + rn * 0.25, 1, 0])); else gunFrame(A, nrm([0.045 + rn * 0.3, 0.02 + rn * 0.5 + wd * 0.9, 1]), nrm([0.04 + rn * 0.1, 1, 0])); A.p = [hip[0] + rn * 0.03, hip[1] - rn * 0.06 - wd * 0.03, hip[2] - wd * 0.1 - rn * (lang ? 0 : 0.05)];
    gunFrame(R, [0, 0, 1]); R.p = [-(w.sx || 0), -w.sight, rohr ? 0.14 : lang ? (w.scope ? 0.2 : 0.17) : 0.42]; const e = sstep(0, 1, ak); qlerp(T.q, A.q, R.q, e); for (let k = 0; k < 3; k++) T.p[k] = lerp(A.p[k], R.p[k], e);
    const hoch = H.neig + H.stoss * 0.35, f = nrm([s[0] * 0.8 + yr + bx * 0.6 + H.gier, s[1] * 0.8 + pr - vy + hoch, 1]), ro = H.roll + rr + s[0] * 0.8 + bx * 1.4, dir = qrot([0, 0, 0], T.q, f), up = qrot([0, 0, 0], T.q, [Math.sin(ro), Math.cos(ro), 0]); gunFrame(T, dir, up);
    T.p[0] += bx + s[0] * 0.12 + H.hin[0]; T.p[1] += by + atem - dn + vy - this.land * 0.25 + H.hin[1] + H.stoss * 0.05 + s[1] * 0.1 - pr * 0.02; T.p[2] += zr + H.hin[2]; for (let k = 0; k < 3; k++) T.p[k] += AUGE[k];
    // Hände folgen ihrer Bahn mit etwas Trägheit, so entstehen keine Sprünge
    const t = 1 - Math.exp(-30 * dt); this.l = this.l ? misch(this.l, H.l, t) : H.l; this.r = this.r ? misch(this.r, H.r, w.bolt ? 1 : t) : H.r; H.l = this.l; H.r = this.r; anlegen(p, T, H, { sh: K[2], shL: K[3], poleR: K[4], poleL: K[5] });
    b.flush(this.m, dt); const durch = w.scope && ak > 0.93; if (durch) b.show(false); g.show(!durch); H.o.dt = dt; g.place(this.mg, T, H.o); }
  klinge(p, w, P, bx, by, dn) { const m = P.a.mel, T = this.T, art = w.long ? 'lang' : 'messer', K = HIEB[art], z = RUHE[art].slice(), rn = this.run; z[0] += bx + this.sw[0] * 0.15; z[1] += by - dn - rn * 0.05 + this.sw[1] * 0.1; z[3] += this.sw[0]; const h = m ? bahn(clamp(m.t / m.d), K[m.k % K.length], z) : z, e = m ? sstep(0.15, 0.42, m.t / m.d) * (1 - sstep(0.6, 1, m.t / m.d)) : 0; p.torso(0, 0.845 - this.land * 0.4, 0.06 + 0.1 * e, 0, 0, 0, 0.02, (w.long ? -0.35 : -0.15) + 0.5 * e, 0, 0, 0, 0); gunFrame(T, nrm([h[3], h[4], h[5]]), nrm([h[6], h[7], h[8]])); T.p = [AUGE[0] + h[0], AUGE[1] + h[1], AUGE[2] + h[2]]; stab(p, T, w, this.wer, w.long ? 1 : 0, { sh: 0.18 }); ausHand(p, -1, griffR(w, 1, this.wer), T);
    if (!w.long) p.arm(1, [0.19, 1.4 + by - dn - rn * 0.1, 0.36 + e * -0.08], [0.8, -0.9, 0], nrm([-0.35, 0.55, 0.75]), nrm([-0.75, 0.5, 0.1]), 1.45); }
  faust(p, P, bx, by, dn, ph) { const m = P.a.mel, k = P.fightK || 0, rn = this.run, u = m ? clamp(m.t / m.d) : 0, wer = m ? (m.k % 2 ? 1 : -1) : 0, e = m ? sstep(0.12, 0.42, u) * (1 - sstep(0.5, 1, u)) : 0; p.torso(0, 0.845 - this.land * 0.4, 0.07 + 0.2 * e, 0, 0, 0, 0.02, -0.18 * k - wer * 0.5 * e, 0, 0, 0, 0);
    for (const s of [1, -1]) { const a = s === wer ? e : 0, z = s === wer ? 0 : e, sw = Math.sin(ph + (s > 0 ? PI / 2 : -PI / 2)) * rn, y = lerp(lerp(-0.44, -0.24, rn) + sw * 0.07, s > 0 ? -0.125 : -0.15, k) - z * 0.02, zz = lerp(lerp(0.24, 0.3, rn) + sw * 0.1, s > 0 ? 0.38 : 0.3, k) - z * 0.04; p.shrug(s, 0.35 * a, 0); p.arm(s, [lerp(s * lerp(0.2, 0.105, k), s * 0.015, a) + bx, AUGE[1] + lerp(y, -0.07, a) + by * s * 0.6 - dn, AUGE[2] + lerp(zz, 0.56, a)], [s * 0.85, -0.85, -0.1], nrm([-s * lerp(0.3, 0.05, a), lerp(0.55 * k + 0.1, 0.04, a), 1]), nrm([-s * lerp(0.45, 0.85, a), lerp(0.85, 0.5, a), -0.2]), 1.55); } }
  werfen(p, w, P, bx, by, dn, ph) { const m = P.a.thr, u = m ? clamp(m.t / m.d) : 0, T = this.T, zug = m ? sstep(0.02, 0.14, u) * (1 - sstep(0.24, 0.36, u)) : 0, aus = m ? sstep(0.2, 0.42, u) * (1 - sstep(0.44, 0.6, u)) : 0, vor = m ? sstep(0.44, 0.6, u) * (1 - sstep(0.68, 0.9, u)) : 0, neu = m ? sstep(0.6, 0.7, u) * (1 - sstep(0.76, 1, u)) : 0; void ph;
    p.torso(0, 0.845 - this.land * 0.4, 0.07 + 0.1 * vor, 0, 0, 0, 0.02, -0.12 - 0.6 * aus + 0.45 * vor, 0, 0, 0, 0); const q = [lerp(lerp(lerp(-0.17, -0.08, zug), -0.3, aus), 0.02, vor) + bx + this.sw[0] * 0.12, lerp(lerp(lerp(-0.17, -0.12, zug), 0.1, aus), -0.1, vor) + by - dn - neu * 0.4 - this.run * 0.08, lerp(lerp(lerp(0.34, 0.32, zug), 0.02, aus), 0.52, vor)], kipp = lerp(0.1, 0, aus) + vor * 0.9 - aus * 0.7, c = Math.cos(kipp), k = Math.sin(kipp);
    { const h = griffR(w, 1, this.wer); p.shrug(-1, 0.15 + 0.3 * aus, 0); gunFrame(T, nrm([0.45, -k, c]), nrm([0.22, c, k - 0.12])); T.p = [AUGE[0] + q[0], AUGE[1] + q[1], AUGE[2] + q[2]]; halt(p, -1, h, T, [-0.8, -0.8 + 1.1 * aus, -0.3]); ausHand(p, -1, h, T); }
    if (zug > 0.01 || (m && u < 0.5)) { const z = sstep(0.14, 0.26, u); p.arm(1, [T.p[0] + 0.07 + z * 0.16, T.p[1] + 0.045 + z * 0.03, T.p[2] - 0.075 + z * 0.06 + aus * 0.1], [0.85, -0.7, -0.1], nrm([-0.75, 0.1, 0.65]), nrm([-0.1, 0.95, 0.2]), 1.2); } else p.arm(1, [0.2, 1.24 - dn, 0.35], [0.9, -0.8, 0], nrm([0, 0.5, 1]), nrm([0, 1, 0]), 0.9); return { weg: m && u > 0.52 && u < 0.72 || (m && u >= 0.72 && !(P.inv[this.id]?.res > 0)) }; }
}
