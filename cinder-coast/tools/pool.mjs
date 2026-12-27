// Backt Modelle parallel in Worker-Threads. Auftrag: {name, kind: 'car'|'wheel'|..., lod}
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import os from 'node:os';
if (!isMainThread) {
  const { pack } = await import('./mesher.mjs');
  parentPort.on('message', async j => {
    const t = Date.now(); let mesh;
    if (j.kind === 'car') { const { bakeCar } = await import('./carkit.mjs'), { CARS } = await import('./cars.mjs'), S = CARS[j.name]; mesh = bakeCar(S, j.lod ? { cell: S.cell1 ?? 0.05, tris: S.tris1 ?? 2300, err: 0.006, lod: 1 } : S.bake || {}).mesh; }
    else if (j.kind === 'wheel') mesh = (await import('./wheels.mjs')).bakeWheel(j.name, j.lod);
    else mesh = await (await import(`./${j.kind}.mjs`)).bakeOne(j.name, j.lod);
    const list = Array.isArray(mesh) ? mesh : [[j.name + (j.lod ? '@1' : ''), mesh]];
    parentPort.postMessage({ ms: Date.now() - t, out: list.map(([n, m]) => { const p = pack(m); return [n, { ...p, bytes: p.bytes.toString('base64') }]; }) });
  });
}
export function bakeAll(jobs, log = true) {
  return new Promise((ok, err) => {
    const res = {}, q = jobs.slice(), n = Math.min(os.cpus().length, q.length); let left = q.length;
    for (let i = 0; i < n; i++) {
      const w = new Worker(new URL(import.meta.url)); let cur; const next = () => { cur = q.shift(); if (cur) w.postMessage(cur); else w.terminate(); };
      w.on('message', m => { for (const [k, v] of m.out) { res[k] = v; if (log) console.log(k.padEnd(16), String(v.t).padStart(6), 'tris', String(v.n).padStart(6), 'verts', String(v.bytes.length * 0.75 / 1024 | 0).padStart(4) + 'KB', m.ms + 'ms'); } if (!--left) ok(res); next(); });
      w.on('error', e => { console.error('Fehler bei', cur, e); err(e); }); next();
    }
  });
}
