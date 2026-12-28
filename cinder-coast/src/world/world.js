// Die Welt: setzt Himmel, Gelände, Wasser, Straßen, Gebäude und Ausstattung zusammen
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { noiseTexture } from '../render/textures.js';
import { Sky } from './sky.js';
import { Terrain } from './terrain.js';
import { Water } from './water.js';
import { buildRoads, buildBlocks, Mesher } from './roads.js';
import { buildFreibad } from './freibad.js';
import { buildFacades } from './facade.js';
import { Env } from './env.js';
import { Parts, partA2C } from '../render/parts.js';
import { buildSigns } from './signs.js';
import { buildDetails } from './details.js';
import { buildProps, buildFlags, uSig } from './props.js';
import { radName } from './layout.js';
import { LampMap } from './lamps.js';
import { Veg } from './veg.js';
import { landBuildings, buildLandmarks, tickLandmarks, hafen } from './landmarks.js';
import { uAtlas } from '../render/parts.js';
import { Spiegel } from '../render/spiegel.js';
import { groundAt } from './layout.js';
import { Moebel } from '../render/moebel.js';
import { moebelbild } from '../render/moebelbild.js';
import { Fontaenen } from './fontaene.js';
import { Becken, lochen } from './schwimmbad.js';
import { Schein, uDunst } from '../render/schein.js';
import { clamp } from '../core/math.js';
export class World {
  constructor(eng) { this.eng = eng; this.scene = eng.scene; U.uNoise.value = noiseTexture(); this.sky = new Sky(eng.r); this.scene.add(this.sky.dome); this.sky.dome.layers.enable(3); this.spiegel = new Spiegel(this.sky); this.sp = this.sky.dome.position.clone(); this.env = new Env(eng, this.sky); this.cells = []; this.tick = []; }
  // Aufbau in Schritten, damit der Ladebalken echte Fortschritte zeigt
  async *build() {
    const S = this.scene; await buildSigns(this.eng.q.half, j => radName(j)); moebelbild(this.eng.q.half); const P = this.parts = new Parts(), F = P.moebel = this.moebel = new Moebel(); yield ['Gelände', 0.1]; this.terrain = new Terrain(S); yield ['Meer', 0.2]; this.water = new Water(S, this.terrain, this.sky, this.eng); yield ['Straßen', 0.3]; this.roads = buildRoads(S); yield ['Gehwege', 0.4]; this.blocks = buildBlocks(S); this.freibad = buildFreibad(S, this.blocks[0].material, Mesher); yield ['Häuser', 0.5]; landBuildings(); this.fac = buildFacades(S); yield ['Balkone und Schilder', 0.6]; buildDetails(P, F); this.fac.eintragen(); yield ['Straßenmöbel', 0.68]; buildProps(P, S, F); yield ['Wahrzeichen', 0.71]; buildLandmarks(P, S); hafen.h.bauen(); this.water.segler = this.hafen = hafen.h; buildFlags(P, S, F); yield ['Bauteile', 0.74];
    P.build(S); this.cells.push(P); F.build(S); this.fontaenen = new Fontaenen(S); lochen(this.blocks); this.becken = new Becken(S); this.eng.regen.merke(S, [this.moebel.g]); yield ['Pflanzen', 0.86]; this.veg = new Veg(S, this.terrain);
    this.lamps = new LampMap(this.eng.r, this.terrain); yield ['Fertig', 1];
  }
  update(dt, cam) { const q = this.eng.q; U.uUhr.value = this.env.time; partA2C(this.parts, q.msaa > 0); U.uFocus.value.copy(this.focus || cam.position); this.env.update(dt, cam); uSig.value = U.uTime.value; this.lamps.update(); this.terrain.update(cam.position, q.view); for (const c of this.cells) c.update(cam.position, q.view); this.moebel.update(cam, q); this.hoefe(cam.position); uDunst.value = clamp(this.env.w.rain * 0.55 + (this.env.w.fog - 1) * 0.03); this.glanz(cam.position); tickLandmarks(dt, cam.position, this.env.night); this.fontaenen.update(cam, this.env); this.becken.update(this.spieler, dt, cam, this.env); this.hafen?.update(dt, cam, this.env.night, q.view); this.veg?.update(cam.position, q.veg, this.eng); for (const f of this.tick) f(dt, cam); this.water.update(cam.position, U.uTime.value, this.env.keyPow); this.water.u.uAmb.value.copy(this.env.amb).multiplyScalar(0.9); }
  // Lichtschein um die Laternen in Kameranähe; nur neu sortieren, wenn die Kamera gewandert ist
  hoefe(c) { const F = this.moebel, S = this.hof ||= new Schein(this.scene, 700, { refl: 1 }), n = this.env.night > 0.04 ? 1 : 0; if (F.neuHof || !this.hofL) { F.neuHof = 0; this.hofL = F.hoefe(); this.hofP = null; } const p = this.hofP; if (p && p[3] === n && Math.abs(c.x - p[0]) + Math.abs(c.z - p[2]) < 12) return; this.hofP = [c.x, c.y, c.z, n]; S.begin(); if (n) for (const [x, y, z, g, b, r, gr, bl, i] of this.hofL) { const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 420 * 420 || !F.L[i].vis) continue; S.add(x, y, z, g * 1.5, 0, -1, 0, b, r * 4.2, gr * 4.2, bl * 4.2); } S.end(); }
  // Glanzbahnen auf Nässe: die acht nächsten brennenden Laternen, die fernste davon blendet aus
  glanz(c) { const P = U.uLaP.value, C = U.uLaC.value, an = this.env.night > 0.02 && U.uWet.value > 0.02 && this.hofL; if (!an) { if (C[0].x) for (const v of C) v.set(0, 0, 0); return; } const N = this.glN ||= []; if (!this.glP || Math.abs(c.x - this.glP.x) + Math.abs(c.z - this.glP.z) > 1.5 || this.glF !== this.moebel.neuHof) { this.glP = { x: c.x, z: c.z }; this.glF = this.moebel.neuHof; N.length = 0; for (const l of this.hofL) { const d = (l[0] - c.x) ** 2 + (l[2] - c.z) ** 2; if (d < 9000 && this.moebel.L[l[8]].vis) N.push([d, l]); } N.sort((a, b) => a[0] - b[0]); N.length = Math.min(N.length, 9); }
    const w = Math.sqrt(N.length > 8 ? N[8][0] : 9000); for (let i = 0; i < 8; i++) { const l = N[i]?.[1]; if (!l) { C[i].set(0, 0, 0); continue; } const d = Math.hypot(l[0] - c.x, l[2] - c.z), h = clamp(l[1] - groundAt(l[0], l[2]), 2, 12), k = 5 * h * h * clamp((w - d) / (w * 0.2)); P[i].set(l[0], l[1], l[2], l[4]); C[i].set(l[5] * k, l[6] * k, l[7] * k); } }
  preRender(halb) { this.eng.regen.update(this.eng.cam.position); this.water.spuren.bild(); this.sky.wolken.update(Math.min(U.uTime.value - (this.woT ?? U.uTime.value), 5), this.eng.cam.position, this.eng.q.wolken ?? 2); this.woT = U.uTime.value; if (this.env.frisch) { this.env.frisch = 0; this.sky.renderEnv(this.eng.scene); } const f = this.focus || this.eng.cam.position, y = groundAt(f.x, f.z, f.y + 1), o = Math.max(0, f.y - y); if (!halb) this.spiegel.update(this.eng, this.sp.set(f.x, f.y + (o > 3 ? 0 : 1.5), f.z), y, this.water.force); this.water.reflect(this.eng, this.eng.q.water > 1 && this.eng.cam.position.y > 0.2); }
}
