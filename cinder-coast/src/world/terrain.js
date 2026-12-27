// Gelände in Kacheln mit Detailstufen, Untergrund-Material (Basalt, schwarzer Sand, Gras, Asche, Wald, Weinfelder)
import * as THREE from 'three';
import { BRAND_GLSL } from './brandung.js';
import { FL_GLSL, uFl } from '../render/flaechen.js';
import { std, U } from '../render/mat.js';
import { GRID, T, polar, BAY, CITY_R, ALAND, coastD, beachK, VOLC, CX, CZ, AIR, airPt } from './layout.js';
import { sstep, fbm, clamp, RAD } from '../core/math.js';
const N = 64;
export function biome(x, z, h, slope) { // [Sand, Asche, Wald, Feld]
  const c = coastD(x, z), a = Math.atan2(x - CX, -(z - CZ)) / RAD, b = beachK(a), n = fbm(x * 0.013, z * 0.013, 3), dv = Math.hypot(x - VOLC.x, z - VOLC.z);
  const sand = Math.max(sstep(3.4 + n * 1.2, 1.4, h), b * sstep(74 + n * 22, 44, c)), ash = sstep(VOLC.R * 0.74 + n * 90, VOLC.R * 0.42, dv);
  const fw = sstep(-250, -420, x + n * 120) * sstep(-520, -720, z + n * 90) * sstep(40, 110, c); const forest = Math.max(fw, 0.75 * sstep(0.25, 0.5, fbm(x * 0.006 + 40, z * 0.006, 3))) * (1 - ash) * sstep(0.7, 0.45, slope);
  const dx = x - 740, dz = z + 1110, field = sstep(300, 250, Math.hypot(dx * 0.95, dz * 0.85)) * (1 - ash) * sstep(0.42, 0.3, slope);
  return [clamp(sand), clamp(ash), clamp(forest * (1 - field) * (1 - sand)), field];
}
export const uRauh = { value: 1 };
export class Terrain {
  constructor(scene) {
    this.group = new THREE.Group(); scene.add(this.group); this.chunks = []; this.bio = new Uint8Array(GRID.nx * GRID.nz * 4); const { x0, z0, c, nx, nz } = GRID, H = T.H, V = T.V, I = [];
    const W = N + 1; for (let l = 0; l < 4; l++) { const s = 1 << l, ix = []; const at = (i, j) => j * W + i; for (let j = 0; j < N; j += s) for (let i = 0; i < N; i += s) { const a = at(i, j), b = at(i + s, j), d = at(i, j + s), e = at(i + s, j + s); ix.push(a, d, b, b, d, e); } // Schürzen gegen Risse
      const sk = W * W; for (let i = 0; i < N; i += s) { const q = [[i, i + s, 0, 1], [i, i + s, N, -1]]; for (const [p, r, e, sg] of q) { const A = at(p, e), B = at(r, e), A2 = sk + (e ? W : 0) + p, B2 = sk + (e ? W : 0) + r; sg > 0 ? ix.push(A, B, A2, B, B2, A2) : ix.push(A, A2, B, B, A2, B2); const C = at(e, p), D = at(e, r), C2 = sk + W * 2 + (e ? W : 0) + p, D2 = sk + W * 2 + (e ? W : 0) + r; sg > 0 ? ix.push(C, C2, D, D, C2, D2) : ix.push(C, D, C2, D, D2, C2); } } I.push(ix); }
    this.shared = I.map(ix => new THREE.BufferAttribute(new Uint16Array(ix), 1)); this.mat = terrainMaterial();
    for (let cj = 0; cj + N < nz; cj += N) for (let ci = 0; ci + N < nx; ci += N) {
      let hi = -99, lo = 99; for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const h = H[(cj + j) * nx + ci + i]; if (h > hi) hi = h; if (h < lo) lo = h; } if (hi < -7) continue;
      const n = W * W + W * 4, P = new Float32Array(n * 3), Q = new Float32Array(n * 3), B = new Uint8Array(n * 4), inside = new Uint8Array(W * W); let k = 0;
      const put = (i, j, dy) => { const gi = ci + i, gj = cj + j, o = gj * nx + gi, x = x0 + gi * c, z = z0 + gj * c, h = H[o], hx = H[gj * nx + Math.min(nx - 1, gi + 1)] - H[gj * nx + Math.max(0, gi - 1)], hz = H[Math.min(nz - 1, gj + 1) * nx + gi] - H[Math.max(0, gj - 1) * nx + gi], l = Math.hypot(hx, 2 * c, hz); P[k * 3] = x; P[k * 3 + 1] = h + V[o] - dy; P[k * 3 + 2] = z; Q[k * 3] = -hx / l; Q[k * 3 + 1] = 2 * c / l; Q[k * 3 + 2] = -hz / l; const b = biome(x, z, h, Math.hypot(hx, hz) / (2 * c)); for (let a = 0; a < 4; a++) this.bio[o * 4 + a] = B[k * 4 + a] = b[a] * 255; k++; };
      for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const [r, t] = polar(x0 + (ci + i) * c, z0 + (cj + j) * c); const q = r > BAY + 1 && r < CITY_R - 2 && Math.abs(t) < ALAND - 1.5 / r; inside[k] = q ? 1 : 0; put(i, j, 0); if (q || (r > BAY - 1 && r < CITY_R && Math.abs(t) < ALAND)) P[(k - 1) * 3 + 1] -= 1.5; }
      for (let i = 0; i <= N; i++) put(i, 0, 6); for (let i = 0; i <= N; i++) put(i, N, 6); for (let j = 0; j <= N; j++) put(0, j, 6); for (let j = 0; j <= N; j++) put(N, j, 6);
      const own = inside.some(v => v), lods = own ? I.map(ix => { const o = []; for (let q = 0; q < ix.length; q += 3) if (!(inside[ix[q]] && inside[ix[q + 1]] && inside[ix[q + 2]])) o.push(ix[q], ix[q + 1], ix[q + 2]); return o.length ? new THREE.BufferAttribute(new Uint16Array(o), 1) : null; }) : this.shared; if (!lods[0]) continue;
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setAttribute('aB', new THREE.BufferAttribute(B, 4, true)); g.setIndex(lods[0]); g.computeBoundingSphere(); g.boundingBox = null;
      const m = new THREE.Mesh(g, this.mat); m.receiveShadow = true; m.castShadow = hi - lo > 14; m.matrixAutoUpdate = false; m.layers.enable(2); m.layers.enable(3); m.userData = { lods, cx: x0 + (ci + N / 2) * c, cz: z0 + (cj + N / 2) * c }; this.group.add(m); this.chunks.push(m);
    }
    // Höhenkarte für Wasser, Gras und Partikel
    const D = new Uint16Array(nx * nz), th = THREE.DataUtils.toHalfFloat; for (let i = 0; i < D.length; i++) D[i] = th(H[i]); this.tex = new THREE.DataTexture(D, nx, nz, THREE.RedFormat, THREE.HalfFloatType); this.tex.magFilter = this.tex.minFilter = THREE.LinearFilter; this.tex.needsUpdate = true; this.rect = new THREE.Vector4(x0 - c / 2, z0 - c / 2, 1 / (nx * c), 1 / (nz * c));
  }
  update(cam, k = 1) { for (const m of this.chunks) { const u = m.userData, d = Math.max(0, Math.hypot(u.cx - cam.x, u.cz - cam.z) - 150) / k, l = d < 170 ? 0 : d < 480 ? 1 : d < 1100 ? 2 : 3; if (u.l !== l) { u.l = l; m.geometry.setIndex(u.lods[l] || u.lods[0]); } } }
}
const [rx0, rz0] = airPt(0, -290), [rx1, rz1] = airPt(0, 290);
export function terrainMaterial() {
  return std({ roughness: 0.95 }, {
    key: 'terrain', wet: true, uniforms: { uRun: { value: new THREE.Vector4(rx0, rz0, rx1, rz1) }, uRauh, ...uFl },
    vPars: 'attribute vec4 aB; varying vec4 vB; varying vec3 vN0;', vMain: 'vB = aB; vN0 = normal;',
    fPars: FL_GLSL + /* glsl */`varying vec4 vB; varying vec3 vN0; uniform vec4 uRun; uniform float uRauh; vec3 gNw;${BRAND_GLSL}
float gL( vec3 c ) { return dot( c, vec3( 0.25, 0.65, 0.1 ) ); }`,
    fColor: /* glsl */`vec2 gp = vWPos.xz; vec3 gn = normalize( vN0 ); float sl = 1.0 - gn.y; vec4 na = texture2D( uNoise, gp * 0.0041 ), nb = texture2D( uNoise, gp * 0.027 ), nc = texture2D( uNoise, gp * 0.19 ); float n1 = na.r, n2 = nb.g, n3 = nc.b, n4 = texture2D( uNoise, gp * 0.67 ).b; float gd = length( vWPos - cameraPosition ); vec3 dX = dFdx( vWPos ), dY = dFdy( vWPos ); vec2 gx = dX.xz, gy = dY.xz;
float fern = smoothstep( 35.0, 150.0, gd ), kr = smoothstep( 0.44, 0.56, nb.r ), tk = smoothstep( 0.35, 0.68, n1 * 0.7 + n2 * 0.3 );
float rk = smoothstep( 0.15, 0.3, sl + ( n2 - 0.5 ) * 0.16 ); vec3 gc = vec3( 0.0 ); vec2 gt = vec2( 0.0 ); float gr1 = 0.95, go = 1.0, wR = rk * ( 1.0 - vB.y * 0.35 ), wS = vB.x * ( 1.0 - rk * 0.75 ), wetS = smoothstep( 0.42 + 0.4 * n2, 0.2, vWPos.y ), film = 0.0; if ( vB.x > 0.01 && vWPos.y < 0.5 && vWPos.y > -0.5 ) film = smoothstep( -0.035, 0.02, brFilm( brU( 0.0, gp, uTime ) ) * brK( gp, uTime, sqrt( sl * 2.0 ), uRauh ) - vWPos.y ) * vB.x;
// Wiese: grüner Rasen bis trockenes Gras, in der Ferne das Luftbild mit Büschen
if ( vB.z < 0.99 ) { Fl g = flR( F_RASEN, gp / M_RASEN, gx / M_RASEN, gy / M_RASEN, kr ); float tr = clamp( tk * 1.15, 0.0, 1.0 ); if ( tr > 0.01 ) g = flMix( g, flR( F_WIESE, gp / M_WIESE, gx / M_WIESE, gy / M_WIESE, kr ), tr * 0.88 ); vec3 c = g.c * mix( vec3( 0.72, 0.88, 0.8 ), vec3( 0.80, 0.90, 0.78 ), tr ); float bl = smoothstep( 0.60, 0.74, n2 + ( n4 - 0.5 ) * 0.25 ); if ( bl > 0.01 ) { Fl w = flX( F_WALDBODEN, gp / M_WALDBODEN, gx / M_WALDBODEN, gy / M_WALDBODEN ); w.c *= vec3( 0.50, 0.48, 0.48 ); g.c = c; g = flMix( g, w, bl * 0.8 ); c = g.c; }
 Fl h = flR( F_HANG, gp / M_HANG, gx / M_HANG, gy / M_HANG, kr ); c = mix( c, c * mix( vec3( 1.0 ), clamp( h.c / vec3( 0.121, 0.087, 0.021 ), 0.3, 2.4 ), 0.55 ), mix( 0.35, 1.0, fern ) ); g.n = mix( g.n, h.n * 1.3, fern * 0.8 ); gc = c * ( 0.80 + 0.38 * n3 ); gt = g.n; gr1 = g.r; go = g.o; }
if ( vB.z > 0.01 ) { Fl w = flR( F_WALDBODEN, gp / M_WALDBODEN, gx / M_WALDBODEN, gy / M_WALDBODEN, kr ); vec3 c = w.c * mix( vec3( 0.24, 0.32, 0.20 ), vec3( 0.36, 0.34, 0.30 ), n2 ); gc = mix( gc, c, vB.z ); gt = mix( gt, w.n, vB.z ); gr1 = mix( gr1, w.r, vB.z ); go = mix( go, w.o, vB.z ); }
float row = 0.0; if ( vB.w > 0.01 ) { float q = ( gp.x * 0.83 + gp.y * 0.55 ) / 2.6; row = smoothstep( 0.25, 0.42, abs( fract( q ) - 0.5 ) ); Fl e = flR( F_WALDBODEN, gp / 1.7, gx / 1.7, gy / 1.7, kr ); vec3 soil = vec3( gL( e.c ) ) * vec3( 0.52, 0.33, 0.24 ); vec3 kr2 = vec3( 0.085, 0.135, 0.03 ) * ( 0.6 + 0.8 * n4 ); gc = mix( gc, mix( soil, kr2, mix( row * 0.6, 0.72, smoothstep( 60.0, 95.0, gd ) * ( 0.55 + 0.45 * row ) ) ), vB.w ); gt = mix( gt, e.n, vB.w ); go = mix( go, e.o, vB.w ); }
// Asche und Lapilli am Kegel
if ( vB.y > 0.01 ) { Fl k = flR( F_KIES, gp / M_KIES, gx / M_KIES, gy / M_KIES, kr ), k2 = flX( F_KIES, gp / 7.3, gx / 7.3, gy / 7.3 ); vec3 ash = mix( vec3( 0.098, 0.056, 0.042 ), vec3( 0.038, 0.034, 0.034 ), smoothstep( 0.38, 0.62, n1 + ( n2 - 0.5 ) * 0.5 ) ); ash = mix( ash, vec3( 0.17, 0.145, 0.04 ), smoothstep( 0.66, 0.8, n2 ) * smoothstep( 190.0, 270.0, vWPos.y ) * 0.7 ) * ( 0.7 + 0.55 * n3 ) * mix( gL( k.c ), gL( k2.c ), 0.45 ) / 0.166; gc = mix( gc, ash, vB.y ); gt = mix( gt, k.n + k2.n * 0.6, vB.y ); gr1 = mix( gr1, 0.95, vB.y ); go = mix( go, k.o, vB.y ); }
vec3 nt = vec3( gt.x, 0.0, gt.y );
// Basaltfels: dreiseitig projiziert, Moos auf flachen Stellen
if ( wR > 0.01 ) { vec3 w3 = pow( abs( gn ), vec3( 3.0 ) ); w3 /= w3.x + w3.y + w3.z; vec3 c = vec3( 0.0 ), nr = vec3( 0.0 ); float o = 0.0, ro = 0.0; const float M1 = 4.5; vec3 pp = vWPos / M1, px = dX / M1, py = dY / M1;
 if ( w3.x > 0.04 ) { Fl f = flR( F_FELS, pp.zy, px.zy, py.zy, kr ); c += f.c * w3.x; nr += vec3( 0.0, f.n.y, f.n.x ) * w3.x; o += f.o * w3.x; ro += f.r * w3.x; } if ( w3.z > 0.04 ) { Fl f = flR( F_FELS, pp.xy, px.xy, py.xy, kr ); c += f.c * w3.z; nr += vec3( f.n.x, f.n.y, 0.0 ) * w3.z; o += f.o * w3.z; ro += f.r * w3.z; } if ( w3.y > 0.04 ) { Fl f = flR( F_MOOSFELS, pp.xz, px.xz, py.xz, kr ); c += f.c * w3.y; nr += vec3( f.n.x, 0.0, f.n.y ) * w3.y; o += f.o * w3.y; ro += f.r * w3.y; }
 float st = texture2D( uNoise, vec2( ( gp.x + gp.y ) * 0.006, vWPos.y * 0.075 ) ).g; c = mix( c, vec3( gL( c ) ), 0.55 ) * mix( vec3( 0.38, 0.38, 0.40 ), vec3( 0.86, 0.78, 0.70 ), st ) * ( 0.8 + 0.4 * n3 ); c = mix( c, c * vec3( 0.9, 0.62, 0.52 ), vB.y * 0.7 ); gc = mix( gc, c, wR ); nt = mix( nt, nr * 1.25, wR ); go = mix( go, o, wR ); gr1 = mix( gr1, ro, wR ); }
// schwarzer Lavasand
if ( wS > 0.01 ) { Fl s = flR( F_SAND, gp / M_SAND, gx / M_SAND, gy / M_SAND, kr ); vec3 c = vec3( gL( s.c ) / 0.47 ) * mix( vec3( 0.050, 0.047, 0.047 ), vec3( 0.075, 0.066, 0.058 ), smoothstep( 0.4, 0.7, n2 ) ) * ( 0.85 + 0.3 * n4 ); gc = mix( gc, c, wS ); nt = mix( nt, vec3( s.n.x, 0.0, s.n.y ) * ( 1.0 - 0.55 * wetS ) * ( 1.0 - 0.85 * film ), wS ); gr1 = mix( gr1, 0.92, wS ); go = mix( go, 1.0, wS * 0.6 ); }
gc *= mix( 1.0, 0.5, wetS * vB.x ); float asp = 0.0;
{ vec2 ba = uRun.zw - uRun.xy; float L = length( ba ); vec2 dr = ba / L, pa = gp - uRun.xy; float s = dot( pa, dr ), u = dot( pa, vec2( dr.y, - dr.x ) ); if ( s > -4.0 && s < L + 4.0 && abs( u ) < 76.0 ) { float aa = max( fwidth( u ), 0.02 ), rw = 1.0 - smoothstep( 14.0, 14.0 + aa * 2.0, abs( u ) ); float tw = 1.0 - smoothstep( 6.0, 6.1 + aa, abs( u + 48.0 ) ); tw = max( tw, ( 1.0 - smoothstep( 6.0, 6.1 + aa, min( abs( s - 60.0 ), abs( s - L + 60.0 ) ) ) ) * step( -48.0, u ) * step( u, 0.0 ) );
	float ap = step( -76.0, u ) * step( u, -48.0 ) * smoothstep( 150.0, 151.0, s ) * smoothstep( 430.0, 429.0, s ); Fl af = flR( F_ALTASPHALT, gp / M_ALTASPHALT, gx / M_ALTASPHALT, gy / M_ALTASPHALT, kr ), bf = flX( F_BETON, gp / M_BETON, gx / M_BETON, gy / M_BETON ); vec3 as = af.c * ( 0.55 + 0.4 * n3 ); float k = max( max( rw, tw ), ap ); asp = k; nt = mix( nt, vec3( af.n.x, 0.0, af.n.y ), k ); gr1 = mix( gr1, af.r, k ); go = mix( go, af.o, k ); gc = mix( gc, mix( as, bf.c * ( 0.62 + 0.2 * n3 ), ap * ( 1.0 - tw ) ), k ); if ( k > 0.5 ) { rk = 0.0; row = 0.0; }
	float ln = ( 1.0 - smoothstep( 0.45, 0.45 + aa, abs( u ) ) ) * step( 0.45, fract( s / 40.0 ) ) * step( 60.0, s ) * step( s, L - 60.0 ); ln = max( ln, ( 1.0 - smoothstep( 0.3, 0.3 + aa, abs( abs( u ) - 13.0 ) ) ) ); float th = step( 8.0, min( s, L - s ) ) * step( min( s, L - s ), 36.0 ) * step( abs( u ), 12.0 ) * step( 0.5, fract( u / 3.0 ) ); ln = max( ln, th ) * rw; ln = max( ln, ( 1.0 - smoothstep( 0.12, 0.12 + aa, abs( u + 48.0 ) ) ) * tw * 0.8 ); gc = mix( gc, vec3( 0.55 ), ln * ( 0.6 + 0.5 * n3 ) ); } }
diffuseColor.rgb = gc; ccAO = go; gNw = nt; ccWetK = 0.55 + 0.3 * ( 1.0 - rk );`,
    fRough: 'roughnessFactor = mix( mix( clamp( gr1, 0.5, 1.0 ), 0.42, wetS * vB.x ), 0.07, film );',
    fNormal: /* glsl */`{ vec3 nw = normalize( gn + ( gNw - gn * dot( gNw, gn ) ) * mix( 1.15, 1.6, fern ) ); normal = normalize( ( viewMatrix * vec4( nw, 0.0 ) ).xyz ); }`,
    fEmis: /* glsl */`{ float lv = smoothstep( ${ (VOLC.H * 0.62).toFixed(1) }, ${ (VOLC.H * 0.52).toFixed(1) }, vWPos.y ) * smoothstep( ${(VOLC.rim * 0.86).toFixed(1)}, ${(VOLC.rim * 0.5).toFixed(1)}, distance( gp, vec2( ${VOLC.x.toFixed(1)}, ${VOLC.z.toFixed(1)} ) ) ); if ( lv > 0.0 ) { vec2 q = gp * 0.03 + vec2( uTime * 0.004, 0.0 ); float w = texture2D( uNoise, q ).a, w2 = texture2D( uNoise, q * 2.3 + uTime * 0.003 ).r; float cr = smoothstep( 0.2, 0.75, w * 0.8 + ( w2 - 0.5 ) * 0.7 ); totalEmissiveRadiance += mix( vec3( 0.25, 0.012, 0.0 ), vec3( 9.0, 1.9, 0.16 ), cr * cr ) * lv; } }`,
  });
}
