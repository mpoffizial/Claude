// Himmel: echte Atmosphärenstreuung in eine kleine Tabelle gerechnet, dazu Wolken, Sterne, Mond und die Umgebungsbeleuchtung.
import * as THREE from 'three';
import { U } from '../render/mat.js';

const SCATTER = /* glsl */`
const float RE = 6360e3, RA = 6420e3; const vec3 BR = vec3( 5.8e-6, 13.5e-6, 33.1e-6 ); const float BM = 4.5e-6;
float hitA( vec3 o, vec3 d ) { float b = dot( o, d ), c = dot( o, o ) - RA * RA; return - b + sqrt( max( b * b - c, 0.0 ) ); }
vec3 sky( vec3 d, vec3 s, float haze ) {
	vec3 o = vec3( 0.0, RE + 60.0, 0.0 ); float t = hitA( o, d ); float g = dot( o, d ) * dot( o, d ) - ( dot( o, o ) - RE * RE ); if ( d.y < 0.0 && g > 0.0 ) t = min( t, - dot( o, d ) - sqrt( g ) );
	float bm = BM * haze, mu = dot( d, s ), st = t / 20.0; float pr = 0.0597 * ( 1.0 + mu * mu ), gg = 0.76; float pm = 0.1194 * ( ( 1.0 - gg * gg ) * ( 1.0 + mu * mu ) ) / ( ( 2.0 + gg * gg ) * pow( 1.0 + gg * gg - 2.0 * gg * mu, 1.5 ) );
	vec3 R = vec3( 0.0 ), M = vec3( 0.0 ); float dr = 0.0, dm = 0.0;
	for ( int i = 0; i < 20; i ++ ) { vec3 p = o + d * st * ( float( i ) + 0.5 ); float h = max( length( p ) - RE, 0.0 ); float hr = exp( - h / 8000.0 ) * st, hm = exp( - h / 1300.0 ) * st; dr += hr; dm += hm;
		float lt = hitA( p, s ) / 8.0, lr = 0.0, lm = 0.0; float sh = 1.0;
		for ( int j = 0; j < 8; j ++ ) { vec3 q = p + s * lt * ( float( j ) + 0.5 ); float hh = length( q ) - RE; if ( hh < 0.0 ) { sh = 0.0; break; } lr += exp( - hh / 8000.0 ) * lt; lm += exp( - hh / 1300.0 ) * lt; }
		if ( sh > 0.0 ) { vec3 tau = BR * ( dr + lr ) + bm * 1.1 * ( dm + lm ) + vec3( 0.65e-6, 1.88e-6, 0.085e-6 ) * ( dr + lr ); vec3 a = exp( - tau ); R += a * hr; M += a * hm; } }
	vec3 tv = BR * dr + bm * 1.1 * dm; float up = clamp( s.y * 1.6 + 0.12, 0.0, 1.0 );
	return 22.0 * ( R * BR * pr + M * bm * pm ) + ( vec3( 1.0 ) - exp( - tv ) ) * vec3( 0.06, 0.14, 0.46 ) * up * ( 0.55 + 0.45 * smoothstep( -0.1, 0.35, s.y ) ); }`;

export class Sky {
  constructor(renderer) {
    this.r = renderer; this.haze = 1; this.sunDir = new THREE.Vector3(0, 1, 0); this.moonDir = new THREE.Vector3();
    this.lut = new THREE.WebGLRenderTarget(256, 128, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, depthBuffer: false });
    this.lutMat = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { s: { value: this.sunDir }, hz: { value: 1 } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
      fragmentShader: `varying vec2 vUv; uniform vec3 s; uniform float hz; ${SCATTER}
void main(){ float a = ( vUv.x - 0.5 ) * 6.2831853, e = ( vUv.y - 0.5 ) * 2.0; e = sign( e ) * e * e * 1.5707963; vec3 d = vec3( sin( a ) * cos( e ), sin( e ), cos( a ) * cos( e ) ); gl_FragColor = vec4( sky( d, s, hz ), 1.0 ); }` });
    this.quadScene = new THREE.Scene(); this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.lutMat); this.quad.frustumCulled = false; this.quadScene.add(this.quad);
    this.u = { tLut: { value: this.lut.texture }, uCover: { value: 0.45 }, uCloudCol: { value: new THREE.Color(1, 1, 1) }, uCloudDark: { value: new THREE.Color(0.4, 0.45, 0.5) }, uStars: { value: 0 }, uMoonDir: { value: this.moonDir }, uExp: { value: 1 }, uEnv: { value: 0 }, uSunDisc: { value: 1 }, uNightSky: { value: new THREE.Color(0.004, 0.007, 0.016) }, uGround: { value: new THREE.Color(0.1, 0.1, 0.1) }, uGlow: { value: new THREE.Color(0, 0, 0) } };
    this.mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...U, ...this.u },
      vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4( mat3( modelViewMatrix ) ) * vec4( position, 1.0 ); gl_Position = p.xyww; }',
      fragmentShader: /* glsl */`varying vec3 vD; uniform sampler2D tLut, uNoise; uniform float uTime, uCover, uStars, uExp, uEnv, uSunDisc, uLightning; uniform vec3 uSunDir, uMoonDir, uCloudCol, uCloudDark, uFogCol, uFogSun, uFogP, uNightSky, uGround, uSunCol, uGlow;
vec3 lut( vec3 d ) { float e = asin( clamp( d.y, -1.0, 1.0 ) ) / 1.5707963; e = sign( e ) * sqrt( abs( e ) ); return texture2D( tLut, vec2( atan( d.x, d.z ) / 6.2831853 + 0.5, e * 0.5 + 0.5 ) ).rgb; }
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float dens( vec2 p, float lo ) { float a = texture2D( uNoise, p ).r * 0.62 + texture2D( uNoise, p * 2.7 + 0.3 ).g * 0.26 + texture2D( uNoise, p * 9.0 + 0.7 ).b * 0.12; return smoothstep( lo, lo + 0.2, a ); }
void main(){
	vec3 d = normalize( vD ); vec3 dd = vec3( d.x, max( d.y, 0.0 ), d.z ); vec3 c = lut( normalize( dd + vec3( 0.0, 0.004, 0.0 ) ) ) * uExp + uNightSky * ( 0.5 + 0.8 * ( 1.0 - dd.y ) );
	c += uGlow * exp( - dd.y * 7.0 );
	float mu = max( dot( d, uSunDir ), 0.0 );
	if ( uStars > 0.01 && d.y > 0.0 ) { vec3 q = d * 210.0; vec2 sp = vec2( atan( d.x, d.z ) * 95.0, d.y * 150.0 ); vec2 ci = floor( sp ); float h = h21( ci ); vec2 o = fract( sp ) - 0.5 - ( vec2( h21( ci + 3.1 ), h21( ci + 9.7 ) ) - 0.5 ) * 0.7;
		float s = step( 0.93, h ) * smoothstep( 0.09 + 0.06 * fract( h * 91.0 ), 0.0, length( o ) ); s *= 0.65 + 0.35 * sin( uTime * ( 2.0 + h * 5.0 ) + h * 50.0 ); c += vec3( 0.8, 0.9, 1.0 ) * s * uStars * smoothstep( 0.0, 0.25, d.y ) * 1.3;
		float mw = texture2D( uNoise, vec2( d.x * 0.6 + d.y * 0.4, d.z * 0.5 ) ).r; c += vec3( 0.05, 0.055, 0.09 ) * smoothstep( 0.35, 0.8, mw ) * smoothstep( 0.32, 0.0, abs( d.x * 0.7 - d.z * 0.5 + d.y * 0.25 - 0.1 ) ) * uStars * smoothstep( 0.05, 0.4, d.y ) * 0.6; }
	float md = dot( d, uMoonDir ); if ( uStars > 0.01 ) { float r = acos( clamp( md, -1.0, 1.0 ) ); vec3 t = normalize( cross( uMoonDir, vec3( 0.0, 1.0, 0.0 ) ) ); vec2 mp = vec2( dot( d, t ), dot( d, cross( t, uMoonDir ) ) ) / 0.024;
		float cr = texture2D( uNoise, mp * 0.17 + 0.2 ).r; c += ( vec3( 1.0, 0.96, 0.86 ) * smoothstep( 1.0, 0.93, length( mp ) ) * ( 0.55 + 0.6 * cr ) * 2.2 * step( 0.0, md ) + vec3( 0.25, 0.3, 0.42 ) * pow( max( md, 0.0 ), 90.0 ) * 0.28 ) * uStars; }
	float disc = smoothstep( 0.99992, 0.99997, mu ) * uSunDisc; vec3 sun = uSunCol * ( disc * 26.0 + pow( mu, 900.0 ) * 0.5 * uSunDisc );
	float ca = 0.0; vec3 cc = vec3( 0.0 );
	if ( d.y > 0.015 && uCover > 0.02 ) {
		float lo = mix( 0.72, 0.24, uCover ); vec2 w = vec2( uTime * 0.0011, uTime * 0.0004 ); vec2 p0 = d.xz / ( d.y + 0.09 ) * 0.17 + w; float T = 1.0; vec2 st = d.xz / ( d.y + 0.09 ) * 0.0055, ls = uSunDir.xz * 0.012 / ( abs( uSunDir.y ) + 0.35 );
		for ( int i = 0; i < CLOUD_STEPS; i ++ ) { float f = ( float( i ) + 0.5 ) / float( CLOUD_STEPS ); vec2 p = p0 + st * f; float n = dens( p, lo + abs( f - 0.35 ) * 0.22 ); if ( n < 0.01 ) continue;
			float sh = dens( p + ls * ( 1.0 - f ), lo ) * 0.7 + dens( p + ls * 2.3, lo + 0.06 ) * 0.5; float lit = exp( - sh * 1.7 ); float a = n * ( 1.0 - exp( - 5.0 / float( CLOUD_STEPS ) ) );
			vec3 cl = mix( uCloudDark, uCloudCol, lit * ( 0.55 + 0.45 * f ) ) + uSunCol * pow( mu, 12.0 ) * lit * 0.5 * uSunDisc + uLightning * vec3( 0.7, 0.8, 1.0 ) * ( 0.4 + n ); cc += cl * a * T; T *= 1.0 - a; }
		ca = ( 1.0 - T ) * smoothstep( 0.015, 0.16, d.y ); cc *= smoothstep( 0.015, 0.16, d.y ); }
	c = c * ( 1.0 - ca ) + cc + sun * ( 1.0 - ca ) * ( 1.0 - ca );
	float hz = exp( - max( d.y, 0.0 ) * ( 16.0 / max( uFogP.z, 0.6 ) ) ) * clamp( uFogP.z * 0.55, 0.0, 1.0 ); vec3 fc = mix( uFogCol, uFogSun, pow( mu, 6.0 ) ); c = mix( c, fc, hz );
	if ( uEnv > 0.5 && d.y < 0.0 ) c = mix( fc, uGround, smoothstep( 0.0, -0.12, d.y ) );
	gl_FragColor = vec4( min( c, vec3( 60.0 ) ), 1.0 ); }`, defines: { CLOUD_STEPS: 6 } });
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), this.mat); this.dome.frustumCulled = false; this.dome.renderOrder = -10;
    this.envScene = new THREE.Scene(); this.envDome = new THREE.Mesh(this.dome.geometry, this.mat.clone()); this.envDome.material.uniforms = { ...U, ...this.u, uEnv: { value: 1 }, uSunDisc: { value: 0 } }; this.envDome.material.defines.CLOUD_STEPS = 3; this.envDome.scale.setScalar(10); this.envDome.frustumCulled = false; this.envScene.add(this.envDome);
    this.pmrem = new THREE.PMREMGenerator(renderer); this.env = null;
  }
  renderLut() { const r = this.r, t = r.getRenderTarget(); this.lutMat.uniforms.hz.value = this.haze; r.setRenderTarget(this.lut); r.render(this.quadScene, this.quadCam); r.setRenderTarget(t); }
  renderEnv(scene) { const old = this.env; this.env = this.pmrem.fromScene(this.envScene, 0.02, 0.1, 100, { size: 128 }); scene.environment = this.env.texture; if (old) old.dispose(); }
}

// Dieselbe Streuung auf der CPU, um Sonnen-, Nebel- und Wolkenfarben zu bestimmen
const RE = 6360e3, RA = 6420e3, BR = [5.8e-6, 13.5e-6, 33.1e-6], OZ = [0.65e-6, 1.88e-6, 0.085e-6], BM = 4.5e-6;
const hitA = (o, d) => { const b = o[0] * d[0] + o[1] * d[1] + o[2] * d[2], c = o[0] ** 2 + o[1] ** 2 + o[2] ** 2 - RA * RA; return -b + Math.sqrt(Math.max(b * b - c, 0)); };
export function sunTransmit(sy, haze) {
  const o = [0, RE + 60, 0], sx = Math.sqrt(Math.max(0, 1 - sy * sy)), d = [sx, Math.max(sy, -0.02), 0], t = hitA(o, d) / 32; let r = 0, m = 0;
  for (let i = 0; i < 32; i++) { const x = d[0] * t * (i + .5), y = o[1] + d[1] * t * (i + .5), h = Math.max(0, Math.hypot(x, y) - RE); r += Math.exp(-h / 8000) * t; m += Math.exp(-h / 1300) * t; }
  return BR.map((b, i) => Math.exp(-(b + OZ[i]) * r - BM * haze * 1.1 * m));
}
export function skyColor(d, s, haze) {
  const o = [0, RE + 60, 0], st = hitA(o, d) / 14, mu = d[0] * s[0] + d[1] * s[1] + d[2] * s[2], g = 0.76, bm = BM * haze;
  const pr = 0.0597 * (1 + mu * mu), pm = 0.1194 * ((1 - g * g) * (1 + mu * mu)) / ((2 + g * g) * Math.pow(1 + g * g - 2 * g * mu, 1.5)); let dr = 0, dm = 0; const R = [0, 0, 0], Mi = [0, 0, 0];
  for (let i = 0; i < 14; i++) {
    const p = [d[0] * st * (i + .5), o[1] + d[1] * st * (i + .5), d[2] * st * (i + .5)], h = Math.max(0, Math.hypot(...p) - RE), hr = Math.exp(-h / 8000) * st, hm = Math.exp(-h / 1300) * st; dr += hr; dm += hm;
    const lt = hitA(p, s) / 6; let lr = 0, lm = 0, ok = true;
    for (let j = 0; j < 6; j++) { const q = [p[0] + s[0] * lt * (j + .5), p[1] + s[1] * lt * (j + .5), p[2] + s[2] * lt * (j + .5)], hh = Math.hypot(...q) - RE; if (hh < 0) { ok = false; break; } lr += Math.exp(-hh / 8000) * lt; lm += Math.exp(-hh / 1300) * lt; }
    if (ok) for (let k = 0; k < 3; k++) { const a = Math.exp(-(BR[k] + OZ[k]) * (dr + lr) - bm * 1.1 * (dm + lm)); R[k] += a * hr; Mi[k] += a * hm; }
  }
  const up = Math.max(0, Math.min(1, s[1] * 1.6 + 0.12)), q = Math.max(0, Math.min(1, (s[1] + 0.1) / 0.45)), ms = [0.06, 0.14, 0.46], w = up * (0.55 + 0.45 * q * q * (3 - 2 * q));
  return [0, 1, 2].map(k => 22 * (R[k] * BR[k] * pr + Mi[k] * bm * pm) + (1 - Math.exp(-BR[k] * dr - bm * 1.1 * dm)) * ms[k] * w);
}
