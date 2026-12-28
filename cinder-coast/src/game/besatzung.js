// Leute auf den Segelyachten: Rudergänger und Mitsegler auf See, Gäste im Cockpit am Liegeplatz. Sie entstehen erst in Kameranähe.
import { randomLook } from './looks.js';
import { clamp, damp, hyp, wrap } from '../core/math.js';
import { U } from '../render/mat.js';
export class Besatzung {
  constructor(G) { this.G = G; this.t = 0; this.B = new Map(); }
  update(dt) {
    this.G.world.hafen?.stoss(this.G.veh.list, dt); if ((this.t -= dt) > 0) return; this.t = 0.5; const G = this.G, H = G.world.hafen, c = G.cam.position, w = G.world.env, B = this.B; if (!H) return; const h = w.time, warm = h > 7.5 && h < 22.8 && U.uRain.value < 0.1;
    for (const [b, L] of B) { const d = hyp(b.x - c.x, b.z - c.z); if (d > (b.k ? 170 : 105) || !b.k && !warm && d > 40) { for (const q of L) if (!q.gone) G.peds.remove(q); B.delete(b); } else for (const q of L) if (q.dead && q.a.seat) q.a.seat = null; }
    let n = 0; for (const L of B.values()) n += L.length; for (const b of H.L) { if (n > 7) break; if (B.has(b)) continue; const d = hyp(b.x - c.x, b.z - c.z); if (d > (b.k ? 130 : 70)) break; if (!b.k && (!warm || b.v.uid % 5 !== 1 && b.v.uid % 5 !== 4)) continue; const L = (b.k ? b.v.uid % 2 ? [0, 1, 2] : [0, 1] : b.v.uid % 5 === 4 ? [2] : [2, 3]).map(i => this.an(b, i)); B.set(b, L); n += L.length; }
  }
  an(b, i) {
    const G = this.G, q = G.peds.add(randomLook(b.v.uid * 31 + i * 7 + 5, 'villa'), b.x, b.z, b.yaw, { y: 1, keep: true }), a = q.a, S = { zt: 0, zy: 0, zp: 0, red: 0 }; q.ride = { id: 'segel', b, x: b.x, y: 1, z: b.z, rb: { w: [0, 0, 0], h: [1, 1, 1] }, s: {}, speed: 0 }; a.seat = { v: q.ride, i }; a.act = null;
    q.brain = (w, dt) => {
      a.v = 0; a.x = q.ride.x = b.x; a.z = q.ride.z = b.z; a.y = 1; if ((S.zt -= dt) < 0) { S.zt = 1.6 + Math.random() * 4.5; const r = Math.random(), P = G.player, d = P ? hyp(P.x - a.x, P.z - a.z) : 99; if (d < 22 && r < 0.45) S.zu = P; else { S.zu = null; if (i === 0) { S.zy = (Math.random() - 0.5) * 1.1; S.zp = r < 0.6 ? 0.02 : -0.42; } else if (i === 1) { S.zy = (b.lee > 0 ? 1 : -1) * (0.5 + Math.random() * 0.9) * (r < 0.8 ? 1 : -0.4); S.zp = r < 0.3 ? -0.3 : 0.04; } else { S.zy = r < 0.7 ? 0 : (Math.random() - 0.5) * 1.8; S.zp = r < 0.7 ? 0.03 : 0.12; } if (i > 1 && !b.k && Math.random() < 0.5) a.b?.g?.sprich?.(1 + Math.random() * 1.8); } }
      if (b.schreck > 0) { b.schreck -= dt; if (!S.red) { S.red = 1; S.zu = G.player; S.zt = 4; a.flinch = 0.8; a.b?.g?.fuehl?.('wuetend', 4); if (i < 2 || !b.k) q.say('unfall', 1); } } else S.red = 0; let y = S.zy, p = S.zp; if (S.zu) { y = wrap(Math.atan2(S.zu.x - a.x, S.zu.z - a.z) - a.yaw); if (Math.abs(y) > 1.6) { y = 0; S.zu = null; } p = 0.05; } a.head = damp(a.head, clamp(y, -1.25, 1.25), 3, dt); a.headP = damp(a.headP, p, 3, dt);
    }; return q;
  }
}
