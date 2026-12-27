import * as THREE from 'three';
import { Engine } from './render/engine.js';
import { World } from './world/world.js';
import * as layout from './world/layout.js';
import { loadModels, geo } from './core/assets.js';
import { Settings } from './core/settings.js';
import { Input } from './core/input.js';
import { Game } from './game/game.js';
import { Police } from './game/police.js';
import * as details from './world/details.js'; import * as signs from './world/signs.js';
import * as human from './game/human.js';
import { SEAT } from './game/carview.js';
import { PAINT } from './game/vehicles.js';
(async () => {
  const canvas = document.getElementById('c'), eng = new Engine(canvas), world = new World(eng), set = new Settings(), input = new Input(canvas, set);
  await loadModels(); for await (const [n] of world.build()) void n;
  const G = new Game(eng, world, set, input); G.use('police', new Police(G));
  // Prüfstand: Tasten setzen, Zeit weiterlaufen lassen, Bild rechnen
  window.CC = { top(x, z, w = 120, h = 300) { const y = layout.groundAt(x, z), c = eng.cam; G.camOverride = () => {}; G.begin(x, z, 0); G.player.hidden = true; G.pedK = 0; c.fov = 2 * Math.atan(w / 2 / h) * 180 / Math.PI * 1; c.up.set(0, 0, -1); c.position.set(x, y + h, z); c.lookAt(x, y, z); c.up.set(0, 1, 0); c.updateProjectionMatrix(); c.updateMatrixWorld(); return y; }, G, D: details, S: signs, THREE, eng, world, L: layout, human, geo, SEAT, PAINT, keys: {}, go(sec, keys = {}, o = {}) { const dt = o.dt || 1 / 30, n = Math.round(sec / dt), K = set.k; input.ui = false; input.raw.clear(); for (const k in keys) if (keys[k] && K[k]) input.raw.add(K[k]); for (let i = 0; i < n; i++) { input.update(dt); if (o.lx) input.lx += o.lx * dt; if (o.ly) input.ly += o.ly * dt; o.f?.(i * dt); G.update(dt); input.end(); } input.raw.clear(); }, look(px, py, pz, tx, ty, tz, fov = 60) { const c = eng.cam; c.fov = fov; c.position.set(px, py, pz); c.lookAt(tx, ty, tz); c.updateProjectionMatrix(); c.updateMatrixWorld(); }, orbit(a, d, h, fov = 45, ty = 1) { const P = G.player; this.look(P.x + Math.sin(P.yaw + a) * d, P.y + h, P.z + Math.cos(P.yaw + a) * d, P.x, P.y + ty, P.z, fov); G.camOverride = () => {}; }, free() { G.camOverride = null; }, shot() { G.update(1 / 60); G.render(1 / 60); const i = eng.r.info.render; return { calls: i.calls, tris: +(i.triangles / 1e6).toFixed(2), p: G.peds.list.length, v: G.veh.list.length }; } };
  document.getElementById('lade')?.remove(); window.READY = true;
})();
