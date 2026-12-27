// Backt alle Modelle (Autos, Räder, Innenraum, Figuren, Waffen) nach src/generated/models.json – ein Datensatz je Zeile.
// Aufruf: node tools/bake.mjs [nur diese Arten, z. B. car wheel]
import fs from 'node:fs'; import { bakeAll } from './pool.mjs'; import { CARS } from './cars.mjs'; import { WHEELS } from './wheels.mjs'; import { INTERIOR } from './interior.mjs'; import { PEOPLE } from './people.mjs'; import { WEAPON_JOBS } from './weapons.mjs';
const out = new URL('../src/generated/models.json', import.meta.url), only = process.argv.slice(2), jobs = []; const add = (kind, names, lods = [0, 1]) => { if (!only.length || only.includes(kind)) for (const l of lods) for (const name of names) jobs.push({ kind, name, lod: l }); };
add('car', Object.keys(CARS)); add('wheel', WHEELS); add('interior', INTERIOR, [0]); add('people', PEOPLE); add('weapons', WEAPON_JOBS, [0]); add('weapons', WEAPON_JOBS.filter(n => /^(korv|basalt|wespe|brandung|falke|habicht|nebel|krater)(\.slide|\.mag)?$/.test(n)), [1]);
jobs.sort((a, b) => (a.kind === 'car' && !a.lod ? 0 : 1) - (b.kind === 'car' && !b.lod ? 0 : 1));
const pre = { car: '', wheel: 'rad.', interior: 'in.', people: '', weapons: 'w.' };
const all = fs.existsSync(out) ? Object.fromEntries(JSON.parse(fs.readFileSync(out)).map(m => [m.id, m])) : {};
const meta = { id: '_meta', cars: Object.fromEntries(Object.entries(CARS).map(([k, c]) => [k, { axles: c.axles, Rw: c.Rw, W: c.W, wheel: c.wheel, tw: c.tw, wx: c.wx, H: c.H }])) };
const save = () => fs.writeFileSync(out, '[\n' + [meta, ...Object.values(all).filter(m => m.id !== '_meta')].map(m => JSON.stringify(m)).join(',\n') + '\n]\n');
const t = Date.now(); for (const kind of Object.keys(pre)) { const js = jobs.filter(j => j.kind === kind); if (!js.length) continue; const r = await bakeAll(js, false); for (const k in r) all[pre[kind] + k] = { id: pre[kind] + k, ...r[k] }; save(); console.log(kind.padEnd(9), js.length, 'Netze', ((Date.now() - t) / 1000).toFixed(1) + ' s'); }
console.log('Modelle:', Object.keys(all).length, ' Größe:', (fs.statSync(out).size / 1048576).toFixed(2), 'MB'); process.exit(0);
