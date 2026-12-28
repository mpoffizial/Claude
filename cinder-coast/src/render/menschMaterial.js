// Menschen-Material: Haut mit Streulicht, Augen mit Hornhaut, Haarsträhnen, Stoffe. Ein Zeichenaufruf je Person, Bilder liegen in Texturfeldern.
import * as THREE from 'three';
import { patch } from './mat.js';
import { L } from '../game/leute.js';
import { BAD } from '../world/schwimmbad.js';
// Plätze: 0 Kopfhaut/Gesicht, 1 Körperhaut, 2 Auge, 3 Brauen/Wimpern, 4 Mund, 5 Haar, 6 Bart, 7 Hut, 8 Oberteil, 9 Hose/Rock, 10 Schuhe, 11 Jacke, 12 Brille, 13 Zubehör
export const NP = 14;
const col = (h, k = 1) => { const c = new THREE.Color(h); return new THREE.Vector3(c.r * k, c.g * k, c.b * k); };
const nichts = () => new THREE.Texture();
export function menschMaterial(look, vm = false) {
  const B = look.bau || {}, m = new THREE.MeshPhysicalMaterial({ roughness: 0.7, sheen: 1, sheenRoughness: 0.5, sheenColor: new THREE.Color(0.05, 0.05, 0.05), specularIntensity: 1 }); m.alphaToCoverage = true; m.side = THREE.DoubleSide; m.shadowSide = THREE.BackSide;
  const u = m.userData.u = { uMh: { value: L.tex.haut }, uMf: { value: L.tex.farbe }, uMn: { value: L.tex.normal }, uM1: { value: L.tex.m1 }, uM2: { value: L.tex.m2 }, uMb: { value: L.tex.blatt }, uMa: { value: L.tex.haar }, uC1: { value: Array.from({ length: NP }, () => new THREE.Vector4(0.5, 0.5, 0.5, 0.8)) }, uC2: { value: Array.from({ length: NP }, () => new THREE.Vector4(0.8, 0.8, 0.8, 0)) }, uC3: { value: Array.from({ length: NP }, () => new THREE.Vector4(0, 0, 0, 0)) }, uHl: { value: new THREE.Vector3() }, uHa: { value: new THREE.Vector3(1, 1, 1) }, uHb: { value: new THREE.Vector3(1, 1, 1) }, uHaar: { value: new THREE.Vector4() }, uBart: { value: new THREE.Vector4() }, uIris: { value: new THREE.Vector4() }, uLip: { value: new THREE.Vector4() }, uHx: { value: new THREE.Vector4() }, uNass: { value: 0 }, uDrin: { value: 0 } };
  farben(m, look); void B; void nichts;
  return patch(m, {
    vm, key: 'mensch', uniforms: Object.assign(u, BAD.u), lampe: 'mix( 1.0, 0.05 + 0.26 * smoothstep( - 0.3, 0.9, ccN.y ), uDrin )',
    vPos: BAD.vPos, vPars: BAD.vPars + `attribute vec4 aMat; flat varying int vS; flat varying float vLy; varying vec4 vMx; varying vec2 vMu; varying vec3 vBP; varying vec3 vBN;`,
    vMain: 'vS = int( aMat.x + 0.5 ); vLy = aMat.z; vMx = vec4( aMat.y / 255.0, aMat.w / 255.0, 0.0, 0.0 ); vMu = uv; vBP = position; vBN = normal;',
    vShadow: 'worldPosition.xyz += inverseTransformDirection( transformedNormal, viewMatrix ) * 0.012;',
    fPars: /* glsl */`precision highp sampler2DArray; ${BAD.pars}
flat varying int vS; flat varying float vLy; varying vec4 vMx; varying vec2 vMu; varying vec3 vBP; varying vec3 vBN;
uniform sampler2DArray uMh, uMf, uMn; uniform sampler2D uM1, uM2, uMb, uMa; uniform vec4 uC1[${NP}], uC2[${NP}], uC3[${NP}]; uniform vec3 uHl, uHa, uHb; uniform vec4 uHaar, uBart, uIris, uLip, uHx; uniform float uNass, uDrin;
mat3 mTB( vec3 N, vec3 p, vec2 q ) { vec3 q0 = dFdx( p ), q1 = dFdy( p ); vec2 s0 = dFdx( q ), s1 = dFdy( q ); vec3 a = cross( q1, N ), b = cross( N, q0 ), T = a * s0.x + b * s1.x, B = a * s0.y + b * s1.y; float d = max( dot( T, T ), dot( B, B ) ), k = d == 0.0 ? 0.0 : inversesqrt( d ); return mat3( T * k, B * k, N ); }
float mLu( vec3 c ) { return dot( c, vec3( 0.3, 0.59, 0.11 ) ); }
vec3 mTr( float s ) { vec3 w = abs( vBN ); w /= w.x + w.y + w.z; return texture2D( uNoise, vBP.zy * s ).rgb * w.x + texture2D( uNoise, vBP.xz * s ).rgb * w.y + texture2D( uNoise, vBP.xy * s ).rgb * w.z; }`,
    fColor: /* glsl */`
bool mHaut = vS <= 1, mAuge = vS == 2, mHaar = vS == 5 || vS == 6, mStoff = vS >= 7 && vS != 12; float mD = length( vViewPosition ), mNah = smoothstep( 9.0, 3.0, mD ), mRough = 0.6, mSss = 0.0, mThin = 0.0, mOel = 0.0; vec2 mNo = vec2( 0.0 ); vec3 mCol = vec3( 0.5 ); mat3 mT = mTB( normalize( vNormal ) * ( gl_FrontFacing || vS <= 1 ? 1.0 : -1.0 ), -vViewPosition, vMu ); float mA = 1.0, mSh = 0.0; vec3 mV = normalize( vViewPosition ); ccAO = mix( 0.25, 1.0, clamp( vMx.x, 0.0, 1.0 ) );
if ( mHaut ) {
	vec3 a = texture( uMh, vec3( vMu, uHl.x ) ).rgb * uHa; if ( uHl.z > 0.01 ) a = mix( a, texture( uMh, vec3( vMu, uHl.y ) ).rgb * uHb, uHl.z );
	vec3 k2 = vec3( 0.0, 0.0, 1.0 ); vec3 n3 = mTr( 9.0 ); mRough = 0.56;
	if ( vS == 0 ) { vec3 k1 = texture2D( uM1, vMu ).rgb; k2 = texture2D( uM2, vMu ).rgb; float st = texture2D( uNoise, vMu * 21.0 ).b, s2 = texture2D( uNoise, vMu * 47.0 ).g, pu = mix( 0.5, smoothstep( 0.32, 0.72, st * 0.5 + s2 * 0.5 ), mNah );
		a = mix( a, a * uLip.rgb, k1.b * uLip.a ); mOel = k2.r; float b = k1.g * uBart.w; a = mix( a, mix( a * 0.62, uBart.rgb, 0.7 ), clamp( b * ( 0.42 + 0.85 * pu ), 0.0, 0.94 ) ); float h = k1.r * uHaar.w; a = mix( a, uHaar.rgb * ( 0.5 + 0.45 * pu ), clamp( h * ( 0.55 + 0.6 * pu ), 0.0, 0.97 ) );
		{ vec3 q = vBP - vec3( 0.0, uHx.z, 0.0 ); float sx = abs( q.x ), n = texture2D( uNoise, vMu * 5.0 ).r * 0.6 + texture2D( uNoise, vMu * 17.0 ).g * 0.4, vo = smoothstep( 0.05, 0.095, q.z ); vec2 c1 = vec2( ( sx - 0.043 ) / 0.021, ( q.y + 0.05 ) / 0.019 ), c2 = vec2( sx / 0.013, ( q.y + 0.047 ) / 0.013 ), c3 = vec2( sx / 0.024, ( q.y + 0.108 ) / 0.013 ), c4 = vec2( ( sx - 0.031 ) / 0.013, ( q.y + 0.018 ) / 0.006 );
			float rb = ( 0.75 * exp( - dot( c1, c1 ) ) + 0.85 * exp( - dot( c2, c2 ) ) + 0.35 * exp( - dot( c3, c3 ) ) ) * vo + 0.75 * smoothstep( 0.066, 0.078, sx ) * smoothstep( 0.05, 0.02, abs( q.y + 0.02 ) ); float hk = smoothstep( 0.03, 0.22, mLu( a ) );
			a *= mix( vec3( 1.0 ), vec3( 1.05, 0.8, 0.78 ), clamp( rb * 0.62 + ( n - 0.46 ) * 0.75, -0.25, 1.0 ) * mix( 0.35, 1.0, hk ) ); a *= 1.0 - vec3( 0.1, 0.13, 0.09 ) * exp( - dot( c4, c4 ) ) * vo * ( 0.4 + uHx.y ); a *= 0.93 + 0.14 * texture2D( uNoise, vMu * 33.0 ).b; }
		float fr = smoothstep( 0.66, 0.8, texture2D( uNoise, vMu * 11.0 + 0.3 ).b ) * smoothstep( 0.2, 0.0, abs( vBP.y - uHx.z - 0.01 ) * 3.0 ) * uHx.x; a *= 1.0 - fr * vec3( 0.25, 0.42, 0.5 ); ccAO *= mix( 1.0, k2.b, 0.85 ); mThin = k2.g * smoothstep( 0.056, 0.07, abs( vBP.x ) ); mRough = mix( mRough, 0.36, k1.b ) ; mRough += h * 0.25 + b * 0.12; }
	mCol = a * ( 0.95 + 0.1 * n3.b ); mSss = 1.0; mCol *= mix( vec3( 0.8, 0.64, 0.6 ), vec3( 1.0 ), smoothstep( 0.0, 0.6, ccAO ) );
	mRough = mix( mRough, 0.34, mOel * 0.75 ) + ( n3.b - 0.5 ) * 0.14; mRough = mix( mRough, 0.24, uNass );
	if ( mNah > 0.01 ) { vec2 e = vec2( 1.0 / 1024.0, 0.0 ); float h0 = mLu( a ), hx = mLu( texture( uMh, vec3( vMu + e.xy, uHl.x ) ).rgb * uHa ), hy = mLu( texture( uMh, vec3( vMu + e.yx, uHl.x ) ).rgb * uHa ); if ( uHl.z > 0.5 ) { hx = mLu( texture( uMh, vec3( vMu + e.xy, uHl.y ) ).rgb * uHb ); hy = mLu( texture( uMh, vec3( vMu + e.yx, uHl.y ) ).rgb * uHb ); } float hb = max( mLu( uHaar.rgb * 0.0 + a ), 0.03 ); mNo = clamp( vec2( h0 - hx, h0 - hy ) / hb, -0.35, 0.35 ) * uHx.y * mNah; float q = 90.0; vec2 pn = vec2( texture2D( uNoise, vMu * q ).b - texture2D( uNoise, vMu * q + vec2( 0.004, 0.0 ) ).b, texture2D( uNoise, vMu * q ).b - texture2D( uNoise, vMu * q + vec2( 0.0, 0.004 ) ).b ); mNo += pn * 0.55 * smoothstep( 2.4, 0.7, mD ); }
}
else if ( mAuge ) {
	vec2 e = vMu * 2.0 - 1.0; vec3 vt = normalize( vec3( dot( mT[ 0 ], mV ), dot( mT[ 1 ], mV ), max( dot( mT[ 2 ], mV ), 0.25 ) ) ); float ri = 0.3, r0 = length( e ), dome = max( 0.0, 1.0 - r0 * r0 / ( ri * ri ) ); vec2 p = e - vt.xy / vt.z * 0.1 * dome; float r = length( p ), up = clamp( 0.5 + 0.0 * e.y, 0.0, 1.0 );
	vec2 q = clamp( p / ri * 0.5 + 0.5, 0.01, 0.99 ); vec3 ir = texture2D( uMb, vec2( ${(682 / 1024).toFixed(5)} + q.x * ${(336 / 1024).toFixed(5)}, ${(6 / 1024).toFixed(5)} + q.y * ${(336 / 1024).toFixed(5)} ) ).rgb; ir *= ir; vec3 iris = mix( vec3( mLu( uIris.rgb ) ), uIris.rgb, 0.72 ) * ( 0.2 + 1.55 * ir ); iris = mix( iris, iris * vec3( 1.35, 1.05, 0.72 ), smoothstep( 0.22, 0.11, r ) * 0.6 ); float pr = uIris.w * mix( 1.0, 1.45, uNight ), aw = fwidth( r ) + 0.008; iris *= smoothstep( pr - aw, pr + aw, r ); iris *= 0.75 + 0.8 * dome * max( 0.0, dot( normalize( p + 1e-4 ), -vt.xy ) );
	float vn = texture2D( uNoise, e * vec2( 0.5, 1.3 ) + 0.4 ).b; vec3 sk = mix( vec3( 0.55, 0.515, 0.485 ), vec3( 0.5, 0.29, 0.25 ), smoothstep( 0.5, 1.0, abs( e.x ) ) * 0.5 + smoothstep( 0.62, 0.8, vn ) * 0.12 * smoothstep( 0.4, 0.9, r0 ) ); float lim = smoothstep( ri + 0.035, ri - 0.03, r0 ); mCol = mix( sk, iris, lim ); mCol *= mix( 1.0, 0.55, smoothstep( 0.06, 0.0, abs( r0 - ri ) ) ); if ( vMx.y > 0.5 ) mCol *= 0.2;
	float lid = smoothstep( 0.46, 0.02, e.y ) * smoothstep( -0.75, -0.3, e.y ) * smoothstep( 0.98, 0.55, abs( e.x ) ); mCol *= mix( 0.3, 1.0, lid ); ccAO = mix( 0.2, 0.72, lid ); mRough = 0.07; mSss = 0.35;
}
else if ( vS == 3 ) { vec4 t = texture2D( uMb, vMu ); mA = t.a * ( vMu.y > 0.33 ? uHx.w : 1.0 ); mCol = vMu.y > 0.33 ? uC1[ 3 ].rgb * ( 0.5 + 0.9 * t.r ) : vec3( 0.012, 0.009, 0.008 ); mRough = 0.65; }
else if ( vS == 4 ) { float w = vMx.y; mCol = w > 0.85 ? vec3( 0.33, 0.075, 0.065 ) : w > 0.4 ? vec3( 0.42, 0.12, 0.11 ) : vec3( 0.74, 0.67, 0.56 ); mRough = w > 0.4 ? 0.3 : 0.18; mSss = 0.5; ccAO = 0.35 * smoothstep( uHx.z - 0.13, uHx.z - 0.02, vBP.z * 0.0 + uHx.z - 0.06 ) + 0.1; mCol *= smoothstep( 0.05, 0.115, vBP.z ); }
else if ( mHaar ) { vec4 t = texture2D( uMa, vMu ); mA = t.a; if ( vS == 5 ) mA *= smoothstep( 0.0, 0.06, 1.0 - vMu.y - 0.085 * t.b ); float v = t.r, tief = t.g; mCol = uC1[ vS ].rgb * ( 0.42 + 1.05 * v ) * mix( 0.45, 1.0, tief ) * ( 0.8 + 0.4 * vMx.y ); mCol = mix( mCol, uC2[ vS ].rgb * ( 0.5 + v ), uC2[ vS ].a * smoothstep( 0.35, 0.95, t.b ) ); mCol *= mix( 0.35, 1.0, vMx.x ); mCol *= mix( 1.0, 0.5, uNass ); mRough = mix( 0.7, 0.3, uNass ); ccAO *= mix( 0.4, 1.0, tief ); }
else if ( vS == 12 ) { mCol = vMx.y > 0.5 ? uC2[ 12 ].rgb : uC1[ 12 ].rgb; mRough = vMx.y > 0.5 ? 0.06 : uC1[ 12 ].a; }
else {
	vec4 c1 = uC1[ vS ], c2 = uC2[ vS ], c3 = uC3[ vS ]; vec4 t = vec4( 0.72, 0.72, 0.72, 0.75 ); if ( vLy < 254.0 ) t = texture( uMf, vec3( vMu, vLy ) ); float lu = mLu( t.rgb ); int art = int( c3.x + 0.5 );
	if ( art == 1 ) c1.rgb = mix( vec3( mLu( c1.rgb ) ) * vec3( 0.93, 1.0, 1.12 ), c1.rgb, 0.55 ) * 0.86; vec3 dy = c1.rgb * lu / max( c3.y, 0.02 ); if ( art == 1 ) { float hl = smoothstep( 1.25, 2.6, lu / max( c3.y, 0.02 ) ); dy = mix( min( dy, c1.rgb * 1.55 ), vec3( mLu( c1.rgb ) * 1.3 + 0.07 ), hl * 0.3 ); } mCol = mix( c2.rgb * lu / max( c3.z, 0.02 ), dy, clamp( t.a / 0.75, 0.0, 1.0 ) ); mCol = mix( mCol, t.rgb, smoothstep( 0.82, 0.95, t.a ) );
	mRough = c1.a; vec3 n3 = mTr( 7.0 ); float fein = smoothstep( 4.5, 1.2, mD );
	int mu = int( c2.a + 0.5 ); if ( mu == 1 ) { float s = sin( vBP.y * 210.0 ); mCol = mix( mCol, c2.rgb * lu / max( c3.y, 0.02 ), smoothstep( -0.15, 0.15, s ) ); } else if ( mu == 2 ) { float s = smoothstep( 0.2, 0.32, abs( fract( vBP.y * 9.0 ) - 0.5 ) ), q = smoothstep( 0.2, 0.32, abs( fract( atan( vBP.x, vBP.z + 0.02 ) * 3.6 ) - 0.5 ) ); mCol = mix( mCol, c2.rgb * lu / max( c3.y, 0.02 ), ( s + q ) * 0.42 ); }
	float ao; if ( vLy < 254.0 || c3.w >= 0.0 ) { vec3 nt = texture( uMn, vec3( vMu, c3.w ) ).rgb; mNo = -( nt.xy * 2.0 - 1.0 ) * vec2( 1.0 ); ao = nt.b; } else ao = 1.0; ccAO = mix( 0.2, 1.0, clamp( vMx.x * ao, 0.0, 1.0 ) ); mCol *= mix( 0.5, 1.0, smoothstep( 0.0, 0.7, ao ) );
	if ( art <= 3 ) { float w = art == 1 ? 3600.0 : art == 3 ? 2200.0 : 5200.0, ph = ( vBP.y + ( vBP.x + vBP.z ) * 0.8 ) * w, tk = smoothstep( 1.6, 0.5, fwidth( ph ) ), tw = 0.5 + 0.5 * sin( ph ); mCol *= 1.0 + ( n3.b - 0.5 ) * 0.2 + ( tw - 0.5 ) * 0.2 * tk * ( art == 1 ? 1.0 : 0.0 ); mSh = art == 3 ? 0.9 : art == 2 ? 0.55 : 0.4; mNo += ( n3.xy - 0.5 ) * 0.22 * fein; } else if ( art == 4 ) { mNo += ( n3.xy - 0.5 ) * 0.5 * smoothstep( 6.0, 1.5, mD ); mRough += ( n3.b - 0.5 ) * 0.3; mCol *= 0.85 + 0.3 * n3.b; } else if ( art == 5 ) { mNo += ( n3.xy - 0.5 ) * 0.12; mRough += ( n3.r - 0.5 ) * 0.1; }
	float na = uNass * mix( 1.0, 0.86 + 0.28 * n3.r, 0.8 ); mCol *= mix( 1.0, art == 4 ? 0.9 : 0.58, clamp( na, 0.0, 1.0 ) ); mRough = mix( mRough, 0.47 + ( n3.b - 0.5 ) * 0.26, clamp( na, 0.0, 1.0 ) * 0.85 ); mSh *= 1.0 - uNass;
}
if ( vS == 3 ) { mA = smoothstep( 0.12, 0.8, mA ); if ( mA < 0.02 ) discard; } else if ( mHaar ) { float kn = clamp( mD * 0.05, 0.0, 0.35 ); mA = clamp( ( mA - 0.34 + kn ) / max( fwidth( mA ) * 1.2, 0.18 ) + 0.5 - kn, 0.0, 1.0 ); if ( mA < 0.02 ) discard; } else mA = 1.0;
diffuseColor = vec4( max( mCol, vec3( 0.0 ) ), mA );`,
    fRough: 'roughnessFactor = clamp( mRough, 0.05, 1.0 ); metalnessFactor = vS == 12 && vMx.y < 0.5 ? uC2[ 12 ].a : 0.0;',
    fNormal: /* glsl */`{ vec3 nn = normalize( mT * vec3( mNo, 1.0 ) ); if ( mHaut || mStoff ) normal = nn; else normal = normalize( vNormal ); }`,
    fEmis: 'ccAO *= mix( 1.0, 0.62, uDrin );',
    fMat: /* glsl */`material.sheenColor = mHaut ? vec3( 0.03, 0.018, 0.014 ) * ( 1.0 - uNass ) : mStoff ? ( vec3( 0.05 ) + mCol * 0.45 ) * mSh : vec3( 0.0 ); material.sheenRoughness = 0.45; if ( mAuge ) material.specularF90 = 1.0; if ( mHaut || vS == 4 ) { float so = smoothstep( 0.12, 0.62, ccAO ); material.specularColor *= so; material.specularF90 *= so; } if ( mHaar || vS == 3 ) { material.specularColor = vec3( mix( 0.012, 0.03, uNass ) ); material.specularF90 = mix( 0.12, 0.4, uNass ); }`,
    fEnd: /* glsl */`
#if NUM_DIR_LIGHTS > 0
{ vec3 Ld = directLight.direction; float nl = dot( geometryNormal, Ld ); if ( mSss > 0.0 ) { vec3 w = vec3( 0.46, 0.2, 0.12 ) * mSss; vec3 wr = clamp( ( vec3( nl ) + w ) / ( ( 1.0 + w ) * ( 1.0 + w ) ), 0.0, 1.0 ) - vec3( max( nl, 0.0 ) ); outgoingLight += max( wr, vec3( -0.25 ) ) * directLight.color * diffuseColor.rgb * RECIPROCAL_PI * vec3( 1.0, 0.82, 0.74 ); if ( mThin > 0.05 ) outgoingLight += vec3( 0.95, 0.22, 0.1 ) * mThin * mThin * directLight.color * RECIPROCAL_PI * diffuseColor.rgb * pow( clamp( dot( -Ld, geometryViewDir ) * 0.5 + 0.5, 0.0, 1.0 ), 2.0 ) * smoothstep( 0.35, -0.6, nl ) * 1.1; }
if ( mHaar ) { vec3 T = normalize( mT[ 1 ] + normal * ( texture2D( uMa, vMu ).r - 0.5 ) * 0.35 ), Hh = normalize( Ld + geometryViewDir ); float th1 = dot( normalize( T + normal * 0.14 ), Hh ), th2 = dot( normalize( T - normal * 0.12 ), Hh ), s1 = pow( sqrt( max( 0.0, 1.0 - th1 * th1 ) ), 140.0 ), s2 = pow( sqrt( max( 0.0, 1.0 - th2 * th2 ) ), 36.0 ), wn = smoothstep( -0.25, 0.7, nl ); outgoingLight += directLight.color * wn * ( ( vec3( 0.006 ) + sqrt( diffuseColor.rgb ) * 0.03 ) * s1 + diffuseColor.rgb * 0.45 * s2 + sqrt( diffuseColor.rgb ) * 0.018 * s2 ) * ccAO; outgoingLight += diffuseColor.rgb * directLight.color * RECIPROCAL_PI * pow( clamp( dot( -Ld, geometryViewDir ), 0.0, 1.0 ), 5.0 ) * 1.4 * smoothstep( 0.4, -0.5, nl ); } }
#endif
outgoingLight += reflectedLight.directDiffuse * ( ccNetz( vWPos ) - 1.0 ); outgoingLight = ccBad( outgoingLight, diffuseColor.rgb, vWPos );`,
  });
}
// Hautbilder so tönen, dass die Gesichtsfarbe der gewünschten Farbe entspricht
const tonwert = P => { const H = L.H.haut, z0 = col(P.skin ?? 0xc98d6b), zl = z0.x * 0.3 + z0.y * 0.59 + z0.z * 0.11, ziel = new THREE.Vector3(zl * 1.08, zl, zl * 0.93).lerp(z0, 0.76 + 0.3 * Math.min(1, Math.max(0, (zl - 0.35) / 0.25))).multiplyScalar(zl > 0.1 ? 1 - 0.36 * Math.min(1, (zl - 0.1) / 0.4) : 1 + 0.5 * (1 - zl / 0.1)); return n => { const q = H[n]; return new THREE.Vector3(Math.min(2.6, ziel.x / q[0]), Math.min(2.6, ziel.y / q[1]), Math.min(2.6, ziel.z / q[2])); }; };
// Farben von Handrücken, Handfläche und Unterarm (linear)
export function hautTon(look) { const B = look.bau; if (!B) return null; const H = L.H.haut, ton = tonwert(look.pal || {}), [a, b, t] = B.haut, f = (n, k) => { const q = H[n], z = ton(n); return new THREE.Vector3(q[k] * z.x, q[k + 1] * z.y, q[k + 2] * z.z); }; return [3, 6, 9].map(k => f(a, k).lerp(f(b, k), t)); }
// Farben und Stoffe aus dem Aussehen in die Plätze schreiben
const ART = { jersey: 0, denim: 1, wolle: 2, strick: 3, leder: 4, nylon: 5, schuh: 6 };
export function farben(m, look) {
  const u = m.userData.u, B = look.bau, P = look.pal || {}; if (!B) return; const setz = (i, o) => { const a = col(o.c ?? 0x888888), b = col(o.c2 ?? 0xffffff); u.uC1.value[i].set(a.x, a.y, a.z, o.r ?? 0.8); u.uC2.value[i].set(b.x, b.y, b.z, o.m ?? 0); u.uC3.value[i].set(ART[o.art] ?? 0, o.hell ?? 0.7, o.hell2 ?? 0.7, o.n ?? -1); };
  for (const [i, o] of Object.entries(B.platz)) setz(+i, o);
  const H = L.H.haut, ton = tonwert(P); const [a, b, t] = B.haut; u.uHl.value.set(L.hautNr?.[a] ?? 0, L.hautNr?.[b] ?? 0, t); u.uHa.value.copy(ton(a)); u.uHb.value.copy(ton(b));
  const h = col(P.hair ?? 0x2a1b12), bt = col(P.beardCol ?? P.hair ?? 0x2a1b12, 0.8), ir = col(P.iris ?? 0x4a3420, 1.0); u.uHaar.value.set(h.x, h.y, h.z, B.kopfhaut); u.uBart.value.set(bt.x, bt.y, bt.z, B.stoppeln); u.uIris.value.set(ir.x, ir.y, ir.z, 0.1); const lp = B.lippen; u.uLip.value.set(lp[0], lp[1], lp[2], lp[3]); u.uHx.value.set(B.sommer || 0, B.falten ?? 0.7, 1.64, B.braue ?? 1);
}
export const nachTexturen = () => {};
