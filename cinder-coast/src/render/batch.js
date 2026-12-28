// Sammelt viele kleine Körper zu einem Netz je Zelle (Farbe, Rauheit, Metall, Leuchten je Punkt)
import * as THREE from 'three';
import { FL_GLSL, uFl } from './flaechen.js';
import { std } from './mat.js';
const _c = new THREE.Color();
export class Batch {
  constructor() { this.P = []; this.N = []; this.C = []; this.S = []; this.I = []; this.k = 0; this.x = 0; this.y = 0; this.z = 0; this.c = 1; this.s = 0; this.sc = 1; }
  at(x, y, z, yaw = 0, sc = 1) { this.x = x; this.y = y; this.z = z; this.c = Math.cos(yaw); this.s = Math.sin(yaw); this.sc = sc; return this; }
  col(hex, o = {}) { _c.set(hex); const g = v => Math.round(Math.min(1, Math.sqrt(v)) * 255); this.cc = [g(_c.r), g(_c.g), g(_c.b), Math.round((o.ao ?? 1) * 255)]; this.cs = [Math.round((o.r ?? 0.7) * 255), Math.round((o.m ?? 0) * 255), Math.round((o.e ?? 0) * 255), Math.round((o.on ?? 0) * 255)]; return this; } // r Rauheit, m Metall, e leuchtet nachts, on leuchtet immer
  v(x, y, z, nx, ny, nz) { const k = this.sc; x *= k; y *= k; z *= k; this.P.push(this.x + x * this.c + z * this.s, this.y + y, this.z - x * this.s + z * this.c); this.N.push(nx * this.c + nz * this.s, ny, -nx * this.s + nz * this.c); this.C.push(...this.cc); this.S.push(...this.cs); return this.k++; }
  quad(a, b, c, d) { this.I.push(a, b, c, a, c, d); }
  face(p0, p1, p2, p3, n) { const v = [p0, p1, p2, p3].map(p => this.v(p[0], p[1], p[2], n[0], n[1], n[2])); this.quad(...v); }
  box(cx, cy, cz, hx, hy, hz, o = {}) { // o.b: Fase, o.skip: Seiten weglassen (b = Boden)
    const x0 = cx - hx, x1 = cx + hx, y0 = cy - hy, y1 = cy + hy, z0 = cz - hz, z1 = cz + hz, tp = o.taper ?? 0, X0 = x0 + tp, X1 = x1 - tp, Z0 = z0 + tp, Z1 = z1 - tp;
    this.face([x0, y0, z1], [x1, y0, z1], [X1, y1, Z1], [X0, y1, Z1], [0, 0, 1]); this.face([x1, y0, z0], [x0, y0, z0], [X0, y1, Z0], [X1, y1, Z0], [0, 0, -1]); this.face([x1, y0, z1], [x1, y0, z0], [X1, y1, Z0], [X1, y1, Z1], [1, 0, 0]); this.face([x0, y0, z0], [x0, y0, z1], [X0, y1, Z1], [X0, y1, Z0], [-1, 0, 0]); this.face([X0, y1, Z1], [X1, y1, Z1], [X1, y1, Z0], [X0, y1, Z0], [0, 1, 0]); if (!o.nob) this.face([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0]); return this; }
  // Zylinder/Kegel zwischen zwei Punkten
  tube(ax, ay, az, bx, by, bz, ra, rb = ra, n = 8, caps = true) {
    let dx = bx - ax, dy = by - ay, dz = bz - az; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; let ux, uy, uz; if (Math.abs(dy) < 0.9) { ux = -dz; uy = 0; uz = dx; } else { ux = 1; uy = 0; uz = 0; const q = ux * dx; ux -= q * dx; uy -= q * dy; uz -= q * dz; } const ul = Math.hypot(ux, uy, uz); ux /= ul; uy /= ul; uz /= ul; const wx = dy * uz - dz * uy, wy = dz * ux - dx * uz, wz = dx * uy - dy * ux, sl = (ra - rb) / l, nn = 1 / Math.hypot(1, sl); const A = [], B = [];
    for (let i = 0; i <= n; i++) { const a = i / n * 6.283185, c = Math.cos(a), s = Math.sin(a), nx = ux * c + wx * s, ny = uy * c + wy * s, nz = uz * c + wz * s; A.push(this.v(ax + nx * ra, ay + ny * ra, az + nz * ra, (nx + dx * sl) * nn, (ny + dy * sl) * nn, (nz + dz * sl) * nn)); B.push(this.v(bx + nx * rb, by + ny * rb, bz + nz * rb, (nx + dx * sl) * nn, (ny + dy * sl) * nn, (nz + dz * sl) * nn)); }
    for (let i = 0; i < n; i++) this.quad(A[i], A[i + 1], B[i + 1], B[i]);
    if (caps) for (const [p, r, s] of [[[ax, ay, az], ra, -1], [[bx, by, bz], rb, 1]]) if (r > 0.004) { const o = this.v(p[0], p[1], p[2], dx * s, dy * s, dz * s), v = []; for (let i = 0; i <= n; i++) { const a = i / n * 6.283185, c = Math.cos(a), q = Math.sin(a); v.push(this.v(p[0] + (ux * c + wx * q) * r, p[1] + (uy * c + wy * q) * r, p[2] + (uz * c + wz * q) * r, dx * s, dy * s, dz * s)); } for (let i = 0; i < n; i++) s > 0 ? this.I.push(o, v[i], v[i + 1]) : this.I.push(o, v[i + 1], v[i]); }
    return this; }
  cyl(x, y, z, r, h, n = 10, r2 = r) { return this.tube(x, y, z, x, y + h, z, r, r2, n); }
  lathe(x, y, z, prof, n = 12) { const R = []; for (let k = 0; k < prof.length; k++) { const [r, h] = prof[k], p = prof[Math.max(0, k - 1)], q = prof[Math.min(prof.length - 1, k + 1)]; let nr = q[1] - p[1], nh = -(q[0] - p[0]); const l = Math.hypot(nr, nh) || 1; nr /= l; nh /= l; const row = []; for (let i = 0; i <= n; i++) { const a = i / n * 6.283185, c = Math.cos(a), s = Math.sin(a); row.push(this.v(x + c * r, y + h, z + s * r, c * nr, nh, s * nr)); } if (k) for (let i = 0; i < n; i++) this.quad(R[k - 1][i], row[i], row[i + 1], R[k - 1][i + 1]); R.push(row); } return this; }
  ball(x, y, z, r, n = 8, sy = 1) { const p = []; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI; p.push([Math.max(0.0001, Math.cos(a) * r), Math.sin(a) * r * sy]); } return this.lathe(x, y, z, p, n + 2); }
  poly(pts, n) { const v = pts.map(p => this.v(p[0], p[1], p[2], n[0], n[1], n[2])); for (let i = 1; i + 1 < v.length; i++) this.I.push(v[0], v[i], v[i + 1]); return this; }
  mark() { return { i0: this.I.length, k0: this.k }; }
  end(m) { return { k0: m.k0, k1: this.k }; } // Bereich für zerstörbare Teile
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); const N = new Int8Array(this.N.length / 3 * 4); for (let i = 0; i < this.k; i++) for (let a = 0; a < 3; a++) N[i * 4 + a] = Math.round(this.N[i * 3 + a] * 127); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(new Uint8Array(this.C), 4, true)); g.setAttribute('aS', new THREE.BufferAttribute(new Uint8Array(this.S), 4, true)); g.setIndex(this.k > 65535 ? new THREE.Uint32BufferAttribute(this.I, 1) : new THREE.Uint16BufferAttribute(this.I, 1)); g.computeBoundingSphere(); return g; }
  mesh(mat, o = {}) { if (!this.k) return null; const m = new THREE.Mesh(this.geometry(), mat); m.castShadow = o.cast !== false; m.receiveShadow = true; m.matrixAutoUpdate = false; return m; }
}
let pm = null;
export function batchMaterial() {
  return pm || (pm = std({ roughness: 0.7 }, { key: 'batch', wet: true, uniforms: uFl, vPars: 'attribute vec4 aC; attribute vec4 aS; varying vec4 vC; varying vec4 vS; varying vec3 vNw;', vMain: 'vC = aC; vS = aS; vNw = normal;', fPars: FL_GLSL + 'varying vec4 vC; varying vec4 vS; varying vec3 vNw; vec3 bNt = vec3( 0.0 ); float bL( vec3 c ) { return dot( c, vec3( 0.25, 0.65, 0.1 ) ); }',
    fColor: /* glsl */`diffuseColor.rgb *= vC.rgb * vC.rgb; ccAO = clamp( vC.a, 0.0, 1.0 ); float bn = texture2D( uNoise, vWPos.xz * 0.31 + vWPos.y * 0.27 ).b * 0.6 + texture2D( uNoise, vec2( vWPos.x + vWPos.z, vWPos.y ) * 0.09 ).g * 0.4, bR = vS.x, bM = vS.y; vec3 dX = dFdx( vWPos ), dY = dFdy( vWPos ), an = abs( normalize( vNw ) );
if ( max( vS.z, vS.a ) < 0.05 && bR > 0.24 ) { bool me = bM > 0.22; float L = me ? F_BLECH : bR > 0.6 ? F_PUTZ : - 1.0, M = me ? 1.6 : 1.8; if ( L > - 0.5 ) { Fl f; if ( an.y > max( an.x, an.z ) ) { f = flX( L, vWPos.xz / M, dX.xz / M, dY.xz / M ); bNt = vec3( f.n.x, 0.0, f.n.y ); } else if ( an.x > an.z ) { f = flX( L, vWPos.zy / M, dX.zy / M, dY.zy / M ); bNt = vec3( 0.0, f.n.y, f.n.x ); } else { f = flX( L, vWPos.xy / M, dX.xy / M, dY.xy / M ); bNt = vec3( f.n.xy, 0.0 ); }
 if ( me ) { float ro = ( 1.0 - f.a ) * smoothstep( 0.45, 0.7, bn ); diffuseColor.rgb = mix( diffuseColor.rgb * mix( 1.0, bL( f.c ) / 0.579, 0.6 ), vec3( 0.13, 0.055, 0.025 ), ro * 0.75 ); bR = mix( clamp( bR + ( f.r - 0.5 ) * 0.35, 0.06, 1.0 ), 0.93, ro ); bM *= 1.0 - ro; bNt *= 0.45 + ro * 0.6; } else { diffuseColor.rgb *= mix( 1.0, bL( f.c ) / 0.612, 0.85 ); bR = clamp( bR * 0.6 + f.r * 0.4, 0.05, 1.0 ); bNt *= 0.6; } ccAO *= f.o; } diffuseColor.rgb *= 0.80 + 0.40 * bn; } ccWetK = 0.6;`,
    fRough: 'roughnessFactor = clamp( bR, 0.05, 1.0 ); metalnessFactor = bM;', fNormal: 'if ( dot( bNt, bNt ) > 0.0 ) normal = normalize( normal + ( viewMatrix * vec4( bNt, 0.0 ) ).xyz );', fEmis: 'totalEmissiveRadiance += vC.rgb * vC.rgb * ( vS.z * uNight * 9.0 + vS.w * 3.0 );' }));
}
// Zellenraster: sammelt Teile nach Ort, mit Sichtweite je Ebene
export class Cells {
  constructor(size, mat, dist, o = {}) { this.s = size; this.mat = mat; this.dist = dist; this.o = o; this.m = new Map(); this.list = []; }
  get(x, z) { const k = Math.floor(x / this.s) + ',' + Math.floor(z / this.s); let b = this.m.get(k); if (!b) { this.m.set(k, b = new Batch()); b.cx = (Math.floor(x / this.s) + 0.5) * this.s; b.cz = (Math.floor(z / this.s) + 0.5) * this.s; } return b; }
  build(scene) { for (const b of this.m.values()) { const m = b.mesh(this.mat, this.o); if (!m) continue; m.userData.cx = b.cx; m.userData.cz = b.cz; b.obj = m; if (this.o.layer) m.layers.enable(this.o.layer); scene.add(m); this.list.push(m); b.P = b.N = b.C = b.S = b.I = null; } return this; }
  update(cam, k = 1) { const d = this.dist * k + this.s * 0.7, d2 = d * d; for (const m of this.list) { const dx = m.userData.cx - cam.x, dz = m.userData.cz - cam.z; m.visible = dx * dx + dz * dz < d2; } }
}
// blendet einen Punktbereich in einem fertigen Netz aus (abgefahrene Laterne o. Ä.)
export function hideRange(mesh, r) { const a = mesh.geometry.attributes.position, p = a.array; if (!r.save) r.save = p.slice(r.k0 * 3, r.k1 * 3); for (let i = r.k0 * 3; i < r.k1 * 3; i++) p[i] = -9999; a.addUpdateRange(r.k0 * 3, (r.k1 - r.k0) * 3); a.needsUpdate = true; }
export function showRange(mesh, r) { if (!r.save) return; const a = mesh.geometry.attributes.position; a.array.set(r.save, r.k0 * 3); a.addUpdateRange(r.k0 * 3, r.save.length); a.needsUpdate = true; r.save = null; }
