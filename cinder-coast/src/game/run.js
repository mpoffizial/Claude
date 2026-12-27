// Werkzeugkasten für Aufträge: Ziele, Dialoge, Szenen, Gegner, Fristen. Ein Auftrag besteht aus Abschnitten (Generatoren).
import { CAST, castLook, gangLook, randomLook } from './looks.js';
import { guard, wakeUp } from './police.js';
import { freeSpot, roadSpot, ride, getOut } from './gang.js';
import { fight } from './peds.js';
import { gy } from './actor.js';
import { WEAPONS } from './arms.js';
import { clamp, damp, lerp, sstep, hyp, rnd, pick, PI } from '../core/math.js';
export const ROSA = { f: 1, o: 'o.blazer', k: 'k.w2', h: ['h.dutt', 'h.brille'], sc: 0.94, pal: { skin: 0xb9805e, hair: 0xb8b4ac, top: 0x7a2c3a, top2: 0xe5dfd0, pants: 0x2b2a2c, shoe: 0x1b1412, iris: 0x2c1a0e, accent: 0xe8a0a8 } };
export const RUHN = { o: 'o.anzug', k: 'k.m1', h: ['h.scheitel'], sc: 1.02, pal: { skin: 0xdcab88, hair: 0x8b8882, top: 0xd9d2c4, top2: 0x9c3b22, pants: 0xd9d2c4, shoe: 0x4a2f20, iris: 0x5b7f95, accent: 0xb8481e } };
export const ILVY = { f: 1, o: 'o.blazer', k: 'k.w3', h: ['h.bob', 'h.brille'], sc: 0.97, pal: { skin: 0xe6bb9c, hair: 0x1d130c, top: 0x2b3440, top2: 0xf0ede4, pants: 0x3a4a5a, shoe: 0x1b1412, iris: 0x4f6b4a, accent: 0x49c5bb } };
export const LEAL = { f: 1, o: 'o.polizistin', k: 'k.w1', h: ['h.zopf'], sc: 1, pal: { skin: 0x9a6444, hair: 0x1d130c, top: 0xdfe4e2, top2: 0x0c5a66, pants: 0x14323a, shoe: 0x111111, iris: 0x2c1a0e, accent: 0x0c5a66 } };
export const ZE = { o: 'o.arbeiter', k: 'k.m3', h: ['h.kappe', 'h.bart'], sc: 0.98, pal: { skin: 0xcf9670, hair: 0x2f1c10, top: 0xc4500f, top2: 0x26303f, pants: 0x26303f, shoe: 0x4a2f20, iris: 0x4a3420, accent: 0xf2e205 } };
const SWAP = { nika: 'milo', milo: 'nika', tarek: 'juna', juna: 'tarek' };
export class Run {
  constructor(G, def, i, resumed) { this.G = G; this.def = def; this.i = i; this.resumed = resumed; this.peds = []; this.cars = []; this.marks = []; this.items = []; this.fails = []; this.lines = []; this.tg = []; this.npcs = {}; this.data = {}; this.t = 0; this.tx = null; this.cond = null; this.txt = ''; this.sub = ''; }
  get P() { return this.G.player; }
  get me() { return CAST[this.G.who].n.split(' ')[0]; }
  // Teammitglied, das gerade nicht gespielt wird
  mate(id) { return id === this.G.who ? SWAP[id] : id; }
  name(id) { return CAST[id].n.split(' ')[0]; }
  begin() { const f = this.def.stages[this.i]; if (!f) { this.G.missions.complete(this); return; } this.fails = []; this.clearMarks(); this.tx = null; this.txt = this.sub = ''; this.gen = f(this, this.data); this.cond = null; const re = this.resumed; this.fromCheck = re; this.step(); this.resumed = false; }
  step(v) { if (this.over) return; const r = this.gen.next(v); if (this.over) return; if (r.done) { this.i++; this.G.missions.stage(this); this.begin(); return; } const c = r.value; if (typeof c === 'number') { let t = c; this.cond = dt => (t -= dt) <= 0; } else if (c?.then) { let ok = false; c.then(() => { ok = true; }); this.cond = () => ok; } else this.cond = c || (() => true); }
  update(dt) { const G = this.G; this.t += dt; for (const m of this.marks) if (m.follow) G.marks.place(m, m.follow.x, m.follow.s ? m.follow.y - m.follow.s.y : m.follow.y, m.follow.z); this.speak(dt); if (this.G.player.dead) return; for (const f of this.fails) if (f.f(dt)) { G.missions.failed(f.why); return; } if (this.cond) { const r = this.cond(dt); if (r && !this.over) { this.cond = null; this.step(r === true ? undefined : r); } } if (this.over) return; if (this.tx) { this.tx.t -= dt; if (this.tx.t <= 0) { const w = this.tx.why; this.tx = null; if (w) { G.missions.failed(w); return; } } } G.ui.objective(G.cut ? '' : this.def.n, G.cut ? '' : this.txt, this.sub); if (!G.places.robT) G.ui.timer(this.tx && !G.cut ? this.tx.t : null, this.tx?.label, this.bar && !G.cut ? this.bar.k : null); if (this.bar && !this.tx && !G.cut) G.ui.timer('', this.bar.label, this.bar.k); }
  // ---- Text ----
  obj(t, s = '') { this.txt = t; this.sub = s; if (t) this.G.audio?.ui('ziel'); }
  chat(...L) { this.lines.push(...L); }
  said() { return () => !this.lines.length && !(this.lT > 0); }
  speak(dt) { if (this.lT > 0) { this.lT -= dt; if (this.lT > 0) return; const q = this.talker; if (q && q.a.act === 'reden') q.a.act = null; } if (!this.lines.length) return; const [w, t, s] = this.lines.shift(); if (!t) { this.lT = w; return; } this.lT = s || 1.5 + t.length * 0.056; this.G.ui.say(w, t, this.lT); const q = this.npcs[w]; this.talker = q; if (q && !q.dead && !q.ride && !q.alarm) q.a.act = 'reden'; this.G.audio?.talk?.(w, t, this.lT, q); }
  hush() { this.lines.length = 0; this.lT = 0; this.G.ui.say('', ''); }
  // ---- Orte ----
  mark(x, z, o = {}) { const m = this.G.marks.add({ x, z, y: o.y ?? gy(x, z, 400), r: 2.2, ...o }); this.marks.push(m); return m; }
  clearMarks() { for (const m of this.marks) m.remove(); this.marks = []; this.tg = []; this.G.nav.target(null); }
  aim(x, z, y, txt = '') { const t = { x, z, y: y ?? gy(x, z, 400), txt }; this.tg = [t]; this.G.nav.target(x, z, t.y); return t; }
  *go(x, z, o = {}) {
    const G = this.G, P = this.P; if (o.text) this.obj(o.text, o.sub); const r = o.r || (P.veh ? 5 : 2), m = this.mark(x, z, { r, h: o.h || 2.2, y: o.y }); let car = false; const show = () => { this.aim(x, z, o.y); m.hide = false; }; show(); const c0 = o.car;
    yield dt => { void dt; if (c0) { const miss = P.veh !== c0; if (miss !== car) { car = miss; if (miss) { this.keepT = this.txt; this.txt = o.back || 'Steig wieder ein'; m.hide = true; } else { this.txt = this.keepT || this.txt; show(); } } if (miss) { const t = this.aimAt(c0); void t; return false; } } if (o.foot && P.veh) { this.sub = 'Steig aus'; return false; } else if (o.foot) this.sub = ''; const d = hyp(P.x - x, P.z - z); return d < r + (P.veh ? 2.2 : 0.4) && Math.abs(P.y - m.y) < 7 && (!o.stop || !P.veh || Math.abs(P.veh.speed) < 1.2); };
    m.remove(); this.tg = []; G.nav.target(null); }
  aimAt(q, up = 1.6) { if (!this.tg.length || this.tg[0].q !== q) { this.tg = [{ q, get x() { return q.x; }, get y() { return q.y; }, get z() { return q.z; }, up, txt: '', min: 4 }]; } if ((this.navT = (this.navT || 0) - 1) < 0) { this.navT = 40; this.G.nav.target(q.x, q.z, q.y); } }
  *enter(v, text) { const P = this.P; if (text) this.obj(text); yield () => { this.aimAt(v); if (P.veh === v) return true; return false; }; this.tg = []; this.G.nav.target(null); }
  // ---- Leute und Wagen ----
  npc(name, look, x, z, yaw = 0, o = {}) { const G = this.G, p = o.exact ? { x, z } : freeSpot(x, z), q = G.peds.add(look, p.x, p.z, yaw, { keep: true, team: 'freund', hp: 220, name, ...o }); q.keep = 'fest'; q.brain = (w, dt) => { q.stop(dt); const P = G.player, d = hyp(P.x - q.x, P.z - q.z); if (o.look !== false && d < 9) { q.lookAt(P.x, P.y + 1.55, P.z, dt); if (d < 5) q.faceTo(P.x, P.z, dt, 2.4); } }; if (name) this.npcs[name] = q; this.peds.push(q); return q; }
  person(id, x, z, yaw, o) { const c = this.mate(id); return this.npc(this.name(c), this.G.prog.look?.[c] || castLook(c), x, z, yaw, o); }
  car(id, x, z, yaw, o = {}) { const G = this.G; for (const v of [...G.veh.list]) if (v !== this.P.veh && !v.role?.startsWith?.('mission') && hyp(v.x - x, v.z - z) < 5.5 && !v.home) G.veh.remove(v); const v = G.veh.spawn(id, x, o.y ?? gy(x, z, 400), z, yaw, { dirt: 0.08, ...o }); v.role = o.role ?? (id === 'taxi' ? 'taxi' : ''); v.mission = 1; v.keep = 1; v.owned = false; v.c.hand = 1; this.cars.push(v); return v; }
  roadCar(id, x, z, yaw = null, o = {}) { const s = roadSpot(x, z, yaw); return this.car(id, s.x, s.z, s.yaw, { y: s.y, ...o }); }
  guard(x, z, o = {}) { const G = this.G, p = freeSpot(x, z), q = G.peds.add(o.look || gangLook(Math.floor(rnd(0, 1e6))), p.x, p.z, o.yaw ?? rnd(0, 6), { team: 'sirokko', hp: o.hp || 100, wid: o.wid || 'korv', paint: 'basalt', keep: true, acc: o.acc ?? 1.05, money: Math.floor(rnd(30, 160)), y: o.y }); if (o.armor) q.armor = o.armor; guard(q, { group: o.group, view: o.view, pts: o.pts, yaw: o.yaw, hold: o.hold, cover: o.cover, pref: o.pref, T: o.T, onDead: o.onDead }); this.peds.push(q); if (o.awake) wakeUp(q); return q; }
  // Verbündeter, der mitkämpft
  ally(q, wid = 'falke') { const G = this.G, a = q.a; q.keep = true; a.equip(wid, 'oliv'); q.mag = WEAPONS[wid].mag; q.hp = q.hp0 = 420; q.team = 'freund'; q.brain = (w, dt) => { let b = null, bd = 62; for (const e of G.peds.list) if (e.team === 'sirokko' && !e.dead && e.alarm) { const d = hyp(e.x - a.x, e.z - a.z); if (d < bd) { bd = d; b = e; } } if (b) { fight(q, dt, { x: b.x, y: b.y, z: b.z, crouch: b.a.crouch, vx: 0, vz: 0, dead: b.dead }, { pref: 16 }); return; } a.aim = 0; a.crouch = damp(a.crouch, 0, 6, dt); const P = G.player, d = hyp(P.x - a.x, P.z - a.z); if (d > 6) q.go(P.x, P.z, d > 14 ? 5.4 : 3, dt); else q.stop(dt); }; return q; }
  ride(q, v, i) { ride(q, v, i); } out(q, b) { getOut(q, b); }
  wake(L) { for (const q of L) wakeUp(q); }
  *kill(L, text, sub) { this.obj(text); const G = this.G; yield () => { const n = L.filter(q => !q.dead && !q.gone).length; for (const q of L) q.mark = 1; this.sub = sub ? sub(n) : n > 1 ? `Noch ${n}` : 'Noch einer'; const o = []; for (const q of L) if (!q.dead && !q.gone) o.push({ x: q.x, y: q.y, z: q.z, up: 2.2, txt: '', min: 14 }); this.tg = o.slice(0, 6); if (o[0]) { if ((this.navT = (this.navT || 0) - 1) < 0) { this.navT = 60; G.nav.target(o[0].x, o[0].z, o[0].y); } } return n === 0; }; this.sub = ''; this.tg = []; G.nav.target(null); }
  *lose(text = 'Häng die Inselpolizei ab') { this.obj(text, 'Raus aus ihrer Sicht, dann ruhig bleiben'); this.tg = []; this.G.nav.target(null); yield () => !this.G.police.level; this.sub = ''; }
  *pickup(L, text, k = 'paket') { this.obj(text); const G = this.G, it = L.map(([x, z, y]) => { const q = G.items.drop(k, x, y ?? gy(x, z, 400), z, { keep: 1, fix: y !== undefined, on: () => { G.audio?.ui('fund'); } }); this.items.push(q); return q; }); yield () => { const o = it.filter(q => !q.gone); this.tg = o.slice(0, 5).map(q => ({ x: q.x, y: q.y, z: q.z, up: 0.9, txt: '', min: 3 })); if (o[0] && (this.navT = (this.navT || 0) - 1) < 0) { this.navT = 60; G.nav.target(o[0].x, o[0].z, o[0].y); } if (it.length > 1) this.sub = `${it.length - o.length} von ${it.length}`; return !o.length; }; this.sub = ''; this.tg = []; G.nav.target(null); }
  time(s, label, why) { this.tx = s == null ? null : { t: s, label, why }; }
  failIf(why, f) { this.fails.push({ why, f }); }
  safe(v, why = 'Der Wagen ist hin') { this.failIf(why, () => v.dead || (v.s.car && v.hp <= 0)); }
  alive(q, why) { this.failIf(why, () => q.dead); }
  // nach dem Tod an der letzten Marke weitermachen
  tp(x, z, yaw, car) { const G = this.G; G.begin(x, z, yaw); if (car) { const v = this.roadCar(car, x, z, null, { col: 0x2f4f52 }); v.mission = 0; v.keep = 1; return v; } return null; }
  // ---- Szenen ----
  *scene(S, o = {}) {
    const G = this.G, P = this.P, cam = G.cam; if (P.veh && o.stop !== false) { P.veh.c.brk = 1; } G.cut = 'szene'; G.noDamage = true; P.aim = false; P.hidden = false; const ends = G.ui.hidden; void ends; let i = 0, t = 0, sh = null, last = -1, idle = 0; const V = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
    const start = k => { sh = typeof S[k] === 'function' ? S[k]() : S[k]; t = 0; sh.f?.(); this.hush(); if (sh.say) this.chat(sh.say); sh.t ??= sh.say ? (sh.say[2] || 1.7 + sh.say[1].length * 0.058) : 3; if (sh.p) G.eng.cutBlur?.(); };
    start(0); G.camOverride = dt => { t += dt; const k = clamp(t / sh.t), e = sh.ease === 0 ? k : sstep(0, 1, k); if (sh.p) { this.sc = sh; } const c = sh.p ? sh : this.sc; if (c) { const kk = sh.p ? e : 1 + 0 * e, p = c.p2 ? V(c.p, c.p2, kk) : c.p, l = c.l2 ? V(c.l, c.l2, kk) : c.l; const f = lerp(c.fov || 42, c.fov2 || c.fov || 42, kk), w = c.still ? 0 : 0.012, T = G.clock; cam.position.set(p[0] + Math.sin(T * 0.7) * w, Math.max(p[1] + Math.sin(T * 0.9 + 1) * w, gy(p[0], p[2], p[1] + 0.4) + 0.12), p[2]); cam.lookAt(l[0], l[1], l[2]); if (cam.fov !== f) { cam.fov = f; cam.updateProjectionMatrix(); } cam.updateMatrixWorld(); const g = G.eng.grade; G.dofLock = true; g.dof = c.dof ?? (hyp(p[0] - l[0], p[2] - l[2]) < 6 ? 0.5 : 0); g.focus = Math.max(0.6, Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) * (c.foc || 1)); } };
    yield dt => { idle += dt; G.ui.prompt('jump', 'Weiter'); if (i !== last) last = i; if (G.input.hit('jump') || G.input.hit('fire') || t >= sh.t) { i++; if (i >= S.length) return true; start(i); } return false; };
    this.hush(); G.camOverride = null; G.cut = null; G.noDamage = false; G.dofLock = false; G.eng.grade.dof = 0; P.snap = true; if (!P.veh) { P.cy = P.yaw; P.cp = -0.06; } }
  // Kamerafahrten rund um Personen: Winkel relativ zur Blickrichtung
  shot(q, a, d, h, o = {}) { const y = (q.a ? q.a.yaw : q.yaw || 0) + a, ty = q.y + (o.ty ?? 1.5) - (q.s ? q.s.y : 0), by = q.y - (q.s ? q.s.y : 0); return { p: [q.x + Math.sin(y) * d, by + h, q.z + Math.cos(y) * d], l: [q.x + (o.lx || 0), ty, q.z + (o.lz || 0)], fov: o.fov || 34, ...o }; }
  // Gespräch: Schuss und Gegenschuss zwischen zwei Leuten
  duo(a, b, L) { const G = this.G, P = this.P, me = this.me, out = []; L.forEach(([w, t, s], n) => { out.push(() => { const S = w === me ? P : this.npcs[w] || a, O = S === P ? (b === P || !b ? a : b) : (S === a ? b || P : a), dx = S.x - O.x, dz = S.z - O.z, l = hyp(dx, dz) || 1, ux = dx / l, uz = dz / l, sd = (n % 2 ? 1 : -1) * 0.34, wide = n % 5 === 4 || n === 0; void G; const y = S.y; const p = wide ? [(S.x + O.x) / 2 + uz * (l * 0.9 + 2.1), y + 1.5, (S.z + O.z) / 2 - ux * (l * 0.9 + 2.1)] : [O.x - ux * 0.55 + uz * sd * 1.25, O.y + 1.68, O.z - uz * 0.55 - ux * sd * 1.25]; const lk = wide ? [(S.x + O.x) / 2, y + 1.3, (S.z + O.z) / 2] : [S.x, y + 1.5, S.z]; return { p, l: lk, p2: [p[0] + ux * 0.12, p[1], p[2] + uz * 0.12], l2: lk, fov: wide ? 40 : 30, say: [w, t, s], ease: 0 }; }); }); return out; }
  // Spieler ansprechen lassen: stellt ihn passend hin
  stand(q, d = 1.7) { const P = this.P; if (P.veh) return; const s = Math.sin(q.a.yaw), c = Math.cos(q.a.yaw), p = freeSpot(q.x + s * d, q.z + c * d); P.teleport(p.x, p.z, q.a.yaw + PI, gy(p.x, p.z, q.y + 1)); }
  // ---- Aufräumen ----
  dispose(ok) { const G = this.G; this.over = true; this.hush(); this.clearMarks(); if (G.cut) { G.cut = null; G.camOverride = null; G.dofLock = false; G.eng.grade.dof = 0; } G.noDamage = false; G.noCrime = false; G.frozen = false; G.police.mult = 1; G.police.off = false; G.trafficK = G.pedK = 1; for (const q of this.items) if (!q.gone) G.items.remove(q); for (const q of this.peds) { if (q.gone) continue; q.mark = 0; if (ok && !q.dead) { q.keep = false; q.leaveT = 1; if (q.ride) getOut(q); q.brain = (w, dt) => { q.stop(dt); if (hyp(q.x - this.P.x, q.z - this.P.z) > 45 && !G.sees(q.x, q.y + 1, q.z)) G.peds.remove(q); }; } else if (!q.dead || !ok) G.peds.remove(q); else q.keep = false; } for (const v of this.cars) { v.mission = 0; if (v.gone) continue; if (ok || v === this.P.veh) v.keep = 0; else G.veh.remove(v); } G.ui.objective('', ''); G.ui.timer(null); this.bar = null; for (const v of [...G.veh.list]) if (v.ai?.t === 'jagd') { v.ai = null; v.keep = 0; if (!ok) G.veh.remove(v); } }
}
void pick; void randomLook; void PI;
