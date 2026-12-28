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
}
const PROBE = /* glsl */`
#define CC_PROBE
uniform samplerCube uProbe; uniform vec4 uProbeP; uniform vec3 uProbeB; vec4 ccEnvK = vec4( 1.0, 1.0, 1.0, 0.0 );
// c: Himmelsspiegelung als Rückfall. Der Strahl trifft den Boden oder eine gedachte Häuserwand rund um die Kartenmitte
vec3 ccSpiegel( vec3 R, float r, vec3 c ) {
	c *= ccEnvK.rgb; if ( uProbeP.w < 0.01 || r > 0.78 ) return c; vec3 o = vWPos - uProbeP.xyz; float q = uProbeB.y, l = length( o.xz ); float w = smoothstep( q * 1.9, q * 1.05, l ) * smoothstep( 0.78, 0.5, r ) * smoothstep( 60.0, 25.0, abs( o.y ) ) * uProbeP.w; if ( w < 0.004 ) return c;
	float a = dot( R.xz, R.xz ) + 1e-5, b = dot( o.xz, R.xz ), k = max( q, l * 1.05 ), t = ( - b + sqrt( max( b * b - a * ( l * l - k * k ), 0.0 ) ) ) / a; t = min( t, 400.0 ); if ( R.y < -0.002 ) { float g = ( uProbeB.x - vWPos.y ) / R.y; if ( g > 0.0 ) t = min( t, g ); }
	return mix( c, textureLod( uProbe, o + R * t, uProbeB.z * r * ( 1.7 - 0.7 * r ) ).rgb, w ); }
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
      .replace('#include <common>', `#include <common>\nvarying vec3 vWPos;\n${GLSL_COMMON}\n${PROBE}\n${DYN}\n${h.vm ? VM_SCHATTEN : ''}\n${h.fPars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat ccAO = 1.0; float ccWetK = 1.0;\n${h.fColor || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${h.fRough || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${h.fNormal || ''}\nvec3 ccN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );${h.vm ? '\n#if NUM_DIR_LIGHTS > 0\nccLoc *= ccVmSchatten( vWPos, normalize( ( vec4( normalize( vNormal ), 0.0 ) * viewMatrix ).xyz ) );\n#endif' : ''}${h.wet ? WET : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nvec3 ccL = ccLamp( vWPos, ccN ) + ccDyn( vWPos, ccN ); totalEmissiveRadiance += diffuseColor.rgb * ccL * ( ( 1.0 - 0.7 * metalnessFactor ) * ${h.lampe || '1.0'} );\n${h.fEmis || ''}`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n${h.fMat || ''}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\nccAO = clamp( ccAO, 0.0, 1.5 ); reflectedLight.indirectDiffuse *= ccAO; reflectedLight.indirectSpecular *= ccAO;\n#ifdef USE_CLEARCOAT\nclearcoatSpecularIndirect *= ccAO;\n#endif`)
      .replace('#include <opaque_fragment>', `${h.fEnd || ''}\noutgoingLight = max( outgoingLight, vec3( 0.0 ) ); if ( ! ( outgoingLight.x + outgoingLight.y + outgoingLight.z < 1e6 ) ) outgoingLight = max( totalEmissiveRadiance, vec3( 0.0 ) );\n#include <opaque_fragment>`)
      .replace('#include <fog_fragment>', h.noFog ? '' : 'gl_FragColor.rgb = ccFog( gl_FragColor.rgb, vWPos );');
  };
  mat.customProgramCacheKey = () => key + (h.wet ? 'w' : '') + (h.vm ? 'v' : '');
  return mat;
}
// Nässe: nach oben zeigende Flächen werden dunkler und glatter, mit Pfützen aus Rauschen
const WET = /* glsl */`
if ( uWet > 0.001 ) {
	float up = smoothstep( 0.35, 0.9, ccN.y ) * ccWetK;
	float pn = texture2D( uNoise, vWPos.xz * 0.021 ).r * 0.65 + texture2D( uNoise, vWPos.xz * 0.11 ).g * 0.35;
	float pud = smoothstep( 0.62 - 0.2 * uWet, 0.74 - 0.2 * uWet, pn ) * up * uWet;
	diffuseColor.rgb *= 1.0 - 0.42 * uWet * mix( 0.35, 1.0, up );
	roughnessFactor = mix( roughnessFactor, mix( 0.36, 0.06, pud ), uWet * mix( 0.3, 1.0, up ) );
	#ifdef CC_RIPPLES
	if ( uRain > 0.01 && pud > 0.05 ) {
		vec2 rp = vWPos.xz * 3.0, ri = floor( rp ), rf = fract( rp ) - 0.5; float rh = hash2( ri ); float rt = fract( uTime * 1.3 + rh );
		vec2 ro = rf - ( vec2( hash2( ri + 7.1 ), hash2( ri + 3.7 ) ) - 0.5 ) * 0.5; float rd = length( ro );
		float rw = sin( ( rd - rt * 0.45 ) * 45.0 ) * smoothstep( 0.1, 0.0, abs( rd - rt * 0.45 ) ) * ( 1.0 - rt );
		normal = normalize( normal + ( viewMatrix * vec4( ro.x, 0.0, ro.y, 0.0 ) ).xyz * rw * 2.2 * uRain * pud );
	}
	#endif
	normal = normalize( mix( normal, ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz, pud * 0.85 ) );
}`;

export const std = (o = {}, h = {}) => patch(new THREE.MeshStandardMaterial(o), h);
