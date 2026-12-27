// Räume hinter den Scheiben: mit Blender gerechnete Zimmer und Läden als Bildlagen mit Tiefe (tools/raeume)
import * as THREE from 'three';
import { bildQuelle } from '../game/leute.js';
const LAGEN = 30; // 0-23 Hauptbilder, 24-29 hintere Lagen ohne freie Möbel (vier je Lage)
export const uRa = { tRa: { value: null }, uRaFein: { value: 1 } };
// Ladenart je Schild (Reihenfolge wie SHOPS in world/signs.js); Zahl = Lage des Ladenbildes
const [MODE, CAFE, BAECK, BAR, IMB, BUCH, TECH, MARKT, APO, FRIS, WERK, BLUM, HALLE, SPIEL, SPORT, ANTIK] = Array.from({ length: 16 }, (_, i) => i);
export const LADEN = [CAFE, BAECK, IMB, BAR, BUCH, FRIS, BAR, FRIS, MODE, APO, WERK, BAR, TECH, HALLE, HALLE, MARKT, CAFE, BAR, MARKT, IMB, TECH, WERK, MODE, BAR, WERK, WERK, BLUM, BUCH, BAECK, WERK, CAFE, SPORT, ANTIK, BAR, SPIEL, TECH, APO, MODE, BUCH, BAR, ANTIK, BLUM, WERK, ANTIK, MODE, MARKT, WERK, CAFE, ANTIK, SPIEL, HALLE, SPORT, IMB, FRIS, HALLE, HALLE, HALLE, SPIEL, ANTIK, TECH, IMB, TECH, HALLE, SPIEL];
export async function ladeRaeume(eng, q, onP) {
  const fein = q === 'hoch' || q === 'ultra'; uRa.uRaFein.value = fein ? 1 : 0; const gl = eng.r.getContext(), W = fein ? 1024 : 512, H = W / 2, anis = gl.getExtension('EXT_texture_filter_anisotropic'), t = gl.createTexture(), A = gl.TEXTURE_2D_ARRAY; let k = 0;
  gl.bindTexture(A, t); gl.texStorage3D(A, Math.log2(W) + 1, gl.RGBA8, W, H, LAGEN * 2); const p = (a, b) => gl.texParameteri(A, a, b); p(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); p(gl.TEXTURE_MAG_FILTER, gl.LINEAR); p(gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); p(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); if (anis) gl.texParameterf(A, anis.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(anis.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  const x = new THREE.ExternalTexture(t); x.isDataArrayTexture = true; const los = [], lade = async (i, name) => { const o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: 'flipY' }; if (W !== 1024) Object.assign(o, { resizeWidth: W, resizeHeight: H, resizeQuality: 'high' }); const b = await createImageBitmap(await bildQuelle(name), o); eng.r.state.activeTexture(gl.TEXTURE0); gl.bindTexture(A, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texSubImage3D(A, 0, 0, 0, i, W, H, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); eng.r.resetState(); onP?.(++k / (2 * LAGEN)); };
  for (let i = 0; i < LAGEN; i++) { const n = 'r_' + String(i).padStart(2, '0'); los.push(() => lade(i, n + '_t'), () => lade(LAGEN + i, n + '_l')); }
  const arbeit = async () => { while (los.length) await los.shift()(); }; await Promise.all([arbeit(), arbeit(), arbeit(), arbeit()]); gl.bindTexture(A, t); gl.generateMipmap(A); gl.bindTexture(A, null); eng.r.resetState(); uRa.tRa.value = x;
}
export const raNotfall = () => { if (uRa.tRa.value) return; const t = new THREE.DataArrayTexture(new Uint8Array(LAGEN * 8).map((_, i) => [90, 86, 80, 255][i % 4]), 1, 1, LAGEN * 2); uRa.uRaFein.value = 0; t.needsUpdate = true; uRa.tRa.value = t; };
// a: Punkt auf der Scheibe (-0,5…0,5), d: Weg je Raumtiefe in Raummaßen. Im Bild läuft der Strahl geradlinig in der Bildtiefe t = z / (1 + z).
// Vor den Möbeln springt er in freien Kegeln; geht er hinter einem freien Möbel vorbei, zählt dessen Dicke, dahinter die Lage ohne freie Möbel.
export const RA_GLSL = /* glsl */`
uniform highp sampler2DArray tRa; uniform float uRaFein;
struct Raum { vec3 t; vec3 l; vec3 q; };
vec3 raHell( vec3 e ) { e *= e; return e / ( 1.004 - e ); }
Raum raum( vec2 a, vec2 d, float lage, vec2 teil, float sp, vec2 gx, vec2 gy, float nah ) {
	Raum R; vec2 s = vec2( d.x < 0.0 ? - 1.0 : 1.0, d.y < 0.0 ? - 1.0 : 1.0 ), e = ( s * 0.5 - a ) / ( s * max( abs( d ), vec2( 1e-4 ) ) ); float z = clamp( min( e.x, e.y ), 0.0, 1.0 ), te = z / ( 1.0 + z ), t = te, du = 1.0; vec2 m = d - a; int li = int( lage + 0.5 ), hl = 24 + li / 4; vec2 ho = vec2( float( li & 1 ) * 0.5, 0.5 - float( ( li >> 1 ) & 1 ) * 0.5 ), pe = a + m * te; bool vorn = true;
	#define RAUV( P ) vec2( teil.x + clamp( ( P ).x * sp + 0.5, 0.003, 0.997 ) * teil.y, clamp( ( P ).y + 0.5, 0.004, 0.996 ) )
	#define RAWAND( P ) min( 0.5, 1.0 - 2.0 * max( abs( ( P ).x ), abs( ( P ).y ) ) )
	gx *= vec2( teil.y * sp, 1.0 ); gy *= vec2( teil.y * sp, 1.0 );
	if ( nah > 0.0 ) {
		vec2 gr = vec2( textureSize( tRa, 0 ).xy ); float L = length( m ) + 1e-4, tt = 0.0, kl = min( 0.6 / ( gr.x * L ), 0.002 ), wl = min( 0.009 / L, 0.03 ); int art = 1;
		for ( int i = 0; i < 48; i ++ ) {
			vec2 p = a + m * tt, uv = RAUV( p ); ivec2 iu = ivec2( uv * gr ); float A = floor( texelFetch( tRa, ivec3( iu, li ), 0 ).a * 255.0 - 76.5 ), f, c;
			if ( uRaFein > 0.5 ) { int b = int( texelFetch( tRa, ivec3( iu, li + ${LAGEN} ), 0 ).a * 255.0 - 127.5 ); f = ( A * 8.0 + float( b & 7 ) ) * ( 0.5 / 1423.0 ); c = 0.003 * exp2( float( b >> 3 ) * 0.62535 ); } else { f = A * ( 0.5 / 177.0 ); c = 0.05; }
			float h = f - tt; bool ende = tt >= te - 1e-4;
			if ( h > 0.0014 && ! ende ) { tt = min( tt + max( h * c / ( L + c ), kl ), te ); continue; }
			ivec2 ih = ivec2( ( ho + uv * 0.5 ) * gr ); float dk = ( texelFetch( tRa, ivec3( ih, hl + ${LAGEN} ), 0 ).a * 255.0 - 128.0 ) * ( 0.12 / 127.0 );
			if ( h <= 0.0014 && - h <= max( dk, 0.003 ) + 0.0014 ) { t = tt; pe = p; art = 0; du = - h > 0.007 ? 0.72 : 1.0; break; }
			float g = ( texelFetch( tRa, ivec3( ih, hl ), 0 ).a * 255.0 - 77.0 ) * ( 0.5 / 177.0 ); bool wand = RAWAND( p ) - g < 0.055;
			if ( ende ) { art = abs( f - te ) < 0.012 ? 0 : wand ? 1 : 2; break; }
			if ( wand && tt >= g - 0.005 ) { t = tt; pe = p; break; }
			tt = min( tt + wl, te );
		}
		if ( art == 2 ) for ( int j = 1; j < 14; j ++ ) { vec2 p = a + m * max( te - float( j ) * wl * 2.0, 0.0 ); if ( RAWAND( p ) - ( texelFetch( tRa, ivec3( ( ho + RAUV( p ) * 0.5 ) * gr, hl ), 0 ).a * 255.0 - 77.0 ) * ( 0.5 / 177.0 ) < 0.055 ) { pe = p; break; } } // hinter großem Möbel: Wandfarbe von daneben
		vorn = art == 0;
	}
	vec3 uv = vec3( RAUV( pe ), float( li ) ); vec2 hx = gx * ( 1.0 - t ), hy = gy * ( 1.0 - t ); if ( ! vorn ) { uv = vec3( ho + uv.xy * 0.5, float( hl ) ); hx *= 0.5; hy *= 0.5; }
	R.t = raHell( textureGrad( tRa, uv, hx, hy ).rgb ) * du; R.l = raHell( textureGrad( tRa, uv + vec3( 0.0, 0.0, ${LAGEN}.0 ), hx, hy ).rgb ) * du;
	if ( nah > 0.0 && nah < 1.0 ) { uv = vec3( RAUV( a + m * te ), float( li ) ); hx = gx * ( 1.0 - te ); hy = gy * ( 1.0 - te ); R.t = mix( raHell( textureGrad( tRa, uv, hx, hy ).rgb ), R.t, nah ); R.l = mix( raHell( textureGrad( tRa, uv + vec3( 0.0, 0.0, ${LAGEN}.0 ), hx, hy ).rgb ), R.l, nah ); }
	z = t / ( 1.0 - t ); R.q = vec3( a + d * z, z ); return R; }
`;
