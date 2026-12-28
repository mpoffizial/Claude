// Ärmel in der Ich-Sicht: Farben und Schnitt des Kleidungsstücks, dazu simulierte Falten (Höhe im Eckpunkt, Neigung im Bild), Webstruktur in echter Größe, Nähte und Bündchen.
import * as THREE from 'three';
import { patch } from './mat.js';
import { L } from '../game/leute.js';
import { NP, farben } from './menschMaterial.js';
// je Stoffart: Faltenbild, Kachelbild, Kachelgröße mm, Faltenstärke, Tiefe der Feinstruktur, Saum (0 Steppnaht, 1 Rippbund, 2 Gummizug, 3 Knopfleiste schlicht)
const STOFF = { leder: ['leder', 'leder', 48, 1, 1, 0], denim: ['baumwolle', 'denim', 24, 0.78, 0.85, 0], jersey: ['baumwolle', 'jersey', 24, 0.72, 0.6, 0], strick: ['strick', 'strick', 51.2, 0.85, 0.7, 1], nylon: ['glatt', 'nylon', 40, 0.95, 1, 2], wolle: ['baumwolle', 'webe', 20, 0.75, 0.5, 3], schuh: ['leder', 'leder', 48, 1, 1, 0] };
export function aermelMaterial(look) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.7, sheen: 1, sheenRoughness: 0.5, sheenColor: new THREE.Color(0.05, 0.05, 0.05) }), t = L.tex, v4 = () => Array.from({ length: NP }, () => new THREE.Vector4(0.5, 0.5, 0.5, 0.8)), v3 = () => ({ value: new THREE.Vector3() }), v = () => ({ value: new THREE.Vector4() }); m.side = THREE.DoubleSide;
  const u = m.userData.u = { uMf: { value: t.farbe }, uMn: { value: t.normal }, uFa: { value: t.f_baumwolle }, uSt: { value: t.s_jersey }, uC1: { value: v4() }, uC2: { value: v4() }, uC3: { value: v4() }, uFk: { value: new THREE.Vector4(1, 24, 10, 1) }, uFs: { value: new THREE.Vector4(0, 0, 0, 0) }, uHl: v3(), uHa: v3(), uHb: v3(), uHaar: v(), uBart: v(), uIris: v(), uLip: v(), uHx: v(), uNass: { value: 0 } };
  farben(m, look);
  return patch(m, {
    vm: true, key: 'aermel', uniforms: u,
    vPars: 'attribute vec4 aMat; attribute vec4 aArm; uniform sampler2D uFa; uniform vec4 uFk; flat varying int vS; flat varying float vLy; varying vec4 vMx; varying vec2 vMu; varying vec3 vBP; varying vec3 vBN; varying vec4 vAr;',
    vMain: 'vS = int( aMat.x + 0.5 ); vLy = aMat.z; vMx = vec4( aMat.y / 255.0, aMat.w, 0.0, 0.0 ); vMu = uv; vBP = position; vBN = normal; vAr = aArm; { float hF = ( textureLod( uFa, aArm.xy, 0.0 ).b - 0.4 ) * 0.040 * aArm.z * uFk.x; transformed += objectNormal * max( hF, 0.0012 - aArm.w ); }',
    vShadow: 'worldPosition.xyz += inverseTransformDirection( transformedNormal, viewMatrix ) * 0.012;',
    fPars: /* glsl */`precision highp sampler2DArray;
flat varying int vS; flat varying float vLy; varying vec4 vMx; varying vec2 vMu; varying vec3 vBP; varying vec3 vBN; varying vec4 vAr;
uniform sampler2DArray uMf, uMn; uniform sampler2D uFa, uSt; uniform vec4 uC1[${NP}], uC2[${NP}], uC3[${NP}]; uniform vec4 uFk, uFs;
float aLu( vec3 c ) { return dot( c, vec3( 0.3, 0.59, 0.11 ) ); }
vec3 aTr( float s ) { vec3 w = abs( vBN ); w /= w.x + w.y + w.z; return texture2D( uNoise, vBP.zy * s ).rgb * w.x + texture2D( uNoise, vBP.xz * s ).rgb * w.y + texture2D( uNoise, vBP.xy * s ).rgb * w.z; }
float aRi( float x, float w ) { return exp( - x * x / ( w * w ) ); }`,
    fColor: /* glsl */`
vec4 c1 = uC1[ vS ], c2 = uC2[ vS ], c3 = uC3[ vS ]; int art = int( c3.x + 0.5 ), saum = int( uFs.x + 0.5 ); vec4 t = vec4( 0.72, 0.72, 0.72, 0.75 ); if ( vLy < 254.0 ) t = texture( uMf, vec3( vMu, vLy ) ); float hE = max( c3.y, 0.02 ), rz = smoothstep( 30.0, 18.0, vMx.y ); if ( t.a > 0.3 && t.a < 0.85 ) t.rgb = mix( t.rgb, vec3( hE ), rz * 0.85 ); float lu = aLu( t.rgb ); vec3 mCol;
if ( art == 1 ) c1.rgb = mix( vec3( aLu( c1.rgb ) ) * vec3( 0.93, 1.0, 1.12 ), c1.rgb, 0.55 ) * 0.86; vec3 dy = c1.rgb * lu / hE; mCol = mix( c2.rgb * lu / max( c3.z, 0.02 ), dy, clamp( t.a / 0.75, 0.0, 1.0 ) ); mCol = mix( mCol, t.rgb, smoothstep( 0.82, 0.95, t.a ) );
int mu = int( c2.a + 0.5 ); if ( mu == 1 ) mCol = mix( mCol, c2.rgb * lu / hE, smoothstep( -0.15, 0.15, sin( vBP.y * 210.0 ) ) ); else if ( mu == 2 ) { float s = smoothstep( 0.2, 0.32, abs( fract( vBP.y * 9.0 ) - 0.5 ) ), q = smoothstep( 0.2, 0.32, abs( fract( atan( vBP.x, vBP.z + 0.02 ) * 3.6 ) - 0.5 ) ); mCol = mix( mCol, c2.rgb * lu / hE, ( s + q ) * 0.42 ); }
vec3 n3 = aTr( 7.0 ), n4 = aTr( 2.3 ); float mRough = c1.a, mSh = 0.0, fk = vAr.z * uFk.x; vec3 fa = texture2D( uFa, vAr.xy ).rgb; float hz = ( fa.b - texture2D( uFa, vAr.xy, 4.6 ).b ) * 40.0 * fk; vec2 dUv = vec2( vAr.x * uFk.y, vAr.y * uFk.z ); vec3 dt = texture2D( uSt, dUv ).rgb;
float mAo = 1.0; if ( c3.w >= 0.0 ) mAo = mix( texture( uMn, vec3( vMu, c3.w ) ).b, 1.0, rz ); ccAO = mix( 0.2, 1.0, vMx.x * mix( 1.0, mAo, 0.6 ) ) * mix( 0.42, 1.0, smoothstep( -3.2, 1.2, hz ) ) * ( gl_FrontFacing ? 1.0 : 0.3 ); mCol *= mix( 0.62, 1.0, smoothstep( 0.0, 0.7, mAo ) );
// Saum: Steppnähte, Rippen, Gummizug
float eE = vMx.y, dE = max( fwidth( eE ), 0.02 ), um = 0.17, naht = 0.0, nK = 0.0, nS = 0.0, rip = 0.0;
if ( saum == 0 || saum == 3 ) { float e1 = saum == 0 ? 7.0 : 5.0, e2 = art == 1 || art == 4 ? 13.0 : art == 0 ? 17.5 : 52.0, a1 = eE - e1, a2 = eE - e2, w = 0.42 + dE * 0.5, st = smoothstep( 0.30, 0.42, abs( fract( vAr.y * um * 1000.0 / 3.1 ) - 0.5 ) ), g1 = aRi( a1, w ), g2 = aRi( a2, w ); naht = max( g1, g2 ) * ( 1.0 - st ) * min( 1.0, 0.42 / w ); nK = aRi( a1, 1.5 ) + aRi( a2, 1.5 ); nS = ( a1 * aRi( a1, 1.3 ) + a2 * aRi( a2, 1.3 ) ) * 0.34; float ka = eE - e2 - 1.2; nS += aRi( ka, 0.5 ) * 0.5 * step( 0.5, float( art == 1 || art == 4 || saum == 3 ) ); }
else { float bL = saum == 1 ? 62.0 : 26.0, im = smoothstep( bL + 1.5, bL - 1.5, eE ), N = saum == 1 ? 54.0 : 34.0; rip = im * cos( vAr.y * N * 6.2832 ) * ( saum == 1 ? 0.95 : 0.7 ) * smoothstep( 1.1, 0.45, fwidth( vAr.y * N ) ); float tr = 0.5 + 0.5 * sin( vAr.y * N * 6.2832 ); mCol *= 1.0 - im * ( 1.0 - tr ) * 0.34; ccAO *= 1.0 - im * ( 1.0 - tr ) * 0.4; float ka = eE - bL; nS = aRi( ka, 1.1 ) * 0.9; nK = aRi( ka, 1.4 ); }
float fD = dt.b - 0.5;
if ( art == 4 || art == 6 ) { mCol *= mix( 0.66, 1.12, dt.b ) * ( 0.86 + 0.3 * n4.r ); float ab = smoothstep( 0.9, 3.6, hz ) * ( 0.35 + 0.65 * n3.b ); mCol = mix( mCol, mCol * 1.5 + 0.008, ab * 0.45 ); mCol *= mix( 0.7, 1.0, smoothstep( -3.5, 0.0, hz ) ); mRough = clamp( c1.a - 0.02 + ( 0.55 - dt.b ) * 0.3 + ( n4.g - 0.5 ) * 0.22 + ab * 0.1, 0.24, 0.8 ); }
else if ( art == 5 ) { mCol *= 0.94 + 0.12 * dt.b; mRough = clamp( c1.a * 0.92 + ( 0.5 - dt.b ) * 0.12, 0.25, 0.7 ); mSh = 0.25; }
else { float st = art == 1 ? 0.95 : art == 3 ? 0.62 : 0.5; mCol *= 1.0 + fD * st; if ( art == 1 ) { mCol = mix( mCol, vec3( aLu( mCol ) * 1.35 + 0.045 ), smoothstep( 0.72, 1.0, dt.b ) * 0.32 + smoothstep( 1.0, 3.2, hz ) * 0.18 ); } mCol *= 0.93 + 0.14 * n4.r; mRough = clamp( c1.a + ( 0.5 - dt.b ) * 0.12, 0.5, 1.0 ); mSh = art == 3 ? 0.9 : art == 2 ? 0.6 : 0.45; }
mCol = mix( mCol, art == 1 ? vec3( 0.36, 0.2, 0.07 ) : mix( c1.rgb * 1.5 + 0.03, c1.rgb * 0.7, step( 0.28, aLu( c1.rgb ) ) ), naht * 0.85 ); mCol *= 1.0 - 0.3 * nK * ( 1.0 - naht ) * step( eE, 70.0 );
mCol *= mix( 1.0, 0.72, uWet * 0.7 ); mRough = mix( mRough, 0.42, uWet * 0.5 );
diffuseColor = vec4( max( mCol, vec3( 0.0 ) ), 1.0 );`,
    fRough: 'roughnessFactor = clamp( mRough, 0.05, 1.0 ); metalnessFactor = 0.0;',
    fNormal: /* glsl */`
{ vec3 q0 = dFdx( - vViewPosition ), q1 = dFdy( - vViewPosition ), Ng = normalize( vNormal ) * ( gl_FrontFacing ? 1.0 : -1.0 ); vec2 s0 = dFdx( vAr.xy ), s1 = dFdy( vAr.xy ); vec3 r1 = cross( q1, Ng ), r2 = cross( Ng, q0 ); float de = dot( q0, r1 ); de = abs( de ) < 1e-14 ? 1e-14 : de; vec3 gt = ( r1 * s0.x + r2 * s1.x ) / de, gp = ( r1 * s0.y + r2 * s1.y ) / de; vec3 et = gt / max( length( gt ), 1e-5 ), ep = gp / max( length( gp ), 1e-5 );
	vec2 fs = ( fa.rg - 0.5 ) / 0.4 * fk * ( gl_FrontFacing ? 1.0 : -1.0 ); vec3 gr = gt * fs.x * 0.57 + gp * fs.y * 0.36; float gl = length( gr ); gr *= 1.15 / max( 1.15, gl );
	vec2 ds = ( dt.rg - 0.5 ) / 0.4 * uFk.w; gr += et * ds.x + ep * ds.y; gr += et * nS * -0.8; gr += ep * rip * -0.75;
	if ( c3.w >= 0.0 ) { vec3 nt = texture( uMn, vec3( vMu, c3.w ) ).rgb; vec2 a0 = dFdx( vMu ), a1 = dFdy( vMu ); vec3 ga = ( r1 * a0.x + r2 * a1.x ) / de, gb = ( r1 * a0.y + r2 * a1.y ) / de; float gm = max( length( ga ), length( gb ) ); vec2 nq = ( nt.xy * 2.0 - 1.0 ) * 0.4 * uFs.y * ( 1.0 - rz ); gr += ( ga * nq.x + gb * nq.y ) / max( gm, 1e-5 ); }
	normal = normalize( Ng - gr ); if ( any( isnan( normal ) ) || any( isinf( normal ) ) ) normal = Ng; }`,
    fMat: 'material.sheenColor = ( vec3( 0.05 ) + mCol * 0.45 ) * mSh; material.sheenRoughness = 0.45; material.specularColor *= mix( 0.35, 1.0, ccAO );',
  });
}
// Stoff des Ärmels einstellen, der den Arm bedeckt (slot kommt aus dem Netz)
export function aermelStoff(m, look, slot) {
  const u = m.userData.u, o = look.bau?.platz[slot]; if (!o) return; const s = STOFF[o.art] || STOFF.jersey, t = L.tex; u.uFa.value = t['f_' + s[0]] || u.uFa.value; u.uSt.value = t['s_' + s[1]] || u.uSt.value; u.uFk.value.set(s[3], 570 / s[2], Math.max(1, Math.round(230 / s[2])), s[4]); u.uFs.value.set(s[5], 0.55, 0, 0);
}
