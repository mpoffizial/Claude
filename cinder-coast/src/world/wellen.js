// Wellen aus einem Windspektrum, je Bild per schneller Fourier-Transformation auf der Grafikkarte zusammengesetzt.
// Zwei Kacheln teilen sich eine Textur: 23 m Windsee (Wellen von 0,9 bis 11 m) in RG, 3,1 m Kräuselung (4 bis 90 cm) in BA, jeweils Neigung in x und z.
import * as THREE from 'three';
import { rng } from '../core/math.js';

const N = 256, TAU = Math.PI * 2, T0 = 400;
export const LA = 23, LB = 3.1, WIND = [0.25, -0.968]; // Kachelgrößen in Metern, Laufrichtung der Wellen
const STUFEN = 10;
// Startwerte h0(k) und Tabelle: Wie viel Neigung geht verloren, wenn 2^l Texel gemittelt werden?
function spektrum(L, lmin, lmax, saat, breit) {
  const r = rng(saat), D = new Float32Array(N * N * 4), h = new Float64Array(N * N * 2), g = () => { const u = Math.max(1e-9, r()), v = r() * TAU, q = Math.sqrt(-2 * Math.log(u)); return [q * Math.cos(v), q * Math.sin(v)]; }; let sum = 0; const M = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const [a, b] = g(), nx = i < N / 2 ? i : i - N, nz = j < N / 2 ? j : j - N, kx = nx * TAU / L, kz = nz * TAU / L, k = Math.hypot(kx, kz), l = TAU / k; if (!k || l < lmin || l > lmax) continue; const c = (kx * WIND[0] + kz * WIND[1]) / k, d = Math.pow((1 + c) / 2, breit) * 0.94 + 0.06, ra = Math.min(1, (lmax / l - 1) * 3 + 0.25) * Math.min(1, (l / lmin - 1) * 2 + 0.2), w = Math.sqrt(d * ra) / (k * k), o = (j * N + i) * 2; h[o] = a * w; h[o + 1] = b * w; const s = 2 * k * k * (h[o] ** 2 + h[o + 1] ** 2); sum += s; M.push([k, s]); }
  // 0,0036 Neigungsstreuung je Oktave (rund 7 m/s Wind)
  const ziel = 0.0036 * Math.log2(lmax / lmin), f = Math.sqrt(ziel / sum), dx = L / N, V = new Float32Array(STUFEN); for (let l = 0; l < STUFEN; l++) { let v = 0; for (const [k, s] of M) { const x = k * dx * 2 ** l / 2, q = x > 3.14159 ? 0 : Math.sin(x) / x; v += s * f * f * (1 - q * q); } V[l] = v / 2; } V[0] = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = j * N + i, m = ((N - j) % N) * N + (N - i) % N; D[o * 4] = h[o * 2] * f; D[o * 4 + 1] = h[o * 2 + 1] * f; D[o * 4 + 2] = h[m * 2] * f; D[o * 4 + 3] = -h[m * 2 + 1] * f; }
  return [D, V];
}
// Schaumbild: Netze aus Blasenrändern in mehreren Größen, R = grobes Netz, G = feines Netz, B = Blasen
const SCHAUM = /* glsl */`uniform vec2 uG; vec2 h2( vec2 p, float n ) { p = mod( p, n ); vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) + n * 0.0137 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
vec2 zelle( vec2 u, float n ) { u *= n; vec2 i = floor( u ), f = fract( u ); float a = 9.0, b = 9.0; for ( int y = -1; y < 2; y ++ ) for ( int x = -1; x < 2; x ++ ) { vec2 g = vec2( x, y ), o = h2( i + g, n ); float d = length( g + 0.15 + 0.7 * o - f ); if ( d < a ) { b = a; a = d; } else if ( d < b ) b = d; } return vec2( a, b - a ); }
float welle( vec2 u, float n ) { vec2 i = floor( u * n ), f = fract( u * n ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i, n ).x, h2( i + vec2( 1, 0 ), n ).x, f.x ), mix( h2( i + vec2( 0, 1 ), n ).x, h2( i + vec2( 1, 1 ), n ).x, f.x ), f.y ); }
vec2 wirr( vec2 u, float n ) { return vec2( welle( u, n ), welle( u + vec2( 0.37, 0.71 ), n ) ) - 0.5; }
void main() { vec2 u = gl_FragCoord.xy / uG, w = u + 0.075 * wirr( u, 6.0 ) + 0.034 * wirr( u, 15.0 ) + 0.014 * wirr( u, 37.0 ) + 0.006 * wirr( u, 90.0 );
	// Fäden unterschiedlicher Dicke, stellenweise gerissen, in den großen Löchern stehen kleine
	float dick = welle( u, 5.0 ) * 0.6 + welle( u + 0.2, 13.0 ) * 0.4, ri = smoothstep( 0.25, 0.6, welle( u + 0.6, 17.0 ) * 0.6 + welle( u, 41.0 ) * 0.4 ); float a = 1.0 - smoothstep( 0.0, 0.12 + 0.42 * dick, zelle( w, 7.0 ).y ), b = 1.0 - smoothstep( 0.0, 0.16 + 0.4 * dick, zelle( w + 0.31, 17.0 ).y ), c = 1.0 - smoothstep( 0.0, 0.5, zelle( w * 1.0 + 0.17, 39.0 ).y ), k = zelle( u, 71.0 ).x;
	float fl = welle( u, 4.0 ) * 0.5 + welle( u + 0.3, 9.0 ) * 0.3 + welle( u + 0.1, 27.0 ) * 0.2; gl_FragColor = vec4( clamp( a * mix( 0.3, 0.62, ri ) + 0.32 * b * mix( 0.5, 1.0, dick ) + 0.16 * c + 0.62 * ( fl - 0.5 ) + 0.08, 0.0, 1.0 ), clamp( 0.5 * b + 0.36 * c + 0.5 * ( fl - 0.5 ) + 0.1, 0.0, 1.0 ), clamp( 1.0 - k * 1.5, 0.0, 1.0 ), 1.0 ); }`;
const VS = 'void main(){ gl_Position = vec4( position.xy, 0.0, 1.0 ); }', MUL = 'vec2 cm( vec2 a, vec2 b ) { return vec2( a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x ); }\n';
export class Wellen {
  constructor(r) {
    this.r = r; const typ = r.extensions.has('EXT_color_buffer_float') ? THREE.FloatType : THREE.HalfFloatType, [a, va] = spektrum(LA, 0.9, 11.5, 71, 2.2), [b, vb] = spektrum(LB, 0.04, 0.9, 72, 1); this.va = va; this.vb = vb;
    const D = new Float32Array(N * N * 8); D.set(a); D.set(b, N * N * 4); const h = new THREE.DataTexture(D, N, N * 2, THREE.RGBAFormat, THREE.FloatType); h.needsUpdate = true;
    const o = { type: typ, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }; this.a = new THREE.WebGLRenderTarget(N, N, o); this.b = new THREE.WebGLRenderTarget(N, N, o);
    this.z = new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 8 }); this.tex = this.z.texture;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.q); this.cam = new THREE.Camera();
    const m = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false });
    this.m0 = m(`uniform sampler2D tH; uniform float uT; ${MUL}
vec2 F( ivec2 c, int o, float L ) { vec4 h = texelFetch( tH, c + ivec2( 0, o ), 0 ); vec2 n = vec2( c ); n -= ${N}.0 * step( ${N / 2}.0, n ); vec2 k = n * 6.28318531 / L; float K = length( k ); if ( K < 0.0001 ) return vec2( 0.0 ); float w = sqrt( 9.81 * K + 0.000074 * K * K * K ); w = floor( w * ${T0}.0 / 6.28318531 + 0.5 ); float a = fract( w * uT ) * 6.28318531; vec2 e = vec2( cos( a ), - sin( a ) ), H = cm( h.xy, e ) + cm( h.zw, vec2( e.x, - e.y ) ); return cm( vec2( - k.y, k.x ), H ); }
void main() { ivec2 c = ivec2( gl_FragCoord.xy ); gl_FragColor = vec4( F( c, 0, ${LA.toFixed(1)} ), F( c, ${N}, ${LB.toFixed(1)} ) ); }`, { tH: { value: h }, uT: { value: 0 } });
    // Radix 4 nach Stockham: vier Durchgänge waagerecht, vier senkrecht
    this.m1 = m(`uniform sampler2D tI; uniform int uS, uV; ${MUL}
vec4 g( ivec2 c, int i ) { return texelFetch( tI, uV == 0 ? ivec2( i, c.y ) : ivec2( c.x, i ), 0 ); }
void main() { ivec2 c = ivec2( gl_FragCoord.xy ); int x = uV == 0 ? c.x : c.y, q = uS / 4, b = ( x / uS ) * q + x % q; float a = 6.28318531 * float( x % uS ) / float( uS ); vec4 s = g( c, b ); for ( int m = 1; m < 4; m ++ ) { vec4 v = g( c, b + m * ${N / 4} ); vec2 w = vec2( cos( a * float( m ) ), sin( a * float( m ) ) ); s += vec4( cm( w, v.xy ), cm( w, v.zw ) ); } gl_FragColor = s; }`, { tI: { value: null }, uS: { value: 4 }, uV: { value: 0 } }); this.t = -1;
    const F = new THREE.WebGLRenderTarget(512, 512, { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 8 }), alt = r.getRenderTarget(); this.q.material = m(SCHAUM, { uG: { value: new THREE.Vector2(512, 512) } }); r.setRenderTarget(F); r.render(this.sc, this.cam); r.setRenderTarget(alt); this.q.material.dispose(); this.foam = F.texture;
  }
  update(t) {
    if (t === this.t) return; this.t = t; const r = this.r, alt = r.getRenderTarget(), u = this.m1.uniforms; this.m0.uniforms.uT.value = t / T0 % 1; this.q.material = this.m0; r.setRenderTarget(this.a); r.render(this.sc, this.cam); this.q.material = this.m1; let a = this.a, b = this.b;
    for (let v = 0; v < 2; v++) for (const S of [4, 16, 64, 256]) { const z = v && S === 256 ? this.z : b; u.tI.value = a.texture; u.uS.value = S; u.uV.value = v; this.m1.uniformsNeedUpdate = true; r.setRenderTarget(z); r.render(this.sc, this.cam); [a, b] = [b, a]; } r.setRenderTarget(alt);
  }
}
