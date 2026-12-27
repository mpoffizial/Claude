// Zielführung und Kartenpunkte: Wegpunkt, Auftragsziel, Route auf der Straße, Punkte auf der Minikarte
import { route } from './roadnet.js';
import { gy } from './actor.js';
import { hyp } from '../core/math.js';
export class Nav {
  constructor(G) { G.nav = this; this.G = G; this.way = null; this.tg = null; this.rt = 0; this.bt = 0; this.path = null; this.to = null; }
  setWay(x, z) { this.way = x == null ? null : { x, z, y: gy(x, z, 400) }; this.rt = 0; this.path = null; this.G.audio?.ui('punkt'); }
  target(x, z, y) { this.tg = x == null ? null : { x, z, y: y ?? gy(x, z, 400) }; this.rt = 0; }
  get goal() { return this.way || this.tg; }
  off(P) { let b = 1e9; for (const p of this.path) { const d = hyp(p[0] - P.x, p[2] - P.z); if (d < b) b = d; } return b; }
  update(dt) {
    const G = this.G, P = G.player, ui = G.ui; if (this.way && hyp(P.x - this.way.x, P.z - this.way.z) < (P.veh ? 20 : 9)) { this.way = null; this.path = null; ui.toast('Ziel erreicht'); } const g = this.goal;
    if ((this.rt -= dt) < 0) { this.rt = 1.3; const v = P.veh, air = v && (v.s.boat || v.s.heli); if (!g || air || hyp(P.x - g.x, P.z - g.z) < 40) this.path = null; else if (!this.path || !this.to || hyp(this.to.x - g.x, this.to.z - g.z) > 12 || this.off(P) > 24) { this.path = route(P.x, P.z, g.x, g.z, v && Math.abs(v.speed) > 3 ? v.yaw : null, 1)?.pts || null; this.to = { x: g.x, z: g.z }; } } ui.route = this.path;
    if ((this.bt -= dt) < 0) { this.bt = 0.18; ui.blips = this.blips(false); }
    const L = []; if (G.missions?.act) for (const t of G.missions.act.tg) L.push(t); if (G.acts?.tg) L.push(...G.acts.tg); if (this.way) L.push({ ...this.way, up: 3, txt: '' }); ui.marks3(L); }
  // alle Punkte; full: große Karte mit allen Orten
  blips(full) {
    const G = this.G, P = G.player, o = [], act = G.missions?.act; if (!act || act.def.shops || full) o.push(...G.places.blips(full)); G.missions?.blips(o, full); G.acts?.blips(o, full); if (this.way) o.push({ x: this.way.x, z: this.way.z, kind: 'ziel', col: '#f2e205', edge: 1, g: 'way', n: 'Wegpunkt' });
    const pol = G.police; if (pol?.level || full) for (const u of pol?.units || []) { if (u.done) continue; const v = u.v; if (v && !v.dead && v.driver) o.push({ x: v.x, z: v.z, kind: 'punkt', col: '#7fc7ff', r: 9 }); for (const q of u.off || []) if (!q.dead && !q.gone) o.push({ x: q.x, z: q.z, kind: 'punkt', col: '#7fc7ff', r: 6 }); } if (pol?.heliV && !pol.heliV.dead && pol.level) o.push({ x: pol.heliV.x, z: pol.heliV.z, kind: 'icon', icon: 'heli', col: '#7fc7ff', r: 8 });
    for (const q of G.peds.list) if (q.team === 'sirokko' && !q.dead && !q.a.seat && (q.alarm || q.mark || hyp(q.x - P.x, q.z - P.z) < 45)) o.push({ x: q.x, z: q.z, kind: 'punkt', col: '#ff5a26', r: q.alarm ? 8 : 6.5 }); else if (q.team === 'freund' && !q.dead && !q.a.seat) o.push({ x: q.x, z: q.z, kind: 'punkt', col: '#49c5bb', r: 8 }); for (const v of G.veh.list) { if (v.ai?.t === 'jagd' && !v.dead && v.driver) o.push({ x: v.x, z: v.z, kind: 'punkt', col: '#ff5a26', r: 9, edge: 1 }); else if (v.owned && v !== P.veh && !v.dead) o.push({ x: v.x, z: v.z, kind: 'icon', icon: 'auto', col: '#49c5bb', edge: full ? 0 : 1, r: 7.5, n: 'Dein Wagen', g: 'auto' }); }
    return o; }
}
