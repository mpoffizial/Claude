// Garderobe: macht aus einem Aussehen (Kleidung, Frisur, Farben, Alter, Statur) den Bauplan für Netz und Material
import { L } from './leute.js';
import { rng, clamp, lerp } from '../core/math.js';
// Stücke: Netz, Stoffart, Rauheit; f1/f2 = welche Farbe der Person für Haupt- und Zweitfarbe
const ST = {
  tee: { p: 'tee', a: 'jersey', r: 0.86 }, tee_w: { p: 'tee_w', a: 'jersey', r: 0.84 }, langarm: { p: 'langarm', a: 'jersey', r: 0.85 }, pulli: { p: 'pulli', a: 'strick', r: 0.92 }, hoodie: { p: 'hoodie', a: 'strick', r: 0.9 }, hemd: { p: 'hemd', a: 'jersey', r: 0.78 }, hemd_kurz: { p: 'hemd_kurz', a: 'jersey', r: 0.78 }, bluse: { p: 'bluse', a: 'jersey', r: 0.6 },
  feldjacke: { p: 'feldjacke', a: 'nylon', r: 0.74 }, lederjacke: { p: 'lederjacke', a: 'leder', r: 0.42 }, sakko: { p: 'sakko', a: 'wolle', r: 0.8 }, zweireiher: { p: 'zweireiher', a: 'wolle', r: 0.8 }, blazer: { p: 'blazer', a: 'wolle', r: 0.8 }, sportjacke: { p: 'sportjacke', a: 'nylon', r: 0.5 }, warnweste: { p: 'warnweste', a: 'nylon', r: 0.6 }, schutzweste: { p: 'schutzweste', a: 'nylon', r: 0.72 },
  jeans: { p: 'jeans', a: 'denim', r: 0.84, hose: 1 }, jeans_eng: { p: 'jeans_eng', a: 'denim', r: 0.82, hose: 1 }, chino: { p: 'chino', a: 'wolle', r: 0.82, hose: 1 }, anzughose: { p: 'anzughose', a: 'wolle', r: 0.8, hose: 1 }, jogger: { p: 'jogger', a: 'strick', r: 0.84, hose: 1 }, shorts: { p: 'shorts', a: 'wolle', r: 0.82, hose: 1 }, shorts_jeans: { p: 'shorts_jeans', a: 'denim', r: 0.84, hose: 1 }, leggings: { p: 'leggings', a: 'nylon', r: 0.55, hose: 1 }, rock: { p: 'rock', a: 'wolle', r: 0.78, hose: 1 }, latzhose: { p: 'latzhose', a: 'denim', r: 0.84 },
  kleid_midi: { p: 'kleid_midi', a: 'jersey', r: 0.62 }, kleid_stufen: { p: 'kleid_stufen', a: 'jersey', r: 0.72 }, kleid_glocke: { p: 'kleid_glocke', a: 'jersey', r: 0.66 },
  badshirt: { p: 'tee', a: 'nylon', r: 0.5 }, badshirt_w: { p: 'tee_w', a: 'nylon', r: 0.48 }, badlang: { p: 'langarm', a: 'nylon', r: 0.48 }, badehose: { p: 'shorts', a: 'nylon', r: 0.56, hose: 1 }, badeleggings: { p: 'leggings', a: 'nylon', r: 0.46, hose: 1 },
  leder: { p: 'schuh_leder', a: 'schuh', r: 0.45, schuh: 1 }, wander: { p: 'schuh_wander', a: 'schuh', r: 0.62, schuh: 1 }, fein: { p: 'schuh_fein', a: 'schuh', r: 0.3, schuh: 1 }, schwarz: { p: 'schuh_schwarz', a: 'schuh', r: 0.42, schuh: 1 }, turn: { p: 'schuh_turn', a: 'schuh', r: 0.6, schuh: 1 }, flach: { p: 'schuh_flach', a: 'schuh', r: 0.42, schuh: 1 },
};
const ERSATZ = { pulli: 'langarm', hoodie: 'langarm', hemd_kurz: 'hemd', lederjacke: 'feldjacke', sportjacke: 'langarm', chino: 'jeans', jogger: 'jeans', shorts: 'shorts_jeans', schuh_turn: 'schuh_wander', warnweste: null, schutzweste: null };
const WEISS = 0xe9e6df;
// Kleidung je Ensemble: [Stück, Platz, Hauptfarbe, Zweitfarbe, Muster]
const EN = {
  'o.tee': (c, r) => [['tee', 8, c.top, c.top], [r() < 0.7 ? 'jeans' : 'chino', 9, c.pants], [r() < 0.5 ? 'turn' : 'leder', 10, c.shoe, WEISS]],
  'o.jacke': (c, r) => [['feldjacke', 11, c.top, c.top2], [r() < 0.6 ? 'jeans' : 'chino', 9, c.pants], [r() < 0.5 ? 'wander' : 'leder', 10, c.shoe, 0x3a3c40]],
  'o.anzug': (c, r) => [['sakko', 11, c.top, r() < 0.7 ? WEISS : 0x9db4cc], ['anzughose', 9, c.pants], ['schwarz', 10, c.shoe, 0x15161a]],
  'o.hoodie': (c, r) => [['hoodie', 8, c.top, c.top2], [r() < 0.7 ? 'jeans' : 'jogger', 9, c.pants], ['turn', 10, c.shoe, WEISS]],
  'o.sport': (c, r) => [['sportjacke', 11, c.top, c.top2], ['jogger', 9, c.pants, c.top2], ['turn', 10, c.shoe, WEISS]],
  'o.strand': (c, r) => [['hemd_kurz', 8, c.top, r() < 0.5 ? c.top : c.top2], ['shorts', 9, c.pants], ['turn', 10, c.shoe, WEISS]],
  'o.arbeiter': (c, r) => [['latzhose', 11, c.pants, c.top], ...(r() < 0.5 ? [['warnweste', 13, 0xe2f03a, 0xd8dcd8]] : []), ['wander', 10, c.shoe, 0x6a6c70]],
  'o.kraeftig': (c, r) => [['hemd', 8, c.top, r() < 0.6 ? c.top : c.top2], ['jeans', 9, c.pants], ['leder', 10, c.shoe, 0x3a3c40]],
  'o.top': (c, r) => [['tee_w', 8, c.top, c.top], [r() < 0.65 ? 'jeans_eng' : r() < 0.6 ? 'shorts_jeans' : 'chino', 9, c.pants], ['turn', 10, c.shoe, WEISS]],
  'o.lederjacke': (c, r) => [['lederjacke', 11, c.top, c.top], ['jeans_eng', 9, c.pants], ['leder', 10, c.shoe, 0x2a2b2e]],
  'o.kleid': (c, r) => { const k = r(); return [[k < 0.45 ? 'kleid_midi' : k < 0.62 ? 'kleid_stufen' : 'kleid_glocke', 8, c.top, c.top2], [r() < 0.7 ? 'flach' : 'turn', 10, c.shoe, WEISS]]; },
  'o.lauf': (c, r) => [['tee_w', 8, c.top, c.top2], ['leggings', 9, c.pants], ['turn', 10, c.shoe, WEISS]],
  'o.blazer': (c, r) => { const k = r(), h = r() < 0.5; return [[k < 0.75 ? 'blazer' : 'bluse', 11, c.top, WEISS], [h ? 'rock' : 'anzughose', 9, c.pants], [h ? 'flach' : 'fein', 10, c.shoe, 0x15161a]]; },
  'o.polizei': c => [['hemd_kurz', 8, c.top, c.top], ['schutzweste', 11, c.top2, WEISS], ['anzughose', 9, c.pants], ['schwarz', 10, 0x111111, 0x111113]],
};
EN['o.polizistin'] = EN['o.polizei'];
// Schwimmbad: Schwimmshirt und Badeshorts, barfuß; die Aufsicht in Gelb und Rot
EN['o.bad_m'] = (c, r) => [[r() < 0.62 ? 'badshirt' : 'badlang', 8, c.top, c.top2], ['badehose', 9, c.pants, c.top2]];
EN['o.bad_w'] = (c, r) => [[r() < 0.55 ? 'badshirt_w' : 'badlang', 8, c.top, c.top2], [r() < 0.72 ? 'badehose' : 'badeleggings', 9, c.pants, c.top2]];
EN['o.aufsicht'] = c => [['tee', 8, 0xe3b516, 0xe3b516], ['badehose', 9, 0xa82218, 0xe3b516], ['turn', 10, 0xe9e6df, WEISS]];
// Frisuren: Haarnetz, wie dicht die Kopfhaut mitgefärbt wird
const FR = { 'h.kurz': ['kurz', 1], 'h.scheitel': ['scheitel', 1], 'h.stoppel': [null, 0.86], 'h.locken': ['locken', 1], 'h.lang': ['lang', 1], 'h.bob': ['bob', 1], 'h.zopf': ['zopf', 1], 'h.dutt': ['dutt', 1], 'h.kappe': ['rand', 0.95], 'h.muetze': ['rand', 0.95], 'h.helm': [null, 0.9], 'h.polizeikappe': ['rand', 0.95] };
const lum = h => { const l = x => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.3 * l(h >> 16 & 255) + 0.59 * l(h >> 8 & 255) + 0.11 * l(h & 255); };
const da = p => L.H.teile[p] ? p : ERSATZ[p] && L.H.teile[ERSATZ[p]] ? ERSATZ[p] : null;
// Aussehen einmalig ergänzen: Statur, Alter, Gesicht, Kleidungsstücke
const sig = l => JSON.stringify([l.f, l.o, l.h, l.pal, l.seed, l.alter, l.masse, l.muskel, l.prop, l.gesicht, l.stark, l.stoppeln, l.braue, l.t, l.st, l.eth]);
export function bau(look) {
  if (look.bau && look.bau.k === sig(look)) return look.bau; const P = look.pal, seed = look.seed ?? (look.seed = Math.floor(Math.abs(Math.sin((P.skin ^ (P.hair << 1) ^ (P.top << 2)) * 12.9898 + (look.f ? 7 : 1)) * 1e6) % 1e5)), r = rng(seed * 13 + 5), rk = rng(seed * 31 + 11), f = look.f ? 1 : 0, hS = L.H.teile, B = {}; Object.defineProperty(look, 'bau', { value: B, enumerable: false, configurable: true, writable: true }); for (let i = 0; i < 4; i++) { r(); rk(); }
  const alter = look.alter ?? clamp(r() * r() * 1.1), ls = lum(P.skin), ein = look.eth || (() => { const d = clamp((0.42 - ls) / 0.36), a = r(); return d > 0.72 ? [0.12 * a, 1 - 0.12 * a, 0] : d > 0.4 ? (a < 0.35 ? [0.25, 0.1, 0.65] : [0.45, 0.4, 0.15]) : d > 0.15 ? (a < 0.4 ? [0.3, 0, 0.7] : [0.85, 0.05, 0.1]) : a < 0.22 ? [0.12, 0, 0.88] : [1, 0, 0]; })();
  const masse = look.masse ?? clamp(0.5 + (r() + r() + r() - 1.5) * 0.42 + (look.o === 'o.kraeftig' ? 0.24 : 0), 0.12, 0.98), muskel = look.muskel ?? clamp((f ? 0.42 : 0.56) + (r() - 0.5) * 0.5 - alter * 0.14, 0.1, 0.95), h = look.h || [], sg = f ? 'female' : 'male', rasse = ls < 0.1 ? 'african' : ein[2] > 0.5 ? 'asian' : 'caucasian';
  const ag = ['young', 'middleage', 'old'], k = clamp(alter) * 2, i = Math.min(1, Math.floor(k)); B.haut = [`${ag[i]}_${rasse}_${sg}`, `${ag[i + 1]}_${rasse}_${sg}`, Math.round(clamp(k - i) * 50) / 50]; const fr = h.map(x => FR[x]).find(Boolean), bart = h.includes('h.bart'); B.kopfhaut = fr ? fr[1] : (f ? 0.9 : 0.18 + r() * 0.2); B.stoppeln = f ? 0 : bart ? 1.7 : (look.stoppeln ?? (r() < 0.45 ? 0.12 + r() * 0.3 : 0.05)); B.falten = lerp(0.5, 1.15, alter); B.sommer = rasse === 'caucasian' && r() < 0.2 ? r() * 0.7 : 0; B.braue = f ? 0.9 : 1; const lp = f && r() < 0.45; B.lippen = P.lip ? (() => { const q = P.lip; return [(q >> 16 & 255) / 255, (q >> 8 & 255) / 255, (q & 255) / 255, 0.7]; })() : lp ? [0.95, 0.52, 0.55, 0.75] : [0.92, 0.72, 0.72, f ? 0.6 : 0.35];
  const br = look.braue ?? Math.floor(r() * 12), prop = look.prop ?? 0.42 + r() * 0.3, brust = 0.3 + r() * 0.3;
  // Kleidung
  const nr = id => L.H.farbe.indexOf(id), nn = id => L.H.normale.indexOf(id), teile = [], platz = {}; let schuh = 10; for (const [s, slot, c, c2, m] of look.st || (EN[look.o] || EN['o.tee'])(P, rk)) { const S = ST[s], p = da(S.p); if (!p) continue; const D = hS[p], he = D.hell || [0.5, 0.5]; teile.push({ id: p, slot, lay: nr(p), stoff: S.a }); platz[slot] = { c: c ?? 0x888888, c2: c2 ?? c ?? 0xffffff, r: S.r, art: S.a, hell: he[0], hell2: he[1], n: nn(p), m: m || 0 }; }
  // Kopf: Brauen, Wimpern, Zähne, Haar
  teile.push({ id: 'braue' + br, slot: 3 }, { id: f ? 'wimper1' : 'wimper0', slot: 3 }, { id: 'zaehne', slot: 4 }); { const q = P.brow ?? P.hair, z = lum(q) > 0.12 ? 0.55 : 0.9, m = x => Math.round(x * z); platz[3] = { c: m(q >> 16 & 255) << 16 | m(q >> 8 & 255) << 8 | m(q & 255), r: 0.6 }; } const hid = fr?.[0] && hS['haar_' + fr[0]] ? 'haar_' + fr[0] : null, spitz = P.haar2 ?? P.hair; if (hid) teile.push({ id: hid, slot: 5, lay: nr(hS[hid].blatt || 'haar') }); platz[5] = { c: P.hair, c2: spitz, m: P.haar2 ? 0.8 : 0.0, r: 0.5 }; if (bart && hS.haar_bart) { teile.push({ id: 'haar_bart', slot: 6, lay: nr(hS.haar_bart.blatt || 'haar') }); } platz[6] = { c: P.beardCol ?? P.hair, c2: P.hair, r: 0.55 };
  const zu = { 'h.brille': ['brille', 12], 'h.sonnenbrille': ['sonnenbrille', 12], 'h.kappe': ['kappe', 7], 'h.muetze': ['muetze', 7], 'h.helm': ['helm', 7], 'h.polizeikappe': ['polizeikappe', 7] }; for (const x of h) { const z = zu[x]; if (z && hS[z[0]]) { teile.push({ id: z[0], slot: z[1], lay: nr(z[0]) }); platz[z[1]] = { c: z[1] === 12 ? (P.glass ?? 0x14110f) : P.accent, c2: z[1] === 12 ? 0x0a0c0e : P.top2 ?? 0xffffff, r: z[1] === 12 ? 0.3 : 0.8, m: 0, art: x === 'h.helm' ? 'schuh' : x === 'h.muetze' ? 'strick' : 'wolle', n: nn(z[0]), hell: hS[z[0]].hell?.[0] ?? 0.6, hell2: hS[z[0]].hell?.[1] ?? 0.6 }; } }
  B.platz = platz; const q = x => Math.round(x * 40) / 40; B.plan = { f, alter: q(alter), muskel: q(muskel), masse: q(masse), prop: q(prop), brust: q(brust), eth: ein.map(q), seed: look.gesicht ?? seed, stark: look.stark ?? 1, ...(look.t ? { t: look.t } : {}), schuhPlatz: schuh, teile }; B.k = sig(look); return B;
}
export const bauplan = (look, vm) => { const p = bau(look).plan; return vm ? { ...p, fp: 1, nurArme: 1 } : p; };
