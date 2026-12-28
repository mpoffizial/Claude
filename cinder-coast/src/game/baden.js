// Haltungen rund ums Wasser: Liegen auf Liege und Tuch, Sitzen am Beckenrand, Rutschen, Kraulen, Brustschwimmen, Wassertreten.
// Figurenraum: y oben, z = Blickrichtung im Stand. Rückenlage: Füße bei +z, Kopf bei -z. Bauchlage: Kopf bei +z.
import { qeul, qmul, qlerp, qrot, qbasis } from './human.js';
import { clamp, lerp, sstep, PI, TAU } from '../core/math.js';
const { sin, cos, hypot, abs, max, min } = Math, H = PI / 2, Q = () => [0, 0, 0, 1], qa = Q(), qb = Q(), qc = Q(), qd = Q(), qe = Q(), qf = Q(), qg = Q();
const nrm = v => { const l = hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, setz = (o, q) => { o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[3]; return o; }, X = (o, a) => qeul(o, a, 0, 0), Z = (o, a) => qeul(o, 0, 0, a);
// Rumpf aus drei freien Drehungen: Becken a, Brust b, Kopf k
function rumpf(P, x, y, z, a, b, k) { const q = P.q, p = P.p[0]; p[0] = x; p[1] = y; p[2] = z; setz(q[0], a); qlerp(q[1], a, b, 0.45); P.place(1); setz(q[2], b); P.place(2); P.place(3); setz(q[4], k); qlerp(q[3], b, k, 0.45); P.place(4); for (const i of [5, 10]) { setz(q[i], b); P.place(i); P.place(i + 1); } P.place(15); P.place(19); }
// Punkt und Richtung im Brustraum (Maße wie im Stand), Punkt am Kopf
const br = (P, T) => { const c = P.R.p[2], v = qrot([0, 0, 0], P.q[2], [T[0] - c[0], T[1] - c[1], T[2] - c[2]]), p = P.p[2]; return [p[0] + v[0], p[1] + v[1], p[2] + v[2]]; }, bv = (P, v) => qrot([0, 0, 0], P.q[2], v), kv = (P, v) => qrot([0, 0, 0], P.q[4], v);
export const ko = (P, T) => { const v = qrot([0, 0, 0], P.q[4], T), p = P.p[4]; return [p[0] + v[0], p[1] + v[1], p[2] + v[2]]; };
// Bein: Knöchel nach T, Knie Richtung k, Zehen Richtung zeh, Fußrücken Richtung oben
function bein(P, s, T, k, zeh, oben, toe = 0) { const i = s > 0 ? 15 : 19, l = P.R.l; P.ik(i, l[2], l[3], T, k); qbasis(P.q[i + 2], nrm(oben), nrm(zeh)); P.place(i + 3); X(qg, -toe); qmul(P.q[i + 3], P.q[i + 2], qg); }
// weicher Umlauf durch Stützpunkte [Phase, x, y, z …]
function bahn(K, p, o = []) { const n = K.length; p = ((p % 1) + 1) % 1; let i = 0; while (i + 1 < n && K[i + 1][0] <= p) i++; const g = j => K[((j % n) + n) % n], ph = j => g(j)[0] + Math.floor(j / n), a = ph(i), b = ph(i + 1), u = (p - a) / (b - a || 1), u2 = u * u, u3 = u2 * u; for (let c = 1; c < K[0].length; c++) { const p0 = g(i - 1)[c], p1 = g(i)[c], p2 = g(i + 1)[c], p3 = g(i + 2)[c], m1 = (p2 - p0) / (ph(i + 1) - ph(i - 1)) * (b - a), m2 = (p3 - p1) / (ph(i + 2) - ph(i)) * (b - a); o[c - 1] = (2 * u3 - 3 * u2 + 1) * p1 + (u3 - 2 * u2 + u) * m1 + (3 * u2 - 2 * u3) * p2 + (u3 - u2) * m2; } return o; }

// Maße der Person: g = {po: Gesäß hinten, rz: Rücken hinten, hz: Hüfte vorn, bz: Bauch vorn}
const MASS = { po: -0.125, rz: -0.13, hz: 0.1, bz: 0.13 };
// ---- Liegen und Sitzen am Boden ----
// o: art ruecken | bauch | hocke | stuetz | kante; y Höhe der Fläche, w Neigung der Lehne, fuge [y, z] Fuß der Lehne; beine, arme Spielarten; hand bevorzugte Seite; blick [seitlich, nach unten]; t Zeit
export function liegen(P, o) {
  const y = o.y || 0, w = o.w || 0, t = o.t || 0, g = o.mass || MASS, L = P.R.l[2] + P.R.l[3], bl = o.blick || [0, 0], at = sin(t * (o.schlaf ? 1.1 : 1.55)), h = o.hand || 1, arme = o.arme || 0, beine = o.beine || 0, frei = !o.ohneArme, wackel = sin(t * 0.37 + h * 2);
  if (o.art === 'ruecken') {
    const hh = y - min(g.po, w ? 0 : g.rz) - 0.014, c = P.R.p[2]; let z0 = o.z || 0; X(qa, -(H - 0.22 * w)); X(qb, -(H - w) + 0.012 * at); X(qc, -(H - w) - (w ? 0.02 : 0.2) + (o.kopf || 0)); qeul(qd, clamp(bl[1], -0.35, 0.75), clamp(bl[0], -1.25, 1.25), 0); qmul(qe, qc, qd); rumpf(P, 0, hh, z0, qa, qb, qe);
    if (w) { const f = o.fuge || [y, -0.14], p = P.p[2], ab = (p[1] - f[0]) * cos(w) + (p[2] - f[1]) * sin(w), d = (c[2] - g.rz - 0.012 - ab) / sin(w); z0 += clamp(d, -0.12, 0.16); rumpf(P, 0, hh, z0, qa, qb, qe); }
    for (const s of [1, -1]) {
      const an = beine === 2 || beine === 1 && s === h; if (an) bein(P, s, [s * 0.105, y + 0.082, z0 + 0.46 + (s === h ? 0 : 0.05)], [s * (0.12 + 0.1 * wackel), 1, 0.25], [s * 0.14, 0, 1], [0, 1, 0]);
      else if (beine === 3) { const o2 = s === h; bein(P, s, [s * (o2 ? -0.005 : 0.03), y + 0.055 + (o2 ? 0.086 : 0), z0 + L * (o2 ? 0.984 : 0.995)], [s * 0.12, 1, 0], [s * 0.2, 0.93, 0.28], [0, 0.28, -0.95]); }
      else bein(P, s, [s * (0.12 + 0.012 * wackel), y + 0.055, z0 + L * 0.997], [s * 0.16, 1, 0], [s * (0.46 + 0.06 * wackel), 0.84, 0.22], [0, 0.22, -0.95]);
      if (!frei) continue; const a = arme === 3 ? (s === h ? 2 : 1) : arme === 5 ? (s === h ? 4 : 0) : arme;
      if (a === 1) P.arm(s, br(P, [s * 0.088, 1.07 + s * 0.018, g.bz + 0.034 + 0.004 * at + (s === h ? 0.014 : 0)]), bv(P, [s, -0.35, -0.55]), bv(P, nrm([-s * 0.93, -0.22, 0.04])), bv(P, nrm([0, 1, 0.12])), 0.34);
      else if (a === 2) P.arm(s, ko(P, [s * 0.105, 0.045 - 0.01 * s, -0.128]), bv(P, [s, 0.45, 0.08]), kv(P, nrm([-s * 0.92, 0.32, -0.08])), kv(P, nrm([0, -1, 0.1])), 0.3);
      else if (a === 4) P.arm(s, ko(P, [s * 0.045, 0.098, 0.105]), bv(P, [s, 0.75, 0.25]), kv(P, nrm([-s * 0.96, 0.12, 0.1])), kv(P, nrm([0, -1, 0.05])), 0.42);
      else if (a === 6) P.arm(s, br(P, [-s * 0.10, 1.29 - (s === h ? 0 : 0.045), 0.17 + (s === h ? 0.035 : 0)]), bv(P, [s, -0.8, 0.25]), bv(P, nrm([-s * 0.85, 0.45, -0.1])), bv(P, nrm([0, 0.95, 0.3])), 0.35);
      else { const T = br(P, [s * 0.285, w ? 1.0 : 0.93, g.rz + 0.05]); if (T[1] < y + 0.042) T[1] = y + 0.042; P.arm(s, T, bv(P, [s, 0.05, -0.12]), nrm([s * 0.05, w ? -0.05 : 0, 1]), [-s, 0.05, 0], 0.32); }
    } return z0;
  }
  if (o.art === 'bauch') {
    const st = beine === 9 || arme === 7, hh = y + max(g.hz, min(g.bz, 0.17)) - 0.016, z0 = o.z || 0, d = o.seite || h; X(qa, H - (st ? 0.10 : 0.0)); X(qb, H - (st ? 0.62 : 0.03) + 0.012 * at);
    if (st) { X(qc, H - 1.12); qeul(qd, clamp(bl[1], -0.3, 0.7), clamp(bl[0], -1, 1), 0); qmul(qe, qc, qd); } else { X(qc, H - 0.05); qeul(qd, 0, d * 1.22, 0); qmul(qe, qc, qd); } rumpf(P, 0, hh, z0, qa, qb, qe);
    for (const s of [1, -1]) {
      const hoch = beine === 1 || beine === 2 && s === h; if (hoch) { const u = 0.35 * sin(t * 0.9 + (s > 0 ? 0 : 2)), k = z0 - P.R.l[2]; bein(P, s, [s * 0.10, y + 0.062 + P.R.l[3] * cos(u * 0.6), k + P.R.l[3] * sin(u * 0.6)], [0, -1, -0.15], [0, 0.42, -0.9], [0, -0.9, -0.42]); }
      else bein(P, s, [s * 0.115, y + 0.078, z0 - L * 0.992], [s * 0.1, -1, 0], [-s * 0.22, -0.2, -0.95], [0, -0.96, 0.2], 0.1);
      if (!frei) continue; if (st) P.arm(s, [s * 0.075, y + 0.045, z0 + 0.70], [s * 0.6, -0.75, -0.1], nrm([-s * 0.35, 0.12, 0.92]), nrm([-s * 0.6, 0.75, 0.1]), 0.5);
      else P.arm(s, [s * 0.10, y + 0.035 + (s === d ? 0.034 : 0), z0 + 0.655 + (s === d ? 0.012 : 0)], [s, -0.05, 0.4], nrm([-s, 0, 0.1]), nrm([0, 0.05, -1]), 0.2); }
    return z0;
  }
  if (o.art === 'kante') { // Beckenrand: Kante bei z = 0, Unterschenkel im Wasser
    X(qa, -0.12 + (o.vor || 0) * 0.5); X(qb, 0.16 + (o.vor || 0) + 0.012 * at); qeul(qe, 0.04 + bl[1], bl[0], 0.02 * wackel); rumpf(P, 0, y - g.po * 0.82, -0.17, qa, qb, qe);
    for (const s of [1, -1]) { const u = sin(t * 1.7 + (s > 0 ? 0 : 2.2)) * 0.5 + sin(t * 0.61 + s) * 0.5; bein(P, s, [s * 0.12, y - 0.325, 0.29 + 0.075 * u], [s * 0.1, 0.5, 1], [s * 0.12, -0.45 + 0.12 * u, 0.88], [0, 0.88, 0.45]); if (!frei) continue; if (arme === 1) P.arm(s, [s * 0.07, y + 0.265, 0.13], [s, -0.5, -0.4], nrm([-s * 0.75, -0.3, 0.6]), nrm([-s * 0.3, 0.75, 0.55]), 0.6); else P.arm(s, [s * 0.30, y + 0.045, -0.13], [s * 0.7, 0, -1], nrm([s * 0.25, -0.12, 0.96]), nrm([-s, 0, 0.25]), 0.45); } return 0;
  }
  if (o.art === 'stuetz') { // auf dem Tuch, nach hinten auf die Hände gestützt
    X(qa, -0.52); X(qb, -0.40 + 0.012 * at); qeul(qe, -0.06 + bl[1], bl[0], 0); rumpf(P, 0, y - g.po * 0.9, -0.12, qa, qb, qe);
    for (const s of [1, -1]) { if (beine === 1 && s === h) bein(P, s, [s * 0.10, y + 0.082, 0.36], [s * 0.15, 1, 0.3], [s * 0.12, 0, 1], [0, 1, 0]); else if (beine === 3) bein(P, s, [s * (s === h ? 0 : 0.03), y + 0.058 + (s === h ? 0.085 : 0), -0.12 + L * 0.972], [s * 0.1, 1, 0], [s * 0.2, 0.9, 0.35], [0, 0.35, -0.93]); else bein(P, s, [s * 0.13, y + 0.058, -0.12 + L * 0.98], [s * 0.14, 1, 0], [s * 0.4, 0.86, 0.25], [0, 0.25, -0.95]); if (frei) { const S = P.p[s > 0 ? 6 : 11]; P.arm(s, [s * 0.27, y + 0.05, S[2] - 0.12], [s * 0.4, 0.1, -1], nrm([s * 0.45, -0.1, -0.85]), nrm([s * 0.85, 0, 0.45]), 0.12); } } return 0;
  }
  // hocke: angezogene Knie, Arme um die Schienbeine
  X(qa, -0.30); X(qb, 0.42 + 0.012 * at); qeul(qe, 0.10 + bl[1], bl[0], 0); rumpf(P, 0, y - g.po * 0.9, -0.25, qa, qb, qe);
  for (const s of [1, -1]) { bein(P, s, [s * 0.085, y + 0.082, 0.21], [s * 0.06, 1, 0.5], [s * 0.1, 0, 1], [0, 1, 0]); if (frei) P.arm(s, [s * 0.085, y + 0.27 + (s === h ? 0.02 : 0), 0.225], [s, -0.35, -0.3], nrm([-s * 0.96, -0.08, 0.02]), nrm([0, 1, -0.2]), 0.55); } return 0;
}

// ---- Schwimmen ----
// Kraul: Hand taucht vorn ein, greift, zieht unter dem Körper durch und kommt mit hohem Ellbogen zurück (Orte zur Schulter, x zur eigenen Seite)
const KRAUL = [[0, 0.0, 0.02, 0.5], [0.14, 0.01, -0.09, 0.485], [0.3, 0.05, -0.33, 0.30], [0.44, -0.06, -0.44, -0.02], [0.57, 0.02, -0.27, -0.36], [0.66, 0.10, 0.0, -0.42], [0.76, 0.24, 0.16, -0.20], [0.87, 0.19, 0.17, 0.15], [0.95, 0.06, 0.10, 0.40]];
export function kraul(P, ph, o = {}) {
  const T = ph * TAU, r = -0.52 * cos((ph - 0.36) * TAU), k = o.tief || 0, at = o.atmen === undefined ? Math.floor(ph0(o)) % 2 : o.atmen, luft = at ? sstep(0.58, 0.72, ph % 1) * sstep(1.02, 0.9, ph % 1) : 0;
  Z(qf, r * 0.55); X(qd, 1.52); qmul(qa, qf, qd); Z(qf, r * 0.95); X(qd, 1.47); qmul(qb, qf, qd); Z(qf, r * lerp(0.12, 1, luft)); X(qd, lerp(1.22, 1.42, luft)); qmul(qc, qf, qd); qeul(qd, 0, luft * 1.05, 0); qmul(qe, qc, qd); rumpf(P, 0, -k, 0, qa, qb, qe); const A = [];
  for (const s of [1, -1]) {
    const a = ph + (s > 0 ? 0 : 0.5), S = P.p[s > 0 ? 6 : 11]; bahn(KRAUL, a, A); const luf = sstep(0.62, 0.74, a % 1) * sstep(1, 0.9, a % 1), T2 = [S[0] + s * A[0], S[1] + A[1], S[2] + A[2]], zug = sstep(0.12, 0.3, a % 1) * sstep(0.62, 0.5, a % 1);
    P.arm(s, T2, [s * lerp(0.75, 0.55, luf), lerp(0.55, 1.2, luf), lerp(0.15, -0.1, luf)], nrm([-s * 0.12 * zug, lerp(-0.12, -1, zug) - 0.55 * luf, lerp(1, 0.18, zug)]), nrm([-s, -0.1, 0.05]), lerp(0.12, 0.32, luf));
    const b = T * 3 + (s > 0 ? 0 : PI), kk = sin(b), kn = max(0, cos(b)); bein(P, s, [s * 0.085, -k - 0.035 + 0.115 * kk, -(P.R.l[2] + P.R.l[3]) * (0.985 - 0.012 * kn)], [s * 0.05, -1, 0.05], [-s * 0.18, -0.30 - 0.28 * kk, -0.93], [0, -0.93, 0.30], 0.2);
  }
}
const ph0 = o => o.zug || 0;
// Brust: gleichzeitiger Armzug, Kopf über Wasser, Beine schwingen kreisförmig nach
const BARM = [[0, 0.055, -0.03, 0.47], [0.13, 0.20, -0.06, 0.43], [0.27, 0.40, -0.16, 0.16], [0.37, 0.24, -0.26, 0.07], [0.45, 0.09, -0.17, 0.17], [0.58, 0.05, -0.07, 0.44], [0.8, 0.05, -0.04, 0.475]], BBEIN = [[0, 0.055, -0.21, -0.82], [0.2, 0.06, -0.22, -0.82], [0.36, 0.13, -0.10, -0.55], [0.46, 0.21, -0.03, -0.38], [0.53, 0.35, -0.06, -0.46], [0.62, 0.36, -0.16, -0.70], [0.71, 0.09, -0.22, -0.82], [0.85, 0.05, -0.21, -0.825]];
export const brustTempo = p => 0.62 + 0.75 * sstep(0.52, 0.66, p % 1) * (1 - sstep(0.7, 1, p % 1)) + 0.38 * (1 - sstep(0, 0.12, p % 1)) * 1 + 0.3 * sstep(0.12, 0.28, p % 1) * sstep(0.44, 0.34, p % 1);
export function brust(P, ph, o = {}) {
  const p = ph % 1, hoch = sstep(0.12, 0.34, p) * sstep(0.62, 0.42, p), bl = o.blick || [0, 0]; X(qa, 1.30 - 0.16 * hoch); X(qb, 1.16 - 0.34 * hoch); qeul(qe, 0.16 - 0.16 * hoch + bl[1] * 0.5, bl[0] * 0.8, 0); rumpf(P, 0, -0.045 + 0.02 * hoch, 0, qa, qb, qe); const A = [];
  for (const s of [1, -1]) { bahn(BARM, p, A); const S = P.p[s > 0 ? 6 : 11], ein = sstep(0.28, 0.38, p) * sstep(0.55, 0.44, p), aus = sstep(0.04, 0.16, p) * sstep(0.33, 0.24, p); P.arm(s, [s * (0.02 + A[0]), S[1] + A[1] - 0.02, S[2] + A[2]], [s, lerp(0.25, -0.35, ein), -0.25], nrm([s * (0.25 * aus - 0.35 * ein), lerp(-0.05, 0.3, ein), 1]), nrm([-s * lerp(0.9, 0.35, ein), lerp(-0.2, 0.85, ein), 0.1]), 0.12);
    bahn(BBEIN, p, A); const dr = sstep(0.4, 0.5, p) * sstep(0.7, 0.6, p); bein(P, s, [s * A[0], A[1], A[2] * (P.R.l[2] + P.R.l[3]) / 0.84], [s * lerp(0.25, 0.75, dr), -1, 0.25], nrm([s * dr * 1.4, lerp(-0.28, -0.45, dr), lerp(-0.95, -0.2, dr)]), nrm([s * 0.1, lerp(-0.95, -0.35, dr), lerp(0.28, -0.75, dr)]), 0.15 * (1 - dr)); }
}
// Wassertreten; rand = 1: beide Hände an der Beckenkante vor der Brust
export function treten(P, t, o = {}) {
  const bl = o.blick || [0, 0], r = o.rand || 0; X(qa, 0.16 - 0.05 * r); X(qb, 0.12 + 0.1 * r); qeul(qe, bl[1], bl[0], 0); rumpf(P, 0.012 * sin(t * 0.9), -0.52 + sin(t * 1.4) * 0.022 + 0.03 * r, 0, qa, qb, qe);
  for (const s of [1, -1]) { const k = t * lerp(3, 1.6, r) + (s > 0 ? 0 : PI), e = P.p[s > 0 ? 15 : 19]; bein(P, s, [s * (0.17 + 0.07 * sin(k)), e[1] - 0.70 + 0.09 * cos(k), 0.10 + 0.14 * sin(k)], [s * 0.5, 0.15, 1], [s * 0.35, -0.55, 0.75], [0, 0.75, 0.55]);
    const S = P.p[s > 0 ? 6 : 11], c = sin(t * 2.1), d = cos(t * 2.1); if (r > 0.5) P.arm(s, [s * 0.21, 0.185, 0.335], [s, -0.9, -0.2], nrm([-s * 0.12, -0.3, 0.95]), nrm([-s, 0, 0.1]), 0.75); else P.arm(s, [S[0] + s * (0.21 + 0.13 * c), S[1] - 0.17 - 0.03 * d, S[2] + 0.31 - 0.07 * abs(c)], [s, -0.8, -0.45], nrm([s * 0.35 * c, -0.1, 1]), nrm([-s * 0.9, 0.42 * d, 0]), 0.12); }
}
// Mischung aus Treten (k = 0) und Schwimmen (k = 1); T = Hilfspose
export function schwimmen(P, T, ph, k, o) {
  if (k < 0.995) treten(P, o.t, o); if (k <= 0.005) return P; const Z2 = k < 0.995 ? T : P; if (Z2 !== P) Z2.R = P.R; if (o.stil === 'brust') brust(Z2, ph, o); else kraul(Z2, ph, o); if (Z2 !== P) { for (let i = 0; i < 23; i++) qlerp(P.q[i], P.q[i], T.q[i], k); for (let a = 0; a < 3; a++) P.p[0][a] = lerp(P.p[0][a], T.p[0][a], k); for (let i = 1; i < 23; i++) P.place(i); } return P;
}
// Leiter: k = 0 unten … 1 oben; Hände an den Holmen, Füße wechseln die Sprossen
export function leiter(P, k) {
  const w = k * 4 * PI, e = sstep(0.72, 1, k); X(qa, 0.10 * (1 - e)); X(qb, 0.20 * (1 - e)); X(qe, -0.12 * (1 - e)); rumpf(P, 0.02 * sin(w), 0.93, -0.02, qa, qb, qe); for (const s of [1, -1]) { const u = sin(w + (s > 0 ? 0 : PI)); bein(P, s, [s * 0.11, 0.09 + 0.24 * max(0, u) * (1 - e), 0.16 * (1 - e) + 0.02], [s * 0.25, 0.1, 1], [s * 0.12, 0.05, 1], [0, 1, 0]); P.arm(s, [s * 0.27, lerp(1.32, 0.98, e) + 0.06 * u * (1 - e), lerp(0.36, 0.12, e)], [s, -0.8, -0.4], nrm([0, 0.12, 1]), nrm([-s * 0.4, 0.9, 0]), 1.25); }
}
