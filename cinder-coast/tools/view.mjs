// Rendert Modelle in ein Bild: node tools/view.mjs <models.json> <out.png> <script-datei.js>
import { build } from 'esbuild'; import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [json, out, script] = process.argv.slice(2), dir = path.dirname(new URL(import.meta.url).pathname);
const b = await build({ entryPoints: [dir + '/viewer/viewer.js'], bundle: true, write: false, format: 'iife', logLevel: 'error' });
const br = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await br.newPage({ viewport: { width: 1500, height: 1000 } });
pg.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) console.log(m.type(), m.text().slice(0, 1500)); }); pg.on('pageerror', e => console.log('PAGEERR', e.message));
await pg.setContent('<!doctype html><body></body>'); await pg.addScriptTag({ content: b.outputFiles[0].text });
await pg.evaluate(m => { window.MODELS = m; }, JSON.parse(fs.readFileSync(json)));
if (fs.existsSync(json + '.meta')) await pg.evaluate(m => { window.META = m; }, JSON.parse(fs.readFileSync(json + '.meta')));
await pg.evaluate(fs.readFileSync(script, 'utf8')); await pg.screenshot({ path: out }); await br.close();
