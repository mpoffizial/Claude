import * as THREE from 'three';
import { Engine } from './render/engine.js';
import { World } from './world/world.js';
import * as layout from './world/layout.js';
import { loadModels, geo } from './core/assets.js';
import * as human from './game/human.js';
import { weaponMaterial } from './render/weaponMaterial.js';
(async () => {
  const canvas = document.getElementById('c'), eng = new Engine(canvas), world = new World(eng);
  const t0 = performance.now(); await loadModels(); console.log('Modelle', Math.round(performance.now() - t0)); for await (const [n] of world.build()) console.log(n, Math.round(performance.now() - t0));
  window.CC = { THREE, eng, world, L: layout, human, geo, weaponMaterial, eye(x, z, yaw, h = 1.7, pitch = 0, fov = 65) { const y = layout.groundAt(x, z) + h; this.look(x, y, z, x + Math.sin(yaw) * 10, y + Math.tan(pitch) * 10, z + Math.cos(yaw) * 10, fov); }, look(px, py, pz, tx, ty, tz, fov = 60) { const c = eng.cam; c.fov = fov; c.position.set(px, py, pz); c.lookAt(tx, ty, tz); c.updateProjectionMatrix(); c.updateMatrixWorld(); }, step(n = 1, dt = 1 / 60) { for (let i = 0; i < n; i++) world.update(dt, eng.cam); }, shot() { world.update(1 / 60, eng.cam); world.preRender(); eng.render(1 / 60); return { calls: eng.r.info.render.calls, tris: eng.r.info.render.triangles, parts: world.parts?.count }; } };
  window.READY = true;
})();
