// Die Welt: setzt Himmel, Gelände, Wasser, Straßen, Gebäude und Ausstattung zusammen
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { noiseTexture } from '../render/textures.js';
import { Sky } from './sky.js';
import { Terrain } from './terrain.js';
import { Water } from './water.js';
import { buildRoads, buildBlocks } from './roads.js';
import { buildFacades } from './facade.js';
import { Env } from './env.js';
import { Parts, partA2C } from '../render/parts.js';
import { buildSigns } from './signs.js';
import { buildDetails } from './details.js';
import { buildProps, buildFlags, uSig } from './props.js';
import { radName } from './layout.js';
import { LampMap } from './lamps.js';
import { Veg } from './veg.js';
import { landBuildings, buildLandmarks, tickLandmarks } from './landmarks.js';
import { uAtlas } from '../render/parts.js';
import { Spiegel } from '../render/spiegel.js';
import { groundAt } from './layout.js';
import { Moebel } from '../render/moebel.js';
import { moebelbild } from '../render/moebelbild.js';
export class World {
  constructor(eng) { this.eng = eng; this.scene = eng.scene; U.uNoise.value = noiseTexture(); this.sky = new Sky(eng.r); this.scene.add(this.sky.dome); this.sky.dome.layers.enable(3); this.spiegel = new Spiegel(this.sky); this.sp = this.sky.dome.position.clone(); this.env = new Env(eng, this.sky); this.cells = []; this.tick = []; }
  // Aufbau in Schritten, damit der Ladebalken echte Fortschritte zeigt
  async *build() {
    const S = this.scene; await buildSigns(this.eng.q.half, j => radName(j)); moebelbild(this.eng.q.half); const P = this.parts = new Parts(), F = P.moebel = this.moebel = new Moebel(); yield ['Gelände', 0.1]; this.terrain = new Terrain(S); yield ['Meer', 0.2]; this.water = new Water(S, this.terrain, this.sky); yield ['Straßen', 0.3]; this.roads = buildRoads(S); yield ['Gehwege', 0.4]; this.blocks = buildBlocks(S); yield ['Häuser', 0.5]; landBuildings(); this.fac = buildFacades(S); yield ['Balkone und Schilder', 0.6]; buildDetails(P, F); this.fac.eintragen(); yield ['Straßenmöbel', 0.68]; buildProps(P, S, F); yield ['Wahrzeichen', 0.71]; buildLandmarks(P, S); buildFlags(P, S, F); yield ['Bauteile', 0.74];
    P.build(S); this.cells.push(P); F.build(S); yield ['Pflanzen', 0.86]; this.veg = new Veg(S, this.terrain);
    this.lamps = new LampMap(this.eng.r, this.terrain); yield ['Fertig', 1];
  }
  update(dt, cam) { const q = this.eng.q; partA2C(this.parts, q.msaa > 0); U.uFocus.value.copy(this.focus || cam.position); this.env.update(dt, cam); uSig.value = U.uTime.value; this.lamps.update(); this.terrain.update(cam.position, q.view); for (const c of this.cells) c.update(cam.position, q.view); this.moebel.update(cam.position, q); tickLandmarks(dt, cam.position, this.env.night); this.veg?.update(cam.position, q.veg, this.eng); for (const f of this.tick) f(dt, cam); this.water.update(cam.position, U.uTime.value, this.env.keyPow); this.water.u.uAmb.value.copy(this.env.amb).multiplyScalar(0.9); }
  preRender(halb) { const f = this.focus || this.eng.cam.position, y = groundAt(f.x, f.z, f.y + 1), o = Math.max(0, f.y - y); if (!halb) this.spiegel.update(this.eng, this.sp.set(f.x, f.y + (o > 3 ? 0 : 1.5), f.z), y, this.water.force); this.water.reflect(this.eng, this.eng.q.water > 1 && this.eng.cam.position.y > 0.2); }
}
