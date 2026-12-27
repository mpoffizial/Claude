import * as THREE from 'three';
import { Engine } from './render/engine.js';
import { World } from './world/world.js';
(async () => {
  const canvas = document.getElementById('c'), eng = new Engine(canvas), world = new World(eng);
  const t0 = performance.now(); for await (const [n] of world.build()) console.log(n, Math.round(performance.now() - t0));
  window.CC = { THREE, eng, world, look(px, py, pz, tx, ty, tz, fov = 60) { const c = eng.cam; c.fov = fov; c.position.set(px, py, pz); c.lookAt(tx, ty, tz); c.updateProjectionMatrix(); c.updateMatrixWorld(); }, step(n = 1, dt = 1 / 60) { for (let i = 0; i < n; i++) world.update(dt, eng.cam); }, shot() { world.update(1 / 60, eng.cam); world.preRender(); eng.render(1 / 60); return { calls: eng.r.info.render.calls, tris: eng.r.info.render.triangles, parts: world.parts?.count }; } };
  window.READY = true;
})();
