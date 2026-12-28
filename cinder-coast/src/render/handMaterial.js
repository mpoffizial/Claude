// Haut der Hände und Arme in der Ich-Sicht: gebackenes Feinrelief (Falten, Nägel, Handlinien), Adern und Sehnen als Höhe, Poren und Hautleisten als Kachel, Streulicht.
import * as THREE from 'three';
import { patch } from './mat.js';
import { L } from '../game/leute.js';
import { hautTon } from './menschMaterial.js';
const SEITE = 0.44; // Meter je Texturbreite (tools/leute/hand.py)
export function handMaterial(look) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.5, sheen: 1, sheenRoughness: 0.45, sheenColor: new THREE.Color(0.03, 0.018, 0.014) }), t = L.tex;
  const u = m.userData.u = { uHn: { value: t.handN }, uHm: { value: t.handM }, uFe: { value: t.fein }, uLe: { value: t.leisten }, uT1: { value: new THREE.Vector3() }, uT2: { value: new THREE.Vector3() }, uT3: { value: new THREE.Vector3() }, uFx: { value: new Float32Array(32) }, uHp: { value: new THREE.Vector4(0.6, 0.6, 0, 0) }, uNl: { value: new THREE.Vector4(0, 0, 0, 0) }, uNass: { value: 0 } };
  handFarben(m, look);
  return patch(m, {
    vm: true, key: 'hand', uniforms: u,
    vPars: 'attribute vec4 aH; uniform float uFx[ 32 ]; varying vec4 vH; varying vec2 vMu;',
    vMain: 'int hj = int( aH.y + 0.5 ); float hb = hj % 16 == 15 ? 0.0 : uFx[ hj ]; vH = vec4( aH.x / 255.0, clamp( hb, 0.0, 2.0 ), aH.w / 255.0, 0.0 ); vMu = uv; transformed += objectNormal * ( aH.z / 255.0 * smoothstep( 0.15, 1.35, hb ) * 0.0030 );',
    vShadow: 'worldPosition.xyz += inverseTransformDirection( transformedNormal, viewMatrix ) * 0.012;',
    fPars: /* glsl */`uniform sampler2D uHn, uHm, uFe, uLe; uniform vec3 uT1, uT2, uT3; uniform vec4 uHp, uNl; uniform float uNass; varying vec4 vH; varying vec2 vMu; float hLu( vec3 c ) { return dot( c, vec3( 0.3, 0.59, 0.11 ) ); }`,
    fColor: /* glsl */`
float hD = length( vViewPosition ), pal = smoothstep( 0.4, 0.68, vH.x ), hoch = smoothstep( 0.5, 0.42, vMu.y ), beug = smoothstep( 0.35, 1.3, vH.y ); vec3 hn = texture2D( uHn, vMu ).rgb, hm = texture2D( uHm, vMu ).rgb; float n1 = texture2D( uNoise, vMu * 3.1 ).r, n2 = texture2D( uNoise, vMu * 9.0 + 0.3 ).g, n3 = texture2D( uNoise, vMu * 27.0 ).b;
vec3 hc = mix( mix( uT1, uT2, pal ), uT3, hoch * ( 1.0 - pal * 0.4 ) ); float hell = smoothstep( 0.03, 0.3, hLu( hc ) );
float blut = clamp( hm.r + ( n1 - 0.5 ) * 0.5 + ( n2 - 0.5 ) * 0.28 - beug * ( 1.0 - pal ) * 0.16, 0.0, 1.0 ); hc *= mix( vec3( 1.0 ), mix( vec3( 1.05, 1.11, 1.12 ), vec3( 1.1, 0.77, 0.72 ), smoothstep( 0.12, 0.92, blut ) ), mix( 0.45, 1.0, hell ) ); hc *= 0.93 + 0.14 * n3;
float ader = hm.b; hc *= 1.0 - vec3( 0.17, 0.05, 0.0 ) * smoothstep( 0.18, 0.62, ader ) * uHp.x * ( 1.0 - pal ) * mix( 0.5, 1.0, hell );
float kav = mix( 1.0, hn.b, 0.9 ); hc *= mix( vec3( 0.62, 0.42, 0.38 ), vec3( 1.0 ), kav );
float fleck = smoothstep( 0.7, 0.82, texture2D( uNoise, vMu * 7.0 + 0.3 ).b ) * uHp.z * ( 1.0 - pal ); hc *= 1.0 - fleck * vec3( 0.22, 0.36, 0.42 );
float haar = smoothstep( 0.60, 0.72, texture2D( uNoise, vec2( vMu.x * 46.0 + n1 * 0.8, vMu.y * 5.5 ) ).b ) * uHp.w * hoch * ( 1.0 - pal ) * smoothstep( 1.4, 0.5, hD ); hc *= 1.0 - 0.38 * haar;
float na = smoothstep( 0.12, 0.32, hm.g ), nw = clamp( ( hm.g - 0.42 ) / 0.5, 0.0, 1.0 ); vec3 nc = mix( hc * vec3( 1.12, 0.86, 0.85 ) + vec3( 0.045, 0.028, 0.026 ), vec3( 0.72, 0.66, 0.58 ) * mix( 0.75, 1.0, hell ), nw * 0.9 ); nc = mix( nc, uNl.rgb, uNl.a ); hc = mix( hc, nc, na );
diffuseColor = vec4( hc, 1.0 ); ccAO = mix( 0.55, 1.0, kav );`,
    fRough: 'roughnessFactor = mix( mix( 0.5, 0.56, pal ) + ( n3 - 0.5 ) * 0.14 + ( n2 - 0.5 ) * 0.1 - beug * ( 1.0 - pal ) * 0.05, mix( 0.24, 0.16, uNl.a ), na ); roughnessFactor = mix( roughnessFactor, 0.22, uNass ); metalnessFactor = 0.0;',
    fNormal: /* glsl */`
{ vec3 q0 = dFdx( - vViewPosition ), q1 = dFdy( - vViewPosition ), Ng = normalize( vNormal ); vec2 s0 = dFdx( vMu ), s1 = dFdy( vMu ); vec3 r1 = cross( q1, Ng ), r2 = cross( Ng, q0 ); float de = dot( q0, r1 ); de = abs( de ) < 1e-14 ? 1e-14 : de; vec3 gu = ( r1 * s0.x + r2 * s1.x ) / de, gv = ( r1 * s0.y + r2 * s1.y ) / de;
	vec2 st = ( hn.rg - 0.5 ) / 0.6 * mix( 1.0, 0.42, beug * ( 1.0 - pal ) ) * uHp.y * 1.15; const float E = 1.4 / 1024.0; float x1 = texture2D( uHm, vMu + vec2( E, 0.0 ) ).b, x2 = texture2D( uHm, vMu - vec2( E, 0.0 ) ).b, y1 = texture2D( uHm, vMu + vec2( 0.0, E ) ).b, y2 = texture2D( uHm, vMu - vec2( 0.0, E ) ).b; st += vec2( x1 - x2, y1 - y2 ) * ( 1.15 * uHp.x / ( 2.0 * E * 440.0 ) );
	float f1 = ( 1.0 - pal ) * ( 1.0 - na ) * smoothstep( 1.5, 0.4, hD ), f2 = pal * ( 1.0 - na ) * smoothstep( 1.2, 0.3, hD ); st += ( texture2D( uFe, vMu * 14.667 ).rg - 0.5 ) / 0.8 * f1 * 0.62 + ( texture2D( uLe, vMu * 22.0 ).rg - 0.5 ) / 0.8 * f2 * 0.42;
	vec3 gr = ( gu * st.x + gv * st.y ) * ${SEITE.toFixed(3)}; float gl = length( gr ); if ( gl > 1.6 ) gr *= 1.6 / gl; normal = normalize( Ng - gr ); if ( any( isnan( normal ) ) || any( isinf( normal ) ) ) normal = Ng; }`,
    fMat: 'material.sheenColor = vec3( 0.03, 0.018, 0.014 ) * ( 1.0 - na ) * ( 1.0 - uNass ); material.specularF90 *= mix( 0.7, 1.0, kav );',
    fEnd: /* glsl */`
#if NUM_DIR_LIGHTS > 0
{ vec3 Ld = directLight.direction; float nl = dot( geometryNormal, Ld ), ng = dot( normalize( vNormal ), Ld ); vec3 w = vec3( 0.46, 0.2, 0.12 ) * ( 1.0 - na * 0.6 ), wr = clamp( ( vec3( mix( nl, ng, 0.4 ) ) + w ) / ( ( 1.0 + w ) * ( 1.0 + w ) ), 0.0, 1.0 ) - vec3( max( nl, 0.0 ) ); outgoingLight += max( wr, vec3( -0.25 ) ) * directLight.color * diffuseColor.rgb * RECIPROCAL_PI * vec3( 1.0, 0.82, 0.74 );
	float du = smoothstep( 0.55, 0.62, vMu.y ) * pow( clamp( 1.0 - dot( normalize( vNormal ), geometryViewDir ), 0.0, 1.0 ), 2.0 ); outgoingLight += vec3( 0.95, 0.24, 0.12 ) * du * directLight.color * RECIPROCAL_PI * diffuseColor.rgb * pow( clamp( dot( - Ld, geometryViewDir ) * 0.5 + 0.5, 0.0, 1.0 ), 2.0 ) * smoothstep( 0.3, -0.6, ng ) * 0.9; }
#endif`,
  });
}
// Hautfarben passend zum Gesicht; Adern kräftiger bei Männern und muskulösen Leuten, dazu Nagellack
export function handFarben(m, look) {
  const u = m.userData.u, h = hautTon(look); if (!h) return; u.uT1.value.copy(h[0]); u.uT2.value.copy(h[1]); u.uT3.value.copy(h[2]); const p = look.bau?.plan || {}, f = look.f ? 1 : 0;
  u.uHp.value.set((f ? 0.42 : 0.8) + ((p.muskel ?? 0.5) - 0.5) * 0.8 - ((p.masse ?? 0.5) - 0.5) * 0.5, (f ? 0.85 : 1) + (p.alter ?? 0) * 0.35, look.bau?.sommer || 0, f ? 0.12 : 0.85); const n = look.pal?.nagel; if (n !== undefined) { const c = new THREE.Color(n); u.uNl.value.set(c.r, c.g, c.b, 0.96); } else u.uNl.value.set(0, 0, 0, 0);
}
