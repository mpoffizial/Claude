// Start: Laden mit echtem Fortschritt, Verdrahtung aller Teile, Hauptschleife, Grafikstufe messen, Auflösung nachführen
import { loecher } from './world/becken.js';
import { uR } from './render/scheiben.js';
import { copLook, castLook } from './game/looks.js';
import { U as ccU } from './render/mat.js';
import { Stadtleben } from './game/stadtleben.js';
import { Besatzung } from './game/besatzung.js';
import { Badegaeste } from './game/badegaeste.js';
import * as THREE from 'three';
import { Engine, PRESETS } from './render/engine.js';
import { World } from './world/world.js';
import * as layout from './world/layout.js';
import { loadModels, geo } from './core/assets.js';
import { ladeLeute, ladeBilder, warte } from './game/leute.js';
import { ladeFlaechen, flNotfall } from './render/flaechen.js';
import { ladeLaub } from './world/leaves.js';
import { ladeRaeume, raNotfall } from './render/raeume.js';
import { Settings } from './core/settings.js';
import { Input } from './core/input.js';
import { Game } from './game/game.js';
import { Police } from './game/police.js';
import { Marks } from './game/marks.js';
import { Items } from './game/items.js';
import { Flow } from './game/flow.js';
import { Places } from './game/places.js';
import { Missions } from './game/missions.js';
import { Acts } from './game/activities.js';
import { Nav } from './game/nav.js';
import { Demo } from './game/demo.js';
import { UI } from './ui/ui.js';
import { IslandMap, MB } from './ui/map.js';
import { uKarte, uKarteB } from './render/carMaterial.js';
import { Touch } from './ui/touch.js';
import { Menu } from './ui/menu.js';
import { Phone } from './ui/phone.js';
import { Photo } from './ui/photo.js';
import { Tips } from './ui/tips.js';
import { Audio } from './core/audio.js';
import * as details from './world/details.js';
import { breakables } from './world/props.js';
import { SEAT } from './game/carview.js';
import { PAINT } from './game/vehicles.js';
import { clamp, damp } from './core/math.js';
const $ = id => document.getElementById(id), Q = new URLSearchParams(location.search), TEST = Q.has('test');
const LADE = ['V schaltet jederzeit zwischen First Person und Third Person um.', 'Neuer Lack in der Garage Zündpunkt, und die Streifen erkennen deinen Wagen nicht mehr.', 'Nasse Straßen verlängern den Bremsweg. Die Polizei bremst auch schlecht.', 'Wer geduckt kommt, wird später gehört.', 'Auf der Insel liegen dreißig Obsidiane. Einer davon liegt dort, wo es am heißesten ist.', 'Rosa Tavares fährt seit vierzig Jahren unfallfrei. Sagt Rosa Tavares.', 'Ein Wagen auf dem Stellplatz deiner Wohnung gehört dir.'];
let pos = 0; const paintBar = () => { const b = $('bahn'), p = $('proz'); if (b) b.style.transform = `scaleX(${pos})`; if (p) p.textContent = `${Math.round(pos * 100)} %`; };
const next = () => new Promise(r => { let d = false; const f = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(() => setTimeout(f, 0)); setTimeout(f, 60); });
const step = async (k, t) => { pos = Math.max(pos, k); paintBar(); if (t && $('schritt')) $('schritt').textContent = t; await next(); };
const fail = (h, t) => { const l = $('lade'); if (!l) return; l.classList.remove('weg'); l.innerHTML = `<h1>Cinder<br>Coast</h1><p class="tipp"></p><p><button type="button" class="knopf">Neu laden</button></p>`; l.querySelector('.tipp').textContent = h + ' ' + t; l.querySelector('button').onclick = () => location.reload(); };
// Fehlt ein Bild oder reicht der Grafikspeicher nicht, läuft das Spiel mit schlichten Flächen weiter
const notfall = f => e => { console.warn('Ersatzbilder:', e); f(); };
async function start(data = {}) {
  const canvas = $('c'), root = $('wurzel'); let ti = Math.floor(Math.random() * LADE.length); const tip = () => { const e = $('tipp'); if (e) e.textContent = LADE[ti++ % LADE.length]; }; tip(); const tt = setInterval(tip, 5200); let eng;
  try { eng = new Engine(canvas); if (!eng.r.capabilities.isWebGL2 && !eng.r.getContext().texStorage2D) throw new Error('WebGL 2 fehlt'); } catch (e) { console.error(e); clearInterval(tt); fail('Dieser Browser kann die 3D-Grafik nicht starten.', 'Schalte die Hardwarebeschleunigung in den Browser-Einstellungen ein oder nimm einen aktuellen Browser.'); return; }
  try {
    const set = new Settings(), input = new Input(canvas, set), world = new World(eng); await step(0.01, 'Modelle werden geladen'); const malen = (a, b) => k => { pos = Math.max(pos, a + k * (b - a)); paintBar(); }; await loadModels(malen(0.01, 0.17)); await step(0.17, 'Leute ziehen sich an'); await ladeLeute(malen(0.17, 0.2)); { const v = set.v.preset, klein = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 820; await ladeBilder(eng, TEST ? Q.get('q') || 'hoch' : v === 'auto' ? (klein ? 'mittel' : 'hoch') : v, malen(0.2, 0.25)); const q = TEST ? Q.get('q') || 'hoch' : v === 'auto' ? (klein ? 'mittel' : 'hoch') : v; await step(0.25, 'Straßen werden gepflastert'); await ladeFlaechen(eng, q, malen(0.25, 0.29)).catch(notfall(flNotfall)); await step(0.29, 'Bäume werden gepflanzt'); await ladeLaub(eng, q, malen(0.29, 0.295)); await step(0.295, 'Läden räumen ein'); await ladeRaeume(eng, q, malen(0.295, 0.31)).catch(notfall(raNotfall)); } await step(0.3, 'Himmel');
    for await (const [n, k] of world.build()) await step(0.3 + k * 0.48, n);
    const map = new IslandMap(Math.min(1, eng.r.capabilities.maxTextureSize / 4096)); await step(0.79, 'Karte wird gezeichnet'); await map.paint(k => step(0.79 + k * 0.08)); { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(map.c, 0, 0, 1024, 1024); const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.colorSpace = THREE.SRGBColorSpace; uKarte.value = t; uKarteB.value.set(MB.x0, MB.z0, MB.w, MB.h); } await document.fonts?.ready;
    const G = new Game(eng, world, set, input), audio = G.audio = new Audio(G); { let t = performance.now(); if (!TEST || Q.has('ton')) for (const k of audio.prep()) if (performance.now() - t > 40) { await step(0.88 + k * 0.04, 'Klänge werden berechnet'); t = performance.now(); } } await step(0.92, 'Leute steigen aus dem Bus'); G.use('police', new Police(G)); G.use('marks', new Marks(G)); G.use('items', new Items(G)); const flow = new Flow(G); G.use('places', new Places(G)); G.use('missions', new Missions(G)); G.use('acts', new Acts(G)); G.use('nav', new Nav(G)); G.use('flow', flow); G.use('leben', new Stadtleben(G)); G.use('besatzung', new Besatzung(G)); G.use('badegaeste', new Badegaeste(G));
    const ui = new UI(G, root, map), touch = new Touch(G, root), menu = new Menu(G, root, map), phone = new Phone(G, root); void new Photo(G, root); const demo = new Demo(G), tips = new Tips(G); G.touchFigure = () => { ui.wepId = null; };
    input.onUnlock = () => { if (!menu.open && !G.photo) menu.pause(); }; input.onBlur = () => { if (!TEST && !menu.open && !G.photo && !G.demo && !G.cut) menu.pause(); };
    document.addEventListener('visibilitychange', () => { G.audio.hidden(document.hidden); if (document.hidden && !menu.open && !G.demo && !G.photo && !TEST) menu.pause(); }); for (const e of ['pointerdown', 'keydown', 'touchend']) addEventListener(e, () => G.audio.unlock(), { passive: true });
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); G.dead = true; fail('Die Grafik wurde unterbrochen.', 'Das passiert, wenn der Speicher der Grafikkarte knapp wird. Dein automatischer Spielstand ist noch da.'); });
    // Grafikstufe: ein paar Bilder ohne Bildschirmtakt rendern und stoppen
    const bench = () => { const gl = eng.r.getContext(), px = new Uint8Array(4), T = []; for (let i = 0; i < 6; i++) { const t = performance.now(); G.render(0.016); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); T.push(performance.now() - t); } T.sort((a, b) => a - b); return T[2]; };
    demo.on(); G.update(0.016); await step(0.93, 'Grafik wird abgestimmt'); if (!TEST) { G.render(0.016); await step(0.96); } if (set.v.preset === 'auto') { if (TEST) G.autoP = Q.get('q') || 'hoch'; else { const phone0 = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 820; const m = bench(); G.autoP = m > 30 ? 'niedrig' : m > 11 || phone0 ? 'mittel' : m > 4.2 ? 'hoch' : 'ultra'; } G.applySettings(); } await step(0.98, 'Fast da');
    // ---- Hauptschleife ----
    let last = performance.now(), fA = 1 / 60, okT = 0, badT = 0, hold = 0, err = 0, lowT = 0; const v = set.v;
    const pace = dt => { if (dt > 0.2) return; fA = damp(fA, dt, 1.6, dt); const goal = 1 / v.fpsGoal; if (!v.dynres) { if (eng.dyn !== 1) eng.dyn = 1; return; } hold -= dt; if (fA > goal * 1.16) { okT = 0; badT += dt; if (badT > 0.9) { badT = 0; if (eng.dyn > 0.56) { eng.dyn = Math.max(0.55, eng.dyn - clamp((fA / goal - 1) * 0.16, 0.04, 0.12)); hold = 14; } } if (v.preset === 'auto' && eng.dyn < 0.6 && fA > 1 / 34) { lowT += dt; if (lowT > 7) { lowT = 0; const L = Object.keys(PRESETS), i = L.indexOf(G.autoP); if (i > 0) { G.autoP = L[i - 1]; eng.dyn = 0.8; G.applySettings(); ui.toast('Grafik auf ' + { niedrig: 'Niedrig', mittel: 'Mittel', hoch: 'Hoch' }[G.autoP] + ' gestellt, damit es flüssig läuft'); } } } } else { badT = 0; lowT = Math.max(0, lowT - dt); if (fA < goal * 1.05 && eng.dyn < 1 && hold < 0) { okT += dt; if (okT > 4) { okT = 0; eng.dyn = Math.min(1, eng.dyn + 0.06); hold = 5; } } } };
    const keys = () => { if (input.ui || G.demo) return; if (input.hit('pause')) { menu.pause(); return; } if (G.cut) return; if (input.hit('map')) menu.pause('karte'); else if (input.hit('phone')) phone.toggle(); else if (input.hit('photo')) G.photoMode(); else if (input.hit('radio')) G.audio.nextStation(1); };
    const tick = dt => { input.update(dt); keys(); menu.update(dt); if (G.paused) { G.audio.update(dt); if (G.redraw > 0) { G.redraw--; G.look(0.001); G.render(0.016); } input.end(); return; } G.update(dt); ui.wheel(dt); ui.update(dt); tips.update(dt); touch.update(); audio.update(dt); G.render(dt); input.end(); };
    const frame = now => { if (G.dead) return; requestAnimationFrame(frame); let dt = (now - last) / 1000; last = now; if (dt <= 0) return; pace(dt); dt = Math.min(dt, 0.12); try { tick(dt); err = Math.max(0, err - 0.02); } catch (e) { if (err++ < 5) console.error(e); if (err > 40) { G.dead = true; fail('Im Spiel ist ein Fehler aufgetreten.', String(e.message || e)); } } };
    if (TEST) bench2(G, { ui, touch, menu, phone, demo, tips, map, tick }); else requestAnimationFrame(t => { last = t; frame(t); });
    window.claude?.hot?.snapshot?.(() => ({ stand: G.demo ? null : flow.pack() })); menu.title(); ui.fade(false, 1.2); clearInterval(tt); await step(1, 'Bereit'); const l = $('lade'); if (l) { l.classList.add('weg'); setTimeout(() => { if (l.classList.contains('weg')) l.style.display = 'none'; }, 700); } if (data.stand) { menu.closeAll(); demo.off(); flow.load(data.stand); ui.show(true); } window.READY = true;
  } catch (e) { console.error(e); clearInterval(tt); fail('Beim Laden ist etwas schiefgegangen.', String(e.message || e)); if (TEST) throw e; }
}
// Prüfstand (?test=1): Tasten setzen, Zeit weiterlaufen lassen, Bild rechnen
function bench2(G, X) {
  const { eng, world, input, set } = G; window.CC = { loecher, uR, looks: { copLook, castLook }, ...X, U: ccU, breakables, warte, D: details, THREE, eng, world, L: layout, geo, SEAT, PAINT, G, keys: {},
    top(x, z, w = 120, h = 300) { const y = layout.groundAt(x, z), c = eng.cam; G.camOverride = () => {}; G.begin(x, z, 0); G.player.hidden = true; G.pedK = 0; c.fov = 2 * Math.atan(w / 2 / h) * 180 / Math.PI; c.up.set(0, 0, -1); c.position.set(x, y + h, z); c.lookAt(x, y, z); c.up.set(0, 1, 0); c.updateProjectionMatrix(); c.updateMatrixWorld(); return y; },
    play(who = 'nika', view = 'dritte', x, z, yaw) { X.menu.closeAll(); X.demo.off(); G.flow.newGame(who, view); X.ui.show(true); G.ui.fade(false, 0); document.getElementById('lade')?.remove(); if (x !== undefined) G.begin(x, z, yaw || 0); input.ui = false; },
    go(sec, keys = {}, o = {}) { const dt = o.dt || 1 / 30, n = Math.round(sec / dt), K = set.k; if (!o.ui) input.ui = false; input.raw.clear(); for (const k in keys) if (keys[k] && K[k]) input.raw.add(K[k]); for (let i = 0; i < n; i++) { input.update(dt); X.menu.update(dt); if (o.lx) input.lx += o.lx * dt; if (o.ly) input.ly += o.ly * dt; o.f?.(i * dt); G.update(dt); X.ui.wheel(dt); X.ui.update(dt); X.tips.update(dt); X.touch.update(); input.end(); } input.raw.clear(); },
    async run(sec, keys = {}, o = {}) { const dt = o.dt || 1 / 20; for (let t = 0; t < sec; t += dt * 10) { this.go(dt * 10, keys, { ...o, dt }); await new Promise(r => setTimeout(r, 0)); } },
    look(px, py, pz, tx, ty, tz, fov = 60) { const c = eng.cam; c.fov = fov; c.position.set(px, py, pz); c.lookAt(tx, ty, tz); c.updateProjectionMatrix(); c.updateMatrixWorld(); }, orbit(a, d, h, fov = 45, ty = 1) { const P = G.player; this.look(P.x + Math.sin(P.yaw + a) * d, P.y + h, P.z + Math.cos(P.yaw + a) * d, P.x, P.y + ty, P.z, fov); G.camOverride = () => {}; }, free() { G.camOverride = null; },
    async shot(real) { await warte(); eng.bel.sofort = 2; world.water.force = !real; G.update(1 / 60); X.ui.update(1 / 60); if (world.env.wet > 0.02 && eng.q.nass) G.render(1 / 60); G.render(1 / 60); const i = eng.r.info.render; return { calls: i.calls, tris: +(i.triangles / 1e6).toFixed(2), p: G.peds.list.length, v: G.veh.list.length }; } }; }
if (window.claude?.hot?.ready) window.claude.hot.ready(start); else start(window.claude?.hot?.data ?? {});
