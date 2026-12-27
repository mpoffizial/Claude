// Entpackt die gebackenen Modelle (siehe tools/mesher.mjs: pack) in BufferGeometries.
import * as THREE from 'three';
// Format 2 (tools/autos/pack.py): Differenzen in Byte-Ebenen, vorher per Deflate gepackt; entpacken() läuft einmal beim Laden
const b64 = t => { const a = atob(t), u = new Uint8Array(a.length); for (let i = 0; i < a.length; i++) u[i] = a.charCodeAt(i); return u; };
export async function entpacken(m) { if (!m.z || typeof m.bytes !== 'string') return m; m.bytes = new Uint8Array(await new Response(new Blob([b64(m.bytes)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); return m; }
function decode2(m) {
  const b = m.bytes, n = m.n, T = m.t * 3; let o = 0; const spalte = bits => { const a = new Int32Array(n), hi = bits > 8; let v = 0; for (let i = 0; i < n; i++) { const z = b[o + i] | (hi ? b[o + n + i] << 8 : 0); v += z & 1 ? -((z + 1) >> 1) : z >> 1; a[i] = v; } o += hi ? n * 2 : n; return a; };
  const pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3); for (let a = 0; a < 3; a++) { const c = spalte(16), l = m.lo[a], k = (m.hi[a] - l) / 65535; for (let i = 0; i < n; i++) pos[i * 3 + a] = l + (c[i] & 65535) * k; }
  const X = spalte(16), Y = spalte(16), wrap = v => (v << 16) >> 16; for (let i = 0; i < n; i++) { let x = wrap(X[i]) / 2047, y = wrap(Y[i]) / 2047, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const ox = x; x = (1 - Math.abs(y)) * (ox >= 0 ? 1 : -1); y = (1 - Math.abs(ox)) * (y >= 0 ? 1 : -1); } const l = Math.hypot(x, y, z) || 1; nrm[i * 3] = x / l; nrm[i * 3 + 1] = y / l; nrm[i * 3 + 2] = z / l; }
  const mat = b.slice(o, o += n), byte = () => { const c = spalte(8), u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = c[i] & 255; return u; }, ao = byte(); let gl = null; if (m.gl) { const u = byte(), v = byte(); gl = new Uint8Array(n * 2); for (let i = 0; i < n; i++) { gl[i * 2] = u[i]; gl[i * 2 + 1] = v[i]; } }
  const idx = n > 65535 ? new Uint32Array(T) : new Uint16Array(T); let h = 0; for (let i = 0; i < T; i++) { const c = b[o + i] | b[o + T + i] << 8 | b[o + 2 * T + i] << 16, v = h - c; idx[i] = v; if (c === 0) h++; } return { n, pos, nrm, mat, ao, skin: null, gl, idx };
}
export function decode(m) {
  if (m.z) return decode2(m);
  const bin = typeof m.bytes === 'string' ? Uint8Array.from(atob(m.bytes), c => c.charCodeAt(0)).buffer : m.bytes;
  const n = m.n, T = m.t * 3; let o = 0;
  const P = new Uint16Array(bin.slice(o, o += n * 6)), N = new Int16Array(bin.slice(o, o += n * 4)), M = new Uint8Array(bin.slice(o, o += n)), A = new Uint8Array(bin.slice(o, o += n));
  const S = m.skin ? new Uint8Array(bin.slice(o, o += n * 8)) : null;
  const Gl = m.gl ? new Uint8Array(bin.slice(o, o += n * 2)) : null;
  const I = m.wide ? new Uint32Array(bin.slice(o, o += T * 4)) : new Uint16Array(bin.slice(o, o += T * 2));
  const pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    for (let a = 0; a < 3; a++) pos[i * 3 + a] = m.lo[a] + P[i * 3 + a] / 65535 * (m.hi[a] - m.lo[a]);
    let x = N[i * 2] / 32767, y = N[i * 2 + 1] / 32767, z = 1 - Math.abs(x) - Math.abs(y);
    if (z < 0) { const ox = x; x = (1 - Math.abs(y)) * (ox >= 0 ? 1 : -1); y = (1 - Math.abs(ox)) * (y >= 0 ? 1 : -1); }
    const l = Math.hypot(x, y, z) || 1; nrm[i * 3] = x / l; nrm[i * 3 + 1] = y / l; nrm[i * 3 + 2] = z / l;
  }
  return { n, pos, nrm, mat: M, ao: A, skin: S, gl: Gl, idx: I };
}
export function toGeometry(d, filter = null) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(d.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(d.nrm, 3));
  const ma = new Uint8Array(d.n * 4); for (let i = 0; i < d.n; i++) { ma[i * 4] = d.mat[i]; ma[i * 4 + 1] = d.ao[i]; if (d.gl) { ma[i * 4 + 2] = d.gl[i * 2]; ma[i * 4 + 3] = d.gl[i * 2 + 1]; } }
  g.setAttribute('aMat', new THREE.BufferAttribute(ma, 4));
  if (d.skin) {
    const si = new Uint8Array(d.n * 4), sw = new Uint8Array(d.n * 4);
    for (let i = 0; i < d.n; i++) for (let k = 0; k < 4; k++) { si[i * 4 + k] = d.skin[i * 8 + k]; sw[i * 4 + k] = d.skin[i * 8 + 4 + k]; }
    g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true));
  }
  let idx = d.idx;
  if (filter) { const o = []; for (let i = 0; i < idx.length; i += 3) if (filter(d.mat[idx[i]])) o.push(idx[i], idx[i + 1], idx[i + 2]); idx = d.n > 65535 ? new Uint32Array(o) : new Uint16Array(o); }
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  return g;
}
