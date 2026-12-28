// Renderer, Schattenkaskaden und Nachbearbeitung (Umgebungsverdeckung, Lichtblüte, Sonnenstrahlen, Tonwerte, Kantenglättung)
import * as THREE from 'three';
import { U } from './mat.js';
import { clamp, damp } from '../core/math.js';
import { Vorbild, Regenkarte } from './nass.js';
import { Belichtung, BEL } from './belichtung.js';

export const PRESETS = {
  niedrig: { scale: 0.7, msaa: 0, fxaa: 1, ao: 0, bloom: 1, rays: 0, shadow: 1, view: 0.55, veg: 0.4, water: 1, dpr: 1, env: 1, probe: 0, mir: 0, wolken: 0, nass: 0 },
  mittel: { scale: 0.85, msaa: 0, fxaa: 1, ao: 1, bloom: 1, rays: 0, shadow: 2, view: 0.8, veg: 0.7, water: 1, dpr: 1.25, env: 1, probe: 64, mir: 384, wolken: 1, nass: 1 },
  hoch: { scale: 1, msaa: 4, fxaa: 0, ao: 1, bloom: 1, rays: 1, shadow: 3, view: 1, veg: 1, water: 2, dpr: 1.5, env: 1, probe: 128, mir: 640, wolken: 2, nass: 2 },
  ultra: { scale: 1, msaa: 4, fxaa: 0, ao: 2, bloom: 1, rays: 1, shadow: 4, view: 1.35, veg: 1.3, water: 2, dpr: 2, env: 1, probe: 256, mir: 1024, wolken: 3, nass: 3 },
};
const SH = [null, { n: 1, size: 1024, r: [34] }, { n: 2, size: 1536, r: [24, 120] }, { n: 3, size: 2048, r: [18, 75, 380] }, { n: 3, size: 3072, r: [20, 95, 560] }];
// Tonkurve: AgX (aus three.js) mit etwas mehr Kontrast und Farbe, damit Lichter wie bei einer Kamera ausbleichen
const TON = 'vec3 ccLook( vec3 v ) { v = pow( max( v, 0.0 ), vec3( uTon.x ) ); return mix( vec3( dot( v, vec3( 0.2126, 0.7152, 0.0722 ) ) ), v, uTon.y ); }\n' + THREE.ShaderChunk.tonemapping_pars_fragment.replace('color = AgXOutsetMatrix * color;', 'color = AgXOutsetMatrix * ccLook( color );');
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const FULL = new THREE.BufferGeometry(); FULL.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); FULL.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const pass = (fs, uniforms, defines) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + fs, uniforms, defines: defines || {}, depthTest: false, depthWrite: false });
const DEPTH = /* glsl */`uniform sampler2D tDepth; uniform vec4 uProj; uniform vec2 uNF; float linZ( float d ) { return uNF.x * uNF.y / ( uNF.y - d * ( uNF.y - uNF.x ) ); } vec3 vpos( vec2 uv ) { float z = linZ( texture2D( tDepth, uv ).x ); return vec3( ( uv * 2.0 - 1.0 ) * uProj.xy * z, - z ); }`;

export class Engine {
  constructor(canvas) {
    this.canvas = canvas; const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, stencil: false, powerPreference: 'high-performance' });
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.setPixelRatio(1);
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(60, 1.6, 0.2, 9000); this.vmCam = new THREE.PerspectiveCamera(52, 1.6, 0.012, 60); this.vmCam.layers.set(1); this.vmOn = false;
    this.lights = []; this.q = { ...PRESETS.hoch }; this.dyn = 1; this.exposure = 0.5; this.grade = { sat: 1.06, con: 1.05, warm: 0, vig: 0.28, grain: 0.02, fade: 0, red: 0, blur: 0, flash: 0, drug: 0, dof: 0, focus: 8 }; this.sunVis = 1; this.sunDir = U.uSunDir.value;
    this.quad = new THREE.Mesh(FULL); this.quad.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.quad); this.qc = new THREE.Camera(); this.frame = 0; this.prevVP = new THREE.Matrix4(); this.w = this.h = 2; this.vor = new Vorbild(this); this.regen = new Regenkarte(this); this.bel = new Belichtung(); this.cam.layers.enable(4); this.buildPasses(); this.setQuality({});
  }
  buildPasses() {
    const t = () => ({ value: null }), B = this.tBel = t(), D = { tDepth: t(), uProj: { value: new THREE.Vector4() }, uNF: { value: new THREE.Vector2() } }; this.D = D;
    this.mAO = pass(/* glsl */`${DEPTH} uniform vec2 uPx, uNFV; uniform vec4 uProjV; uniform float uFr;
float h( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
vec3 vposV( vec2 uv ) { float d = texture2D( tDepth, uv ).x; if ( d > 0.05 ) return vec3( 0.0, 0.0, -1e3 ); d /= 0.04; float z = uNFV.x * uNFV.y / ( uNFV.y - d * ( uNFV.y - uNFV.x ) ); return vec3( ( uv * 2.0 - 1.0 ) * uProjV.xy * z, - z ); }
void main() { float d0 = texture2D( tDepth, vUv ).x; if ( d0 > 0.99999 ) { gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 ); return; }
	if ( d0 < 0.05 ) { // Hände und Waffe vor dem Auge
		vec3 p = vposV( vUv ), dx1 = vposV( vUv + vec2( uPx.x, 0.0 ) ) - p, dx2 = p - vposV( vUv - vec2( uPx.x, 0.0 ) ), dy1 = vposV( vUv + vec2( 0.0, uPx.y ) ) - p, dy2 = p - vposV( vUv - vec2( 0.0, uPx.y ) ), n = normalize( cross( abs( dx1.z ) < abs( dx2.z ) ? dx1 : dx2, abs( dy1.z ) < abs( dy2.z ) ? dy1 : dy2 ) );
		const float R = 0.05; float sr = min( R / ( -p.z * uProjV.y ) * 0.5, 0.2 ), a0 = h( gl_FragCoord.xy + uFr ) * 6.2831853, o = 0.0, asp = uPx.x / uPx.y;
		for ( int i = 0; i < N; i ++ ) { float f = ( float( i ) + 0.5 ) / float( N ), a = a0 + float( i ) * 2.399963; vec3 q = vposV( vUv + vec2( cos( a ) * asp, sin( a ) ) * sr * f ) - p; float l2 = dot( q, q ), l = sqrt( l2 ) + 1e-5; o += max( ( dot( q, n ) - 0.0006 ) / l - 0.06, 0.0 ) * smoothstep( R * R * 1.3, 0.0, l2 ); }
		gl_FragColor = vec4( clamp( 1.0 - o * 1.9 / float( N ), 0.0, 1.0 ), clamp( -p.z * 0.08, 0.0, 1.0 ), 0.0, 1.0 ); return; }
	vec3 p = vpos( vUv ); vec3 dx1 = vpos( vUv + vec2( uPx.x, 0.0 ) ) - p, dx2 = p - vpos( vUv - vec2( uPx.x, 0.0 ) ), dy1 = vpos( vUv + vec2( 0.0, uPx.y ) ) - p, dy2 = p - vpos( vUv - vec2( 0.0, uPx.y ) );
	vec3 n = normalize( cross( abs( dx1.z ) < abs( dx2.z ) ? dx1 : dx2, abs( dy1.z ) < abs( dy2.z ) ? dy1 : dy2 ) );
	float R = min( 0.55 + 0.014 * -p.z, 2.4 ), sr = min( R / ( -p.z * uProj.y ) * 0.5, 0.12 ), a0 = h( gl_FragCoord.xy + uFr ) * 6.2831853, o = 0.0; float asp = uPx.x / uPx.y;
	for ( int i = 0; i < N; i ++ ) { float f = ( float( i ) + 0.5 ) / float( N ), a = a0 + float( i ) * 2.399963; vec2 u = vUv + vec2( cos( a ) * asp, sin( a ) ) * sr * sqrt( f ) ; vec3 q = vpos( u ) - p; float l2 = dot( q, q ); float l = sqrt( l2 ) + 1e-4, c = max( ( dot( q, n ) - 0.006 - 0.0022 * -p.z ) / l - 0.08, 0.0 ); o += c * smoothstep( R * R * 1.4, 0.0, l2 ); }
	float ao = clamp( 1.0 - o * 1.75 / float( N ), 0.0, 1.0 ); gl_FragColor = vec4( ao, clamp( -p.z / 400.0, 0.0, 1.0 ), 0.0, 1.0 ); }`, { ...D, uPx: { value: new THREE.Vector2() }, uFr: { value: 0 }, uNFV: { value: new THREE.Vector2(this.vmCam.near, this.vmCam.far) }, uProjV: { value: new THREE.Vector4() } }, { N: 10 });
    this.mABlur = pass(/* glsl */`uniform sampler2D tA; uniform vec2 uD; void main() { vec2 c = texture2D( tA, vUv ).rg; float s = c.r * 0.28, w = 0.28; for ( int i = 1; i < 4; i ++ ) for ( int k = -1; k < 2; k += 2 ) { vec2 q = texture2D( tA, vUv + uD * float( i * k ) ).rg; float g = ( 0.28 - 0.06 * float( i ) ) * exp( - abs( q.g - c.g ) * 900.0 / ( 1.0 + c.g * 120.0 ) ); s += q.r * g; w += g; } gl_FragColor = vec4( s / w, c.g, 0.0, 1.0 ); }`, { tA: t(), uD: { value: new THREE.Vector2() } });
    this.mDown = pass(/* glsl */`uniform sampler2D tA; uniform vec2 uPx; uniform float uFirst, uExp; ${BEL} vec3 g( vec2 o ) { return min( texture2D( tA, vUv + o * uPx ).rgb, vec3( 60.0 ) ); }
void main() { vec3 a = g( vec2( -2, 2 ) ), b = g( vec2( 0, 2 ) ), c = g( vec2( 2, 2 ) ), d = g( vec2( -2, 0 ) ), e = g( vec2( 0 ) ), f = g( vec2( 2, 0 ) ), g1 = g( vec2( -2, -2 ) ), h = g( vec2( 0, -2 ) ), i = g( vec2( 2, -2 ) ), j = g( vec2( -1, 1 ) ), k = g( vec2( 1, 1 ) ), l = g( vec2( -1, -1 ) ), m = g( vec2( 1, -1 ) );
	vec3 s = e * 0.125 + ( a + c + g1 + i ) * 0.03125 + ( b + d + f + h ) * 0.0625 + ( j + k + l + m ) * 0.125; if ( uFirst > 0.5 ) { s *= CC_EXP; float y = max( s.r, max( s.g, s.b ) ); s *= max( y - 1.25, 0.0 ) / max( y, 1e-4 ); s /= 1.0 + y * 0.045; } gl_FragColor = vec4( s, 1.0 ); }`, { tA: t(), tBel: B, uPx: { value: new THREE.Vector2() }, uFirst: { value: 0 }, uExp: { value: 1 } });
    this.mUp = pass(/* glsl */`uniform sampler2D tA; uniform vec2 uPx; uniform float uK; void main() { vec3 s = texture2D( tA, vUv ).rgb * 4.0; for ( int i = -1; i < 2; i += 2 ) { s += 2.0 * texture2D( tA, vUv + vec2( float( i ), 0.0 ) * uPx ).rgb + 2.0 * texture2D( tA, vUv + vec2( 0.0, float( i ) ) * uPx ).rgb; for ( int j = -1; j < 2; j += 2 ) s += texture2D( tA, vUv + vec2( float( i ), float( j ) ) * uPx ).rgb; } gl_FragColor = vec4( s / 16.0 * uK, 1.0 ); }`, { tA: t(), uPx: { value: new THREE.Vector2() }, uK: { value: 1 } }); this.mUp.blending = THREE.AdditiveBlending; this.mUp.transparent = true;
    this.mRays = pass(/* glsl */`uniform sampler2D tA, tDepth; uniform vec2 uS; uniform float uK, uExp; ${BEL} void main() { float ex = CC_EXP; vec2 d = ( uS - vUv ) / 28.0; vec2 p = vUv; float o = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ); p += d * o; vec3 s = vec3( 0.0 ); float w = 1.0; for ( int i = 0; i < 26; i ++ ) { float m = step( 0.99999, texture2D( tDepth, p ).x ); vec2 e = p - uS; s += min( texture2D( tA, p ).rgb * ex, vec3( 4.0 ) ) * m * w * smoothstep( 0.42, 0.0, length( e ) ); w *= 0.95; p += d; } gl_FragColor = vec4( s * uK / 26.0, 1.0 ); }`, { tA: t(), tBel: B, tDepth: D.tDepth, uS: { value: new THREE.Vector2() }, uK: { value: 0 }, uExp: { value: 1 } });
    this.mFinal = pass(/* glsl */`uniform sampler2D tA, tAO, tBloom, tRays; ${BEL} ${DEPTH} uniform float uExp, uSat, uCon, uWarm, uVig, uGrain, uTime, uFade, uRed, uBlur, uFlash, uDrug, uAOk, uBl, uAsp, uDof, uFocus, uSharp; uniform vec2 uRes, uTon; uniform mat4 uRe;
${TON}
vec3 smp( vec2 u ) { return texture2D( tA, u ).rgb; }
void main() { float ex = CC_EXP; vec2 uv = vUv; if ( uDrug > 0.0 ) uv += vec2( sin( uv.y * 9.0 + uTime * 1.7 ), cos( uv.x * 7.0 + uTime * 1.3 ) ) * 0.008 * uDrug;
	float dz = texture2D( tDepth, uv ).x; vec3 c = smp( uv );
	#ifdef MBLUR
	if ( uBlur > 0.001 && dz > 0.05 ) { vec4 q = uRe * vec4( uv * 2.0 - 1.0, dz * 2.0 - 1.0, 1.0 ); vec2 v = ( uv - ( q.xy / q.w * 0.5 + 0.5 ) ) * uBlur; float l = length( v ); v *= min( l, 0.035 ) / max( l, 1e-5 ); v *= smoothstep( 5.0, 14.0, linZ( dz ) ); if ( l > 0.0008 ) { float o = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) - 0.5; for ( int i = 1; i < 7; i ++ ) c += smp( uv + v * ( ( float( i ) + o ) / 6.0 - 0.5 ) ); c /= 7.0; } }
	#endif
	#ifdef DOF
	if ( uDof > 0.0 ) { float z = linZ( dz ), co = min( abs( z - uFocus ) / ( z * uFocus ) * uDof * 5.0, z < uFocus ? 0.3 : 0.75 ); if ( dz < 0.05 ) co = 0.0; if ( co > 0.03 ) { vec3 s = c; float w = 1.0; for ( int i = 0; i < 22; i ++ ) { float a = float( i ) * 2.399963, r = sqrt( ( float( i ) + 0.5 ) / 22.0 ) * co * 0.011; vec2 u = uv + vec2( cos( a ), sin( a ) * uAsp ) * r; float zz = linZ( texture2D( tDepth, u ).x ); float k = zz < z - 1.0 ? clamp( abs( zz - uFocus ) / ( zz * uFocus ) * uDof * 9.0, 0.0, 1.0 ) : 1.0; vec3 q = smp( u ); k *= 1.0 + min( dot( q, vec3( 0.3 ) ) * ex, 3.0 ); s += q * k; w += k; } c = s / w; } }
	#endif
	if ( uSharp > 0.0 ) { vec2 p = 1.0 / uRes; vec3 n = smp( uv + vec2( p.x, 0.0 ) ) + smp( uv - vec2( p.x, 0.0 ) ) + smp( uv + vec2( 0.0, p.y ) ) + smp( uv - vec2( 0.0, p.y ) ); vec3 e = c * 4.0 - n; c = max( c + clamp( e, -c * 0.35, c * 0.35 ) * uSharp, 0.0 ); }
	#ifdef AO
	{ vec2 ap = texture2D( tAO, uv ).rg; float z = ap.g * 400.0; float k = uAOk * smoothstep( 260.0, 60.0, z ); float lum = dot( c, vec3( 0.3, 0.6, 0.1 ) ) * ex; k *= mix( 1.0, 0.55, clamp( lum * 0.7, 0.0, 1.0 ) ); c *= mix( vec3( 1.0 ), mix( vec3( ap.r ), vec3( 1.0 ), ( 1.0 - ap.r ) * vec3( 0.12, 0.05, 0.0 ) ), k ); }
	#endif
	c *= ex; c += texture2D( tBloom, uv ).rgb * uBl;
	#ifdef RAYS
	c += texture2D( tRays, uv ).rgb;
	#endif
	c = AgXToneMapping( c ); c = mix( vec3( dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) ), c, uSat ); c = max( ( c - 0.18 ) * uCon + 0.18, 0.0 ); c *= 1.0 + vec3( 0.06, 0.012, -0.06 ) * uWarm;
	vec2 q = ( vUv - 0.5 ) * vec2( mix( 1.0, uAsp, 0.35 ), 1.0 ); float vg = 1.0 - uVig * smoothstep( 0.18, 0.85, dot( q, q ) * 2.2 ); c *= vg; c = mix( c, vec3( dot( c, vec3( 0.35 ) ) ) * vec3( 1.0, 0.25, 0.2 ), uRed * smoothstep( 0.05, 0.6, dot( q, q ) * 2.0 ) ); c = mix( c, vec3( 1.0 ), uFlash );
	c = mix( c * 12.92, 1.055 * pow( max( c, 1e-5 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, c ) );
	float gr = fract( sin( dot( gl_FragCoord.xy + fract( uTime ) * 61.0, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) - 0.5; c += gr * ( uGrain + 0.004 ); gl_FragColor = vec4( c * ( 1.0 - uFade ), 1.0 ); }`,
    { tA: t(), tBel: B, tAO: t(), tBloom: t(), tRays: t(), ...D, uExp: { value: 1 }, uSat: { value: 1 }, uCon: { value: 1 }, uWarm: { value: 0 }, uVig: { value: 0.3 }, uGrain: { value: 0 }, uTime: U.uTime, uFade: { value: 0 }, uRed: { value: 0 }, uBlur: { value: 0 }, uFlash: { value: 0 }, uDrug: { value: 0 }, uAOk: { value: 1 }, uBl: { value: 0.1 }, uAsp: { value: 1.6 }, uDof: { value: 0 }, uFocus: { value: 10 }, uSharp: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uRe: { value: new THREE.Matrix4() }, uTon: { value: new THREE.Vector2(1.2, 1.24) }, toneMappingExposure: { value: 1 } });
    this.mFxaa = pass(/* glsl */`uniform sampler2D tA; uniform vec2 uPx; float l( vec3 c ) { return dot( c, vec3( 0.299, 0.587, 0.114 ) ); } void main() { vec3 m = texture2D( tA, vUv ).rgb; float M = l( m ), a = l( texture2D( tA, vUv + vec2( -1, -1 ) * uPx ).rgb ), b = l( texture2D( tA, vUv + vec2( 1, -1 ) * uPx ).rgb ), c = l( texture2D( tA, vUv + vec2( -1, 1 ) * uPx ).rgb ), d = l( texture2D( tA, vUv + vec2( 1, 1 ) * uPx ).rgb ); float lo = min( M, min( min( a, b ), min( c, d ) ) ), hi = max( M, max( max( a, b ), max( c, d ) ) ); if ( hi - lo < max( 0.03, hi * 0.09 ) ) { gl_FragColor = vec4( m, 1.0 ); return; }
	vec2 g = vec2( - ( a + b - c - d ), a + c - b - d ); float r = 1.0 / ( min( abs( g.x ), abs( g.y ) ) + max( ( a + b + c + d ) * 0.03125, 0.0078 ) ); g = clamp( g * r, -8.0, 8.0 ) * uPx; vec3 A = 0.5 * ( texture2D( tA, vUv + g * ( 1.0 / 3.0 - 0.5 ) ).rgb + texture2D( tA, vUv + g * ( 2.0 / 3.0 - 0.5 ) ).rgb ), B = A * 0.5 + 0.25 * ( texture2D( tA, vUv - g * 0.5 ).rgb + texture2D( tA, vUv + g * 0.5 ).rgb ); float y = l( B ); gl_FragColor = vec4( y < lo || y > hi ? A : B, 1.0 ); }`, { tA: t(), uPx: { value: new THREE.Vector2() } });
  }
  setQuality(q) {
    const o = this.q; this.q = { ...o, ...q }; const s = SH[this.q.shadow];
    if (!this.lights.length || q.shadow !== undefined && q.shadow !== o.shadow) {
      for (const l of this.lights) { this.scene.remove(l, l.target); l.shadow.map?.dispose(); l.dispose(); } this.lights = [];
      const n = s ? s.n : 1; for (let i = 0; i < n; i++) { const l = new THREE.DirectionalLight(0xffffff, i ? 0 : 1); l.castShadow = !!s; l.layers.enable(1); l.layers.enable(3); if (s) { l.shadow.mapSize.set(s.size, s.size); l.shadow.autoUpdate = false; l.shadow.needsUpdate = true; const c = l.shadow.camera, R = s.r[i]; Object.assign(c, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 1400 }); c.updateProjectionMatrix(); c.userData.cascade = i; l.shadow.normalBias = [0.025, 0.09, 0.45][i]; l.shadow.bias = [-0.00006, -0.00012, -0.0003][i]; l.shadow.radius = [2.2, 1.6, 1][i]; l.userData = { R, i, pos: new THREE.Vector3(1e9, 0, 0), dir: new THREE.Vector3() }; } this.scene.add(l, l.target); this.lights.push(l); }
      this.scene.traverse(m => { if (m.material) for (const k of [].concat(m.material)) k.needsUpdate = true; });
    }
    this.r.shadowMap.enabled = !!s; const f = this.mFinal, set = (k, v) => { if (!!f.defines[k] !== !!v) { if (v) f.defines[k] = 1; else delete f.defines[k]; f.needsUpdate = true; } }; set('AO', this.q.ao); set('RAYS', this.q.rays); set('MBLUR', this.q.mblur); this.mAO.defines.N = this.q.ao > 1 ? 16 : 9; this.mAO.needsUpdate = true; this.setsDof = v => set('DOF', v); this.resize(true);
  }
  resize(force) {
    const cw = Math.max(1, this.canvas.clientWidth || innerWidth), ch = Math.max(1, this.canvas.clientHeight || innerHeight), pr = Math.min(window.devicePixelRatio || 1, this.q.dpr || 1.5), W = Math.max(2, Math.round(cw * pr)), H = Math.max(2, Math.round(ch * pr)), k = this.q.scale * this.dyn, w = Math.max(2, Math.round(W * k / 2) * 2), h = Math.max(2, Math.round(H * k / 2) * 2);
    if (!force && W === this.W && H === this.H && w === this.w && h === this.h) return; this.W = W; this.H = H; this.w = w; this.h = h; this.r.setSize(W, H, false); this.cam.aspect = this.vmCam.aspect = W / H; this.cam.updateProjectionMatrix(); this.vmCam.updateProjectionMatrix();
    for (const t of this.rts || []) t.dispose(); const hf = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.q.msaa || 0, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true, stencilBuffer: false }); this.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); this.rt.depthTexture.format = THREE.DepthFormat; this.rt.depthTexture.minFilter = this.rt.depthTexture.magFilter = THREE.NearestFilter;
    const aw = w >> 1, ah = h >> 1; this.ao = [0, 1].map(() => new THREE.WebGLRenderTarget(aw, ah, { type: THREE.HalfFloatType, depthBuffer: false })); this.bl = []; let bw = w >> 1, bh = h >> 1; for (let i = 0; i < 6 && bw > 6 && bh > 6; i++) { this.bl.push(new THREE.WebGLRenderTarget(bw, bh, hf)); bw >>= 1; bh >>= 1; }
    this.ry = new THREE.WebGLRenderTarget(Math.max(2, w >> 2), Math.max(2, h >> 2), hf); this.ldr = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false }); this.rts = [this.rt, ...this.ao, ...this.bl, this.ry, this.ldr];
  }
  blit(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  // Schattenkaskaden rund um den Blickpunkt nachführen, am Texelraster ausgerichtet
  updateShadows(focus, dir, color, power) {
    const L = this.lights; L[0].color.copy(color); L[0].intensity = power; const s = SH[this.q.shadow]; const pos = this._p || (this._p = new THREE.Vector3()), v = this._v || (this._v = new THREE.Vector3()), m = this._m || (this._m = new THREE.Matrix4()), z = this._z || (this._z = new THREE.Vector3());
    for (const l of L) { if (!s) { l.position.copy(focus).addScaledVector(dir, 100); l.target.position.copy(focus); l.updateMatrixWorld(); l.target.updateMatrixWorld(); continue; }
      const u = l.userData, i = u.i; const fwd = v.set(0, 0, -1).transformDirection(this.cam.matrixWorld); fwd.y = 0; fwd.normalize(); pos.copy(focus).addScaledVector(fwd, u.R * 0.62);
      const moved = u.pos.distanceTo(pos), turned = u.dir.distanceTo(dir); const due = i === 0 || (i === 1 ? this.frame % 2 === 0 || moved > u.R * 0.12 : (moved > u.R * 0.16 || turned > 0.004 || this.frame - (u.last || -1e9) > 240)); if (!due) continue; u.last = this.frame;
      m.lookAt(dir, z.set(0, 0, 0), THREE.Object3D.DEFAULT_UP); const e = m.elements, t = 2 * u.R / s.size, a = pos.x * e[0] + pos.y * e[1] + pos.z * e[2], b = pos.x * e[4] + pos.y * e[5] + pos.z * e[6]; const da = Math.round(a / t) * t - a, db = Math.round(b / t) * t - b; u.pos.copy(pos); u.dir.copy(dir); pos.x += e[0] * da + e[4] * db; pos.y += e[1] * da + e[5] * db; pos.z += e[2] * da + e[6] * db;
      l.target.position.copy(pos); l.position.copy(pos).addScaledVector(dir, 700); l.updateMatrixWorld(); l.target.updateMatrixWorld(); l.shadow.needsUpdate = true; }
  }
  // Eigene Schattenkarte für das, was vor dem Auge liegt (vmObj: Arme und Waffenteile), 1,2 m breit
  vmSchatten() {
    const on = this.vmOn && this.q.shadow > 1 && this.vmObj?.length && this.lights[0]?.intensity > 0.02; U.uVmK.value = on ? 1 : 0; const n = on ? this.q.shadow > 2 ? 1536 : 1024 : this.vs ? this.vs.width : 1, r = this.r; // ohne Schatten bleibt eine leere Karte gebunden, sonst zeichnet die Karte gar nichts
    if (!this.vs || this.vs.width !== n) { this.vs?.dispose(); const t = this.vs = new THREE.WebGLRenderTarget(n, n, { depthBuffer: true, stencilBuffer: false, format: THREE.RedFormat }); t.depthTexture = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); t.depthTexture.format = THREE.DepthFormat; t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter; U.uVmS.value = t.depthTexture; r.setRenderTarget(t); r.clear(); }
    if (!on) return;
    if (!this.vsc) { this.vsc = new THREE.OrthographicCamera(-0.6, 0.6, 0.6, -0.6, 0.1, 3); this.vsc.layers.set(1); this.vss = new THREE.Scene(); this.vss.matrixWorldAutoUpdate = false; this.vsm = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); this.vsm.colorWrite = false; }
    const c = this.cam, s = this.vsc, e = c.matrixWorld.elements, d = this.sunDir; s.position.set(c.position.x - e[8] * 0.42 - e[4] * 0.12, c.position.y - e[9] * 0.42 - e[5] * 0.12, c.position.z - e[10] * 0.42 - e[6] * 0.12); const x = s.position.x, y = s.position.y, z = s.position.z; s.position.addScaledVector(d, 1.5); s.up.set(0, 1, 0); if (Math.abs(d.y) > 0.98) s.up.set(1, 0, 0); s.lookAt(x, y, z); s.updateMatrixWorld();
    U.uVmM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(s.projectionMatrix).multiply(s.matrixWorldInverse);
    const o = this.vss.children = this.vmObj.filter(m => m.visible), alt = o.map(m => m.material); for (const m of o) m.material = this.vsm; const en = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.vs); r.autoClear = true; r.render(this.vss, s); r.shadowMap.autoUpdate = en; o.forEach((m, i) => { m.material = alt[i]; }); this.vss.children = [];
  }
  render(dt) {
    const r = this.r, q = this.q, c = this.cam, D = this.D; this.frame++; r.info.reset(); this.resize(); c.updateMatrixWorld(); U.uPx.value = Math.tan(c.fov * 0.00872665) / this.h * (q.msaa ? 0.55 : 1);
    this.vor.vorher(c); const nach = this.vor.an, S = this.scene; if (nach) c.layers.disable(4); r.setRenderTarget(this.rt); r.autoClear = true; r.render(S, c); this.vor.nachher(c); S.matrixWorldAutoUpdate = false;
    if (nach) { const m = c.layers.mask; c.layers.set(4); r.setRenderTarget(this.rt); r.autoClear = r.shadowMap.autoUpdate = false; r.render(S, c); r.autoClear = r.shadowMap.autoUpdate = true; c.layers.mask = m; c.layers.enable(4); } // Lichthöfe, Regen und Rauch erst nach der Kopie: sie gehören nicht ins Spiegelbild
    if (this.vmOn) { this.vmSchatten(); r.setRenderTarget(this.rt); const gl = r.getContext(), vc = this.vmCam; vc.position.copy(c.position); vc.quaternion.copy(c.quaternion); vc.updateMatrixWorld(); r.autoClear = false; const en = r.shadowMap.enabled; r.shadowMap.enabled = en; r.shadowMap.autoUpdate = false; gl.depthRange(0, 0.04); const bg = this.scene.background; r.render(this.scene, this.vmCam); gl.depthRange(0, 1); r.shadowMap.autoUpdate = true; r.autoClear = true; this.scene.background = bg; } S.matrixWorldAutoUpdate = true;
    D.tDepth.value = this.rt.depthTexture; const p = c.projectionMatrix.elements; D.uProj.value.set(1 / p[0], 1 / p[5], 0, 0); D.uNF.value.set(c.near, c.far); const F = this.mFinal.uniforms, g = this.grade;
    if (q.ao) { const v = this.vmCam.projectionMatrix.elements; this.mAO.uniforms.uProjV.value.set(1 / v[0], 1 / v[5], 0, 0); this.mAO.uniforms.uPx.value.set(1 / this.ao[0].width, 1 / this.ao[0].height); this.blit(this.mAO, this.ao[0]); this.mABlur.uniforms.tA.value = this.ao[0].texture; this.mABlur.uniforms.uD.value.set(1 / this.ao[0].width, 0); this.blit(this.mABlur, this.ao[1]); this.mABlur.uniforms.tA.value = this.ao[1].texture; this.mABlur.uniforms.uD.value.set(0, 1 / this.ao[0].height); this.blit(this.mABlur, this.ao[0]); }
    this.tBel.value = this.bel.miss(this, dt);
    { let src = this.rt; const d = this.mDown.uniforms, u = this.mUp.uniforms; d.uExp.value = this.exposure; for (let i = 0; i < this.bl.length; i++) { d.tA.value = src.texture; d.uPx.value.set(1 / src.width, 1 / src.height); d.uFirst.value = i === 0 ? 1 : 0; this.blit(this.mDown, this.bl[i]); src = this.bl[i]; } r.autoClear = false; for (let i = this.bl.length - 1; i > 0; i--) { u.tA.value = this.bl[i].texture; u.uPx.value.set(1 / this.bl[i].width, 1 / this.bl[i].height); u.uK.value = 0.85; this.blit(this.mUp, this.bl[i - 1]); } r.autoClear = true; }
    if (q.rays) { const v = this._s || (this._s = new THREE.Vector3()); v.copy(c.position).addScaledVector(this.sunDir, 1000).project(c); const on = v.z < 1 && Math.abs(v.x) < 1.5 && Math.abs(v.y) < 1.5, R = this.mRays.uniforms; R.uK.value = on ? this.sunVis * clamp(1.5 - Math.hypot(v.x, v.y)) * 0.55 : 0; if (R.uK.value > 0.002) { R.tA.value = this.rt.texture; R.uS.value.set(v.x * 0.5 + 0.5, v.y * 0.5 + 0.5); R.uExp.value = this.exposure; this.blit(this.mRays, this.ry); } else { r.setRenderTarget(this.ry); r.clear(); } }
    F.tA.value = this.rt.texture; F.tAO.value = this.ao[0].texture; F.tBloom.value = this.bl[0].texture; F.tRays.value = this.ry.texture; F.uExp.value = this.exposure; F.uSat.value = g.sat; F.uCon.value = g.con; F.uWarm.value = g.warm; F.uVig.value = g.vig; F.uGrain.value = g.grain; F.uFade.value = g.fade; F.uRed.value = g.red; F.uFlash.value = g.flash; F.uDrug.value = g.drug; F.uAsp.value = this.W / this.H; F.uRes.value.set(this.w, this.h); F.uSharp.value = this.w < this.W * 0.97 ? 0.35 : 0.12; F.uBl.value = 0.11 * q.bloom; F.uDof.value = g.dof; F.uFocus.value = g.focus; this.setsDof(g.dof > 0); F.uBlur.value = q.mblur ? g.blur * clamp(0.016 / Math.max(dt, 0.004), 0.4, 1.4) * 0.6 : 0;
    const vp = this._vp || (this._vp = new THREE.Matrix4()); vp.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); F.uRe.value.copy(vp).invert().premultiply(this.prevVP); this.prevVP.copy(vp);
    if (q.fxaa) { this.blit(this.mFinal, this.ldr); this.mFxaa.uniforms.tA.value = this.ldr.texture; this.mFxaa.uniforms.uPx.value.set(1 / this.W, 1 / this.H); this.blit(this.mFxaa, null); } else this.blit(this.mFinal, null);
  }
}
