// Tageszeit und Wetter: Sonnenstand, Mond, Licht- und Nebelfarben, Wolken, Regen, Nässe, Blitze
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { sunTransmit, skyColor } from './sky.js';
import { uLit } from './facade.js';
import { sea } from './water.js';
import { clamp, lerp, sstep, RAD, PI, damp } from '../core/math.js';
export const WEATHER = {
  klar: { n: 'Klar', cover: 0.24, haze: 0.8, rain: 0, wind: 0.6, fog: 0.85, dim: 0, sea: 0.8 }, heiter: { n: 'Heiter', cover: 0.46, haze: 1, rain: 0, wind: 0.9, fog: 1, dim: 0.04, sea: 1 }, wolkig: { n: 'Bewölkt', cover: 0.74, haze: 1.2, rain: 0, wind: 1.3, fog: 1.25, dim: 0.35, sea: 1.2 },
  regen: { n: 'Regen', cover: 0.96, haze: 1.6, rain: 0.65, wind: 1.7, fog: 2.4, dim: 0.72, sea: 1.45 }, gewitter: { n: 'Gewitter', cover: 1, haze: 1.8, rain: 1, wind: 2.6, fog: 2.9, dim: 0.84, sea: 1.9 }, nebel: { n: 'Nebel', cover: 0.62, haze: 2.4, rain: 0, wind: 0.3, fog: 8.5, dim: 0.5, sea: 0.5 }, sirokko: { n: 'Sirokko', cover: 0.4, haze: 4.2, rain: 0, wind: 2.2, fog: 2.6, dim: 0.22, sea: 1.3, dust: 1 },
};
const NEXT = { klar: ['heiter', 'heiter', 'klar', 'sirokko'], heiter: ['klar', 'wolkig', 'klar', 'nebel'], wolkig: ['heiter', 'regen', 'heiter'], regen: ['wolkig', 'gewitter', 'heiter'], gewitter: ['regen', 'wolkig'], nebel: ['heiter', 'klar'], sirokko: ['klar', 'heiter'] };
const PHI = 37 * RAD, DEC = 6 * RAD;
export const sunAt = h => { const H = (h - 13) / 24 * 2 * PI, cd = Math.cos(DEC), sd = Math.sin(DEC); return [-cd * Math.sin(H), Math.sin(PHI) * sd + Math.cos(PHI) * cd * Math.cos(H), Math.sin(PHI) * cd * Math.cos(H) - Math.cos(PHI) * sd]; };
export class Env {
  constructor(eng, sky) {
    this.eng = eng; this.sky = sky; this.time = 9.2; this.day = 1; this.rate = 24 / 2880; this.kind = 'heiter'; this.w = { ...WEATHER.heiter, dust: 0 }; this.left = 420; this.auto = true; this.night = 0; this.wet = 0; this.flash = 0; this.nextBolt = 6; this.onThunder = null; this.keyPow = 1; this.sun = [0, 1, 0];
    this.last = { t: -99, w: -99, env: -99, el: 9 }; this.clock = 0; this.amb = new THREE.Color(); this.dir = new THREE.Vector3(); this.hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1); this.hemi.layers.enable(1); this.hemi.layers.enable(2); this.hemi.layers.enable(3); eng.scene.add(this.hemi);
  }
  set(kind, now) { if (!WEATHER[kind]) return; this.kind = kind; this.left = 300 + Math.random() * 400; if (now) { Object.assign(this.w, { dust: 0 }, WEATHER[kind]); this.wet = WEATHER[kind].rain ? 1 : 0; this.last.t = this.last.env = -99; this.frisch = 1; this.sky.wolken.st = null; } }
  setTime(h) { this.time = ((h % 24) + 24) % 24; this.last.t = this.last.env = -99; this.frisch = 1; }
  update(dt, cam) {
    this.clock += dt; const adv = dt * this.rate; this.time += adv; if (this.time >= 24) { this.time -= 24; this.day++; }
    if (this.auto) { this.left -= dt; if (this.left < 0) this.set(NEXT[this.kind][Math.floor(Math.random() * NEXT[this.kind].length)]); }
    const T = { dust: 0, ...WEATHER[this.kind] }, w = this.w; for (const k of ['cover', 'haze', 'rain', 'wind', 'fog', 'dim', 'sea', 'dust']) w[k] = damp(w[k], T[k], k === 'rain' ? 0.12 : 0.06, dt);
    this.wet = w.rain > 0.08 ? Math.min(1, this.wet + dt * w.rain * 0.05) : Math.max(0, this.wet - dt * 0.007);
    U.uTime.value += dt; U.uRain.value = w.rain < 0.03 ? 0 : w.rain; U.uWet.value = this.wet; U.uWind.value.set(0.25 * w.wind, -0.968 * w.wind); sea.rough = w.sea;
    // Blitze
    this.flash = Math.max(0, this.flash - dt * 4.5); if (this.kind === 'gewitter' && w.rain > 0.5) { this.nextBolt -= dt; if (this.nextBolt < 0) { this.nextBolt = 5 + Math.random() * 14; this.flash = 1; const d = 300 + Math.random() * 2600; this.onThunder?.(d); } } if (this.flash > 0.3 && this.flash < 0.5 && Math.random() < 0.2) this.flash = 0.9; U.uLightning.value = this.flash * this.flash * 2.2;
    const h = this.time, s = this.sun = sunAt(h), el = Math.asin(s[1]) / RAD; this.el = el; const hour = Math.abs(((h + 24 - this.last.t) % 24)); const sunMoved = this.last.t < 0 || hour > 0.012, wk = w.cover + w.haze * 0.3 + w.dim + w.fog * 0.1 + w.dust;
    if (sunMoved || Math.abs(wk - this.last.w) > 0.01) { this.last.t = h; this.last.w = wk; this.relight(s, el); }
    const eng = this.eng, k = this.flash > 0.02 ? this.flash * 6 : 0; eng.updateShadows(U.uFocus.value, this.dir, this.key || (this.key = new THREE.Color()), this.keyPow + k);
    const need = this.clock - this.last.env > 2.4 && (Math.abs(el - this.last.el) > (Math.abs(el) < 12 ? 0.45 : 1.6) || Math.abs(wk - (this.last.ew ?? -9)) > 0.05); if (need || this.last.env < 0) { this.last.env = this.clock; this.last.el = el; this.last.ew = wk; this.sky.renderEnv(eng.scene); }
  }
  relight(s, el) {
    const sky = this.sky, u = sky.u, w = this.w, eng = this.eng; sky.sunDir.set(...s); sky.haze = w.haze; sky.renderLut(); const day = sstep(-1.5, 3.5, el), night = this.night = 1 - sstep(-6, 3.2, el); U.uNight.value = this.night = Math.max(night, w.dim > 0.6 ? 0.35 * sstep(14, 4, el) : 0);
    const h = this.time, lateK = h > 12 ? lerp(1, 0.42, sstep(22.2, 24, h)) : lerp(0.34, 0.75, sstep(4.8, 6.5, h)); uLit.value = Math.max(0.05 + 0.1 * w.dim, 0.62 * night * lateK);
    const t = sunTransmit(Math.max(s[1], 0.004), w.haze), over = 1 - sstep(0.1, 0.78, w.dim) * 0.975, up = Math.max(s[1], 0);
    // Mond steht der Sonne gegenüber, etwas versetzt
    const m = sky.moonDir.set(-s[0] * 0.92 + 0.12, Math.max(0.24, -s[1] * 0.85 + 0.2), -s[2] * 0.5 + 0.55).normalize(); const isDay = el > -2.2; this.dir.copy(isDay ? sky.sunDir : m); if (isDay && this.dir.y < 0.045) { this.dir.y = 0.045; this.dir.normalize(); } U.uSunDir.value.copy(this.dir);
    const dust = w.dust; if (isDay) { U.uSunCol.value.setRGB(t[0], t[1] * (1 - 0.12 * dust), t[2] * (1 - 0.34 * dust)); this.key = (this.key || new THREE.Color()).copy(U.uSunCol.value); this.keyPow = 9.5 * over * day; } else { const k = sstep(-2.2, -8, el); U.uSunCol.value.setRGB(0.52, 0.66, 1).multiplyScalar(0.11 * k * over); this.key = (this.key || new THREE.Color()).setRGB(0.52, 0.66, 1); this.keyPow = 0.5 * k * over; }
    u.uSunDisc.value = isDay ? Math.pow(over, 2) * sstep(-1.2, 0.2, el) : 0; u.uStars.value = sstep(-3, -9, el) * (1 - 0.6 * w.cover) * (1 - w.dim);
    // Nebelfarbe = mittlere Himmelsfarbe am Horizont
    const sk = [0, 0, 0], hs = [s[0], Math.max(s[1], -0.12), s[2]]; const near = Math.hypot(s[0], s[2]) || 1, hx = s[0] / near, hz = s[2] / near, tief = sstep(30, 4, el); for (const [k, q] of [[1, 0.25 - 0.23 * tief], [-1, 0.25 + 0.19 * tief]]) { const c = skyColor([hx * k, 0.05, hz * k], hs, w.haze); for (let i = 0; i < 3; i++) sk[i] += c[i] * q; } for (const k of [1, -1]) { const c = skyColor([-hz * k, 0.05, hx * k], hs, w.haze); for (let i = 0; i < 3; i++) sk[i] += c[i] * (0.25 + 0.02 * tief); } const top = skyColor([0, 1, 0], hs, w.haze), sc = skyColor([s[0] / near, 0.05, s[2] / near], hs, w.haze); const grey = (c, k) => { const l = c[0] * 0.25 + c[1] * 0.6 + c[2] * 0.15; return c.map((v, i) => lerp(v, l * [0.98, 1, 1.05][i], k)); };
    const dimK = lerp(1, 0.36, w.dim), g = grey(sk, w.dim * 0.85), nf = [0.0115, 0.0155, 0.027], glow = [0.062, 0.04, 0.026]; const fc = g.map((v, i) => (v * dimK + nf[i] * night * (1 + w.dim)) * (dust ? lerp(1, [1.25, 0.86, 0.5][i], dust * 0.7) : 1)); U.uFogCol.value.setRGB(...fc); const sf = grey(sc, w.dim); U.uFogSun.value.setRGB(...sf.map((v, i) => lerp(fc[i], Math.min(v, 3.2) * (isDay ? 1 : 0) + (isDay ? 0 : fc[i] * 1.1), (1 - w.dim) * 0.75)));
    U.uFogP.value.set(0.00017 * w.fog, 0.0048, 1); const blue = Math.exp(-(((el + 5) / 4.2) ** 2)) * over; this.blue = blue; u.uNightSky.value.setRGB(0.0058 * night + blue * 0.02, 0.0088 * night + blue * 0.046, 0.0172 * night + blue * 0.125); u.uGlow.value.setRGB(...glow).multiplyScalar(night * (0.55 + w.cover * 0.7)); u.uExp.value = lerp(1, 0.3, w.dim);
    const a = grey(top, w.dim), am = a.map((v, i) => (v * 0.5 + sk[i] * 0.5) * dimK + nf[i] * night); u.uCover.value = w.cover; const st = isDay ? day * over : 0.02; u.uCloudCol.value.setRGB(...t.map((v, i) => (Math.pow(v, 0.72) * 2.35 * st + am[i] * 1.05) * (dust ? [1.1, 0.92, 0.72][i] : 1) + night * [0.012, 0.011, 0.014][i])); u.uCloudDark.value.setRGB(...am.map((v, i) => v * lerp(0.78, 0.5, w.dim) + t[i] * 0.17 * st + night * [0.008, 0.007, 0.009][i])); { const W = sky.wolken, cs = (c => { const l = c[0] * 0.5 + c[1] * 0.4 + c[2] * 0.1, k = 0.3 * sstep(2, -3, el); return [lerp(c[0], l * 1.25, k), lerp(c[1], l * 0.86, k), lerp(c[2], l * 0.8, k)]; })(sunTransmit(Math.max(s[1] + 0.02, 0.006), w.haze * 0.8)), tg = sstep(-4.5, 2, el) * over, mo = night * sstep(-2.2, -8, el) * (1 - w.dim); W.w = { cover: w.cover, dim: w.dim, wind: w.wind, haze: w.haze }; W.L.copy(el > -4 ? sky.sunDir : m); if (W.L.y < 0.01) { W.L.y = 0.01; W.L.normalize(); }
      W.u.uWoS.value.setRGB(...cs.map((v, i) => (v * 4.3 * (el > -4 ? tg : 0)) * (dust ? [1.05, 0.86, 0.62][i] : 1) + (el > -4 ? 0 : 1) * mo * [0.02, 0.025, 0.036][i])); W.u.uWoU.value.setRGB(...am.map((v, i) => v * lerp(1.1, 0.95, w.dim) + t[i] * 0.1 * st + night * [0.0185, 0.0155, 0.0148][i] * (0.6 + w.cover))); const wu = W.u.uWoU.value, gr = wu.r * 0.3 + wu.g * 0.55 + wu.b * 0.15, en = 0.72 * clamp((w.dim - 0.3) / 0.45); wu.setRGB(lerp(wu.r, gr * 0.98, en), lerp(wu.g, gr, en), lerp(wu.b, gr * 1.05, en)); }
    u.uGround.value.setRGB(...am.map((v, i) => v * [0.17, 0.165, 0.15][i] + t[i] * up * over * 0.42 + night * [0.012, 0.009, 0.006][i]));
    this.amb.setRGB(...am); { const g = am[0] * 0.3 + am[1] * 0.5 + am[2] * 0.2, su = isDay ? day * over * (0.25 + up) : 0; this.hemi.color.setRGB(...am.map((v, i) => lerp(v, g, 0.6) * 1.15 + t[i] * su * 0.42 + night * [0.046, 0.055, 0.082][i] + blue * [0.05, 0.085, 0.17][i])); this.hemi.groundColor.setRGB(...am.map((v, i) => g * 0.45 + t[i] * su * [1.5, 1.38, 1.2][i] + night * [0.05, 0.043, 0.036][i] + blue * [0.03, 0.04, 0.06][i])); } eng.sunVis = isDay ? over * sstep(-1, 3, el) * (0.35 + 0.65 * sstep(30, 6, el)) : 0; const low = sstep(16, 1, el) * day; eng.exposure = lerp(0.98, 1.5, night) * lerp(1, 1.3, w.dim * (1 - night)) * lerp(1, 1.12, low); { const am = lerp(1.4, 0.5, night); eng.scene.environmentIntensity = am; this.hemi.intensity = lerp(1.35, 0.32, night); } eng.grade.warm = low * 0.35 * (1 - w.dim) + dust * 0.3 - w.dim * 0.2 - night * 0.12; eng.grade.sat = lerp(1.07, 0.94, w.dim);
  }
}
