// Meer: Wellen, Tiefenfarbe, Schaum, Himmelsspiegelung und (ab "hoch") echte Spiegelung der Stadt
import * as THREE from 'three';
import { U, GLSL_COMMON } from '../render/mat.js';
import { polar, BAY, ALAND, terrainH } from './layout.js';
import { sstep, rng } from '../core/math.js';
// [Richtung x, z, Wellenlänge, Höhe]
const WV = [[0.35, -0.94, 46, 0.34], [-0.42, -0.9, 27, 0.2], [0.85, -0.5, 14.5, 0.1], [-0.9, 0.35, 8.2, 0.05]].map(([x, z, l, a]) => { const k = 2 * Math.PI / l, n = Math.hypot(x, z); return [x / n * k, z / n * k, Math.sqrt(9.81 * k), a]; });
export const sea = { rough: 1 };
// kachelbare Wellennormalen: Summe vieler Sinuswellen (RG = Neigung, B = Höhe)
function waveNormals(n = 512) {
  const r = rng(23), gx = new Float32Array(n * n), gy = new Float32Array(n * n), h = new Float32Array(n * n); for (let i = 0; i < 46; i++) { const k = 2 + Math.pow(i / 46, 1.6) * 34, a = r() * 6.2832, kx = Math.round(Math.cos(a) * k), ky = Math.round(Math.sin(a) * k), kk = Math.hypot(kx, ky) || 1, am = Math.pow(kk, -1.32), ph = r() * 6.2832, w = 2 * Math.PI / n; const cx = new Float32Array(n), sx = new Float32Array(n), cy = new Float32Array(n), sy = new Float32Array(n); for (let q = 0; q < n; q++) { cx[q] = Math.cos(kx * q * w + ph); sx[q] = Math.sin(kx * q * w + ph); cy[q] = Math.cos(ky * q * w); sy[q] = Math.sin(ky * q * w); } for (let y = 0, o = 0; y < n; y++) for (let x = 0; x < n; x++, o++) { const c = (cx[x] * cy[y] - sx[x] * sy[y]) * am; h[o] += (sx[x] * cy[y] + cx[x] * sy[y]) * am; gx[o] += kx * c; gy[o] += ky * c; } }
  const D = new Uint8Array(n * n * 4), q = v => Math.max(0, Math.min(255, 127.5 + v * 127.5)); for (let o = 0; o < n * n; o++) { D[o * 4] = q(gx[o] * 0.21); D[o * 4 + 1] = q(gy[o] * 0.21); D[o * 4 + 2] = q(h[o] * 0.5); D[o * 4 + 3] = 255; } const t = new THREE.DataTexture(D, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; }
export function waveAmp(x, z) { const [r, t] = polar(x, z); return r < BAY ? 0.42 : Math.abs(t) > ALAND && r < 900 ? 0.42 + 0.58 * sstep(BAY, 900, r) : 1; }
export function waterH(x, z, time) { let y = 0; const a = waveAmp(x, z) * sea.rough * sstep(0.2, 5, -terrainH(x, z)); for (const w of WV) y += w[3] * Math.sin(w[0] * x + w[1] * z - w[2] * time); return y * a; }
export class Water {
  constructor(scene, terrain, sky) {
    const R = 104, S = 168, P = [], I = []; for (let i = 0; i <= R; i++) { const r = i === 0 ? 0 : 1.6 * i + Math.pow(i / R, 5.2) * 7600; for (let j = 0; j < S; j++) { const a = j / S * Math.PI * 2 + (i % 2) * Math.PI / S; P.push(Math.cos(a) * r, 0, Math.sin(a) * r); } }
    for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * S + j, b = i * S + (j + 1) % S, c = a + S, d = b + S; i % 2 ? I.push(a, b, d, a, d, c) : I.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    this.u = { ...U, tLut: sky.u.tLut, uSkyExp: sky.u.uExp, uNightSky: sky.u.uNightSky, uGlow: sky.u.uGlow, uCloudCol: sky.u.uCloudCol, uCover: sky.u.uCover, uHgt: { value: terrain.tex }, uHR: { value: terrain.rect }, uSunP: { value: 1 }, uRough: { value: 1 }, tRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflOn: { value: 0 }, uAmb: { value: new THREE.Color(0.4, 0.5, 0.6) }, uUnder: { value: 0 }, tWN: { value: waveNormals() } };
    this.mat = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, side: THREE.DoubleSide, depthWrite: true,
      vertexShader: /* glsl */`uniform float uTime, uRough; uniform sampler2D uHgt; uniform vec4 uHR; varying vec3 vWPos; varying vec3 vWN; varying float vDep; varying vec4 vRP; varying float vCr; uniform mat4 uReflM;
void main() { vec4 w = modelMatrix * vec4( position, 1.0 ); vec2 p = w.xz; vec2 uv = ( p - uHR.xy ) * uHR.zw; float h = uv.x > 0.0 && uv.y > 0.0 && uv.x < 1.0 && uv.y < 1.0 ? texture2D( uHgt, uv ).r : -20.0; float r = length( p ), t = abs( atan( p.x, - p.y ) ); float am = r < ${BAY.toFixed(1)} ? 0.42 : ( t > ${ALAND.toFixed(4)} && r < 900.0 ? 0.42 + 0.58 * smoothstep( ${BAY.toFixed(1)}, 900.0, r ) : 1.0 ); am *= uRough * smoothstep( 0.2, 5.0, - h ); float fa = 1.0 - smoothstep( 260.0, 900.0, length( position.xz ) );
	float y = 0.0; vec2 d = vec2( 0.0 ); ${WV.map(w => `{ float q = ${w[0].toFixed(5)} * p.x + ${w[1].toFixed(5)} * p.y - ${w[2].toFixed(5)} * uTime; y += ${w[3].toFixed(3)} * sin( q ); d += vec2( ${w[0].toFixed(5)}, ${w[1].toFixed(5)} ) * ( ${w[3].toFixed(3)} * cos( q ) ); }`).join('\n')}
	y *= am * fa; d *= am * fa; w.y += y; vCr = y; vWN = normalize( vec3( - d.x, 1.0, - d.y ) ); vWPos = w.xyz; vDep = h; vRP = uReflM * vec4( w.x, 0.0, w.z, 1.0 ); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: /* glsl */`varying vec3 vWPos, vWN; varying float vDep, vCr; varying vec4 vRP; ${GLSL_COMMON} uniform sampler2D tLut, uHgt, tRefl, tWN; uniform vec4 uHR; uniform float uSkyExp, uSunP, uReflOn, uCover, uRough, uUnder; uniform vec3 uNightSky, uGlow, uCloudCol, uAmb;
vec3 lut( vec3 d ) { float e = asin( clamp( d.y, -1.0, 1.0 ) ) / 1.5707963; e = sign( e ) * sqrt( abs( e ) ); return texture2D( tLut, vec2( atan( d.x, d.z ) / 6.2831853 + 0.5, e * 0.5 + 0.5 ) ).rgb; }
vec2 nz( vec2 p ) { return texture2D( tWN, p ).rg * 2.0 - 1.0; }
void main() { vec3 V = cameraPosition - vWPos; float dist = length( V ); V /= dist; vec2 p = vWPos.xz; float fd = 1.0 / ( 1.0 + dist * 0.006 );
	float bigN = texture2D( uNoise, p * 0.00061 + uTime * 0.0002 ).r, farK = smoothstep( 220.0, 1100.0, dist ); mat2 r1 = mat2( 0.891, 0.454, - 0.454, 0.891 ), r2 = mat2( 0.545, - 0.839, 0.839, 0.545 );
	vec2 n = nz( r1 * p * 0.0117 + vec2( uTime * 0.0055, uTime * 0.0038 ) ) * 0.15 * ( 1.0 - 0.75 * farK ) + nz( r2 * p * 0.0033 + vec2( uTime * 0.0017, - uTime * 0.0013 ) ) * 0.1 * farK * ( 0.4 + 1.2 * bigN ) + nz( vec2( p.y, - p.x ) * 0.0427 - vec2( uTime * 0.0105, - uTime * 0.0078 ) ) * 0.17 * ( 1.0 - 0.5 * farK ) + nz( r2 * p * 0.131 + vec2( - uTime * 0.021, uTime * 0.017 ) ) * 0.19 * ( 0.35 + 0.65 * fd ) + nz( r1 * p * 0.47 + vec2( uTime * 0.05, uTime * 0.035 ) ) * 0.15 * fd * fd; n *= ( 0.6 + 0.4 * uRough ) * ( 0.75 + 0.5 * bigN ) * ( 1.0 - 0.8 * smoothstep( 700.0, 2600.0, dist ) );
	if ( uRain > 0.01 && dist < 60.0 ) { vec2 rp = p * 2.2, ri = floor( rp ), rf = fract( rp ) - 0.5; float rh = hash2( ri ), rt = fract( uTime * 1.2 + rh ); float rd = length( rf ); n += rf * sin( ( rd - rt * 0.5 ) * 40.0 ) * smoothstep( 0.1, 0.0, abs( rd - rt * 0.5 ) ) * ( 1.0 - rt ) * uRain * 2.0; }
	vec3 N = normalize( vWN + vec3( - n.x, 0.0, - n.y ) ); if ( ! gl_FrontFacing ) N = - N; float nv = max( dot( N, V ), 0.0 );
	float dep = max( - vDep + vCr * 0.5, 0.0 ); vec3 L = uSunDir; float day = max( L.y, 0.0 );
	float F = 0.02 + 0.98 * pow( 1.0 - max( dot( normalize( vWN + ( N - vWN ) * 0.6 ), V ), 0.0 ), 5.0 ); F = min( F, 0.92 );
	vec3 light = uAmb * 0.9 + uSunCol * uSunP * day * 0.32; vec3 deep = vec3( 0.006, 0.035, 0.052 ), mid = vec3( 0.012, 0.105, 0.118 ), shal = vec3( 0.045, 0.23, 0.215 ); vec3 body = mix( shal, mix( mid, deep, smoothstep( 4.0, 13.0, dep ) ), smoothstep( 0.3, 5.0, dep ) ) * light;
	body += uSunCol * uSunP * vec3( 0.01, 0.09, 0.08 ) * pow( max( dot( - V, L ), 0.0 ), 3.0 ) * smoothstep( -0.05, 0.6, vCr ) * 0.55;
	vec3 R = reflect( - V, N ); R.y = abs( R.y ); vec3 rs = lut( normalize( R + vec3( 0.0, 0.02, 0.0 ) ) ) * uSkyExp + uNightSky + uGlow * exp( - R.y * 7.0 ); rs = mix( rs, uCloudCol * 0.8, uCover * 0.4 * smoothstep( 0.05, 0.4, R.y ) ); rs = mix( rs, uFogCol, exp( - R.y * 14.0 ) * 0.6 );
	if ( uReflOn > 0.5 ) { vec2 ru = vRP.xy / vRP.w * 0.5 + 0.5 + ( N.xz - vWN.xz * 0.3 ) * vec2( 0.09, 0.14 ) * ( 0.35 + 0.65 * fd ); ru = clamp( ru, 0.002, 0.998 ); vec4 q = texture2D( tRefl, ru ) * 0.6 + texture2D( tRefl, ru + vec2( 0.0, 0.012 ) ) * 0.25 + texture2D( tRefl, ru + vec2( 0.0, -0.012 ) ) * 0.15; rs = mix( rs, q.rgb, min( q.a, 1.0 ) ); }
	vec3 H = normalize( L + V ); float nh = max( dot( N, H ), 0.0 ), al = mix( 0.05, 0.27, smoothstep( 20.0, 600.0, dist ) ), a2 = al * al; float D = a2 / ( 3.1416 * pow( nh * nh * ( a2 - 1.0 ) + 1.0, 2.0 ) ); vec3 spec = uSunCol * uSunP * min( D, 60.0 ) * ( 0.02 + 0.98 * pow( 1.0 - max( dot( H, V ), 0.0 ), 5.0 ) ) * 0.17 * smoothstep( 0.0, 0.05, L.y );
	vec3 c = mix( body, rs, F ) + spec; float al1 = 1.0 - exp( - dep * 1.15 ); 
	float fn = texture2D( uNoise, p * 0.09 + uTime * 0.006 ).b * 0.6 + texture2D( uNoise, p * 0.31 - uTime * 0.011 ).b * 0.4; float sh = 0.0; if ( vDep > -4.5 ) { float wv = sin( dep * 3.4 + uTime * 1.15 + texture2D( uNoise, p * 0.02 ).r * 9.0 ); sh = smoothstep( 0.62, 0.0, dep ) * 0.9 + smoothstep( 0.25, 1.0, wv ) * smoothstep( 2.3, 0.3, dep ) * 0.75; sh *= smoothstep( 0.36, 0.62, fn + 0.14 ); }
	float cap = smoothstep( 0.33, 0.62, vCr ) * smoothstep( 0.55, 0.7, fn ) * 0.75 * uRough * mix( 0.2, 1.0, smoothstep( 430.0, 800.0, length( p ) ) ); float foam = clamp( max( sh, cap ), 0.0, 1.0 ); c = mix( c, light * 0.95 + ccLamp( vWPos, vec3( 0.0, 1.0, 0.0 ) ) * 0.4, foam ); c += ccLamp( vWPos, vec3( 0.0, 1.0, 0.0 ) ) * vec3( 0.03, 0.05, 0.05 );
	al1 = max( max( al1, F ), foam ); if ( ! gl_FrontFacing ) { c = body * 1.6 + lut( vec3( 0.0, 1.0, 0.0 ) ) * uSkyExp * pow( max( - V.y, 0.0 ), 3.0 ) * 0.5; al1 = 0.9; }
	gl_FragColor = vec4( ccFog( c, vWPos ), al1 ); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; scene.add(this.mesh);
    this.rc = new THREE.PerspectiveCamera(); this.rc.layers.set(2); this.rt = null; this.plane = new THREE.Plane(); this.q = new THREE.Vector4(); this.q2 = new THREE.Vector4(); this.rc.matrixWorldAutoUpdate = false;
  }
  // gespiegelte Kamera unter der Wasserlinie mit schräger Schnittebene
  reflect(eng, on) {
    this.u.uReflOn.value = on ? 1 : 0; if (!on) return; const c = eng.cam, R = this.rc, w = Math.max(2, Math.round(eng.w * 0.42)), h = Math.max(2, Math.round(eng.h * 0.42)); if (!this.rt || this.rt.width !== w || this.rt.height !== h) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType }); this.u.tRefl.value = this.rt.texture; }
    c.updateMatrixWorld(); const e = c.matrixWorld.elements; R.position.set(e[12], -e[13], e[14]); R.up.set(e[4], -e[5], e[6]); R.lookAt(e[12] - e[8], -(e[13] - e[9]), e[14] - e[10]); R.far = c.far; R.near = c.near; R.updateMatrixWorld(); R.matrixWorldInverse.copy(R.matrixWorld).invert(); R.projectionMatrix.copy(c.projectionMatrix); this.u.uReflM.value.multiplyMatrices(R.projectionMatrix, R.matrixWorldInverse);
    const p = this.plane.set(UP, 0.06).applyMatrix4(R.matrixWorldInverse), cp = this.q.set(p.normal.x, p.normal.y, p.normal.z, p.constant), P = R.projectionMatrix.elements, q = this.q2.set((Math.sign(cp.x) + P[8]) / P[0], (Math.sign(cp.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); cp.multiplyScalar(2 / cp.dot(q)); P[2] = cp.x; P[6] = cp.y; P[10] = cp.z + 1; P[14] = cp.w; R.projectionMatrixInverse.copy(R.projectionMatrix).invert();
    const r = eng.r; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.setClearColor(0, 0); r.render(eng.scene, R); r.setRenderTarget(null); r.shadowMap.autoUpdate = true;
  }
  update(cam, time, sunPower) { this.mesh.position.set(Math.round(cam.x / 3.2) * 3.2, 0, Math.round(cam.z / 3.2) * 3.2); this.mesh.updateMatrixWorld(); this.u.uSunP.value = sunPower; this.u.uRough.value = sea.rough; }
}
const UP = new THREE.Vector3(0, 1, 0);
