// Oberflächen: Foto- und selbst berechnete Materialien (Farbe, Normale, Rauheit, Verdeckung) als Texturfelder
import * as THREE from 'three';
import { bildQuelle } from '../game/leute.js';
// Name -> Kachelgröße in Metern; die Reihenfolge bestimmt die Lage im Texturfeld
export const FLN = { asphalt: 2, platten: 3.2, mosaik: 1.28, basalt: 1.6, beton: 3, kies: 1.5, sand: 2.4, bitumen: 2, putz: 2.4, putzalt: 3.2, ziegel: 1.95, naturstein: 3.2, dachziegel: 1.92, blech: 2, stoff: 0.6, fliesen: 1.12, granit: 1.2, rasen: 1.2, wiese: 1.8, waldboden: 2.4, hang: 12, fels: 3, moosfels: 4, rinde: 1.2, dielen: 2, holz: 1.6, altasphalt: 4, palmrinde: 1.2, dattelrinde: 1.6, hecke: 1 };
const NAMEN = Object.keys(FLN), weiss = (c, srgb) => { const t = new THREE.DataArrayTexture(new Uint8Array(NAMEN.length * 4).map((_, i) => c[i % 4]), 1, 1, NAMEN.length); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
export const uFl = { tFa: { value: null }, tFn: { value: null } };
export async function ladeFlaechen(eng, q, onP) {
  const gl = eng.r.getContext(), S = { niedrig: 256, mittel: 512, hoch: 1024, ultra: 1024 }[q] || 1024, anis = gl.getExtension('EXT_texture_filter_anisotropic'), n = NAMEN.length; let k = 0;
  const feld = srgb => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(S) + 1, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, S, S, n); const p = (a, b) => gl.texParameteri(gl.TEXTURE_2D_ARRAY, a, b); p(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); p(gl.TEXTURE_MAG_FILTER, gl.LINEAR); p(gl.TEXTURE_WRAP_S, gl.REPEAT); p(gl.TEXTURE_WRAP_T, gl.REPEAT); if (anis) gl.texParameterf(gl.TEXTURE_2D_ARRAY, anis.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(S > 512 ? 8 : 4, gl.getParameter(anis.MAX_TEXTURE_MAX_ANISOTROPY_EXT))); const x = new THREE.ExternalTexture(t); x.isDataArrayTexture = true; x.wrapS = x.wrapT = THREE.RepeatWrapping; return { t, x }; };
  const A = feld(true), N = feld(false), los = []; const lade = async (f, i, name, exakt) => { const o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: 'flipY' }; if (S !== 1024) Object.assign(o, { resizeWidth: S, resizeHeight: S, resizeQuality: exakt ? 'pixelated' : 'high' }); const b = await createImageBitmap(await bildQuelle(name), o); eng.r.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, f.t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, S, S, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); eng.r.resetState(); onP?.(++k / (2 * n)); };
  NAMEN.forEach((m, i) => { los.push(() => lade(A, i, 'o_' + m + '_a', m === 'mosaik'), () => lade(N, i, 'o_' + m + '_n')); }); const arbeit = async () => { while (los.length) await los.shift()(); }; await Promise.all([arbeit(), arbeit(), arbeit(), arbeit()]);
  for (const f of [A, N]) { gl.bindTexture(gl.TEXTURE_2D_ARRAY, f.t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); } gl.bindTexture(gl.TEXTURE_2D_ARRAY, null); eng.r.resetState(); uFl.tFa.value = A.x; uFl.tFn.value = N.x;
}
export const flNotfall = () => { uFl.tFa.value ||= weiss([150, 148, 144, 255], true); uFl.tFn.value ||= weiss([128, 128, 220, 255]); };
// GLSL: Lagen als Konstanten (F_ASPHALT …), Kachelgrößen (M_ASPHALT …), Abtastung mit vorab gebildeten Ableitungen
export const FL_GLSL = NAMEN.map((n, i) => `#define F_${n.toUpperCase()} ${i}.0\n#define M_${n.toUpperCase()} ${FLN[n].toFixed(3)}`).join('\n') + /* glsl */`
uniform sampler2DArray tFa, tFn;
struct Fl { vec3 c; float a; vec2 n; float r; float o; };
Fl flX( float l, vec2 uv, vec2 dx, vec2 dy ) { vec4 a = textureGrad( tFa, vec3( uv, l ), dx, dy ), b = textureGrad( tFn, vec3( uv, l ), dx, dy ); Fl f; f.c = a.rgb; f.a = a.a; f.n = b.xy * 2.0 - 1.0; f.r = b.z; f.o = b.w; return f; }
Fl flMix( Fl a, Fl b, float k ) { a.c = mix( a.c, b.c, k ); a.a = mix( a.a, b.a, k ); a.n = mix( a.n, b.n, k ); a.r = mix( a.r, b.r, k ); a.o = mix( a.o, b.o, k ); return a; }
// zwei verschieden gedrehte Abtastungen, weich überblendet: keine sichtbare Wiederholung (k = 0..1 aus grobem Rauschen)
Fl flR( float l, vec2 uv, vec2 dx, vec2 dy, float k ) {
	if ( k < 0.004 ) return flX( l, uv, dx, dy ); mat2 R = mat2( 0.7986, 0.6018, - 0.6018, 0.7986 ) * 0.87; Fl b = flX( l, R * uv + vec2( 0.37, 0.71 ), R * dx, R * dy ); b.n = transpose( R ) * b.n / 0.87; if ( k > 0.996 ) return b; return flMix( flX( l, uv, dx, dy ), b, k ); }
// Normale aus der Oberfläche auf die Weltnormale N legen; uv-Achsen kommen aus den Bildschirmableitungen
vec3 flW( vec3 N, vec2 t, vec2 ux, vec2 uy, vec3 px, vec3 py ) { vec3 a = cross( py, N ), b = cross( N, px ), T = a * ux.x + b * uy.x, B = a * ux.y + b * uy.y; float m = inversesqrt( max( max( dot( T, T ), dot( B, B ) ), 1e-24 ) ); return normalize( ( T * t.x + B * t.y ) * m + N * sqrt( max( 1.0 - dot( t, t ), 0.05 ) ) ); }
`;
