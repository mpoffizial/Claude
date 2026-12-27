// Wagen mit Auftrag: Strecke abfahren, jagen und schießen, Besatzung absetzen, Mitfahrer
import { route, nearLane, pathAt } from './roadnet.js';
import { gangLook } from './looks.js';
import { guard, wakeUp } from './police.js';
import { gy } from './actor.js';
import { pushOut } from '../world/solid.js';
import { clamp, hyp, rnd, pick, PI } from '../core/math.js';
import * as THREE from 'three';
const V = new THREE.Vector3();
// nächste Stelle auf einer Fahrspur
export function roadSpot(x, z, yaw = null, back = 0) { const n = nearLane(x, z, yaw, 60); if (!n) return { x, z, y: gy(x, z, 400), yaw: yaw || 0 }; const o = {}; pathAt(n.L, clamp(n.s - back, 2, n.L.len - 2), o); return { x: o.x, z: o.z, y: o.y, yaw: Math.atan2(o.dx, o.dz), L: n.L, s: n.s }; }
export function crew(v, look) { v.driver = { npc: 1, seed: Math.floor(rnd(0, 1e6)) }; v.driver.look = look || gangLook(v.driver.seed); return v; }
export function freeSpot(x, z) { const p = { x, z }; pushOut(p, 0.35, gy(x, z, 400) + 0.3, gy(x, z, 400) + 1.6, null); return p; }
// Strecke abfahren; o.speed(v,a) liefert Tempo je Bild
export function runner(G, v, pts, o = {}) { const a = { path: { pts }, v: o.v || 18, r: o.r || 8, stop: o.stop, onEnd: o.onEnd, grip: o.grip || 6, avoid: o.avoid ?? true, careful: o.careful }; v.wake(); v.ai = { t: 'lauf', a, f: (w, b, dt) => { if (o.speed) a.v = o.speed(v, a); if (!a.done) G.veh.follow(v, a, dt); else if (o.after) o.after(dt); else { v.c.gas = 0; v.c.brk = 1; v.c.hand = Math.abs(v.speed) < 1 ? 1 : 0; } if (o.shoot && !a.done) o.shoot(dt); } }; return a; }
export const roadPath = (x0, z0, x1, z1, yaw = null) => route(x0, z0, x1, z1, yaw, 1)?.pts || [[x0, 0, z0, 0], [x1, 0, z1, 1]];
// Strecke durch mehrere Punkte, geschlossen oder offen
export function multiPath(P, loop) { const o = []; let yaw = null; const L = loop ? [...P, P[0]] : P; for (let i = 0; i < L.length - 1; i++) { const r = roadPath(L[i][0], L[i][1], L[i + 1][0], L[i + 1][1], yaw); for (const p of r) if (!o.length || hyp(p[0] - o[o.length - 1][0], p[2] - o[o.length - 1][2]) > 1) o.push([p[0], p[1], p[2], 0, p[4], p[5]]); const a = r[r.length - 2], b = r[r.length - 1]; if (a) yaw = Math.atan2(b[0] - a[0], b[2] - a[2]); } let s = 0; for (let i = 1; i < o.length; i++) { s += hyp(o[i][0] - o[i - 1][0], o[i][2] - o[i - 1][2]); o[i][3] = s; } return o; }
// jagt ein Ziel, rammt, schießt aus dem Fenster und setzt Leute ab
export function hunter(G, v, o = {}) {
  const u = { v, lat: pick([-1, 1]), n: o.n || 0, rt: 0, w: 0, out: false, men: [], shooter: { a: null, team: 'sirokko', x: 0, z: 0 } }, top = o.v || 33; v.keep = 1; v.wake(); v.c.on = 1;
  v.ai = { t: 'jagd', u, f: (a, b, dt) => { const p = o.T?.() || G.player, c = v.c, T = p.veh, d = hyp(p.x - v.x, p.z - v.z), ts = T ? Math.abs(T.speed) : 0; v.target = T || null; const stop = () => { c.gas = 0; c.brk = 1; c.steer *= 0.9; c.hand = Math.abs(v.speed) < 3 ? 1 : 0; if (Math.abs(v.speed) < 1.3) unload(G, u, o); }; if (p.dead || G.cut) { c.gas = 0; c.brk = 0.6; return; } const los = d < 75 && G.combat.los(v.x, v.y + 0.6, v.z, p.x, p.y + 1, p.z, v);
    if (!T && d < 22 && (los || d < 12)) { stop(); return; } if (T && ts < 1.6 && d < 14 && los) { u.w += dt; if (u.w > 1.1) { stop(); return; } } else u.w = 0;
    if (T && los && d < 55) { const k = clamp(d / Math.max(12, v.speed + 4), 0, 1.3), f = T.rb.f, r = u.n % 2; let x = p.x + T.rb.v[0] * k, z = p.z + T.rb.v[2] * k; if (r) { x -= f[0] * 1.4 - f[2] * u.lat * 1.6; z -= f[2] * 1.4 + f[0] * u.lat * 1.6; } else { x += f[0] * 2 + f[2] * u.lat * 2.3; z += f[2] * 2 - f[0] * u.lat * 2.3; } G.veh.steerTo(v, x, z, clamp(ts + (d - 5) * 0.7 + 2, 6, top), dt); if (d < 32 && o.shoot !== false) G.police.carShot(u, v, p, d, dt); return; }
    if (!u.path || (u.rt -= dt) < 0 || u.path.done) { u.rt = rnd(1.8, 3.2); const R = route(v.x, v.z, p.x, p.z, v.yaw, 1); u.path = R ? { path: R, v: top, r: 8, grip: 6.8, avoid: true } : null; } if (u.path) G.veh.follow(v, u.path, dt); else G.veh.steerTo(v, p.x, p.z, Math.min(top, 14), dt); } }; return u; }
export function unload(G, u, o = {}) { const v = u.v; if (u.out || !v.driver?.npc || v.dead) return; u.out = true; const n = o.men ?? 2, team = []; for (let i = 0; i < n; i++) { const s = i % 2 ? -1 : 1; v.local(s * (v.rb.h[0] + 0.55), v.s.y, 0.1 - Math.floor(i / 2) * 0.9, V); const p = { x: V.x, z: V.z }; pushOut(p, 0.28, v.y - 0.2, v.y + 1, null); const q = G.peds.add(i ? gangLook(v.driver.seed + i * 7) : v.driver.look, p.x, p.z, v.yaw + s * PI / 2, { y: gy(p.x, p.z, v.y + 1), team: 'sirokko', hp: 105, wid: pick(o.wids || ['korv', 'wespe', 'korv']), paint: 'basalt', keep: true, acc: 1.1, money: rnd(30, 120) }); guard(q, { group: team, T: o.T, onDead: o.onDead }); q.car = v; u.men.push(q); } v.driver = null; G.peds.freeSeat(v); v.ai = null; v.c.gas = 0; v.c.hand = 1; for (const q of team) wakeUp(q); G.audio?.at('tuer', v.x, v.y, v.z); o.onOut?.(u.men); }
// Person sitzt als Mitfahrer im Wagen
export function ride(q, v, i = 1) { q.ride = v; q.a.seat = { v, i }; q.a.act = null; q.a.gun?.show(false); q.brain = () => { const a = q.a; a.x = v.x; a.z = v.z; a.y = v.y - 0.6; a.yaw = v.yaw; a.v = 0; }; }
export function getOut(q, brain) { const v = q.ride; if (!v) { q.brain = brain || q.brain; return; } q.ride = null; const i = q.a.seat?.i || 1; q.a.seat = null; v.local((i % 2 ? -1 : 1) * (v.rb.h[0] + 0.6), v.s.y, i > 1 ? -0.8 : 0.1, V); const p = { x: V.x, z: V.z }; pushOut(p, 0.28, v.y - 0.2, v.y + 1, null); q.a.x = p.x; q.a.z = p.z; q.a.y = gy(p.x, p.z, v.y + 1); q.a.yaw = v.yaw; q.a.gun?.show(true); q.brain = brain || null; q.G.audio?.at('tuer', v.x, v.y, v.z); }
