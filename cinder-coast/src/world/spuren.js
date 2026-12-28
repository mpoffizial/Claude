// Spuren im Wasser: Bugwellen, Kielwasser, Ringe und Schaum. Kleine Wellensimulation in einem Fenster, das mit der Kamera wandert
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { RUMPF } from '../game/boot.js';
import { clamp, sstep } from '../core/math.js';
const VS = 'void main(){ gl_Position = vec4( position.xy, 0.0, 1.0 ); }', NB = 4, NT = 16, HZ = 1 / 60;
const f3 = v => v.toFixed(3);
export class Spuren {
  constructor(r, terrain) {
    this.r = r; this.N = 0; this.dx = 0.25; this.ruhe = 99; this.t = 0; this.warte = []; this.o = [0, 0]; this.neu = true; this.alt = new Map();
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.q); this.cam = new THREE.Camera();
    const v4 = n => Array.from({ length: n }, () => new THREE.Vector4()), m = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false });
    this.u = { tA: { value: null }, uO: { value: new THREE.Vector2() }, uSh: { value: new THREE.Vector2() }, uN: { value: 512 }, uDx: { value: 0.25 }, uK: { value: 0.03 }, uZ: { value: 0 }, uHgt: { value: terrain.tex }, uHR: { value: terrain.rect }, uNoise: U.uNoise, uP: { value: v4(NB) }, uL: { value: v4(NB) }, uPa: { value: v4(NB) }, uLa: { value: v4(NB) }, uS: { value: v4(NB) }, uT: { value: v4(NT) }, uTf: { value: new Float32Array(NT) }, uNT: { value: 0 }, uAb: { value: 1 }, uRa: { value: new THREE.Vector4() } };
    // Zustand: Höhe, Tempo, Schaum, Blasen
    this.m = m(/* glsl */`uniform sampler2D tA, uHgt, uNoise; uniform vec4 uHR, uP[${NB}], uL[${NB}], uPa[${NB}], uLa[${NB}], uS[${NB}], uT[${NT}]; uniform float uTf[${NT}], uDx, uK, uZ, uAb; uniform vec2 uO, uSh; uniform int uN, uNT; uniform vec4 uRa;
const vec4 RU[13] = vec4[13]( ${RUMPF.map(r => `vec4( ${r.slice(0, 4).map(f3).join(', ')} )`).join(', ')} );
vec4 A( ivec2 q ) { return q.x < 0 || q.y < 0 || q.x >= uN || q.y >= uN ? vec4( 0.0 ) : texelFetch( tA, q, 0 ); }
// eingetauchte Tiefe des Rumpfs an der Stelle q (Bootskoordinaten); L = Höhe über Wasser, Neigung quer, Neigung längs
float tauch( vec2 q, vec4 L ) { if ( q.y < -3.4 || q.y > 3.7 ) return 0.0; float u = ( q.y + 3.4 ) / 0.6; int i = int( u ); vec4 r = mix( RU[ i ], RU[ i + 1 ], fract( u ) ); float a = abs( q.x ) / r.y; if ( a > 1.0 ) return 0.0; return max( 0.0, - ( L.x + L.y * q.x + L.z * q.y + mix( r.x, r.z, a ) ) ) * smoothstep( 1.0, 0.86, a ); }
vec2 lok( vec2 p, vec4 P ) { vec2 d = p - P.xy; return vec2( d.x * P.w - d.y * P.z, d.x * P.z + d.y * P.w ); }
void main() { ivec2 c = ivec2( gl_FragCoord.xy ), q = c + ivec2( uSh ); vec2 p = ( uO + vec2( c ) + 0.5 ) * uDx; vec4 s = A( q ), l = A( q - ivec2( 1, 0 ) ), r = A( q + ivec2( 1, 0 ) ), o = A( q + ivec2( 0, 1 ) ), n = A( q - ivec2( 0, 1 ) ); vec4 e = l + r + o + n;
	vec4 d = A( q + ivec2( 1, 1 ) ) + A( q + ivec2( -1, 1 ) ) + A( q + ivec2( 1, -1 ) ) + A( q + ivec2( -1, -1 ) ); float lap = ( 4.0 * e.r + d.r - 20.0 * s.r ) / 6.0;
	float h = s.r, v = s.g, F = s.b, B = s.a; v += lap * uK; v *= 0.9975; h = ( h + v ) * 0.9988; h += lap * 0.0035; F += ( e.b * 0.25 - F ) * 0.02; B += ( e.a * 0.25 - B ) * 0.03;
	B += F * 0.014 * ( 1.0 - B ); F *= 0.986 - 0.008 * F; B *= 0.9988; F = max( F - 0.0002, 0.0 ); B = max( B - 0.00012, 0.0 );
	vec2 uv = ( p - uHR.xy ) * uHR.zw; float t = - texture2D( uHgt, uv ).r; if ( uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0 ) t = 20.0; float w = smoothstep( 0.05, 0.9, t ); h *= mix( 0.8, 1.0, w ); v *= mix( 0.8, 1.0, w );
	float nz = texture2D( uNoise, p * 0.11 + uZ * vec2( 0.31, 0.17 ) ).r * 0.6 + texture2D( uNoise, p * 0.043 - uZ * vec2( 0.12, 0.23 ) ).g * 0.4;
	for ( int i = 0; i < ${NB}; i ++ ) { vec4 L = uL[ i ]; if ( L.w < 0.5 ) break; vec4 S = uS[ i ]; vec2 a = lok( p, uP[ i ] ); if ( dot( a, a ) > 130.0 ) continue; float D = tauch( a, L ), Da = tauch( lok( p, uPa[ i ] ), uLa[ i ] ); h += ( D - Da ) * S.w; if ( D > 0.02 ) { v *= 0.9; }
		float ax = abs( a.x ), sp = abs( S.x ), g = S.y, ru = S.x < 0.0 ? -1.0 : 1.0;
		// Schraubenstrahl und Abriss am Spiegel
		float k = smoothstep( 0.55 + 0.5 * g + 0.25 * nz, 0.2, ax ) * smoothstep( -3.25, -3.6, a.y ) * smoothstep( -6.6, -4.4, a.y ); F += k * ( 0.3 * g + 0.16 * S.z ) * smoothstep( 0.25, 0.7, nz ) * 1.2; v += k * ( nz - 0.5 ) * 0.05 * ( g + S.z ); h += k * 0.014 * g * smoothstep( 0.8, 0.0, ax );
		// Spritzwasser fällt neben dem Rumpf ein
		float x0 = 1.12 + 0.17 * ( 1.4 - a.y ) * g, b = smoothstep( 0.34 + 0.05 * ( 1.4 - a.y ), 0.0, abs( ax - x0 - ( nz - 0.5 ) * 0.7 ) ) * smoothstep( 1.6, 0.3, a.y ) * smoothstep( -5.8, -3.2, a.y ); F += b * g * smoothstep( 0.4, 0.75, nz ) * 0.3; h += b * g * 0.0035;
		// Bugwelle vor dem Gleiten
		float m = sp * smoothstep( 9.0, 4.0, sp ) * ( S.w < 1.0 ? 0.010 : 0.12 ), bw = smoothstep( 0.4, 0.0, abs( ax - 0.35 - 0.36 * ( 2.7 - a.y ) ) ) * smoothstep( 2.9, 2.2, a.y ) * smoothstep( -0.6, 1.2, a.y ); h += bw * m * 0.02; F += bw * m * smoothstep( 0.45, 0.7, nz ) * 0.12; }
	for ( int i = 0; i < uNT; i ++ ) { vec4 T = uT[ i ]; vec2 a = p - T.xy; float z = dot( a, a ) / ( T.z * T.z ); if ( z > 4.0 ) continue; h += T.w * ( 1.0 - z ) * exp( - z * 1.6 ); F += uTf[ i ] * exp( - z * 1.8 ) * ( 0.3 + 1.4 * nz ); }
	// Rotorabwind: drückt unter dem Rotor ein, treibt kurze Wellen und Schaumstreifen strahlenförmig nach außen
	if ( uRa.z > 0.01 ) { vec2 a = p - uRa.xy; float r = length( a ), q = r / uRa.w; if ( q < 4.0 ) { float ri = smoothstep( 0.2, 0.95, q ) * smoothstep( 4.0, 1.15, q ) * uRa.z, an = atan( a.y, a.x ) * 0.3183099;
		float n1 = texture2D( uNoise, vec2( an * 2.0, r * 0.115 - uZ * 0.52 ) ).g, n2 = texture2D( uNoise, vec2( an * 5.0 + 0.3, r * 0.16 - uZ * 0.9 ) ).b, n3 = texture2D( uNoise, vec2( an * 6.0 + 0.6, r * 0.045 - uZ * 0.33 ) ).g; v += ( n1 * 0.62 + n2 * 0.38 - 0.5 ) * ri * 0.026; h -= smoothstep( 1.0, 0.1, q ) * uRa.z * 0.0011; F += ri * smoothstep( 0.55, 0.7, n3 * 0.7 + n2 * 0.3 ) * smoothstep( 3.0, 1.0, q ) * 0.02; } }
	// steile Kämme brechen
	F += smoothstep( 0.13, 0.3, h ) * smoothstep( 0.45, 0.62, nz ) * 0.05 * w;
	vec2 ra = min( vec2( c ), vec2( uN - 1 - c.x, uN - 1 - c.y ) ); float rd = smoothstep( 0.0, 14.0, min( ra.x, ra.y ) ); h *= mix( 0.7, 1.0, rd ); v *= mix( 0.7, 1.0, rd );
	gl_FragColor = vec4( clamp( h, -1.2, 1.2 ), clamp( v, -0.6, 0.6 ), min( F, 1.25 ), min( B, 1.0 ) ) * uAb; }`, this.u);
    this.u2 = { tA: this.u.tA, uN: this.u.uN, uDx: this.u.uDx };
    this.m2 = m(/* glsl */`uniform sampler2D tA; uniform int uN; uniform float uDx; vec4 A( ivec2 q ) { return texelFetch( tA, clamp( q, ivec2( 0 ), ivec2( uN - 1 ) ), 0 ); }
void main() { ivec2 c = ivec2( gl_FragCoord.xy ); vec4 s = A( c ); float l = A( c - ivec2( 1, 0 ) ).r, r = A( c + ivec2( 1, 0 ) ).r, u = A( c - ivec2( 0, 1 ) ).r, o = A( c + ivec2( 0, 1 ) ).r; vec2 g = vec2( r - l, o - u ) / ( 2.0 * uDx ); g /= 1.0 + 0.55 * length( g ); gl_FragColor = vec4( max( min( s.b, 1.0 ), 0.62 * s.a ), s.a, g ); }`, this.u2);
    // für das Wasser: Bild mit Schaum, Blasen und Neigung, Höhe zum Heben der Fläche, Lage des Fensters
    this.w = { tSp: { value: null }, tSh: { value: null }, uSp: { value: new THREE.Vector4() } };
  }
  groesse(N, dx) {
    if (N === this.N && dx === this.dx) return; for (const k of ['a', 'b', 'z']) this[k]?.dispose(); this.N = N; this.dx = dx; const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.a = new THREE.WebGLRenderTarget(N, N, o); this.b = new THREE.WebGLRenderTarget(N, N, o); this.z = new THREE.WebGLRenderTarget(N, N, { ...o, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true }); this.u.uN.value = N; this.u.uDx.value = dx; this.u.uK.value = (2.5 * HZ / dx) ** 2; this.neu = true; this.w.tSp.value = this.z.texture;
  }
  // Tropfen: Ort, Radius, Stoß (Meter, negativ drückt ein), Schaum 0…1
  tropfen(x, z, r, h, f = 0) { if (this.warte.length < 96) this.warte.push([x, z, Math.max(r, this.dx * 1.6), h, f]); this.ruhe = 0; }
  // Boote: Liste { x, z, y (über Wasser), l, f, sp, gas, id }
  update(dt, focus, boote, stufe) {
    const [N, dx] = stufe > 1 ? [768, 0.25] : [448, 0.32]; this.groesse(N, dx); let aktiv = this.u.uRa.value.z > 0.02 || boote.some(b => Math.abs(b.sp) > 0.7 || b.gas > 0.05); if (aktiv) this.ruhe = 0; else this.ruhe += dt; const an = this.ruhe < 32; this.w.uSp.value.w = an ? 1 : 0; if (!an) { this.neu = true; this.alt.clear(); return; }
    this.t = Math.min(this.t + dt, 4 * HZ); const n = Math.floor(this.t / HZ + 1e-6); if (!n) return; this.t -= n * HZ; const r = this.r, ziel = r.getRenderTarget(), u = this.u;
    // Fenster rückt nach hinten, wenn man selbst fährt: Die Spur liegt hinter dem Boot
    const ox = Math.round(focus.x / dx - N / 2), oz = Math.round(focus.z / dx - N / 2);
    for (let k = 1; k <= n; k++) {
      u.uSh.value.set(k === 1 && !this.neu ? ox - this.o[0] : 0, k === 1 && !this.neu ? oz - this.o[1] : 0); u.uO.value.set(ox, oz); u.uAb.value = this.neu ? 0 : 1; this.o = [ox, oz]; u.uZ.value = (u.uZ.value + HZ) % 400;
      for (let i = 0; i < NB; i++) { const b = boote[i], L = u.uL.value[i]; if (!b) { L.w = 0; continue; } const a = this.alt.get(b.id) || b, t0 = (k - 1) / n, t1 = k / n, mix = (p, q, t) => p + (q - p) * t, P = (o, j, t) => { o[0].value[j].set(mix(a.x, b.x, t), mix(a.z, b.z, t), Math.sin(b.yaw), Math.cos(b.yaw)); o[1].value[j].set(mix(a.y, b.y, t), mix(a.l, b.l, t), mix(a.f, b.f, t), 1); }; const weit = Math.hypot(a.x - b.x, a.z - b.z) > 6; P([u.uPa, u.uLa], i, weit ? 1 : t0); P([u.uP, u.uL], i, t1); u.uS.value[i].set(b.sp, sstep(4.5, 11, b.sp), clamp(b.gas) * (b.sp < 12 ? 1 : 0.6), b.segel ? 0.55 : 1.15); }
      const T = k === 1 ? this.warte.splice(0, NT) : []; u.uNT.value = T.length; T.forEach((q, i) => { u.uT.value[i].set(q[0], q[1], q[2], q[3]); u.uTf.value[i] = q[4]; });
      u.tA.value = this.a.texture; this.q.material = this.m; r.setRenderTarget(this.b); r.render(this.sc, this.cam); [this.a, this.b] = [this.b, this.a]; this.neu = false;
    }
    this.alt = new Map(boote.map(b => [b.id, b])); this.w.uSp.value.set(ox * dx, oz * dx, 1 / (N * dx), 1); this.frisch = true; r.setRenderTarget(ziel);
  }
  bild() { if (!this.frisch) return; this.frisch = false; const r = this.r, ziel = r.getRenderTarget(); this.u.tA.value = this.a.texture; this.w.tSh.value = this.a.texture; this.q.material = this.m2; r.setRenderTarget(this.z); r.render(this.sc, this.cam); r.setRenderTarget(ziel); }
}
