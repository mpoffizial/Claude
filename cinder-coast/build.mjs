// Baut das Spiel: dist/index.html + style.css + game.js + models.json (Web) und dist/cinder-coast.html (eine Datei, läuft ohne Internet)
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const root = path.dirname(new URL(import.meta.url).pathname), rd = p => fs.readFileSync(path.join(root, p), 'utf8');
const font = (fam, dir, w) => `@font-face{font-family:"${fam}";font-weight:${w};font-display:block;src:url(data:font/woff2;base64,${fs.readFileSync(path.join(root, `node_modules/@fontsource/${dir}/files/${dir}-latin-${w}-normal.woff2`)).toString('base64')}) format("woff2")}`;
export const css = () => [font('Sofia Sans Extra Condensed', 'sofia-sans-extra-condensed', 900), font('Sofia Sans Extra Condensed', 'sofia-sans-extra-condensed', 800), font('Sofia Sans Semi Condensed', 'sofia-sans-semi-condensed', 700), font('Sofia Sans Semi Condensed', 'sofia-sans-semi-condensed', 800)].join('\n') + '\n' + rd('src/ui/style.css');
export const bundle = async (o = {}) => (await build({ entryPoints: [path.join(root, 'src/main.js')], bundle: true, write: false, format: 'iife', target: 'es2022', logLevel: 'error', legalComments: 'none', ...o })).outputFiles[0].text;
if (process.argv[1] && path.resolve(process.argv[1]) === path.join(root, 'build.mjs')) {
  const js = await bundle({ minify: true }), st = css(), html = rd('index.html'), models = fs.readFileSync(path.join(root, 'src/generated/models.json')); fs.mkdirSync(path.join(root, 'dist'), { recursive: true }); const w = (n, d) => { fs.writeFileSync(path.join(root, 'dist', n), d); console.log(n.padEnd(20), (Buffer.byteLength(d) / 1e6).toFixed(2) + ' MB'); };
  w('style.css', st); w('game.js', js); w('models.json', models); w('index.html', html.replace('<script type="module" src="game.js"></script>', '<script src="game.js"></script>'));
  // eine Datei: Modelle komprimiert eingebettet
  const z = zlib.gzipSync(models, { level: 9 }).toString('base64'), safe = js.replace(/<\/script/gi, '<\\/script'); w('cinder-coast.html', html.replace('<link rel="stylesheet" href="style.css">', () => `<style>${st}</style>`).replace('<script type="module" src="game.js"></script>', () => `<script id="modelle" type="application/octet-stream">${z}</script>\n<script>${safe}</script>`));
}
