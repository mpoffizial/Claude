// Modelle laden und bei Bedarf entpacken
import { decode, toGeometry, entpacken } from '../render/models.js';
export const M = { rec: new Map(), dec: new Map(), geo: new Map(), cars: {} };
export async function loadModels(onP) {
  let txt = null; if (globalThis.CC_MODELS) { const s = globalThis.CC_MODELS; delete globalThis.CC_MODELS; const L = Array.isArray(s) ? s : JSON.parse(s); for (const r of L) add(r); await aus(); onP?.(1); return; }
  const emb = globalThis.document?.getElementById('modelle'); if (emb) { onP?.(0.1); await new Promise(r => setTimeout(r, 20)); const b = atob(emb.textContent), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); emb.remove(); onP?.(0.5); const t = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).text(); for (const r of JSON.parse(t)) add(r); await aus(); onP?.(1); return; }
  const res = await fetch('models.json'); if (!res.ok) throw new Error('Modelle konnten nicht geladen werden (' + res.status + ')'); const tot = +res.headers.get('content-length') || 27353390;
  if (res.body?.getReader) { const rd = res.body.getReader(), parts = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onP?.(Math.min(0.99, n / tot)); } txt = await new Blob(parts).text(); } else txt = await res.text(); for (const r of JSON.parse(txt)) add(r); await aus(); onP?.(1);
}
const aus = async () => { const L = [...M.rec.values()]; for (let i = 0; i < L.length; i += 12) await Promise.all(L.slice(i, i + 12).map(entpacken)); };
const add = r => { if (r.id === '_meta') M.cars = r.cars; else M.rec.set(r.id, r); };
export function dec(id) { let d = M.dec.get(id); if (!d) { const r = M.rec.get(id); if (!r) throw new Error('Modell fehlt: ' + id); M.dec.set(id, d = decode(r)); } return d; }
export const has = id => M.rec.has(id);
export function geo(id, key = '', filter = null) { const k = id + '|' + key; let g = M.geo.get(k); if (!g) M.geo.set(k, g = toGeometry(dec(id), filter)); return g; }
