// Wolken als echter Raum: Ein Dichtefeld aus 3D-Rauschen wird Strahl für Strahl durchquert, jeder Punkt fragt den Lichtweg zur Sonne ab.
// Gerechnet wird in zwei Himmelspanoramen: Eines wird streifenweise erneuert und dann weich über das andere geblendet.
import * as THREE from 'three';
import { U } from '../render/mat.js';

export const H0 = 1050, H1 = 3150; // Unter- und Oberkante der Haufenwolken in Metern
const RAU = /* glsl */`
uvec3 hu( ivec3 p ) { uvec3 q = uvec3( p ) * uvec3( 1597334673U, 3812015801U, 2798796415U ); return ( q.x ^ q.y ^ q.z ) * uvec3( 1597334673U, 3812015801U, 2798796415U ); }
vec3 h3( ivec3 p ) { return vec3( hu( p ) ) * ( 1.0 / 4294967295.0 ); }
ivec3 md( ivec3 p, ivec3 n ) { return ( ( p % n ) + n ) % n; }
float perlin( vec3 p, ivec3 n ) { ivec3 i = ivec3( floor( p ) ); vec3 f = fract( p ), u = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 ); float r = 0.0;
	for ( int c = 0; c < 8; c ++ ) { ivec3 o = ivec3( c & 1, ( c >> 1 ) & 1, ( c >> 2 ) & 1 ); vec3 q = vec3( o ), w = mix( 1.0 - u, u, q ); r += w.x * w.y * w.z * dot( normalize( h3( md( i + o, n ) + 7 ) * 2.0 - 1.0 ), f - q ); } return r; }
float worley( vec3 p, ivec3 n ) { ivec3 i = ivec3( floor( p ) ); vec3 f = fract( p ); float m = 9.0; for ( int z = -1; z < 2; z ++ ) for ( int y = -1; y < 2; y ++ ) for ( int x = -1; x < 2; x ++ ) { ivec3 o = ivec3( x, y, z ); vec3 c = vec3( o ) + h3( md( i + o, n ) + 31 ) - f; m = min( m, dot( c, c ) ); } return 1.0 - clamp( sqrt( m ), 0.0, 1.0 ); }
float P( vec3 q, int f ) { return perlin( q * vec3( f, f, f / 4 ), ivec3( f, f, f / 4 ) ); }
float W( vec3 q, int f ) { return worley( q * vec3( f, f, f / 4 ), ivec3( f, f, f / 4 ) ); }`;

// Decke (2D-Wetterkarte): gemeinsam für Himmel und Wolkenschatten am Boden
export const DECKE = '( textureLod( uNoise, P / 15000.0, 3.0 ).r * 0.62 + textureLod( uNoise, P / 4300.0 + 0.37, 3.6 ).r * 0.38 )';
const NOISE_FS = `varying vec2 vUv; uniform float uZ; ${RAU}
void main() { vec3 q = vec3( vUv, uZ ); float p = P( q, 4 ) * 0.5 + P( q, 8 ) * 0.28 + P( q, 16 ) * 0.15 + P( q, 32 ) * 0.07; p = clamp( 0.5 + p * 1.25, 0.0, 1.0 ); float a = W( q, 8 ), b = W( q, 16 ), c = W( q, 32 ), w = a * 0.625 + b * 0.25 + c * 0.125; float k = ( 1.0 - w ) * 0.72, pw = clamp( ( p - k ) / ( 1.0 - k ) * 1.35 + 0.16, 0.0, 1.0 ); gl_FragColor = vec4( pw, a, b, c ); }`;

const PANO_FS = /* glsl */`varying vec2 vUv; uniform highp sampler3D tV; uniform sampler2D uNoise; uniform vec3 uKam, uL; uniform vec2 uOff; uniform vec4 uW; uniform float uCi, uSeed, uRe; // uRe: 0 trocken bis 1 Regenwolke
const float H0 = ${H0.toFixed(1)}, H1 = ${H1.toFixed(1)}, RE = 6.36e6;
#define LOD( t, u ) textureLod( t, u, 0.0 )
float decke( vec2 P ) { return ${DECKE}; }
float strecke( float h, float dy, float c2 ) { return 2.0 * h / ( dy + sqrt( dy * dy + 2.0 * c2 * h / RE ) ); }
// Dichte 0..1. q: x, z im mitwandernden Wolkenfeld, y = Höhe über dem Meer
float dichte( vec3 q, bool fein ) {
	float h = ( q.y - H0 ) / ( H1 - H0 ); if ( h > 1.0 ) return 0.0;
	if ( h < 0.0 ) { // Wolkenfetzen, die unter der Regendecke treiben
		float k = ( q.y - H0 ) / 560.0 + 1.0; if ( uRe < 0.02 || k < 0.0 ) return 0.0; float m = textureLod( uNoise, q.xz / 7400.0 + 0.13, 3.0 ).r, b = textureLod( tV, vec3( q.xz, q.y * 3.0 ) / 2300.0 + 0.4, 0.0 ).r, d = clamp( ( b - mix( 0.86, 0.5, uRe * smoothstep( 0.4, 0.62, m ) ) ) / 0.34, 0.0, 1.0 ) * smoothstep( 0.0, 0.35, k ); if ( d <= 0.0 ) return 0.0;
		if ( fein ) { vec3 e = textureLod( tV, vec3( q.xz, q.y * 2.5 ) / 620.0, 0.0 ).gba; float er = ( 1.0 - dot( e, vec3( 0.5, 0.32, 0.18 ) ) ) * 0.85; d = clamp( ( d - er ) / ( 1.0 - er ) * 1.6, 0.0, 1.0 ); } return d * 0.42; }
	float w = clamp( ( decke( q.xz ) - uW.x ) / uW.y, 0.0, 1.0 ); if ( w < 0.004 ) return 0.0; float top = uW.w * ( 0.35 + 0.65 * w ), pr = smoothstep( 0.0, 0.045, h ) * ( 1.0 - pow( clamp( h / top, 0.0, 1.0 ), 1.7 ) );
	float b = textureLod( tV, vec3( q.xz + q.y * vec2( 0.35, -0.2 ), q.y * 4.0 ) / 5200.0, 0.0 ).r, cov = sqrt( w ) * pr, d = clamp( ( b - 1.0 + cov * uW.z ) / 0.42, 0.0, 1.0 ); if ( d <= 0.0 ) return 0.0;
	if ( fein ) { vec3 e = textureLod( tV, vec3( q.xz, q.y * 4.0 ) / 1130.0, 0.0 ).gba; float f = dot( e, vec3( 0.5, 0.32, 0.18 ) ); f = mix( f, 1.0 - f, clamp( h * 7.0, 0.0, 1.0 ) ); float er = f * 0.62; d = clamp( ( d - er ) / ( 1.0 - er ), 0.0, 1.0 ); vec3 g = textureLod( tV, vec3( q.xz, q.y * 4.0 ) / 410.0 + 0.31, 0.0 ).gba; er = ( 1.0 - g.x * 0.6 - g.y * 0.4 ) * 0.5 * ( 1.0 - d ); d = clamp( ( d - er ) / ( 1.0 - er ) * 1.7, 0.0, 1.0 ); }
	return d * mix( 0.55, 1.0, clamp( h * 2.5, 0.0, 1.0 ) ); }
float hg( float mu, float g ) { float k = 1.0 + g * g - 2.0 * g * mu; return ( 1.0 - g * g ) / ( k * sqrt( k ) ); }
void main() {
	float a = ( vUv.x - 0.5 ) * 6.2831853, e = vUv.y * vUv.y * 1.5707963; vec3 d = vec3( sin( a ) * cos( e ), sin( e ), cos( a ) * cos( e ) ); float c2 = dot( d.xz, d.xz ), mu = dot( d, uL );
	float T = 1.0, S = 0.0, A = 0.0, D = 0.0; float t0 = strecke( H0 - 560.0 * step( 0.02, uRe ) - uKam.y, d.y, c2 ), t1 = strecke( H1 - uKam.y, d.y, c2 ); t1 = min( t1, t0 + 15000.0 );
	if ( t0 < 46000.0 && uW.x < 0.99 ) {
		float gr = ( t1 - t0 ) / float( SCHRITTE ), j = fract( 52.9829189 * fract( dot( gl_FragCoord.xy + uSeed, vec2( 0.06711056, 0.00583715 ) ) ) ), t = t0 + gr * j; int fein = 0;
		float p1 = min( mix( hg( mu, 0.78 ), hg( mu, -0.2 ), 0.38 ), 9.0 ), p2 = mix( hg( mu, 0.45 ), hg( mu, -0.12 ), 0.4 ), sig = 0.042;
		for ( int i = 0; i < SCHRITTE * 3; i ++ ) { if ( t > t1 || T < 0.012 ) break; float hx = t * t * c2 / ( 2.0 * RE ); vec3 q = uKam + d * t; q.y += hx; q.xz -= uOff;
			if ( fein == 0 ) { if ( dichte( q, false ) > 0.0 ) { fein = 5; t -= gr * 0.75; } else t += gr; continue; }
			float ds = gr * 0.25, n = dichte( q, true ); if ( n <= 0.003 ) { fein --; t += ds; continue; } fein = 5;
			float tau = 0.0, l = 38.0, x = 0.0; for ( int k = 0; k < 6; k ++ ) { x += l * 0.5; vec3 s = q + uL * x; s.y += ( x * x ) * ( 1.0 - uL.y * uL.y ) / ( 2.0 * RE ); tau += dichte( s, k < 3 ) * l; x += l * 0.5; l *= 1.75; if ( tau * sig > 14.0 ) break; } tau *= sig;
			float h = clamp( ( q.y - H0 ) / ( ( H1 - H0 ) * uW.w ), 0.0, 1.0 ), pu = mix( 1.0, 1.0 - exp( - n * 5.0 ), 0.55 - 0.45 * mu );
			float li = ( exp( - tau ) * p1 + 0.52 * exp( - tau * 0.32 ) * p2 + 0.3 * exp( - tau * 0.1 ) ) * pu; float am = mix( 0.42, 1.0, sqrt( h ) ) * mix( 1.0, 0.72, n );
			// geschlossene Decke: dicke Stellen dunkel, dünne lassen Licht durch; der Unterrand ist gewellt
			if ( uRe > 0.02 ) { vec2 u = q.xz + ( textureLod( uNoise, q.xz / 9000.0, 4.0 ).rg - 0.5 ) * 900.0; vec3 bu = textureLod( tV, vec3( u, q.y * 1.2 ) / 3900.0, 0.0 ).gba, bv = textureLod( tV, vec3( u.y, - u.x, q.y ) / 1500.0 + 0.37, 0.0 ).gba; float di = textureLod( uNoise, u / 13000.0, 3.4 ).r * 0.5 + textureLod( uNoise, u / vec2( 6100.0, 4300.0 ) + 0.3, 3.2 ).g * 0.22 + ( 1.0 - bu.x * 0.65 - bu.y * 0.35 ) * 0.3 + ( 0.5 - bv.x ) * 0.1 - 0.02; am *= mix( 1.0, mix( 0.3, 1.7, smoothstep( 0.36, 0.66, di ) ) * ( q.y < H0 ? 0.62 : 1.0 ), uRe ); }
			float w = T * ( 1.0 - exp( - n * ds * sig ) ); S += w * li; A += w * am; D += w * t; T *= exp( - n * ds * sig ); t += ds; }
		float z = smoothstep( 46000.0, 30000.0, t0 ); S *= z; A *= z; D *= z; T = 1.0 - ( 1.0 - T ) * z; }
	// Schleierwolken in 9 km Höhe
	if ( uCi > 0.01 ) { float t = strecke( 9000.0 - uKam.y, d.y, c2 ); vec2 q = uKam.xz + d.xz * t - uOff * 1.6; vec2 r = vec2( q.x * 0.89 + q.y * 0.45, - q.x * 0.45 + q.y * 0.89 ); vec2 wa = ( vec2( textureLod( uNoise, r / 41000.0, 4.0 ).r, textureLod( uNoise, r / 41000.0 + 0.5, 4.0 ).r ) - 0.5 ) * 7000.0; float f = textureLod( uNoise, ( r + wa ) / vec2( 90000.0, 26000.0 ), 2.0 ).r * 0.62 + textureLod( uNoise, ( r + wa * 0.5 ) / vec2( 70000.0, 9000.0 ) + 0.2, 1.5 ).r * 0.25 + textureLod( uNoise, ( r + wa * 0.3 ) / vec2( 30000.0, 4600.0 ), 1.0 ).g * 0.13; float g = textureLod( uNoise, q / 47000.0 + 0.7, 3.0 ).r;
		float c = smoothstep( 0.44, 0.82, f ) * smoothstep( 0.35, 0.65, g ) * uCi * smoothstep( 120000.0, 40000.0, t ); float w = T * c; S += w * ( 0.35 + 0.16 * min( hg( mu, 0.7 ), 9.0 ) ); A += w * 0.9; D += w * min( t, 60000.0 ) * 0.5; T *= 1.0 - c; }
	gl_FragColor = vec4( S, A, D / 40000.0, 1.0 - T ); }`;

// Abfrage des Panoramas; verschoben um Kameraweg und Wolkenzug seit der Berechnung
export const WOLKE_GLSL = /* glsl */`uniform sampler2D tWA, tWB; uniform vec4 uWoA, uWoB; uniform vec3 uWoS, uWoU; uniform vec2 uWoP; uniform float uWoL;
vec4 woTex( sampler2D t, vec3 d, vec4 s, float l ) { vec2 p = d.xz / max( d.y, 0.011 ) * uWoP.x + s.xy; vec3 q = normalize( vec3( p.x, s.z, p.y ) ); return textureLod( t, vec2( atan( q.x, q.z ) / 6.2831853 + 0.5, sqrt( asin( clamp( q.y, 0.0, 1.0 ) ) / 1.5707963 ) ), l ); }
// liefert vormultiplizierte Farbe und Deckung; him: Himmelsfarbe dahinter (für den Dunst)
vec4 ccWolkenL( vec3 d, vec3 him, float l ) { l = max( l - uWoL, 0.0 ); vec4 w = uWoB.w > 0.0 ? mix( woTex( tWA, d, uWoA, l ), woTex( tWB, d, uWoB, l ), uWoB.w ) : woTex( tWA, d, uWoA, l ); float k = smoothstep( 0.0, 0.03, d.y ); w *= k; float di = w.b / max( w.a, 0.002 ) * 40000.0, tr = exp( - di / uWoP.y ); return vec4( mix( him * w.a, uWoS * w.r + uWoU * w.g, tr ), w.a ); }
vec4 ccWolken( vec3 d, vec3 him ) { return ccWolkenL( d, him, 0.0 ); }`;

// Das Streumuster der Startpunkte löscht sich in jedem 3x3-Block fast aus; Kanten bleiben durch das Gewicht scharf
const FILTER_FS = 'uniform sampler2D tR; void main() { ivec2 c = ivec2( gl_FragCoord.xy ), n = textureSize( tR, 0 ); vec4 m = texelFetch( tR, c, 0 ), s = m; float w = 1.0; for ( int y = -1; y < 2; y ++ ) for ( int x = -1; x < 2; x ++ ) { if ( x == 0 && y == 0 ) continue; ivec2 q = c + ivec2( x, y ); q.x = ( q.x + n.x ) % n.x; q.y = clamp( q.y, 0, n.y - 1 ); vec4 v = texelFetch( tR, q, 0 ); float d = v.a - m.a, g = 1.0 / ( 1.0 + 40.0 * d * d ); s += v * g; w += g; } gl_FragColor = s / w; }';
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); tri.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const GR = { 0: [1024, 256, 26, 24], 1: [2048, 512, 36, 32], 2: [3072, 768, 48, 48], 3: [4096, 1024, 60, 64] }; // Breite, Höhe, Schritte, Streifen
export class Wolken {
  constructor(r) {
    this.r = r; this.off = new THREE.Vector2(3100, -900); this.sc = new THREE.Scene(); this.cam = new THREE.Camera(); this.q = new THREE.Mesh(tri); this.q.frustumCulled = false; this.sc.add(this.q); this.L = new THREE.Vector3(0, 1, 0); this.st = null; this.stufe = -1; this.t = 0;
    this.u = { tWA: { value: null }, tWB: { value: null }, uWoA: { value: new THREE.Vector4(0, 0, 1500, 0) }, uWoB: { value: new THREE.Vector4(0, 0, 1500, 0) }, uWoS: { value: new THREE.Color(2.6, 2.6, 2.6) }, uWoU: { value: new THREE.Color(0.4, 0.45, 0.5) }, uWoP: { value: new THREE.Vector2(1500, 20000) }, uWoL: { value: 0 } };
    this.pu = { tV: { value: null }, uNoise: U.uNoise, uKam: { value: new THREE.Vector3() }, uL: { value: new THREE.Vector3(0, 1, 0) }, uOff: { value: new THREE.Vector2() }, uW: { value: new THREE.Vector4(0.5, 0.2, 0.7, 0.6) }, uCi: { value: 0.3 }, uSeed: { value: 0 }, uRe: { value: 0 } };
    this.mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: PANO_FS, uniforms: this.pu, depthTest: false, depthWrite: false, defines: { SCHRITTE: 48 } });
    this.fil = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FILTER_FS, uniforms: { tR: { value: null } }, depthTest: false, depthWrite: false });
    this.w = { cover: 0.4, dim: 0, wind: 1, haze: 1 };
  }
  raum() { // 3D-Rauschen einmal auf der Grafikkarte erzeugen
    const r = this.r, alt = r.getRenderTarget(), n = 128, z = 32, v = this.vol = new THREE.WebGL3DRenderTarget(n, n, z, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, wrapR: THREE.RepeatWrapping, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: NOISE_FS, uniforms: { uZ: { value: 0 } }, depthTest: false, depthWrite: false }); this.q.material = m; for (let i = 0; i < z; i++) { m.uniforms.uZ.value = (i + 0.5) / z; r.setRenderTarget(v, i); r.render(this.sc, this.cam); } r.setRenderTarget(alt); m.dispose(); this.pu.tV.value = v.texture;
  }
  groesse(s) { if (s === this.stufe) return; this.stufe = s; const [w, h, n, k] = GR[s]; for (const t of this.rt || []) t.dispose(); this.roh?.dispose(); this.roh = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.rt = [0, 1].map(() => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true })); this.u.uWoL.value = Math.log2(4096 / w); this.mat.defines.SCHRITTE = n; this.mat.needsUpdate = true; this.n = k; this.st = null; }
  // Wetterwerte in Form der Decke übersetzen: Schwelle, Weichheit, Ausfransung, Höhe
  form() { const c = this.w.cover, v = this.pu.uW.value; v.set(0.69 - c * 0.5, 0.2, 0.92 + 0.5 * Math.max(0, c - 0.5) * 2, 0.4 + 0.5 * Math.min(1, c * 1.1)); this.pu.uCi.value = 0.55 * (1 - this.w.dim); const q = Math.max(0, Math.min(1, (this.w.dim - 0.45) / 0.3)); this.pu.uRe.value = q * q * (3 - 2 * q); return v; }
  beginn(cam, t) { this.form(); this.pu.uKam.value.set(cam.x, Math.min(Math.max(cam.y, 0), 800), cam.z); this.pu.uOff.value.copy(this.off); this.pu.uL.value.copy(this.L); this.pu.uSeed.value = (this.pu.uSeed.value + 17.3) % 512; return { cam: this.pu.uKam.value.clone(), off: this.off.clone(), L: this.L.clone(), t, i: 0, c: this.w.cover }; }
  streifen(ziel, i, n) { const r = this.r, R = this.roh, alt = r.getRenderTarget(), ac = r.autoClear, w = Math.ceil(R.width / n); this.q.material = this.mat; R.scissorTest = true; R.scissor.set(i * w, 0, Math.min(w, R.width - i * w), R.height); r.autoClear = false; r.setRenderTarget(R); r.render(this.sc, this.cam); if (i === n - 1) { this.q.material = this.fil; this.fil.uniforms.tR.value = R.texture; r.setRenderTarget(ziel); r.render(this.sc, this.cam); } r.setRenderTarget(alt); r.autoClear = ac; }
  schub(v, a, cam) { v.x = cam.x - a.cam.x - (this.off.x - a.off.x); v.y = cam.z - a.cam.z - (this.off.y - a.off.y); v.z = 1500 - a.cam.y; }
  // dt: Weltzeit, cam: Kameraposition, stufe: 0..3
  update(dt, cam, stufe) {
    if (!this.vol) this.raum(); this.groesse(stufe); this.t += dt; const g = 9 + 8 * this.w.wind; this.off.x += dt * g * 0.92; this.off.y += dt * g * 0.39; const u = this.u;
    const a = this.st, sprung = !a || this.t - a.t > 24 || a.L.dot(this.L) < 0.9985 || Math.abs(a.c - this.w.cover) > 0.09 || a.cam.distanceTo(cam) > 1500;
    if (sprung) { const s = this.st = this.beginn(cam, this.t); this.streifen(this.rt[0], 0, 1); u.tWA.value = this.rt[0].texture; u.tWB.value = this.rt[1].texture; u.uWoB.value.w = 0; this.neu = null; s.i = this.n; }
    else if (!this.neu) this.neu = this.beginn(cam, this.t);
    else if (this.neu.i < this.n) { this.streifen(this.rt[1], this.neu.i++, this.n); }
    else { const k = u.uWoB.value.w = Math.min(1, u.uWoB.value.w + dt * 1.4); if (k >= 1) { this.rt.reverse(); this.st = this.neu; this.neu = null; u.tWA.value = this.rt[0].texture; u.tWB.value = this.rt[1].texture; u.uWoB.value.w = 0; } }
    this.schub(u.uWoA.value, this.st, cam); if (this.neu) this.schub(u.uWoB.value, this.neu, cam); u.uWoP.value.set(1500 - Math.min(Math.max(cam.y, 0), 800), 26000 / Math.max(0.6, this.w.haze));
    // Schatten am Boden: gleiche Decke, gleiche Wanderung
    const f = this.form(), c = this.w.cover; U.uWoD.value.set(this.off.x, this.off.y, f.x + f.y * 0.38, this.w.dim > 0.6 ? 0 : 0.74 * Math.min(1, c * 3) * (1 - this.w.dim)); U.uWoE.value = 1 / (f.y * 0.5);
  }
}
