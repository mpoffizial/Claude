// Entpackt die gebackenen Modelle (siehe tools/mesher.mjs: pack) in BufferGeometries.
import * as THREE from 'three';
export function decode(m) {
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
