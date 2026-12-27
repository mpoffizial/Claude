// Schnelltest: node tools/bake-test.mjs out.json kind:name[@1] ...
import { bakeAll } from './pool.mjs'; import fs from 'node:fs'; import { CARS } from './cars.mjs';
const out = process.argv[2], jobs = process.argv.slice(3).map(s => { const [k, r] = s.split(':'), [name, l] = r.split('@'); return { kind: k, name, lod: l ? 1 : 0 }; });
const res = await bakeAll(jobs); fs.writeFileSync(out, JSON.stringify(res));
fs.writeFileSync(out + '.meta', JSON.stringify(Object.fromEntries(Object.entries(CARS).map(([k, c]) => [k, { axles: c.axles, Rw: c.Rw, W: c.W, wheel: c.wheel, tw: c.tw, wx: c.wx, H: c.H }]))));
process.exit(0);
