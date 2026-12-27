// Wesen: jede Person hat Temperament, eigenen Gang, Gewohnheiten, Rolle im Tag, Blickverhalten und eigene Reaktionen.
// Alles leitet sich aus dem festen Startwert der Person ab, der Ablauf selbst ist zufällig.
import { STIL0 } from './human.js';
import { DAUER, zweiHaendig } from './gesten.js';
import { LINES } from './lines.js';
import { rng, clamp, damp, wrap, hyp, rnd, pick } from '../core/math.js';
// mut, en(ergie), neu(gier), red(selig), nv (Nerven), hoe(flich); mi Grundmiene, v Tempo, g Gang, h Haltungen, k kurze Gesten, b Beine im Sitzen
export const TEMP = {
  ruhig: { mut: 0.5, en: 0.35, neu: 0.4, red: 0.4, nv: 0.15, hoe: 0.7, mi: 'ruhig', v: 0.97, w: 1.2, g: { aw: 0.9, s: 0.98 }, h: ['ruecken', 'taschen', 'gefaltet', 'tasche1', 0, 0], k: ['uhr', 'strecken', 'sonne', 'nacken', 'jacke'], b: [1, 2, 0] },
  nervoes: { mut: 0.15, en: 0.8, neu: 0.5, red: 0.35, nv: 0.95, hoe: 0.6, mi: 'ernst', v: 1.06, w: 0.8, g: { s: 0.88, aw: 0.75, el: 0.12, ru: 0.05, ko: 0.05, b: 0.9 }, h: ['verschraenkt', 'gefaltet', 'tasche1', 0], k: ['uhr', 'kragen', 'nacken', 'haare', 'nase', 'kratzen', 'jacke', 'brille', 'uhr'], b: [5, 0, 0] },
  forsch: { mut: 0.8, en: 0.75, neu: 0.35, red: 0.45, nv: 0.3, hoe: 0.35, mi: 'ernst', v: 1.16, w: 0.9, g: { s: 1.07, aw: 1.2, sc: 1.15, le: 0.045 }, h: ['huefte', 'verschraenkt', 'tasche1', 0], k: ['uhr', 'jacke', 'nacken', 'uhr'], b: [3, 6, 2] },
  neugierig: { mut: 0.6, en: 0.6, neu: 1, red: 0.75, nv: 0.35, hoe: 0.65, mi: 'freundlich', v: 0.95, w: 0.9, g: { aw: 1.05, ko: -0.03, hu: 1.05 }, h: ['huefte1', 'tasche1', 'ruecken', 0], k: ['sonne', 'kinn', 'zeigen', 'brille', 'haare'], b: [0, 1, 5] },
  freundlich: { mut: 0.55, en: 0.55, neu: 0.6, red: 0.95, nv: 0.2, hoe: 1, mi: 'freundlich', v: 1, w: 1.3, g: { wi: 1.15, aw: 1.08 }, h: ['taschen', 'gefaltet', 'tasche1', 0, 0], k: ['haare', 'sonne', 'strecken', 'jacke'], b: [1, 2, 0] },
  griesgram: { mut: 0.7, en: 0.35, neu: 0.2, red: 0.3, nv: 0.4, hoe: 0.05, mi: 'ernst', v: 0.98, w: 0.6, g: { ru: 0.09, ko: 0.1, aw: 0.6, b: 1.12, le: 0.03 }, h: ['verschraenkt', 'taschen', 'ruecken', 'huefte'], k: ['nase', 'kratzen', 'nacken', 'uhr', 'abwinken'], b: [6, 0, 2] },
  vertraeumt: { mut: 0.3, en: 0.3, neu: 0.5, red: 0.35, nv: 0.3, hoe: 0.6, mi: 'ruhig', v: 0.88, w: 0.7, g: { s: 0.94, aw: 0.75, ko: -0.05, wi: 1.1, fu: 0.05 }, h: ['ruecken', 'tasche1', 'gefaltet', 0, 0], k: ['haare', 'sonne', 'kinn', 'gaehnen'], b: [1, 4, 5] },
  lebhaft: { mut: 0.6, en: 1, neu: 0.75, red: 1, nv: 0.4, hoe: 0.6, mi: 'froh', v: 1.07, w: 1, g: { s: 1.03, wi: 1.35, aw: 1.3, hu: 1.2, sc: 1.18 }, h: ['huefte', 'huefte1', 0, 'tasche1'], k: ['strecken', 'haare', 'jacke', 'sonne'], b: [2, 3, 0] },
  cool: { mut: 0.75, en: 0.4, neu: 0.3, red: 0.5, nv: 0.1, hoe: 0.35, mi: 'spoettisch', v: 0.93, w: 0.9, g: { sc: 1.28, b: 1.18, fu: 0.09, aw: 1.08, r: 0.78, ru: -0.02, ko: -0.035, nei: 0.01 }, h: ['taschen', 'tasche1', 'verschraenkt', 'taschen'], k: ['kragen', 'nacken', 'haare', 'brille'], b: [3, 4, 6] },
  muede: { mut: 0.35, en: 0.15, neu: 0.2, red: 0.25, nv: 0.2, hoe: 0.5, mi: 'muede', v: 0.86, w: 0.6, g: { s: 0.89, aw: 0.62, ru: 0.09, ko: 0.1, wi: 0.75, le: 0.03 }, h: ['taschen', 'verschraenkt', 0, 'tasche1'], k: ['gaehnen', 'gaehnen', 'stirn', 'nacken', 'strecken'], b: [4, 0, 6] },
};
// Handlungen, bei denen der Kopf der Handlung folgt
const KOPF = new Set(['handy', 'tippen', 'foto', 'filmen', 'kamera', 'zeitung', 'buch', 'klemmbrett', 'fegen', 'uhr', 'gaehnen', 'nacken', 'strecken', 'naseputz', 'puls', 'dehnen', 'ducken', 'jacke', 's_schlaf', 'schluessel', 'muenze', 'knacken', 'boxen', 'brille', 'nase']);
const MISCH = new Set(['tasse', 'zuhoeren', 'klatschen', 'angeln', 'fegen', 'klemmbrett']); // Dauerhandlungen, die eine kurze Geste unterbrechen darf
const LANGHAAR = new Set(['h.lang', 'h.bob', 'h.locken', 'h.zopf']), STOFF = [0x7c8a5a, 0x2f5d62, 0x9c5a3a, 0xc9b38c, 0x3a4a5a, 0x7a2c3a, 0xb8953f, 0x5a6470, 0xd8d2c4, 0x33383d];
const OHNE = new Set(['o.kleid', 'o.lauf']), WICHTIG = { taschen: 1, tasche1: 1, bauchtasche: 1 };
export class Wesen {
  constructor(q, o = {}) {
    const a = q.a, L = q.look || a.look, r = rng(((L.seed || 1) * 13 + 7) % 1e9), alt = L.alter ?? 0.3; this.q = q; this.a = a; this.r = r; this.old = alt >= 0.72; a.wesen = this; const old = this.old;
    let art = o.art; if (!art) { const W = Object.entries(TEMP).map(([k, t]) => [k, t.w * (old ? { griesgram: 2.4, lebhaft: 0.3, cool: 0.2, ruhig: 1.6 }[k] ?? 1 : 1)]); let s = r() * W.reduce((n, w) => n + w[1], 0); for (const [k, w] of W) if ((s -= w) < 0) { art = k; break; } art ||= 'ruhig'; }
    const T = TEMP[art], z = k => clamp(k + r.r(-0.14, 0.14)); this.art = art; this.T = T; this.mut = z(T.mut); this.en = z(T.en) * (old ? 0.75 : 1); this.neu = z(T.neu); this.red = z(T.red); this.nv = z(T.nv); this.hoe = z(T.hoe);
    // Gang: Temperament, Alter, Statur und eine persönliche Abweichung
    const g = { ...STIL0, ...T.g }, m = L.masse ?? r.r(0.25, 0.75); g.s *= 1 + r.r(-0.035, 0.035); g.aw *= 1 + r.r(-0.2, 0.18); g.wi *= 1 + r.r(-0.2, 0.2); g.hu *= 1 + r.r(-0.15, 0.2); g.sc *= 1 + r.r(-0.15, 0.15); g.fu += r.r(-0.03, 0.09); g.ab += r.r(0, 0.035); g.ru += r.r(-0.02, 0.035); g.ko += r.r(-0.02, 0.03); g.nei += r.r(-0.008, 0.008); g[r() < 0.5 ? 'l' : 'r'] *= 1 - r.r(0, 0.22); if (m > 0.62) { const k = (m - 0.62) * 2.2; g.b *= 1 + 0.35 * k; g.ab += 0.09 * k; g.wi *= 1 - 0.25 * k; g.s *= 1 - 0.05 * k; } if (old) { const k = (alt - 0.6) / 0.4; g.ru += 0.1 * k + r.r(0, 0.07); g.ko -= 0.05 * k; g.s *= 1 - 0.14 * k; g.aw *= 0.72; g.wi *= 0.8; g.b *= 1.08; if (r() < 0.22) g.hi = r.r(0.2, 0.5) * (r() < 0.5 ? 1 : -1); } if (o.stil) Object.assign(g, o.stil);
    this.gang = g; const gs = a.gs; gs.stil = g; gs.hand = o.hand ?? (r() < 0.88 ? -1 : 1); gs.kraft = o.kraft ?? 0.5 + 0.85 * this.en; gs.atem = old ? 1.1 : 1; gs.breit = o.breit ?? (L.f ? r.r(-0.02, 0.02) : r.r(0, 0.05)) + (art === 'forsch' || art === 'cool' ? 0.02 : 0); this.tempo = r.r(1.16, 1.44) * T.v * (old ? r.r(0.64, 0.86) : 1); this.farbe = [r.pick(STOFF), r.pick(STOFF), r.pick(STOFF), r.pick(STOFF)]; this.schirmF = r.pick([0x1d1f22, 0x22304a, 0x7a1f2a, 0x2f4f45, 0xd8a91a, 0x35363a]); this.hatSchirm = r() < 0.5; this.miene(T.mi);
    const h = L.h || [], hoodie = L.o === 'o.hoodie', keine = OHNE.has(L.o); this.brille = h.includes('h.brille') || h.includes('h.sonnenbrille'); this.sonneB = h.includes('h.sonnenbrille'); this.lang = h.some(k => LANGHAAR.has(k)); this.jacke = ['o.anzug', 'o.blazer', 'o.jacke', 'o.lederjacke', 'o.sport'].includes(L.o); this.edel = L.o === 'o.anzug' || L.o === 'o.blazer'; this.H = (o.h || T.h).map(k => WICHTIG[k] ? keine || (L.f && L.o === 'o.blazer') ? pick(['gefaltet', 'verschraenkt', 0]) : hoodie && r() < 0.6 ? 'bauchtasche' : k : k); this.ohneTaschen = keine; this.rock = L.o === 'o.kleid' || (L.f && L.o === 'o.blazer');
    this.K = (o.k || T.k).filter(k => (k !== 'brille' || this.brille) && (k !== 'haare' || this.lang) && (k !== 'jacke' || this.jacke) && (k !== 'kragen' || this.edel || this.jacke) && (k !== 'sonne' || !this.sonneB)); if (this.lang && L.f) this.K.push('haare'); if (this.brille && r() < 0.5) this.K.push('brille'); if (r() < 0.1) this.K.push('naseputz'); if (!this.K.length) this.K.push('nacken');
    this.mein = null; this.dauer = null; this.fest = null; this.kurzA = null; this.kt = 0; this.kT = rnd(1, 9); this.hT = 0; this.lT = rnd(0, 4); this.bl = { t: rnd(0, 1.5), y: 0, p: 0.03 }; this.art2 = ''; this.rT = 0; this.rolle = null; this.ruf = 0; this.gesehen = 0; this.pause = rnd(18, 80); this.reiz = 0; this.redeN = 0; }
  miene(n) { const g = this.a.b.g; g.grund = n; if (!(g.gefT > 0)) g.gef = n; }
  get alt() { return this.old; }
  // Zeile passend zum Temperament
  zeile(kind) { const S = LINES[kind + '.' + this.art], L = LINES[kind]; return S && (!L || Math.random() < 0.72) ? pick(S) : L ? pick(L) : S ? pick(S) : ''; }
  // Hat jemand anderes (Auftrag, Polizei, Schreck) eine Handlung gesetzt?
  frei() { const a = this.a; return !a.act || a.act === this.mein; }
  haendeFrei(n = 1) { const T = this.a.gs.trag; let k = 2; for (const t of T) if (t.s) k--; return k >= n; }
  // kurze Geste, danach geht es weiter wie zuvor
  geste(id, t) { if (!id) return false; if (zweiHaendig(id) && !this.haendeFrei(2) || !this.haendeFrei(1) && id !== 'lachen') return false; this.kurzA = id; this.kt = t || DAUER(id) || 2; this.kT = rnd(5, 14); return true; }
  // längere Beschäftigung
  tu(act, t = 20) { this.dauer = act ? { act, t } : this.fest ? { act: this.fest, t: 1e9 } : null; this.kurzA = null; this.kt = 0; }
  halt(S) { this.a.gs.S = S || null; this.hT = rnd(10, 26); }
  lass() { if (this.a.act === this.mein) this.a.act = null; this.mein = null; this.kurzA = null; this.dauer = this.fest ? { act: this.fest, t: 1e9 } : null; this.kt = 0; }
  // jedes Bild: art = geh | steh | sitz | runde
  lauf(dt, art) {
    const q = this.q, a = this.a, gs = a.gs; if (!this.frei()) { this.mein = null; this.kurzA = null; return; } if (this.art2 !== art) { this.art2 = art; this.hT = 0; if (art === 'geh') this.a.gs.bein = 0; }
    const D = this.dauer; if (D && (D.t -= dt) < 0) { this.dauer = null; D.ende?.(); } if (this.kt > 0 && (this.kt -= dt) <= 0) this.kurzA = null;
    if (!this.kurzA && (!this.dauer || MISCH.has(this.dauer.act)) && (this.kT -= dt) < 0) { this.kT = rnd(7, 21) / (0.45 + this.en * 1.1) * (this.dauer && this.dauer.act !== 'tasse' ? 2 : 1); const k = pick(this.K); if (art === 'geh' && ['strecken', 'nacken', 'kinn', 'zeigen', 'abwinken', 'jacke'].includes(k)) void 0; else if (k === 'zeigen') { a.zeig = [rnd(-0.8, 0.8), rnd(-0.05, 0.2)]; this.geste('zeigen'); } else this.geste(k, k === 'kinn' ? rnd(3, 7) : k === 'sonne' ? rnd(2, 4) : 0); }
    if ((this.hT -= dt) < 0) this.haltung(art); if (art !== 'geh' && (this.lT -= dt) < 0) { this.lT = rnd(5, 17) / (0.6 + this.nv * 0.9); gs.lastZ = Math.random() < 0.18 ? 0 : (gs.lastZ > 0 ? -1 : 1) * rnd(0.5, 1); }
    const act = this.kurzA || this.dauer?.act || null; a.act = this.mein = act; if (act === 'anruf') this.telefon(dt); }
  // Am Telefon wird abwechselnd gesprochen und zugehört
  telefon(dt) { if ((this.rT -= dt) > 0) return; const g = this.a.b.g, q = this.q, G = q.G; if (this.spr) { this.spr = 0; this.rT = rnd(1.2, 4); if (Math.random() < 0.6) this.a.gs.nick = rnd(0.6, 1.2); } else { this.spr = 1; const d = rnd(1.6, 4.5); this.rT = d; g.sprich(d); if (q.dist < 6.5 && q.sagt && !G.cut && !(G.missions?.act?.lines?.length) && G.clock > (this.tZ || 0)) { this.tZ = G.clock + rnd(9, 20); q.sagt(pick(LINES.telefon), 'telefon'); } } }
  haltung(art) {
    const gs = this.a.gs; this.hT = rnd(9, 28) / (0.6 + 0.7 * this.nv); if (art === 'geh') { gs.S = null; gs.SG = this.rolle === 'jogger' ? null : this.old && Math.random() < 0.55 && this.haendeFrei(2) ? 'ruecken' : ['cool', 'griesgram', 'muede', 'ruhig'].includes(this.art) && !this.ohneTaschen && !this.rock && this.haendeFrei(2) && Math.random() < 0.3 ? 'taschen' : null; return; }
    if (art === 'sitz') { const bank = this.a.sit?.bank, S = this.haendeFrei(2) ? pick(bank ? ['s_knie', 's_schoss', 's_lehne', 's_vor', 'verschraenkt', 's_schoss'] : ['s_schoss', 's_knie', 'verschraenkt', 's_kinn', 's_lehne']) : null; gs.S = this.rock && (S === 's_vor' || S === 's_lehne') ? 's_schoss' : S; gs.bein = this.rock ? pick([7, 7, 1, 2]) : this.old && Math.random() < 0.6 ? 0 : pick(this.T.b); return; }
    const S = pick(this.H); gs.S = S && (zweiHaendig(S) ? this.haendeFrei(2) : this.haendeFrei(1)) ? S : null; }
  // ---- Blick ----
  schau(q, t = 2) { this.bl = { q, t }; } schauPunkt(x, y, z, t = 2) { this.bl = { x, Y: y, z, t }; }
  neuerBlick(art) {
    const q = this.q, a = this.a, P = q.G.player, B = this.bl, L = q.G.peds.list; B.q = null; B.x = undefined; const vor = (X, Z) => Math.abs(wrap(Math.atan2(X - a.x, Z - a.z) - a.yaw)) < 1.35; let k = Math.random();
    if (q.dist < 8 && P !== q && !P.veh && !P.dead && vor(P.x, P.z)) { const w = (this.gesehen ? 0.12 : 0.55) + 0.4 * this.neu - (this.art === 'vertraeumt' ? 0.3 : 0); if (k < w) { this.gesehen = 1; B.q = P; B.t = rnd(0.7, 2) * (0.5 + this.neu) * (this.nv > 0.7 ? 0.55 : 1); return; } }
    if (q.dist < 24 && k < 0.35 + 0.35 * this.neu) { let b = null; for (let i = 0; i < 5; i++) { const w = L[Math.floor(Math.random() * L.length)]; if (w && w !== q && !w.a.seat && hyp(w.x - a.x, w.z - a.z) < 11 && vor(w.x, w.z)) { b = w; break; } } if (b) { B.q = b; B.t = rnd(0.8, 2.8); return; } }
    const g = art === 'geh', s = this.art === 'nervoes' ? 0.95 : this.art === 'neugierig' ? 0.85 : 0.55; B.y = rnd(-s, s) * (g ? 0.75 : 1.2); B.p = (this.art === 'vertraeumt' ? -0.14 : this.art === 'muede' || this.art === 'griesgram' ? 0.12 : 0.03) + rnd(-0.06, 0.1); B.t = rnd(0.9, 4.2) / (0.6 + this.en * 0.8); }
  blick(dt, art) {
    const a = this.a, B = this.bl, g = a.b.g; if ((B.t -= dt) < 0) this.neuerBlick(art); let y = B.y || 0, p = B.p ?? 0.03, ziel = false; if (a.act && KOPF.has(a.act)) { y = p = 0; g.blick(0, -0.12); a.head = damp(a.head, 0, 4, dt); a.headP = damp(a.headP, 0, 4, dt); return; }
    if (B.q || B.x !== undefined) { const t = B.q, X = t ? t.x : B.x, Z = t ? t.z : B.z, Y = t ? t.y + (t.a?.sit || t.st === 'sitz' ? 1.18 : 1.6) : B.Y; if (t && (t.gone || t.dead)) B.t = 0; const d = Math.max(0.4, hyp(X - a.x, Z - a.z)), w = wrap(Math.atan2(X - a.x, Z - a.z) - a.yaw); if (Math.abs(w) < 1.75) { y = clamp(w, -1.1, 1.1); p = clamp(-Math.atan2(Y - a.y - (a.sit ? 1.2 : 1.6) * a.sc, d), -0.5, 0.5); ziel = true; if (a.lod === 0) g.blick(clamp(w - a.head, -0.6, 0.6), clamp(-(p - a.headP), -0.4, 0.35)); } else B.t = Math.min(B.t, 0.25); }
    if (!ziel) g.lx = null; const k = 2.6 + 3.2 * this.en; a.head = damp(a.head, y * (ziel ? 0.86 : 1), k, dt); a.headP = damp(a.headP, p * (ziel ? 0.85 : 1), k, dt); }
  // ---- Entscheidungen ----
  // Knall in der Entfernung d: was tut diese Person?
  entscheide(d) { const r = Math.random(); if (d > 28 && this.neu * 0.6 + this.mut * 0.5 > 0.62 && r < 0.6) return 'guck'; if (this.nv > 0.62 && r < 0.36) return 'starr'; if (this.old && r < 0.4) return 'duck'; if (this.mut > 0.45 && r < 0.42) return 'deck'; if (d < 24 && r > 0.74) return 'duck'; return 'flieh'; }
  // Geste nach einem Rempler oder Ärger
  aerger(stark) { const A = this.art; return stark ? A === 'griesgram' || A === 'forsch' || A === 'lebhaft' ? 'faust' : A === 'nervoes' || A === 'freundlich' ? 'kopf_halten' : A === 'cool' || A === 'neugierig' ? 'achsel' : 'abwinken' : A === 'griesgram' || A === 'forsch' ? 'abwinken' : A === 'nervoes' ? 'stopp' : A === 'freundlich' || A === 'ruhig' ? 'achsel' : A === 'cool' ? 'kragen' : 'jacke'; }
  // ---- Rollen: was jemand gerade vorhat ----
  gib(id, s, f) { if (this.a.gs.trag.some(t => t.s === s && s)) return; this.a.gs.trag = [...this.a.gs.trag, { id, s, f }]; }
  hat(id) { return this.a.gs.trag.some(t => t.id === id); }
  nimm(id) { this.a.gs.trag = this.a.gs.trag.filter(t => t.id !== id); }
  // Rolle beim Losgehen: abhängig von Viertel, Uhrzeit, Kleidung und Wesen
  losgehen(zn, h, regen) {
    const q = this.q, r = this.r, L = q.look, d = this.a.gs.hand, o = -d, F = this.farbe, tag = h > 6.5 && h < 20.5; let R = 'flaneur';
    if (L.o === 'o.arbeiter') R = 'arbeiter'; else if (this.edel && r() < 0.8) R = tag ? 'pendler' : 'nacht'; else if (!this.old && (L.o === 'o.lauf' && r() < 0.6 || L.o === 'o.sport' && r() < 0.45)) R = 'jogger'; else if (this.old && r() < 0.65) R = 'rentner'; else if (!tag && r() < 0.6) R = 'nacht'; else if ((zn === 'strand' || zn === 'praia') && r() < 0.55) R = r() < 0.5 ? 'tourist' : 'strand'; else if (zn === 'alt' && r() < 0.3) R = 'tourist'; else if (r() < 0.38) R = 'einkauf'; else if (r() < 0.25) R = 'pendler'; if (regen && (R === 'strand' || R === 'jogger') && r() < 0.6) R = 'flaneur'; this.rolle = R; let v = this.tempo;
    if (R === 'jogger') { v = r.r(2.65, 3.35); if (r() < 0.45) this.gib('kopfhoerer', 0, r.pick([0x1b1b1d, 0xe8e4da, 0x7a1f2a])); if (r() < 0.25) this.gib('flasche', o, r.pick([0x4a90a8, 0x9aa8b0, 0xa8493a])); this.pause = rnd(30, 90); }
    else if (R === 'pendler') { v *= 1.1; if (this.edel ? r() < 0.55 : r() < 0.2) this.gib('aktentasche', o, r.pick([0x2a1c12, 0x15161a, 0x5a3a20])); if (r() < 0.32) this.gib('becher', d, F[0]); else if (r() < 0.2) this.gib('kopfhoerer', 0, 0x1b1b1d); if (this.haendeFrei(1) && r() < 0.3) this.tu(pick(['anruf', 'handy']), rnd(15, 50)); this.pause = rnd(60, 200); }
    else if (R === 'tourist') { v *= 0.86; if (r() < 0.2) this.gib('rollkoffer', o, r.pick([0x7a1f2a, 0x22304a, 0x2f4f45, 0x35363a, 0xc98a1b])); else if (r() < 0.3) this.gib('eis', o, r.pick([0xf0c8d0, 0xf5ecd0, 0x7a4a2a, 0xb7d8a0])); this.pause = rnd(8, 30); }
    else if (R === 'strand') { v *= 0.85; const k = r(); if (k < 0.35) this.gib('eis', d, r.pick([0xf0c8d0, 0xf5ecd0, 0x7a4a2a])); else if (k < 0.6) this.gib('flasche', d, 0x4a90a8); this.pause = rnd(12, 45); }
    else if (R === 'einkauf') { const id = r() < 0.4 ? 'einkauf' : 'tuete', f = id === 'einkauf' ? 0 : r.pick([0xf0ece0, 0x7a2c3a, 0x2f5d62, 0xd8a91a, 0x33383d]); this.gib(id, d, f); if (r() < 0.45) this.gib(r() < 0.5 ? id : 'tuete', o, r.pick([0xf0ece0, 0xa8493a, 0x3a4a5a])); this.pause = rnd(15, 60); }
    else if (R === 'rentner') { if (r() < 0.2) this.gib('tuete', d, F[1]); else if (r() < 0.12) this.gib('blumen', d, F[2]); this.pause = rnd(14, 40); }
    else if (R === 'arbeiter') { if (r() < 0.6) this.gib('werkzeugkiste', d, r.pick([0xa8321e, 0x2a5a7a, 0x55585b])); else if (r() < 0.5) this.gib('brot', d, 0); this.pause = rnd(40, 120); }
    else if (R === 'nacht') { const k = r(); if (k < 0.24) this.gib('zigarette', d, 0); else if (k < 0.34) this.gib('flasche', d, 0x2f4f2a); this.pause = rnd(15, 60); }
    else { v *= 0.93; const k = r(); if (k < 0.12) this.gib('zigarette', d, 0); else if (k < 0.24) this.gib('becher', d, F[0]); else if (k < 0.33) this.gib('eis', d, r.pick([0xf0c8d0, 0xf5ecd0, 0x7a4a2a])); else if (k < 0.4) this.gib('brot', d, 0); else if (k < 0.45) this.gib('blumen', d, F[1]); this.pause = rnd(12, 50); }
    if (!this.dauer && R !== 'jogger' && this.haendeFrei(1) && r() < 0.13) this.tu(r() < 0.5 ? 'handy' : 'anruf', rnd(12, 45)); q.speed = v; return R; }
  // Beschäftigung auf einem Sitzplatz
  setzen(t, h) {
    const r = this.r, d = this.a.gs.hand, tag = h > 7 && h < 20; if (t === 'cafe') { const k = r(); if (k < 0.62) { this.a.gs.tisch = 1; this.tu('tasse', rnd(40, 200)); } else if (k < 0.7 && tag) this.tu('zeitung', rnd(60, 240)); else if (k < 0.84) this.tu(pick(['handy', 'tippen']), rnd(15, 60)); else this.gib('eis', d, 0xf0c8d0); return; }
    const k = r(); if (this.old && k < 0.42 && tag) this.tu('zeitung', rnd(80, 260)); else if (k < 0.14 && tag) this.tu('buch', rnd(80, 260)); else if (k < 0.34) this.tu(pick(['handy', 'tippen']), rnd(15, 70)); else if (k < 0.42) this.tu('anruf', rnd(20, 60)); else if (k < 0.5) this.gib('brot', d, 0); else if (k < 0.58) this.gib('becher', d, this.farbe[0]); else if (k < 0.63) this.gib('zigarette', d, 0); else if ((this.art === 'muede' || this.old) && k < 0.74) this.tu('s_schlaf', rnd(60, 300)); }
}
// ---- Die vier Hauptfiguren: eigener Gang, eigene Angewohnheiten beim Warten ----
export const CASTW = {
  nika: { art: 'cool', stil: { s: 1.02, b: 1.08, fu: 0.05, wi: 1.1, hu: 1.18, sc: 1.15, aw: 1.05, l: 0.85, ru: -0.02, ko: -0.02 }, h: ['tasche1', 'taschen', 'huefte1', 0], k: ['schluessel', 'haare', 'uhr', 'nacken', 'kragen'], kraft: 0.9 },
  tarek: { art: 'ruhig', stil: { s: 0.98, b: 1.32, fu: 0.12, wi: 0.85, hu: 0.7, sc: 1.35, aw: 0.92, ab: 0.05, ru: 0.03 }, h: [0, 'verschraenkt', 'huefte', 0], k: ['knacken', 'boxen', 'nacken', 'strecken'], kraft: 0.7, breit: 0.07 },
  juna: { art: 'forsch', stil: { s: 1.05, b: 0.92, fu: 0, wi: 1, hu: 1, sc: 0.95, aw: 1.12, ru: -0.05, ko: -0.02 }, h: ['huefte', 0, 'ruecken', 'huefte1'], k: ['dehnen', 'puls', 'strecken', 'haare', 'sonne'], kraft: 0.8 },
  milo: { art: 'nervoes', stil: { s: 0.94, b: 0.98, fu: 0.06, wi: 1.2, hu: 0.9, sc: 0.85, aw: 0.72, el: 0.08, ru: 0.09, ko: 0.05 }, h: ['bauchtasche', 'bauchtasche', 'taschen', 0], k: ['muenze', 'brille', 'kratzen', 'muenze', 'nase'], kraft: 1.1 },
};
// Besonderheiten der Erzählfiguren
export const FIGUREN = { rosa: { art: 'freundlich', kraft: 1.1 }, ruhn: { art: 'cool', h: ['ruecken', 'tasche1', 'gefaltet'], k: ['kragen', 'uhr'], kraft: 0.6 }, ilvy: { art: 'nervoes', k: ['brille', 'haare', 'uhr'], kraft: 0.9 }, leal: { art: 'forsch', h: ['huefte', 'verschraenkt', 'huefte1'], k: ['uhr', 'nacken'], kraft: 0.75 }, ze: { art: 'griesgram', h: ['huefte', 'verschraenkt'], k: ['stirn', 'nase', 'kratzen'], kraft: 1 }, kessler: { art: 'ruhig', h: ['verschraenkt', 'ruecken'], k: ['kinn', 'nase'], kraft: 0.6 } };
