// Gelände in Kacheln mit Detailstufen, Untergrund-Material (Basalt, schwarzer Sand, Gras, Asche, Wald, Weinfelder)
import * as THREE from 'three';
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
    key: 'terrain', wet: true, uniforms: { uRun: { value: new THREE.Vector4(rx0, rz0, rx1, rz1) } },
    vPars: 'attribute vec4 aB; varying vec4 vB; varying vec3 vN0;', vMain: 'vB = aB; vN0 = normal;',
    fPars: /* glsl */`varying vec4 vB; varying vec3 vN0; uniform vec4 uRun; float gBump = 0.0;
float gN( vec2 p ) { return texture2D( uNoise, p * 0.23 ).b * 0.55 + texture2D( uNoise, p * 0.061 ).g * 0.45; }`,
    fColor: /* glsl */`vec2 gp = vWPos.xz; vec3 gn = normalize( vN0 ); float sl = 1.0 - gn.y; float n1 = texture2D( uNoise, gp * 0.0041 ).r, n2 = texture2D( uNoise, gp * 0.027 ).g, n3 = texture2D( uNoise, gp * 0.19 ).b, n4 = texture2D( uNoise, gp * 0.67 ).b; float gd = length( vWPos - cameraPosition );
float rk = smoothstep( 0.15, 0.3, sl + ( n2 - 0.5 ) * 0.16 );
vec3 grass = mix( vec3( 0.055, 0.095, 0.022 ), vec3( 0.15, 0.145, 0.05 ), smoothstep( 0.35, 0.68, n1 * 0.7 + n2 * 0.3 ) ); grass *= 0.62 + 0.55 * n3 + 0.32 * n4;
vec3 dirt = vec3( 0.105, 0.075, 0.052 ) * ( 0.7 + 0.6 * n3 ); grass = mix( grass, dirt, smoothstep( 0.62, 0.8, n2 ) * 0.7 );
vec3 fl = mix( vec3( 0.032, 0.045, 0.013 ), vec3( 0.06, 0.045, 0.022 ), n2 ) * ( 0.6 + 0.8 * n4 );
float st = texture2D( uNoise, vec2( ( gp.x + gp.y ) * 0.006, vWPos.y * 0.075 ) ).g; vec3 rock = mix( vec3( 0.042, 0.039, 0.038 ), vec3( 0.115, 0.098, 0.084 ), st ) * ( 0.6 + 0.8 * texture2D( uNoise, vec2( ( gp.x - gp.y ) * 0.07, vWPos.y * 0.16 ) ).b );
vec3 sand = vec3( 0.040, 0.038, 0.039 ) * ( 0.75 + 0.5 * n4 ); float wetS = smoothstep( 1.1 + 0.5 * n2, 0.25, vWPos.y ); 
vec3 ash = mix( vec3( 0.085, 0.052, 0.04 ), vec3( 0.036, 0.032, 0.032 ), smoothstep( 0.38, 0.62, n1 + ( n2 - 0.5 ) * 0.5 ) ) * ( 0.62 + 0.72 * n3 ); ash = mix( ash, vec3( 0.15, 0.13, 0.035 ), smoothstep( 0.66, 0.8, n2 ) * smoothstep( 190.0, 270.0, vWPos.y ) * 0.7 );
vec3 gc = mix( grass, fl, vB.z ); float row = 0.0; if ( vB.w > 0.01 ) { float q = ( gp.x * 0.83 + gp.y * 0.55 ) / 2.6; row = smoothstep( 0.25, 0.42, abs( fract( q ) - 0.5 ) ); vec3 soil = vec3( 0.075, 0.048, 0.035 ) * ( 0.7 + 0.6 * n3 ); gc = mix( gc, mix( soil, vec3( 0.085, 0.135, 0.03 ) * ( 0.6 + 0.8 * n4 ), mix( row * 0.6, 0.72, smoothstep( 60.0, 95.0, gd ) * ( 0.55 + 0.45 * row ) ) ), vB.w ); }
gc = mix( gc, ash, vB.y ); gc = mix( gc, rock, rk * ( 1.0 - vB.y * 0.6 ) ); gc = mix( gc, sand, vB.x * ( 1.0 - rk * 0.75 ) ); gc *= mix( 1.0, 0.5, wetS * vB.x );
{ vec2 ba = uRun.zw - uRun.xy; float L = length( ba ); vec2 dr = ba / L, pa = gp - uRun.xy; float s = dot( pa, dr ), u = dot( pa, vec2( dr.y, - dr.x ) ); if ( s > -4.0 && s < L + 4.0 && abs( u ) < 76.0 ) { float aa = max( fwidth( u ), 0.02 ), rw = 1.0 - smoothstep( 14.0, 14.0 + aa * 2.0, abs( u ) ); float tw = 1.0 - smoothstep( 6.0, 6.1 + aa, abs( u + 48.0 ) ); tw = max( tw, ( 1.0 - smoothstep( 6.0, 6.1 + aa, min( abs( s - 60.0 ), abs( s - L + 60.0 ) ) ) ) * step( -48.0, u ) * step( u, 0.0 ) );
	float ap = step( -76.0, u ) * step( u, -48.0 ) * smoothstep( 150.0, 151.0, s ) * smoothstep( 430.0, 429.0, s ); vec3 as = vec3( 0.042 ) * ( 0.75 + 0.5 * n3 ) + 0.012 * n4; float k = max( max( rw, tw ), ap ); gc = mix( gc, mix( as, vec3( 0.2, 0.195, 0.18 ) * ( 0.8 + 0.3 * n3 ), ap * ( 1.0 - tw ) ), k ); if ( k > 0.5 ) { rk = 0.0; row = 0.0; }
	float ln = ( 1.0 - smoothstep( 0.45, 0.45 + aa, abs( u ) ) ) * step( 0.45, fract( s / 40.0 ) ) * step( 60.0, s ) * step( s, L - 60.0 ); ln = max( ln, ( 1.0 - smoothstep( 0.3, 0.3 + aa, abs( abs( u ) - 13.0 ) ) ) ); float th = step( 8.0, min( s, L - s ) ) * step( min( s, L - s ), 36.0 ) * step( abs( u ), 12.0 ) * step( 0.5, fract( u / 3.0 ) ); ln = max( ln, th ) * rw; ln = max( ln, ( 1.0 - smoothstep( 0.12, 0.12 + aa, abs( u + 48.0 ) ) ) * tw * 0.8 ); gc = mix( gc, vec3( 0.55 ), ln * ( 0.6 + 0.5 * n3 ) ); } }
diffuseColor.rgb = gc; ccAO = 0.75 + 0.25 * smoothstep( 0.2, 0.6, n3 ); ccWetK = 0.55 + 0.3 * ( 1.0 - rk );`,
    fRough: 'roughnessFactor = mix( 0.96, 0.32, wetS * vB.x ); ',
    fNormal: /* glsl */`{ float fd = 1.0 / ( 1.0 + gd * 0.02 ); if ( fd > 0.08 ) { vec2 e = vec2( 0.09, 0.0 ); float h0 = gN( gp ), hx = gN( gp + e.xy ), hz = gN( gp + e.yx ); vec3 nw = normalize( vN0 ); float am = ( 0.35 + 0.9 * rk + 0.2 * vB.y ) * fd; nw = normalize( nw - vec3( hx - h0, 0.0, hz - h0 ) / e.x * 0.16 * am ); normal = normalize( ( viewMatrix * vec4( nw, 0.0 ) ).xyz ); } }`,
    fEmis: /* glsl */`{ float lv = smoothstep( ${ (VOLC.H * 0.62).toFixed(1) }, ${ (VOLC.H * 0.52).toFixed(1) }, vWPos.y ) * smoothstep( ${(VOLC.rim * 0.86).toFixed(1)}, ${(VOLC.rim * 0.5).toFixed(1)}, distance( gp, vec2( ${VOLC.x.toFixed(1)}, ${VOLC.z.toFixed(1)} ) ) ); if ( lv > 0.0 ) { vec2 q = gp * 0.03 + vec2( uTime * 0.004, 0.0 ); float w = texture2D( uNoise, q ).a, w2 = texture2D( uNoise, q * 2.3 + uTime * 0.003 ).r; float cr = smoothstep( 0.2, 0.75, w * 0.8 + ( w2 - 0.5 ) * 0.7 ); totalEmissiveRadiance += mix( vec3( 0.25, 0.012, 0.0 ), vec3( 9.0, 1.9, 0.16 ), cr * cr ) * lv; } }`,
  });
}
