// Hände an der Waffe und ihre beweglichen Teile: eine Quelle für die Ich-Sicht, die eigene Figur und alle anderen Personen.
// Alle Lagen stehen im Waffenraum (x links, y oben, z zur Mündung, Ursprung = Mitte der rechten Faust).
import { qrot } from './human.js';
import { clamp, lerp, sstep, PI } from '../core/math.js';
const nrm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// Handstellung: Griffmitte p, Daumenseite u, Fingerrichtung f, Halbmesser r, Fingerbeugung c, Zeigefinger z, Daumen d
const H = (p, u, f, r = 0.0155, c = 1.42, z = c, d = c) => [...p, ...u, ...f, r, c, z, d];
export const misch = (a, b, t) => t <= 0 ? a : t >= 1 ? b : a.map((v, i) => lerp(v, b[i], t));
// Folge von [Zeit, Handstellung] weich abfahren
const folge = (u, K) => { if (u <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (u < K[i][0]) return misch(K[i - 1][1], K[i][1], sstep(K[i - 1][0], K[i][0], u)); return K[K.length - 1][1]; };
const plus = (h, x, y, z) => { const r = h.slice(); r[0] += x; r[1] += y; r[2] += z; return r; };
export const halt = (P, s, h, G, pole) => { const g = v => qrot([0, 0, 0], G.q, v), q = g([h[0], h[1], h[2]]); P.griff(s, [G.p[0] + q[0], G.p[1] + q[1], G.p[2] + q[2]], g(nrm([h[3], h[4], h[5]])), g(nrm([h[6], h[7], h[8]])), pole, h[9], h[10]); P.curl(s, h[10], h[11], h[12]); };
// ---- Ruhende Griffe je Waffe ----
const rad = w => (w.ra ?? 18) * PI / 180;
// Rechte Faust: die Handwurzel steht hinter dem Griffrücken, die Knöchel laufen an der rechten Seite nach vorn; k = Anteil der Griffneigung, dem die Faust folgt
export const FAUST = { p: [0.001, 0.014, 0.004], f: [-0.2, 0, 1], k: 0.55, r: 0.0165, c: 1.36, d: [0.75, 1.15] };
export function griffR(w, ab = 1) { const a = rad(w) * FAUST.k, c = Math.cos(a), s = Math.sin(a); return H(FAUST.p, [0, c, s], [FAUST.f[0], -s, c], FAUST.r, FAUST.c, 0.3 + 0.6 * ab, FAUST.d[w.art === 'pistole' ? 0 : 1]); }
export function griffL(w) {
  const a = rad(w), c = Math.cos(a), s = Math.sin(a); if (w.art === 'pistole') return H([0.004, -0.016, 0.014], [0, c, s], [-0.42, -s, c], 0.03, 1.22, 1.15, 0.6);
  if (w.art === 'rohr') return H([0, w.sup[0], w.sup[1]], [0, 1, 0], [-0.2, 0, 1]);
  const u = nrm([0.5, 0.22, 0.84]), f0 = [-0.84, 0.1, 0.53], k = f0[0] * u[0] + f0[1] * u[1] + f0[2] * u[2], f = nrm([f0[0] - u[0] * k, f0[1] - u[1] * k, f0[2] - u[2] * k]), n = crs(f, u), r = 0.0235, q = [0.07, w.sup[0] - r - 0.0215, w.sup[1] - 0.045]; return H([0, 1, 2].map(i => q[i] + f[i] * 0.078 + n[i] * (r + 0.012)), u, f, r, 1.5, 1.42, 0.7); }
// Hand am Magazin (von vorn umfasst, Daumen links) und weit unten an der Tasche
const magHand = w => { const m = w.mg || [-0.05, 0.1, 0], a = m[2] * PI / 180, c = Math.cos(a), s = Math.sin(a); return w.art === 'pistole' ? H([0.002, m[0], m[1]], [0.25, c, s], [-0.55, -s, c], 0.021, 1.2) : H([0, m[0], m[1]], [0.12, c, s], [-0.3, -s, c], 0.02, 1.25); };
const tasche = H([0.12, -0.36, 0.02], [0.3, 0.8, 0.5], [-0.3, -0.6, 0.75], 0.02, 1.1);
// ---- Ablauf ----
// S: {rel: 0…1 oder -1, leer: Magazin war leer, pump: 0…1 oder -1, ab: Finger am Abzug, rueck: Verschlussweg vom Schuss, auf: Verschluss gefangen, aus: nichts geladen}
// → {l, r: Handstellungen, o: Lage der Teile, neig: Waffe hochdrehen (Bogenmaß), roll: um den Lauf kippen, stoss: Ruck nach oben}
export function ablauf(w, S) {
  const R = griffR(w, S.ab ?? 1), L = griffL(w), o = { slide: S.rueck || 0 }, A = { l: L, r: R, o, neig: 0, roll: 0, stoss: 0, vor: 0 }, u = S.rel, lang = w.art !== 'pistole';
  if (w.pump) { const z = S.pump >= 0 ? Math.sin(clamp((S.pump - 0.12) / 0.8) * PI) * 0.088 : 0; o.slide = z; A.l = plus(L, 0, 0, -z); if (S.pump >= 0) A.neig = 0.05 * Math.sin(clamp(S.pump) * PI); }
  if (w.bolt && S.pump >= 0) { const p = S.pump, auf = sstep(0.24, 0.36, p) * (1 - sstep(0.72, 0.82, p)), zu = sstep(0.38, 0.52, p) * (1 - sstep(0.55, 0.7, p)) * 0.07, W = -1.05 * auf, x = w.ks[0], y = w.ks[1] - w.muz[0], K = H([x * Math.cos(W) - y * Math.sin(W), w.muz[0] + x * Math.sin(W) + y * Math.cos(W), w.ks[2] - zu], misch([-0.85, 0.5, 0.1], [0, 1, 0.15], auf), [0.25, 0, 1], 0.0105, 1.25, 1.1, 1.0); o.auf = auf; o.slide = zu; A.r = folge(p, [[0.08, R], [0.23, K], [0.83, K], [0.99, R]]); A.neig = 0.05 * Math.sin(clamp((p - 0.2) / 0.65) * PI); A.roll = -0.07 * Math.sin(clamp((p - 0.15) / 0.75) * PI); }
  if (!(u >= 0)) { if (S.auf) o.slide = Math.max(o.slide, 0.034); if (w.rocket && S.aus) o.noMag = 1; return A; }
  const huelle = sstep(0, 0.12, u) * (1 - sstep(0.86, 1, u));
  if (w.shell) { // Einzelpatronen von unten ins Röhrenmagazin
    const k = sstep(0.16, 0.42, u), v = sstep(0.46, 0.68, u), z = lerp(0.075, 0.112, v), p = [lerp(0.09, 0, k), lerp(-0.26, lerp(0.012, 0.047, v), k), lerp(0.03, z, k)], a = H([p[0], p[1] - 0.008, p[2] - 0.012], [0.35, -0.25, 0.9], [-0.55, 0.8, 0.25], 0.012, 0.85, 0.6, 0.55); A.l = folge(u, [[0, tasche], [0.16, plus(a, 0, 0, 0)], [0.72, a], [1, tasche]]); if (u > 0.12 && u < 0.72) o.magOff = p; A.neig = 0.2; A.roll = 0.42; A.stoss = 0.12 * v * (1 - sstep(0.7, 0.85, u)); return A; }
  if (w.rocket) { // Rakete von vorn einschieben
    const k = sstep(0.3, 0.5, u), v = sstep(0.54, 0.74, u), p = [lerp(0.3, 0, k), lerp(-0.42, 0, k), lerp(0.52, lerp(0.62, 0, v), k)], a = H([p[0], p[1] + 0.115, p[2] + 0.55 - 0.3 * (1 - v)], [0.1, 0.3, 1], [-0.7, 0.6, 0], 0.036, 1.0); A.l = folge(u, [[0.02, L], [0.16, tasche], [0.3, tasche], [0.42, a], [0.74, a], [0.92, L]]); if (u < 0.28) o.noMag = 1; else o.magOff = p; A.neig = 0.34 * huelle; A.vor = -0.24 * huelle; A.roll = -0.12 * huelle; return A; }
  if (w.tr) { // Revolver: Trommel nach links ausschwenken, Hülsen ausstoßen, Schnelllader ansetzen, schließen
    const auf = sstep(0.07, 0.15, u) * (1 - sstep(0.68, 0.76, u)), stoss = sstep(0.17, 0.24, u), rein = sstep(0.52, 0.62, u), D = H([0.035, 0.057, 0.045], [0.1, -0.2, 1], [-0.75, 0.6, 0.1], 0.021, 0.95, 0.8, 0.6), E = plus(D, 0.006, 0.004, 0.05), Z = H([0.04, 0.058, -0.045], [0.35, 0.3, 0.9], [-0.5, 0.75, 0.3], 0.017, 0.95, 0.8, 0.8);
    A.l = folge(u, [[0, L], [0.08, D], [0.16, E], [0.24, plus(E, 0, 0, -0.03)], [0.36, tasche], [0.42, tasche], [0.53, Z], [0.63, plus(Z, 0, 0, 0.03)], [0.68, D], [0.76, plus(D, -0.022, 0.006, 0)], [0.92, L]]); o.aus = auf; if (u < 0.46) { o.magOff = [0, 0, -0.034 * stoss]; if (u > 0.27) o.noMag = 1; } else o.magOff = [0, 0, -0.052 * (1 - rein)]; A.neig = lerp(0.75, 0.28, sstep(0.26, 0.42, u)) * huelle; A.roll = -0.5 * huelle; A.stoss = 0.1 * Math.sin(clamp((u - 0.7) / 0.12) * PI); return A; }
  // Stangen- und Kastenmagazine: ziehen, neues holen, einschieben, notfalls durchladen
  const M = magHand(w), a = (w.mg?.[2] || 0) * PI / 180, weg = (h, x = 0, z = 0) => [x, -h * Math.cos(a), z - h * Math.sin(a)], zieh = sstep(0.12, 0.27, u), rein = sstep(0.5, 0.64, u), raus = weg(0.32 * zieh, 0.06 * zieh, -0.02 * zieh), neu = weg(0.3 * (1 - rein) ** 1.3, 0.05 * (1 - rein), 0.02 * (1 - rein));
  if (u < 0.3) o.magOff = raus; else if (u < 0.46) o.noMag = 1; else if (u < 0.66) o.magOff = neu; const mz = u < 0.3 ? plus(M, ...raus) : u < 0.46 ? tasche : plus(M, ...neu); let l = u < 0.1 ? misch(L, M, sstep(0, 0.1, u)) : u < 0.3 ? mz : u < 0.46 ? misch(plus(M, ...weg(0.32, 0.06, -0.02)), plus(M, ...weg(0.3, 0.05, 0.02)), sstep(0.3, 0.46, u)) : mz; if (u >= 0.3 && u < 0.46) l = misch(l, tasche, Math.sin((u - 0.3) / 0.16 * PI));
  A.neig = (lang ? 0.2 : 0.38) * huelle; A.roll = (lang ? -0.42 : -0.34) * huelle; A.stoss = 0.16 * Math.sin(clamp((u - 0.6) / 0.1) * PI);
  if (S.leer && w.kh) { const [x, y, z, h, s] = w.kh, zug = sstep(0.77, 0.85, u) * (1 - sstep(0.86, 0.885, u)) * h, hk = H([x + s * 0.004, y, z - zug], [0, 1, 0.1], [-s, 0.05, 0.12], 0.0085, 1.2, 1.2, 0.7); o.slide = Math.max(o.slide, zug); if (s > 0) l = u < 0.66 ? l : folge(u, [[0.66, M], [0.76, hk], [0.87, hk], [0.98, L]]); else { l = u < 0.66 ? l : folge(u, [[0.66, M], [0.78, L]]); A.r = folge(u, [[0.66, R], [0.76, hk], [0.87, hk], [0.98, R]]); } }
  else if (S.leer && w.fang) { if (u < 0.79) o.slide = 0.034; l = u < 0.66 ? l : folge(u, [[0.68, M], [0.8, L]]); A.stoss += 0.08 * Math.sin(clamp((u - 0.78) / 0.1) * PI); }
  else l = u < 0.66 ? l : folge(u, [[0.68, M], [0.84, L]]);
  A.l = l; return A; }
// Haltung ausführen: Schultern, Hände; G = Lage der Waffe im Figurenraum
export function anlegen(P, G, A, o = {}) { const g = v => qrot([0, 0, 0], G.q, v); if (o.r !== 0) { P.shrug(-1, o.sh ?? 0.12, 0.02); halt(P, -1, A.r, G, o.poleR || g([-0.75, -0.75, -0.25])); } if (o.l !== 0) { P.shrug(1, o.shL ?? 0.32, 0.02); halt(P, 1, A.l, G, o.poleL || g([0.75, -0.95, -0.12])); } }
// Stab mit einer oder beiden Fäusten führen (Messer, Schläger, Brecheisen): Achse = z der Waffe, Schneide = -y
export function stab(P, G, r = 0.0125, zwei = 0, o = {}) { const g = v => qrot([0, 0, 0], G.q, v), at = v => { const q = g(v); return [G.p[0] + q[0], G.p[1] + q[1], G.p[2] + q[2]]; }, u = g([0, 0, 1]); P.shrug(-1, o.sh ?? 0.12, 0.02); P.griff(-1, at([0, 0, 0]), u, g([0.12, -1, 0]), o.pole || [-0.8, -0.8, -0.2], r, 1.42); if (zwei) { P.shrug(1, 0.3, 0.02); P.griff(1, at([0, 0, -0.092]), u, g([-0.12, -1, 0]), o.poleL || [0.8, -0.8, -0.1], r, 1.42); } }
