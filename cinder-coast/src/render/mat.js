// Gemeinsame Shader-Erweiterungen für alle beleuchteten Materialien:
// Schattenkaskaden, Laternenlicht aus einer Karte, Nässe, Höhennebel mit Sonnenstreuung.
import * as THREE from 'three';

export const U = {
  uVmS: { value: null }, uVmM: { value: new THREE.Matrix4() }, uVmK: { value: 0 }, // eigene Schattenkarte der Ich-Sicht (engine.js)
  uTime: { value: 0 }, uNight: { value: 0 }, uWet: { value: 0 }, uRain: { value: 0 }, uWind: { value: new THREE.Vector2(1, 0.3) }, uRw: { value: new THREE.Vector4(0, -99, 0, 0) }, // uRw: Rotorabwind (Ort am Boden, Stärke)
 
  uLampMap: { value: null }, uLampRect: { value: new THREE.Vector4(0, 0, 0, 0) }, uLampGain: { value: 1 },
  uSunDir: { value: new THREE.Vector3(0.4, 0.8, 0.2) }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uFogCol: { value: new THREE.Color(0.6, 0.7, 0.8) }, uFogSun: { value: new THREE.Color(1, 0.8, 0.6) }, uFogP: { value: new THREE.Vector3(0.00022, 0.0045, 1) },
  uNoise: { value: null }, uProbe: { value: null }, uProbeP: { value: new THREE.Vector4(0, 0, 0, 0) }, uProbeB: { value: new THREE.Vector3(0, 30, 7) }, // Spiegelkarte: Mitte + Stärke, Bodenhöhe, gedachter Wandabstand, Stufen
  uVor: { value: null }, uVorM: { value: new THREE.Matrix4() }, uVorP: { value: new THREE.Vector4() }, uVorQ: { value: new THREE.Vector4(1, 1, 0, 0) }, // letztes Bild als Spiegelquelle für nasse Böden (nass.js)
  uLaP: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, -999, 0, 1)) }, uLaC: { value: Array.from({ length: 8 }, () => new THREE.Vector3()) }, // nächste Laternen: Ort, Bündelung, Lichtstärke (Glanzbahnen auf Nässe)
  uReS: { value: null }, uReM: { value: new THREE.Matrix4() }, uReg: { value: new THREE.Vector4(0, 1, 0, 0) }, // Regenkarte (nass.js): Tiefe dem Regen entgegen, Welt→Karte, Richtung zum Himmel + Stärke
  uPx: { value: 0.0008 }, uAuge: { value: new THREE.Vector4(0, 0, 0, 1) }, uNah: { value: 0 }, uUhr: { value: 10 }, // Hauptkamera (Ort, Zoom) und Grenze zwischen Hausteilen und fernen Quadern
  uFocus: { value: new THREE.Vector3() }, uLightning: { value: 0 }, uWoD: { value: new THREE.Vector4(0, 0, 0.6, 0) }, uWoE: { value: 6 }, // Wolkenschatten: Zug x/z, Schwelle, Stärke; Kantenschärfe
  // bewegliche Lichtquellen (Mündungsfeuer, Explosionen, Blaulicht) und Scheinwerferkegel
  uPLp: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -999, 0, 1)) }, uPLc: { value: Array.from({ length: 6 }, () => new THREE.Vector3()) },
  uSLp: { value: Array.from({ length: 3 }, () => new THREE.Vector4(0, -999, 0, 1)) }, uSLd: { value: Array.from({ length: 3 }, () => new THREE.Vector4(0, -1, 0, 0.8)) }, uSLc: { value: Array.from({ length: 3 }, () => new THREE.Vector3()) },
};

// --- Schatten: Licht 0 beleuchtet, Lichter 1..n liefern nur weitere Kaskaden derselben Sonne --------------
const C = THREE.ShaderChunk;
{
  const src = C.lights_fragment_begin, a = src.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'), b = src.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
  if (a < 0 || b < 0) throw new Error('three.js: Lichtblock nicht gefunden');
  C.lights_fragment_begin = src.slice(0, a) + /* glsl */`
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	getDirectionalLightInfo( directionalLights[ 0 ], directLight );
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	ccSh = ( receiveShadow && dot( directLight.color, vec3( 1.0 ) ) > 0.0 ) ? ccShadow() : 1.0;
	#endif
	#ifdef CC_WOLKE
	ccSh *= ccWolke( vWPos );
	#endif
	directLight.color *= ccSh * ccLoc;
	RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
` + src.slice(b);
  const cas = (i, last) => `
		{ vec4 sc = vDirectionalShadowCoord[ ${i} ]; vec2 q = abs( sc.xy * 2.0 - 1.0 ); float m = max( q.x, q.y );
		if ( m < 1.0 && left > 0.0 ) { float w = left * ( 1.0 - smoothstep( ${last ? '0.8' : '0.86'}, 0.98, m ) );
			s += w * getShadow( directionalShadowMap[ ${i} ], directionalLightShadows[ ${i} ].shadowMapSize, directionalLightShadows[ ${i} ].shadowIntensity, directionalLightShadows[ ${i} ].shadowBias, directionalLightShadows[ ${i} ].shadowRadius, sc ); left -= w; } }`;
  C.shadowmap_pars_fragment += /* glsl */`
float ccSh = 1.0, ccLoc = 1.0; // Schattenkarte, eigener Schlagschatten des Materials
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	float ccShadow() {
		float s = 0.0, left = 1.0;
		${cas(0)}
		#if NUM_DIR_LIGHT_SHADOWS > 1
		${cas(1)}
		#endif
		#if NUM_DIR_LIGHT_SHADOWS > 2
		${cas(2, true)}
		#endif
		return s + max( left, 0.0 );
	}
#endif
`;
}

// Spiegelungen: Umgebung aus der lokalen Würfelkarte, sonst Himmel
{
  const a = 'return envMapColor.rgb * envMapIntensity;', k = C.envmap_physical_pars_fragment.indexOf('vec3 getIBLRadiance('), i = C.envmap_physical_pars_fragment.indexOf(a, k); if (k < 0 || i < 0) throw new Error('three.js: Umgebungsblock nicht gefunden');
  const s = C.envmap_physical_pars_fragment; C.envmap_physical_pars_fragment = s.slice(0, i) + 'return ccSpiegel( reflectVec, roughness, envMapColor.rgb * envMapIntensity );' + s.slice(i + a.length);
  C.envmap_physical_pars_fragment = C.envmap_physical_pars_fragment.replace('#ifdef USE_ENVMAP', '#ifndef CC_PROBE\nvec3 ccSpiegel( vec3 d, float r, vec3 c ) { return c; }\n#endif\n#ifdef USE_ENVMAP');
  C.envmap_physical_pars_fragment += '\n#ifdef CC_GLAS\nvec3 ccHimmel( vec3 d, float r ) {\n#ifdef ENVMAP_TYPE_CUBE_UV\nreturn textureCubeUV( envMap, envMapRotation * d, r ).rgb;\n#else\nreturn uFogCol;\n#endif\n}\n#endif'; // Himmel in Blickrichtung, für das Linsenbild der Regentropfen
}
const PROBE = /* glsl */`
#define CC_PROBE
uniform samplerCube uProbe; uniform vec4 uProbeP; uniform vec3 uProbeB; vec4 ccEnvK = vec4( 1.0, 1.0, 1.0, 0.0 );
// c: Himmelsspiegelung als Rückfall. Der Strahl trifft den Boden oder eine gedachte Häuserwand rund um die Kartenmitte
vec3 ccUmfeld( vec3 R, float r, vec3 c ) {
	c *= ccEnvK.rgb; if ( uProbeP.w < 0.01 || r > 0.78 ) return c; vec3 o = vWPos - uProbeP.xyz; float q = uProbeB.y, l = length( o.xz ); float w = smoothstep( q * 1.9, q * 1.05, l ) * smoothstep( 0.78, 0.5, r ) * smoothstep( 60.0, 25.0, abs( o.y ) ) * uProbeP.w; if ( w < 0.004 ) return c;
	float a = dot( R.xz, R.xz ) + 1e-5, b = dot( o.xz, R.xz ), k = max( q, l * 1.05 ), t = ( - b + sqrt( max( b * b - a * ( l * l - k * k ), 0.0 ) ) ) / a; t = min( t, 400.0 ); if ( R.y < -0.002 ) { float g = ( uProbeB.x - vWPos.y ) / R.y; if ( g > 0.0 ) t = min( t, g ); }
	return mix( c, textureLod( uProbe, o + R * t, uProbeB.z * r * ( 1.7 - 0.7 * r ) ).rgb, w ); }
#ifndef CC_VOR
vec3 ccSpiegel( vec3 R, float r, vec3 c ) { return ccUmfeld( R, r, c ); }
#endif
`;
// Nasser Boden: der gespiegelte Strahl wird im letzten Bild gesucht (nächste Punkte je Zelle, grob bis fein), sein Treffer entlang der Bildsenkrechten
// so weit verwischt, wie der Wasserfilm auf rauem Grund streut. Ohne Treffer bleiben Würfelkarte und Himmel.
const VOR = /* glsl */`
#define CC_VOR
uniform sampler2D uVor; uniform mat4 uVorM; uniform vec4 uVorP, uVorQ; vec3 ccVN = vec3( 0.0, 1.0, 0.0 ); float ccNaB = 0.0, ccGl = 0.0, ccBo = 0.0; // Normale und Stärke des Wasserfilms; Bodenfläche
uniform highp sampler2DShadow uReS; uniform mat4 uReM; uniform vec4 uReg;
// 1: unter freiem Himmel, 0: unter einem Dach; Mittel über einen Kreis von r Metern
float ccFrei( vec3 p, float r ) { if ( uReg.w < 0.01 ) return 1.0; vec3 c = ( uReM * vec4( p, 1.0 ) ).xyz; vec2 q = abs( c.xy * 2.0 - 1.0 ); float m = max( q.x, q.y ); if ( m > 0.98 || c.z > 1.0 ) return 1.0; float k = r * length( vec3( uReM[ 0 ].x, uReM[ 1 ].x, uReM[ 2 ].x ) ), s = 0.0; c.z -= 0.0015;
	for ( int i = 0; i < 7; i ++ ) { float a = float( i ) * 2.399963, l = sqrt( ( float( i ) + 0.3 ) / 7.0 ) * k; s += texture( uReS, vec3( c.xy + vec2( cos( a ), sin( a ) ) * l, c.z ) ); } return mix( 1.0, s / 7.0, uReg.w * smoothstep( 0.98, 0.88, m ) ); }
vec3 ccKern( vec2 p, vec2 d, float a, float b, float w ) { float l = max( b - a, 1.0 ); vec2 S = 1.0 / uVorP.xy; return textureGrad( uVor, ( p + d * ( a + b ) * 0.5 ) * S, d * l * S, vec2( - d.y, d.x ) * max( w, l * 0.066 ) * S ).rgb; }
vec4 ccBild( vec3 P, vec3 R, float al ) {
	vec4 a = uVorM * vec4( P, 1.0 ), b = uVorM * vec4( R, 0.0 ); if ( a.w < 0.3 ) return vec4( 0.0 ); vec2 S = uVorP.xy; float k0 = 1.0 / a.w; vec2 p0 = ( a.xy * k0 * 0.5 + 0.5 ) * S; if ( p0.x < 0.0 || p0.y < 0.0 || p0.x > S.x || p0.y > S.y ) return vec4( 0.0 );
	float k1 = 0.0; vec2 p1; if ( b.w > 1e-3 ) p1 = b.xy / b.w; else { vec4 e = a + b * min( ( a.w - 0.25 ) / max( - b.w, 1e-4 ), 300.0 ); k1 = 1.0 / e.w; p1 = e.xy * k1; } p1 = ( p1 * 0.5 + 0.5 ) * S;
	vec2 D = p1 - p0; float N = max( max( abs( D.x ), abs( D.y ) ), 1.0 ); vec2 d = D / N; if ( abs( d.x ) < 1e-5 ) d.x = 1e-5; if ( abs( d.y ) < 1e-5 ) d.y = 1e-5; float dk = ( k1 - k0 ) / N; vec2 g = ( step( vec2( 0.0 ), d ) * S - p0 ) / d; float M = min( N, min( g.x, g.y ) - 0.05 ), n = 1.0; int L = 1, st = 0, Z = int( uVorP.w );
	for ( int i = 0; i < 64; i ++ ) { if ( n >= M || i >= Z ) break; vec2 p = p0 + d * n; float s = float( 1 << L ); vec2 c = floor( p / s ), e = ( ( c + step( vec2( 0.0 ), d ) ) * s - p ) / d; float dn = min( e.x, e.y ) + 0.02, ks = texelFetch( uVor, ivec2( c ), L ).a;
		if ( L > 0 ) { if ( k0 + dk * ( dk < 0.0 ? n + dn : n ) > ks ) { n += dn; if ( floor( ( p0 + d * n ) / s * 0.5 ) != floor( c * 0.5 ) ) L = min( L + 1, 6 ); } else L --; }
		else { float kr = max( k0 + dk * ( n + dn * 0.5 ), 1e-6 ); if ( kr < ks * 0.998 ) { float w = 1.0 / kr, ws = 1.0 / ks; if ( w - ws < 0.45 + 0.03 * ws + abs( dk ) * w * w * 1.5 ) { st = 1; if ( abs( dk ) > 1e-9 ) n = clamp( ( ks - k0 ) / dk, n - 1.0, n + 1.5 ); break; } n += max( dn, 1.6 ); } else { n += dn; if ( floor( ( p0 + d * n ) * 0.5 ) != floor( c * 0.5 ) ) L = 1; } } }
	if ( st == 0 ) { if ( M < N - 0.5 || b.w <= 1e-3 ) return vec4( 0.0 ); n = N; st = 2; } // nichts getroffen oder verdeckt: Bildpunkt in der gespiegelten Richtung
	vec2 X = ( p0 + d * n ) / S * 2.0 - 1.0; float t = 1e4, q; if ( st == 2 ) q = 1.0 / b.w; else { t = abs( d.y ) > abs( d.x ) ? ( a.y - X.y * a.w ) / ( X.y * b.w - b.y ) : ( a.x - X.x * a.w ) / ( X.x * b.w - b.x ); t = max( t, 0.0 ); q = t * max( k0 + dk * n, 0.0 ); }
	// Fußpunkt des Treffers: tiefer kann das Spiegelbild nicht reichen, darunter läge schon wieder Boden
	vec4 h = uVorM * vec4( P + vec3( R.x, 0.0, R.z ) * t, 1.0 ); float nb = h.w > 0.1 ? clamp( dot( ( h.xy / h.w * 0.5 + 0.5 ) * S - p0, d ) / dot( d, d ), 0.0, n ) : 0.0;
	float f = uVorQ.x * q, sv = al * f, sh = al * 1.7 * abs( R.y ) * f + 0.6; vec3 c; if ( sv < 1.2 ) c = ccKern( p0, d, n - 0.5, n + 0.5, 1.0 ); else c = ccKern( p0, d, max( n - 1.2 * sv, nb ), min( n + 1.2 * sv, M ), sh ) * 0.30 + ccKern( p0, d, max( n - 3.0 * sv, nb ), min( n + 3.0 * sv, M ), sh * 1.5 ) * 0.43 + ccKern( p0, d, max( n - 8.0 * sv, nb ), min( n + 8.0 * sv, M ), sh * 2.5 ) * 0.27;
	vec2 u = ( p0 + d * n ) / S; return vec4( c, uVorP.z * smoothstep( 0.0, 0.05, min( u.x, 1.0 - u.x ) ) * smoothstep( 0.0, 0.12, 1.0 - u.y ) ); }
uniform vec4 uLaP[8]; uniform vec3 uLaC[8];
float ccGgx( vec3 n, vec3 v, vec3 l, float a ) { vec3 h = normalize( v + l ); float nl = max( dot( n, l ), 0.0 ), nv = max( dot( n, v ), 0.03 ), nh = max( dot( n, h ), 0.0 ), q = a * a, k = nh * nh * ( q - 1.0 ) + 1.0; return nl * q / ( 3.1416 * k * k ) * 0.5 / max( nl * sqrt( nv * nv * ( 1.0 - q ) + q ) + nv * sqrt( nl * nl * ( 1.0 - q ) + q ), 1e-4 ) * ( 0.02 + 0.98 * pow( 1.0 - max( dot( v, h ), 0.0 ), 5.0 ) ); }
// Glanz der Lampen auf dem Wasserfilm: flach gesehen wird daraus die lange Lichtbahn zum Betrachter
vec3 ccGlanz( vec3 p, vec3 n, float r ) { vec3 v = normalize( cameraPosition - p ), s = vec3( 0.0 ); float a = r * r;
	if ( uNight > 0.02 ) { for ( int i = 0; i < 8; i ++ ) { if ( uLaC[ i ].x <= 0.0 ) continue; vec3 d = uLaP[ i ].xyz - p; float q = dot( d, d ), l = sqrt( q ); d /= l; if ( d.y <= 0.0 ) continue; s += uLaC[ i ] * ( ( 0.86 * pow( d.y, uLaP[ i ].w ) + 0.14 * smoothstep( 0.05, 0.75, d.y ) ) / q * ccGgx( n, v, d, min( a + 0.09 / l, 1.0 ) ) ); } s *= uNight * uLampGain; }
	for ( int i = 0; i < 6; i ++ ) { vec3 d = uPLp[ i ].xyz - p; float q = dot( d, d ), R = uPLp[ i ].w; if ( q < R * R ) { float w = 1.0 - q / ( R * R ), l = sqrt( q + 1e-4 ); s += uPLc[ i ] * ( 3.14 * w * w / ( 1.0 + q * 0.35 ) * ccGgx( n, v, d / l, min( a + 0.09 / l, 1.0 ) ) ); } }
	for ( int i = 0; i < 3; i ++ ) { vec3 d = p - uSLp[ i ].xyz; float l = length( d ), R = uSLp[ i ].w; if ( l < R ) { d /= max( l, 1e-3 ); float c = dot( d, uSLd[ i ].xyz ), k = smoothstep( uSLd[ i ].w - 0.12, mix( uSLd[ i ].w, 1.0, 0.55 ), c ), w = 1.0 - l / R; if ( k > 0.0 ) s += uSLc[ i ] * ( 3.14 * k * w * w / ( 1.0 + l * l * 0.004 ) * ccGgx( n, v, - d, min( a + 0.1 / l, 1.0 ) ) ); } }
	return s; }
vec3 ccSpiegel( vec3 R, float r, vec3 c ) {
	if ( ccNaB < 0.01 ) return ccUmfeld( R, r, c ); vec3 V = normalize( vWPos - cameraPosition ), Q = reflect( V, ccVN ); Q = normalize( vec3( Q.x, max( Q.y, 0.012 ), Q.z ) );
	vec3 b = ccUmfeld( Q, r, c * uVorQ.y * ( uVorP.w < 1.0 ? mix( 0.3, 1.0, smoothstep( 0.02, 0.45, Q.y ) ) : 1.0 ) ); // ohne Suche im Bild: am Horizont stehen Häuser, nicht heller Himmel
	 if ( uVorP.z > 0.01 && r < 0.6 ) { vec4 s = ccBild( vWPos, Q, r * r ); b = mix( b, s.rgb, s.a ); } return mix( ccUmfeld( R, r, c ), b, ccNaB ); }
`;
export const GLSL_COMMON = /* glsl */`
uniform float uTime, uNight, uWet, uRain, uLampGain, uLightning; uniform vec2 uWind;
uniform sampler2D uLampMap; uniform vec4 uLampRect; uniform vec3 uSunDir, uSunCol, uFogCol, uFogSun, uFogP; uniform sampler2D uNoise;
float hash1( float n ) { return fract( sin( n * 127.1 ) * 43758.5453 ); }
float hash2( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
vec3 hash3( vec2 p ) { vec3 q = vec3( dot( p, vec2( 127.1, 311.7 ) ), dot( p, vec2( 269.5, 183.3 ) ), dot( p, vec2( 419.2, 371.9 ) ) ); return fract( sin( q ) * 43758.5453 ); }
#define CC_WOLKE
uniform vec4 uWoD; uniform float uWoE;
// Schatten der Haufenwolken: dieselbe Decke wie am Himmel, entlang der Sonne auf den Boden geworfen
float ccWolke( vec3 wp ) { if ( uWoD.w < 0.01 ) return 1.0; vec2 P = wp.xz + uSunDir.xz / max( uSunDir.y, 0.14 ) * ( 1300.0 - wp.y ) - uWoD.xy; float n = textureLod( uNoise, P / 15000.0, 3.0 ).r * 0.62 + textureLod( uNoise, P / 4300.0 + 0.37, 3.6 ).r * 0.38; return 1.0 - uWoD.w * smoothstep( 0.0, 1.0, ( n - uWoD.z ) * uWoE ); }
vec3 ccFog( vec3 col, vec3 wp ) {
	vec3 d = wp - cameraPosition; float dist = length( d ); vec3 v = d / max( dist, 1e-3 );
	float k = uFogP.y * d.y; float h = abs( k ) > 1e-3 ? ( 1.0 - exp( - k ) ) / k : 1.0 - 0.5 * k;
	float f = 1.0 - exp( - uFogP.x * dist * exp( - uFogP.y * max( cameraPosition.y, 0.0 ) ) * h * uFogP.z );
	float s = pow( max( dot( v, uSunDir ), 0.0 ), 6.0 );
	return mix( col, mix( uFogCol, uFogSun, s ) , clamp( f, 0.0, 1.0 ) );
}
vec3 ccLamp( vec3 wp, vec3 wn ) {
	if ( uNight < 0.004 ) return vec3( 0.0 );
	vec2 uv = ( wp.xz - uLampRect.xy ) * uLampRect.zw;
	if ( uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0 ) return vec3( 0.0 );
	vec4 t = textureLod( uLampMap, uv + wn.xz * uLampRect.zw * 2.8, 0.0 ); float h = wp.y - t.a;
	// entfernte Laternen strahlen flach ein und treffen vor allem senkrechte Flächen
	vec3 w = textureLod( uLampMap, uv + wn.xz * uLampRect.zw * 11.0, 3.4 ).rgb * ( 0.10 + 0.9 * ( 1.0 - abs( wn.y ) ) ) * smoothstep( 9.0, 2.5, h );
	return ( t.rgb * ( smoothstep( 13.0, 2.0, h ) + 0.09 * smoothstep( 44.0, 5.0, h ) ) * ( 0.55 + 0.45 * wn.y ) + w ) * ( step( -4.0, h ) * uNight * uLampGain );
}
`;

export const DYN = /* glsl */`
uniform vec4 uPLp[6]; uniform vec3 uPLc[6]; uniform vec4 uSLp[3], uSLd[3]; uniform vec3 uSLc[3];
vec3 ccDyn( vec3 wp, vec3 wn ) {
	vec3 s = vec3( 0.0 );
	for ( int i = 0; i < 6; i ++ ) { vec3 d = uPLp[ i ].xyz - wp; float q = dot( d, d ), R = uPLp[ i ].w; if ( q < R * R ) { float a = 1.0 - q / ( R * R ); s += uPLc[ i ] * a * a / ( 1.0 + q * 0.35 ) * max( dot( wn, d ) / sqrt( q + 1e-4 ) * 0.75 + 0.25, 0.0 ); } }
	for ( int i = 0; i < 3; i ++ ) { vec3 d = wp - uSLp[ i ].xyz; float l = length( d ), R = uSLp[ i ].w; if ( l < R ) { vec3 v = d / max( l, 1e-3 ); float c = dot( v, uSLd[ i ].xyz ), k = smoothstep( uSLd[ i ].w, mix( uSLd[ i ].w, 1.0, 0.55 ), c ); if ( k > 0.0 ) { float a = 1.0 - l / R; s += uSLc[ i ] * k * a * a / ( 1.0 + l * l * 0.004 ) * max( - dot( wn, v ) * 0.8 + 0.2, 0.0 ); } } }
	return s;
}`;
let uid = 0;
// Hängt gemeinsame und eigene Shader-Bausteine an ein Material. h: {uniforms, vPars, vNormal, vMain, vWorld, vPos (nach gl_Position), fPars, fColor, fRough, fNormal, fEmis, fMat, fEnd, wet, defines}
// Schatten von Waffe, Händen und Ärmeln aufeinander: 9 weiche Abgriffe der eigenen Karte
const VM_SCHATTEN = /* glsl */`
uniform highp sampler2DShadow uVmS; uniform mat4 uVmM; uniform float uVmK;
float ccVmSchatten( vec3 p, vec3 n ) {
	if ( uVmK < 0.5 ) return 1.0; vec3 q = ( uVmM * vec4( p + n * 0.0022, 1.0 ) ).xyz; if ( max( abs( q.x - 0.5 ), abs( q.y - 0.5 ) ) > 0.492 || q.z > 0.999 ) return 1.0;
	float a = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) * 6.2831853, s = texture( uVmS, vec3( q.xy, q.z - 0.0004 ) );
	for ( int i = 0; i < 8; i ++ ) { float r = sqrt( ( float( i ) + 0.6 ) / 8.0 ) * 0.0021, w = a + float( i ) * 2.399963; s += texture( uVmS, vec3( q.xy + vec2( cos( w ), sin( w ) ) * r, q.z - 0.0006 - r * 0.25 ) ); }
	return s / 9.0;
}`;
export function patch(mat, h = {}) {
  const key = h.key || 'cc' + uid++;
  if (h.defines) mat.defines = { ...(mat.defines || {}), ...h.defines };
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, h.uniforms || {});
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWPos;\nuniform float uTime; uniform vec2 uWind;${h.vm ? ' uniform vec3 uSunDir;' : ''}\n${h.vPars || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${h.vNormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${h.vMain || ''}`)
      .replace('#include <project_vertex>', /* glsl */`
vec4 ccW = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
ccW = batchingMatrix * ccW;
#endif
#ifdef USE_INSTANCING
ccW = instanceMatrix * ccW;
#endif
ccW = modelMatrix * ccW;
${h.vWorld || ''}
vWPos = ccW.xyz; vec4 mvPosition = viewMatrix * ccW; gl_Position = projectionMatrix * mvPosition;
${h.vPos || ''}`)
      .replace('#include <worldpos_vertex>', (h.vm ? '#define CC_VM\n' : '') + '#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0\nvec4 worldPosition = ccW;\n' + (h.vShadow || '') + '\n#ifdef CC_VM\nworldPosition.xyz += uSunDir * 1.15;\n#endif\n#endif');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWPos;\n${GLSL_COMMON}\n${h.wet === 'boden' ? PROBE.replace('#define CC_PROBE', '#define CC_PROBE\n#define CC_VOR') + DYN + VOR.replace('#define CC_VOR\n', '') : PROBE + '\n' + DYN}\n${h.vm ? VM_SCHATTEN : ''}\n${h.fPars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat ccAO = 1.0; float ccWetK = 1.0;\n${h.fColor || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${h.fRough || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${h.fNormal || ''}\nvec3 ccN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );${h.vm ? '\n#if NUM_DIR_LIGHTS > 0\nccLoc *= ccVmSchatten( vWPos, normalize( ( vec4( normalize( vNormal ), 0.0 ) * viewMatrix ).xyz ) );\n#endif' : ''}${h.wet ? WET : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nvec3 ccL = ccLamp( vWPos, ccN ) + ccDyn( vWPos, ccN ); totalEmissiveRadiance += diffuseColor.rgb * ccL * ( ( 1.0 - 0.7 * metalnessFactor ) * ${h.lampe || '1.0'} );\n${h.wet === 'boden' ? 'if ( ccNaB > 0.01 ) totalEmissiveRadiance += ccGlanz( vWPos, normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz ), roughnessFactor ) * ccGl;\n' : ''}${h.fEmis || ''}`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n${h.fMat || ''}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\nccAO = clamp( ccAO, 0.0, 1.5 ); reflectedLight.indirectDiffuse *= ccAO; reflectedLight.indirectSpecular *= ccAO;\n#ifdef USE_CLEARCOAT\nclearcoatSpecularIndirect *= ccAO;\n#endif`)
      .replace('#include <opaque_fragment>', `${h.fEnd || ''}\noutgoingLight = max( outgoingLight, vec3( 0.0 ) ); if ( ! ( outgoingLight.x + outgoingLight.y + outgoingLight.z < 1e6 ) ) outgoingLight = max( totalEmissiveRadiance, vec3( 0.0 ) );\n#include <opaque_fragment>`)
      .replace('#include <fog_fragment>', (h.noFog ? '' : 'gl_FragColor.rgb = ccFog( gl_FragColor.rgb, vWPos );') + (h.wet === 'boden' ? '\nif ( ccBo > 0.5 ) gl_FragColor.a = 0.5;' : ''));
  };
  mat.customProgramCacheKey = () => key + (h.wet === 'boden' ? 'b' : h.wet ? 'w' : '') + (h.vm ? 'v' : '');
  return mat;
}
// Nässe: nach oben zeigende Flächen werden dunkler und glatter. Ein Wasserfilm füllt die Poren, in Mulden stehen Pfützen, Tropfen werfen Ringe
const WET = /* glsl */`
if ( uWet > 0.001 ) {
	float up = smoothstep( 0.35, 0.9, ccN.y ) * min( ccWetK, 1.0 );
	#ifdef CC_VOR
	vec3 ng = normalize( ( vec4( normalize( vNormal ), 0.0 ) * viewMatrix ).xyz ); if ( ng.y < 0.0 ) ng = - ng; ccBo = step( 0.8, ng.y ); vec2 wp = vWPos.xz; float pf = max( length( dFdx( wp ) ), length( dFdy( wp ) ) );
	vec4 w1 = texture2D( uNoise, wp * 0.021 ), w2 = texture2D( uNoise, wp * 0.11 ), w3 = texture2D( uNoise, wp * 0.47 + 0.21 );
	float fr = ccFrei( vWPos, 0.30 ), fk = smoothstep( 0.30, 0.72, fr + ( w3.b * 0.6 + w2.b * 0.4 - 0.5 ) * 0.9 * ( 1.0 - abs( fr * 2.0 - 1.0 ) ) ); diffuseColor.rgb *= 1.0 - 0.20 * uWet * smoothstep( 0.0, 0.5, fr ) * ( 1.0 - fk ); up *= fk; // Rand der trockenen Stelle: erst feucht, dann nass
	float pn = w1.r * 0.60 + w2.g * 0.40 + ( ccWetK - 1.0 ) * 0.35, eben = smoothstep( 0.9945, 0.9990, ng.y ); // auf Gefälle läuft das Wasser ab
	float pud = smoothstep( 0.655 - 0.20 * uWet, 0.765 - 0.20 * uWet, pn + ( w3.b - 0.5 ) * 0.035 ) * up * uWet * eben, film = up * uWet; pud *= pud * ( 3.0 - 2.0 * pud );
	diffuseColor.rgb *= mix( vec3( 1.0 ), mix( vec3( 0.62, 0.60, 0.585 ), vec3( 0.50, 0.485, 0.47 ), pud ), film );
	float rw = mix( 0.13 + 0.26 * roughnessFactor, 0.045, pud ); roughnessFactor = mix( roughnessFactor, rw, uWet * mix( 0.25, 1.0, up ) );
	vec2 wi = ( vec2( w2.b, w2.r ) - 0.5 ) * 0.030 + ( vec2( w3.g, w3.a ) - 0.5 ) * 0.022 * smoothstep( 0.4, 0.05, pf ); wi *= 1.0 - 0.75 * pud; // unebener Belag lässt Spiegelbilder wandern
	#ifdef CC_RIPPLES
	if ( uRain > 0.01 && pf < 0.02 && fk > 0.1 ) { float nah = smoothstep( 0.02, 0.004, pf ) * film; vec2 rs = vec2( 0.0 );
		for ( int i = 0; i < 3; i ++ ) { float z = i == 0 ? 4.6 : i == 1 ? 3.1 : 6.7; vec2 rp = wp * z + float( i ) * 17.3, ri = floor( rp ); float h0 = hash2( ri + float( i ) * 3.1 ), rt = uTime * ( 1.5 + 0.5 * h0 ) + h0 * 7.0, rk = floor( rt ); rt = fract( rt ); vec2 hh = hash3( ri + rk * 1.37 ).xy; if ( hash2( ri + rk * 2.17 + 0.5 ) > 0.25 + uRain * 0.9 ) continue; vec2 ro = fract( rp ) - 0.5 - ( hh - 0.5 ) * 0.45; float rd = length( ro ), rr = 0.03 + rt * 0.27, rq = ( rd - rr ) / 0.042; rs += ro / max( rd, 1e-3 ) * ( rq * exp( - rq * rq ) ) * ( 1.0 - rt ) * ( 1.0 - rt ) * smoothstep( 0.0, 0.08, rt ); }
		wi += rs * 0.26 * nah * mix( 0.12, 1.0, pud ); }
	roughnessFactor = max( roughnessFactor, uRain * 0.24 * pud * smoothstep( 0.003, 0.02, pf ) ); // ferne Ringe verschmelzen zu einem unruhigen Spiegel
	#endif
	ccVN = normalize( ng + vec3( wi.x, 0.0, wi.y ) ); ccNaB = film; ccGl = film * mix( 0.42, 1.0, pud ); vec3 nf = normalize( mix( ccN, ccVN, film * mix( 0.62, 1.0, pud ) ) ); normal = normalize( ( viewMatrix * vec4( nf, 0.0 ) ).xyz );
	#else
	float pn = texture2D( uNoise, vWPos.xz * 0.021 ).r * 0.65 + texture2D( uNoise, vWPos.xz * 0.11 ).g * 0.35, pud = smoothstep( 0.62 - 0.2 * uWet, 0.74 - 0.2 * uWet, pn ) * up * uWet;
	diffuseColor.rgb *= 1.0 - 0.42 * uWet * mix( 0.35, 1.0, up );
	roughnessFactor = mix( roughnessFactor, mix( 0.36, 0.06, pud ), uWet * mix( 0.3, 1.0, up ) );
	normal = normalize( mix( normal, ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz, pud * 0.85 ) );
	#endif
}`;

export const std = (o = {}, h = {}) => patch(new THREE.MeshStandardMaterial(o), h);
