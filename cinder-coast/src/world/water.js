// Meer: Wellen, Tiefenfarbe, Schaum, Himmelsspiegelung und (ab "hoch") echte Spiegelung der Stadt
import { lochAt } from './becken.js';
import * as THREE from 'three';
import { U, GLSL_COMMON, DYN } from '../render/mat.js';
import { WOLKE_GLSL } from './wolken.js';
import { polar, BAY, ALAND, terrainH } from './layout.js';
import { sstep } from '../core/math.js';
import { Wellen, LA, LB, WIND } from './wellen.js';
import { BRAND_GLSL, brandH } from './brandung.js';
import { uRauh } from './terrain.js';
import { BOOT_GLSL } from '../game/boot.js';
import { Spuren } from './spuren.js';
// [Richtung x, z, Wellenlänge, Höhe]
const WV = [[0.18, -0.98, 61, 0.27], [0.42, -0.91, 44, 0.24], [-0.3, -0.95, 33, 0.17], [0.62, -0.78, 25.5, 0.12], [0.02, -1, 19.7, 0.105], [-0.58, -0.81, 15.8, 0.075], [0.8, -0.6, 12.6, 0.055], [0.33, -0.94, 10.1, 0.05]].map(([x, z, l, a]) => { const k = 2 * Math.PI / l, n = Math.hypot(x, z); return [x / n * k, z / n * k, Math.sqrt(9.81 * k), a]; });
export const sea = { rough: 1 };
export function waveAmp(x, z) { const [r, t] = polar(x, z); return r < BAY ? 0.42 : Math.abs(t) > ALAND && r < 900 ? 0.42 + 0.58 * sstep(BAY, 900, r) : 1; }
export function waterH(x, z, time) { let y = 0; const h = terrainH(x, z), a = waveAmp(x, z) * sea.rough * sstep(0.2, 5, -h); for (const w of WV) y += w[3] * Math.sin(w[0] * x + w[1] * z - w[2] * time); y *= a; if (h > -4.2 && h < 0.4) y += brandH(x, z, time, h, Math.hypot(terrainH(x + 3, z) - terrainH(x - 3, z), terrainH(x, z + 3) - terrainH(x, z - 3)) / 6, waveAmp(x, z) * sea.rough); return y; }
// Wasserspiegel an einer Stelle: Schwimmbecken und Brunnen vor dem Meer; -1e9 = trocken
export function wasserY(x, z, time) { const q = lochAt(x, z); return q && q.w > -1e8 ? q.w : terrainH(x, z) < -0.9 ? waterH(x, z, time) : -1e9; }
export class Water {
  constructor(scene, terrain, sky, eng) {
    const R = 104, S = 168, P = [], I = []; for (let i = 0; i <= R; i++) { const r = i === 0 ? 0 : 1.6 * i + Math.pow(i / R, 5.2) * 7600; for (let j = 0; j < S; j++) { const a = j / S * Math.PI * 2 + (i % 2) * Math.PI / S; P.push(Math.cos(a) * r, 0, Math.sin(a) * r); } }
    for (let i = 0; i < R; i++) for (let j = 0; j < S; j++) { const a = i * S + j, b = i * S + (j + 1) % S, c = a + S, d = b + S; i % 2 ? I.push(a, b, d, a, d, c) : I.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    this.u = { ...U, tLut: sky.u.tLut, uSkyExp: sky.u.uExp, uNightSky: sky.u.uNightSky, uGlow: sky.u.uGlow, ...sky.wolken.u, uHgt: { value: terrain.tex }, uHR: { value: terrain.rect }, uSunP: { value: 1 }, uRough: { value: 1 }, tRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflY: { value: new THREE.Vector2(0, -1) }, uReflOn: { value: 0 }, uBootP: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uBootQ: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 0, 1)) }, uAmb: { value: new THREE.Color(0.4, 0.5, 0.6) }, uUnder: { value: 0 } };
    const w = this.wellen = new Wellen(eng.r); this.spuren = new Spuren(eng.r, terrain); Object.assign(this.u, this.spuren.w, { tWel: { value: w.tex }, tFo: { value: w.foam }, uVA: { value: w.va }, uVB: { value: w.vb } });
    this.mat = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, side: THREE.DoubleSide, depthWrite: true,
      vertexShader: /* glsl */`uniform float uTime, uRough; uniform sampler2D uHgt; uniform vec4 uHR; varying vec3 vWPos; varying float vDep, vCr, vAm; varying vec3 vBr;${BRAND_GLSL} varying vec4 vRP; uniform mat4 uReflM; uniform vec2 uReflY; uniform sampler2D tSh; uniform vec4 uSp;
void main() { vec4 w = modelMatrix * vec4( position, 1.0 ); vec2 p = w.xz; vec2 uv = ( p - uHR.xy ) * uHR.zw; float h = uv.x > 0.0 && uv.y > 0.0 && uv.x < 1.0 && uv.y < 1.0 ? texture2D( uHgt, uv ).r : -20.0; float r = length( p ), t = abs( atan( p.x, - p.y ) ); float am = r < ${BAY.toFixed(1)} ? 0.42 : ( t > ${ALAND.toFixed(4)} && r < 900.0 ? 0.42 + 0.58 * smoothstep( ${BAY.toFixed(1)}, 900.0, r ) : 1.0 ); vAm = am * uRough; am *= uRough * smoothstep( 0.2, 5.0, - h ); float fa = 1.0 - smoothstep( 260.0, 900.0, length( position.xz ) );
	float y = 0.0; ${WV.map(w => `y += ${w[3].toFixed(3)} * sin( ${w[0].toFixed(5)} * p.x + ${w[1].toFixed(5)} * p.y - ${w[2].toFixed(5)} * uTime );`).join(' ')}
	y *= am * fa; vBr = vec3( 0.0 ); if ( h > -4.5 && h < 0.6 ) { vec2 e = vec2( 3.0, 0.0 ); vec2 g = vec2( texture2D( uHgt, uv + e.xy * uHR.zw ).r - texture2D( uHgt, uv - e.xy * uHR.zw ).r, texture2D( uHgt, uv + e.yx * uHR.zw ).r - texture2D( uHgt, uv - e.yx * uHR.zw ).r ) / 6.0; float k = brK( p, uTime, length( g ), vAm ), D = max( - h, 0.0 ); vBr = vec3( - g, k ); y += k * brH( D, brU( D, p, uTime ) ); }
	if ( uSp.w > 0.5 ) { vec2 q = ( p - uSp.xy ) * uSp.z; float ab = length( position.xz ), wt = smoothstep( 0.5, 0.42, max( abs( q.x - 0.5 ), abs( q.y - 0.5 ) ) ) * smoothstep( 70.0, 35.0, ab ); if ( wt > 0.0 ) { vec2 o = vec2( 0.7 * uSp.z, 0.0 ); y += wt * 0.7 * ( texture2D( tSh, q ).r * 0.4 + ( texture2D( tSh, q + o.xy ).r + texture2D( tSh, q - o.xy ).r + texture2D( tSh, q + o.yx ).r + texture2D( tSh, q - o.yx ).r ) * 0.15 ); } }
	w.y += y; vCr = y; vWPos = w.xyz; vDep = h; vRP = uReflM * vec4( w.x, max( 2.0 * uReflY.x - w.y, uReflY.y ), w.z, 1.0 ); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: /* glsl */`varying vec3 vWPos; varying float vDep, vCr, vAm; varying vec3 vBr; varying vec4 vRP; ${GLSL_COMMON} ${DYN} ${WOLKE_GLSL} ${BRAND_GLSL} uniform sampler2D tLut, uHgt, tRefl, tWel, tFo, tSp; uniform vec4 uHR, uSp; uniform float uSkyExp, uSunP, uReflOn, uRough, uUnder, uVA[10], uVB[10]; uniform vec3 uNightSky, uGlow, uAmb; ${BOOT_GLSL}
vec3 lut( vec3 d ) { float e = asin( clamp( d.y, -1.0, 1.0 ) ) / 1.5707963; e = sign( e ) * sqrt( abs( e ) ); return texture2D( tLut, vec2( atan( d.x, d.z ) / 6.2831853 + 0.5, e * 0.5 + 0.5 ) ).rgb; }
float verlustA( float l ) { l = clamp( l, 0.0, 8.99 ); int i = int( l ); return mix( uVA[ i ], uVA[ i + 1 ], fract( l ) ); }
float verlustB( float l ) { l = clamp( l, 0.0, 8.99 ); int i = int( l ); return mix( uVB[ i ], uVB[ i + 1 ], fract( l ) ); }
// Schaum: Bedeckung 0 bis 1 legt fest, wie viel vom Netz sichtbar ist; fern wird daraus ein weicher weißer Hauch
vec2 schaum( vec2 p, float m, float fp ) { vec4 a = texture2D( tFo, p / 3.7 ), b = texture2D( tFo, mat2( 0.8, 0.6, - 0.6, 0.8 ) * p / 1.37 + 0.3 ); float n = a.r * 0.62 + b.g * 0.38, w = mix( 0.2, 0.45, smoothstep( 0.02, 0.7, fp ) ), t = 1.04 - m, f = smoothstep( t - w, t + w, n + 0.12 ); return vec2( f * ( 0.5 + 0.5 * f ) * smoothstep( 0.0, 0.2, m ), mix( mix( 0.62 + 0.38 * smoothstep( 0.1, 0.75, b.b * 0.4 + b.r * 0.6 ), 0.66 + 0.5 * ( texture2D( uNoise, p * 0.21 ).g * 0.45 + texture2D( uNoise, p * 0.83 ).r * 0.35 + b.b * 0.2 ), smoothstep( 0.45, 0.85, m ) ), 0.86, smoothstep( 0.02, 0.5, fp ) ) ); }
const mat2 DR = mat2( 0.819, 0.574, - 0.574, 0.819 ), DB = mat2( 0.643, - 0.766, 0.766, 0.643 );
const vec4 WV[8] = vec4[8]( ${WV.map(w => `vec4( ${w[0].toFixed(5)}, ${w[1].toFixed(5)}, ${w[2].toFixed(5)}, ${w[3].toFixed(3)} )`).join(', ')} );
void main() { if ( uBootP[ 0 ].w > 0.5 && imBoot( vWPos ) ) discard; vec3 V = cameraPosition - vWPos; float dist = length( V ); V /= dist; vec2 p = vWPos.xz, gx = dFdx( p ), gy = dFdy( p );
	// Fußabdruck des Bildpunkts: Kleinere Wellen verschwinden aus der Neigung und werden zu Rauheit
	float fp = sqrt( sqrt( max( dot( gx, gx ), 1e-9 ) * max( dot( gy, gy ), 1e-9 ) ) ); fp = fp < 300.0 ? max( fp, 0.0004 ) : 300.0; float tief = smoothstep( 0.15, 4.0, - vDep ), am = vAm * tief, ak = sqrt( vAm ) * mix( 0.55, 1.0, tief );
	float boe = smoothstep( 0.32, 0.68, textureLod( uNoise, p * 0.0017 + uTime * vec2( -0.0009, 0.0034 ), 1.0 ).r * 0.7 + textureLod( uNoise, p * 0.0063 + uTime * vec2( -0.002, 0.0081 ), 1.0 ).r * 0.3 ), kl = ak * mix( 0.5, 1.3, boe );
	// Spuren von Booten und Schwimmern: x Schaum, y Blasen im Wasser, zw Neigung
	vec4 wk = vec4( 0.0 ); if ( uSp.w > 0.5 ) { vec2 q = ( p - uSp.xy ) * uSp.z; float e = max( abs( q.x - 0.5 ), abs( q.y - 0.5 ) ); if ( e < 0.5 ) wk = textureLod( tSp, q, log2( max( fp * uSp.z * float( textureSize( tSp, 0 ).x ), 1.0 ) ) ) * smoothstep( 0.5, 0.43, e ); kl *= 1.0 - 0.5 * min( wk.y * 1.6, 1.0 ); }
	vec2 s = vec2( 0.0 ); float v = 0.0; for ( int i = 0; i < 8; i ++ ) { vec2 k = WV[ i ].xy; float kk = dot( k, k ), f = exp( - 0.1 * kk * fp * fp ), a = WV[ i ].w * am; s += k * a * f * cos( dot( k, p ) - WV[ i ].z * uTime ); v += 0.25 * kk * a * a * ( 1.0 - f * f ); }
	float bD = max( - vDep, 0.0 ), bU = 0.0; if ( vBr.z > 0.001 ) { bU = brU( bD, p, uTime ); float D2 = bD + 0.03 + bD * 0.03; s += vBr.xy * vBr.z * ( brH( D2, brU( D2, p, uTime ) ) - brH( bD, bU ) ) / ( D2 - bD ) * smoothstep( 1.6, 0.3, fp ); }
	vec4 a0 = texture2D( tWel, p / ${LA.toFixed(1)} ), a1 = texture2D( tWel, DR * p / ${(LA * 1.31).toFixed(2)} + 0.37 ), b0 = texture2D( tWel, p / ${LB.toFixed(1)} ), b1 = texture2D( tWel, DB * p / ${(LB * 1.23).toFixed(3)} + 0.61 );
	s += ( a0.xy + a1.xy * DR ) * 0.707 * ak * mix( 0.8, 1.15, boe ) + ( b0.zw + b1.zw * DB ) * 0.707 * kl;
	s += wk.zw;
	{ float l = log2( fp * ${(256 / LA).toFixed(3)} ), m = log2( fp * ${(256 / LB).toFixed(3)} ), qa = ak * mix( 0.8, 1.15, boe ); v += verlustA( l ) * qa * qa + verlustB( m ) * kl * kl; }
	if ( uRain > 0.01 && dist < 60.0 ) { for ( int j = 0; j < 2; j ++ ) { vec2 rp = p * ( j == 0 ? 2.2 : 3.7 ), ri = floor( rp ), rf = fract( rp ) - 0.5; float rh = hash2( ri + float( j ) * 7.0 ), rt = fract( uTime * 1.2 + rh ), rd = length( rf ); s += rf * sin( ( rd - rt * 0.5 ) * 40.0 ) * smoothstep( 0.1, 0.0, abs( rd - rt * 0.5 ) ) * ( 1.0 - rt ) * uRain * 1.5 * smoothstep( 60.0, 25.0, dist ); } } v += uRain * 0.006;
	vec3 N = normalize( vec3( - s.x, 1.0, - s.y ) ); if ( ! gl_FrontFacing ) N = - N; float sv = sqrt( v + 0.0012 ), nv = max( dot( N, V ), 0.015 );
	float dep = max( vCr - vDep, 0.0 ); vec3 L = uSunDir; float day = max( L.y, 0.0 ), wol = ccWolke( vWPos );
	float F = 0.02 + 0.98 * pow( 1.0 - nv, 5.0 * exp( - 2.69 * sv ) ) / ( 1.0 + 22.7 * pow( sv, 1.5 ) );
	// Licht aus dem Wasser: über Sand türkis, in der Tiefe dunkles Blaugrün
	vec3 light = uAmb * 0.9 + uSunCol * uSunP * day * 0.32 * wol; vec3 deep = vec3( 0.0035, 0.0165, 0.027 ), mid = vec3( 0.006, 0.05, 0.062 ), shal = vec3( 0.04, 0.17, 0.155 ); vec3 body = mix( shal, mix( mid, deep, smoothstep( 4.0, 14.0, dep ) ), smoothstep( 0.3, 5.0, dep ) ) * light * ( 0.85 + 0.3 * boe );
	body += uSunCol * uSunP * wol * vec3( 0.004, 0.036, 0.032 ) * pow( max( dot( - V, L ), 0.0 ), 3.0 ) * smoothstep( -0.05, 0.6, vCr + s.y * 0.6 ) * 0.7;
	body += light * vec3( 0.045, 0.165, 0.15 ) * min( wk.y * 1.15, 0.9 );
	// Himmel: raue See sieht in flachem Blick höhere, blauere Himmelsteile
	vec3 R = reflect( - V, N ); R.y = abs( R.y ) + sv * 0.9 * ( 1.0 - nv ); R = normalize( R ); vec3 rs = lut( normalize( R + vec3( 0.0, 0.012, 0.0 ) ) ) * uSkyExp + uNightSky + uGlow * exp( - R.y * 7.0 );
	{ vec4 wo = ccWolkenL( normalize( R + vec3( 0.0, 0.01, 0.0 ) ), rs, log2( max( sv * 520.0, 1.0 ) ) ); rs = rs * ( 1.0 - wo.a ) + wo.rgb; } rs = mix( rs, uFogCol, exp( - R.y * 14.0 ) * 0.6 );
	if ( uReflOn > 0.003 ) { vec2 vo = normalize( V.xz + 1e-5 ), se = vec2( - vo.y, vo.x ), dv = vec2( dot( s, se ) * ( 0.12 + 0.5 * nv ), dot( s, vo ) ) * 0.42 * min( 1.0, 14.0 / ( 6.0 + dist * 0.1 ) ); vec2 ru = vRP.xy / vRP.w * 0.5 + 0.5 + dv; vec4 q = vec4( 0.0 ); float gw = 0.0, gs = 0.004 + sv * 0.16, gl = log2( max( gs * float( textureSize( tRefl, 0 ).y ) * 0.8, 1.0 ) ); for ( int i = -2; i < 3; i ++ ) { float g = 1.0 - 0.28 * abs( float( i ) ); q += textureLod( tRefl, clamp( ru + vec2( 0.0, float( i ) * gs ), 0.002, 0.998 ), gl ) * g; gw += g; } q /= gw; rs = mix( rs, q.rgb / max( q.a, 0.01 ), min( q.a, 1.0 ) * uReflOn ); }
	// Sonnenglitzern aus der Verteilung der Wellenneigungen
	vec3 H = normalize( L + V ); vec2 zh = - H.xz / max( H.y, 0.05 ), dz = zh - s; float s2 = v + 0.0022 + 0.0012 * smoothstep( 0.0, 40.0, dist ), pz = exp( - 0.5 * dot( dz, dz ) / s2 ) / ( 6.2831853 * s2 ), hy = H.y * H.y; vec3 spec = uSunCol * uSunP * wol * wol * min( pz * ( 0.02 + 0.98 * pow( 1.0 - max( dot( H, V ), 0.0 ), 5.0 ) ) / ( 4.0 * hy * hy * max( nv, 0.09 ) ), 14.0 ) * smoothstep( 0.0, 0.05, L.y );
	vec3 c = mix( body, rs, F ) + spec; float al1 = 1.0 - exp( - dep * 1.15 );
	// Brandung: weiße Walze am Kamm, dahinter zerfallender Schaum, am Saum eine dünne Kante
	float sh = 0.0; if ( vDep > -4.5 ) { float nr = texture2D( uNoise, p * 0.043 ).g; sh = smoothstep( 0.022, 0.0, dep ) * 0.62 + smoothstep( 0.45, 0.02, dep ) * mix( 0.6, 0.1 + 0.3 * ( 1.0 - bU ), clamp( vBr.z * 1.6, 0.0, 1.0 ) ); if ( vBr.z > 0.01 ) sh = max( sh, clamp( vBr.z * 1.3, 0.0, 1.0 ) * smoothstep( 1.85, 1.05, bD + ( nr - 0.5 ) * 1.4 ) * smoothstep( 0.0, 0.12, bD ) * max( exp( - bU * 3.1 ) * 0.98, smoothstep( 0.93, 0.99, bU ) ) ); sh = clamp( sh * ( 0.7 + 0.6 * nr ), 0.0, 1.0 ); }
	// Schaumkronen: brechen auf steilen Kämmen in Böen und lösen sich dahinter langsam auf
	vec2 pd = p - vec2( ${WIND[0].toFixed(3)}, ${WIND[1].toFixed(3)} ) * uTime * 0.35; float fleck = texture2D( uNoise, p * 0.0117 + uTime * vec2( -0.0024, 0.0095 ) ).g * 0.7 + texture2D( uNoise, p * 0.037 + uTime * vec2( 0.004, 0.011 ) ).g * 0.3, cap = smoothstep( 0.5, 1.25, vCr * 0.75 / max( vAm, 0.3 ) + ( fleck - 0.5 ) * 3.2 + boe * 0.3 - 0.12 + dot( s, vec2( ${WIND[0].toFixed(3)}, ${WIND[1].toFixed(3)} ) ) * 0.35 ) * smoothstep( 0.45, 1.15, vAm ) * mix( 1.0, 0.45, smoothstep( 500.0, 2500.0, dist ) );
	float mF = max( max( sh, cap * 0.8 ), wk.x ), foam = 0.0; vec2 fo = vec2( 0.0 ); if ( mF > 0.01 ) { fo = schaum( cap > max( sh, wk.x ) ? pd : p + normalize( vBr.xy + 1e-4 ) * 1.5 * smoothstep( 0.0, 0.25, bU ) * smoothstep( 1.0, 0.3, bU ) * vBr.z, mF, fp ); foam = fo.x; } c += light * vec3( 0.02, 0.1, 0.09 ) * mF * ( 1.0 - F ) * 0.6; vec3 weiss = ( uAmb * 0.95 + uSunCol * uSunP * wol * 0.33 * max( dot( normalize( vec3( - s.x * 1.4, 1.0, - s.y * 1.4 ) ), L ), 0.0 ) ) * fo.y * 1.06; vec3 dyn = uNight > 0.02 && dist < 90.0 ? ccDyn( vWPos, normalize( vec3( - s.x, 1.0, - s.y ) ) ) : vec3( 0.0 ); c += dyn * vec3( 0.012, 0.035, 0.034 ); c = mix( c, weiss + ccLamp( vWPos, vec3( 0.0, 1.0, 0.0 ) ) * 0.4 + dyn * 0.3, foam * 0.95 ); c += ccLamp( vWPos, vec3( 0.0, 1.0, 0.0 ) ) * vec3( 0.03, 0.05, 0.05 ); if ( ! ( c.r + c.g + c.b < 1e4 ) ) c = uFogCol;
	al1 = max( max( al1, F ), foam ); if ( ! gl_FrontFacing ) { c = body * 1.6 + lut( vec3( 0.0, 1.0, 0.0 ) ) * uSkyExp * pow( max( - V.y, 0.0 ), 3.0 ) * 0.5; al1 = 0.9; }
	gl_FragColor = vec4( ccFog( c, vWPos ), al1 ); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; scene.add(this.mesh);
    this.rc = new THREE.PerspectiveCamera(); this.rc.layers.set(2); this.rt = null; this.plane = new THREE.Plane(); this.q = new THREE.Vector4(); this.q2 = new THREE.Vector4(); this.rc.matrixWorldAutoUpdate = false;
  }
  // Verdeckungsabfrage: Ist überhaupt Wasser im Bild? Ohne Wasser entfällt die Spiegelung
  watch(eng) { const gl = eng.r.getContext(), T = gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q = gl.createQuery(), m = this.mesh; let on = 0; this.seen = 0; this.wait = 0; this.fr = 0; this.k = 0; m.onBeforeRender = (r, s, c) => { if (c !== eng.cam || this.wait || on) return; on = 1; gl.beginQuery(T, q); }; m.onAfterRender = () => { if (!on) return; on = 0; this.wait = 1; gl.endQuery(T); }; this.poll = () => { if (this.wait && gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { this.wait = 0; if (gl.getQueryParameter(q, gl.QUERY_RESULT)) this.seen = this.fr; } }; }
  // gespiegelte Kamera unter der Wasserlinie mit schräger Schnittebene, jedes zweite Bild erneuert
  reflect(eng, on) {
    if (!this.poll) this.watch(eng); this.fr++; this.poll(); const y = eng.cam.position.y; on = on && y < 230 && (this.force || this.fr < 20 || this.fr - this.seen < 24); this.k = this.force ? (on ? 1 : 0) : Math.max(0, Math.min(1, this.k + (on ? 0.12 : -0.12))); this.u.uReflOn.value = this.k * Math.max(0, Math.min(1, (230 - y) / 80)); if (!on || (!this.force && this.rt && this.fr % 2 === 0 && this.k > 0.2)) return; const c = eng.cam, R = this.rc, w = Math.max(2, Math.round(eng.w * 0.42)), h = Math.max(2, Math.round(eng.h * 0.42)); if (!this.rt || this.rt.width !== w || this.rt.height !== h) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.u.tRefl.value = this.rt.texture; }
    c.updateMatrixWorld(); const e = c.matrixWorld.elements;
    // Dicht über dem Wasser folgt die Spiegelebene der Welle unter der Kamera, sonst läge die Kamera im Wellental unter der Ebene
    const yp = y < 4 ? Math.min(waterH(e[12], e[14], U.uTime.value) * (1 - sstep(1.5, 4, y)), y - 0.15) : 0; this.u.uReflY.value.set(yp, 2 * yp - y + 0.01);
    R.position.set(e[12], 2 * yp - e[13], e[14]); R.up.set(e[4], -e[5], e[6]); R.lookAt(e[12] - e[8], 2 * yp - (e[13] - e[9]), e[14] - e[10]); R.far = c.far; R.near = c.near; R.updateMatrixWorld(); R.matrixWorldInverse.copy(R.matrixWorld).invert(); R.projectionMatrix.copy(c.projectionMatrix); this.u.uReflM.value.multiplyMatrices(R.projectionMatrix, R.matrixWorldInverse);
    const p = this.plane.set(UP, 0.06 - yp).applyMatrix4(R.matrixWorldInverse), cp = this.q.set(p.normal.x, p.normal.y, p.normal.z, p.constant), P = R.projectionMatrix.elements, q = this.q2.set((Math.sign(cp.x) + P[8]) / P[0], (Math.sign(cp.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); cp.multiplyScalar(2 / cp.dot(q)); P[2] = cp.x; P[6] = cp.y; P[10] = cp.z + 1; P[14] = cp.w; R.projectionMatrixInverse.copy(R.projectionMatrix).invert();
    const r = eng.r; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.setClearColor(0, 0); r.render(eng.scene, R); r.setRenderTarget(null); r.shadowMap.autoUpdate = true;
  }
  // die vier nächsten Boote schneiden ihren Rumpf aus der Wasserfläche
  boote(list, cam, dt, focus, stufe) {
    const N = list.filter(v => v.meta?.schiff && !v.weit).map(v => [(v.x - cam.x) ** 2 + (v.z - cam.z) ** 2, v]).filter(q => q[0] < 90000).sort((a, b) => a[0] - b[0]), t = U.uTime.value, B = []; for (let i = 0; i < 4; i++) { const v = N[i]?.[1], P = this.u.uBootP.value[i]; if (!v) { P.w = 0; continue; } const e = v.mat.elements; P.set(e[12], e[13], e[14], 1); Q.setFromRotationMatrix(v.mat); this.u.uBootQ.value[i].set(Q.x, Q.y, Q.z, Q.w); if (v.rb.on) B.push({ v, id: v.uid, x: e[12], z: e[14], y: e[13] - waterH(e[12], e[14], t), yaw: v.yaw, l: e[1], f: e[9], sp: v.speed || 0, gas: v.driver != null ? Math.max(0, v.rb.gas ?? v.c?.gas ?? 0) : 0 }); }
    if (dt > 0) this.spuren.update(dt, focus, this.segler?.fahrer.length ? B.concat(this.segler.fahrer) : B, stufe); return B;
  }
  update(cam, time, sunPower) { if (this.sichtbar?.() !== false) this.wellen.update(time); this.mesh.position.set(Math.round(cam.x / 3.2) * 3.2, 0, Math.round(cam.z / 3.2) * 3.2); this.mesh.updateMatrixWorld(); this.u.uSunP.value = sunPower; this.u.uRough.value = uRauh.value = sea.rough; }
}
const UP = new THREE.Vector3(0, 1, 0), Q = new THREE.Quaternion();
