// Regen in der Luft: einzelne Tropfen als Bewegungsfäden, dahinter drei Vorhänge ferner Fäden, am Boden aufspritzende Kronen.
// Alles fragt die Regenkarte (nass.js): Unter Markisen, Vordächern und Brücken fällt nichts.
import * as THREE from 'three';
import { U } from './mat.js';
import { topAt, raySolids } from '../world/solid.js';
import { groundAt } from '../world/layout.js';
import { M } from '../core/assets.js';
import { clamp, rnd } from '../core/math.js';

const BX = 22, BY = 13, FA = [7.2, 8.5, 9.6, 10.8], NF = 6400, NS = 720, WAND = 72; // Kasten der nahen Tropfen, Fallgeschwindigkeiten in m/s, Anzahl Fäden und Kronen, Länge des Vorhangmusters
const LICHT = /* glsl */`
uniform vec3 uAmb; uniform sampler2D uLampMap; uniform vec4 uLampRect; uniform float uNight, uLampGain, uLightning, uK; uniform vec4 uPLp[6], uSLp[3], uSLd[3]; uniform vec3 uPLc[6], uSLc[3]; uniform highp sampler2DShadow uReS; uniform mat4 uReM; uniform vec4 uReg;
// Licht eines Tropfens: der Himmel rundum, Laternen von oben; vor einer Lampe leuchtet er hell auf. e: Blickrichtung
vec3 ccTropf( vec3 p, vec3 e ) { vec3 s = uAmb * 1.75 + uLightning * vec3( 0.5, 0.56, 0.7 );
	if ( uNight > 0.004 ) { vec4 t = textureLod( uLampMap, ( p.xz - uLampRect.xy ) * uLampRect.zw, 1.0 ); float h = p.y - t.a; s += t.rgb * ( uNight * uLampGain * smoothstep( 11.0, 3.0, h ) ); }
	for ( int i = 0; i < 6; i ++ ) { vec3 d = uPLp[ i ].xyz - p; float q = dot( d, d ), R = uPLp[ i ].w; if ( q < R * R ) { float w = 1.0 - q / ( R * R ); s += uPLc[ i ] * ( w * w / ( 1.0 + q * 0.35 ) * ( 0.35 + 2.4 * pow( max( dot( e, d ) / sqrt( q + 1e-3 ), 0.0 ), 6.0 ) ) ); } }
	for ( int i = 0; i < 3; i ++ ) { vec3 d = p - uSLp[ i ].xyz; float l = length( d ), R = uSLp[ i ].w; if ( l < R ) { d /= max( l, 1e-3 ); float c = dot( d, uSLd[ i ].xyz ), k = smoothstep( uSLd[ i ].w, mix( uSLd[ i ].w, 1.0, 0.55 ), c ), w = 1.0 - l / R; s += uSLc[ i ] * ( k * w * w / ( 1.0 + l * l * 0.004 ) * ( 0.22 + 1.6 * pow( max( - dot( e, d ), 0.0 ), 6.0 ) ) ); } }
	return s; }
float ccFrei( vec3 p ) { if ( uReg.w < 0.01 ) return 1.0; vec3 c = ( uReM * vec4( p, 1.0 ) ).xyz; vec2 q = abs( c.xy * 2.0 - 1.0 ); if ( max( q.x, q.y ) > 0.98 || c.z > 1.0 ) return 1.0; return mix( 1.0, texture( uReS, vec3( c.xy, c.z - 0.002 ) ), uReg.w ); }
`;
const quad = (o, n) => { const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); for (const k in o) g.setAttribute(k, o[k]); g.instanceCount = n; return g; };
const V = new THREE.Vector3(), W = new THREE.Vector3(), AUF = new THREE.Vector3(0, 1, 0), Q = new THREE.Quaternion();

export class Regen {
  constructor(S, uAmb) {
    const u = this.u = { ...U, uAmb, uK: { value: 0 }, uO: { value: FA.map(() => new THREE.Vector3()) }, uWi: { value: new THREE.Vector3() }, uMi: { value: new THREE.Vector3() }, uAuM: { value: new THREE.Matrix4() }, uAuH: { value: new THREE.Vector4() }, uDr: { value: new THREE.Matrix4() }, uZug: { value: 0 }, uPb: { value: 0.0015 } }; // uPb: wahre Winkelgröße eines Bildpunkts
    const mat = (vertexShader, fragmentShader, o = {}) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: u, vertexShader: LICHT + vertexShader, fragmentShader: (o.licht ? LICHT : '') + fragmentShader }), netz = (g, m, ord) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = ord; o.visible = false; o.matrixAutoUpdate = false; o.layers.set(4); S.add(o); return o; };
    // nahe Tropfen: Kasten um die Kamera, der mit ihr wandert; die Tropfen selbst bleiben in der Welt
    const a = new Float32Array(NF * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random();
    this.faden = netz(quad({ iR: new THREE.InstancedBufferAttribute(a, 4) }, NF), mat(/* glsl */`attribute vec4 iR; uniform vec3 uO[4], uWi, uMi; uniform mat4 uAuM; uniform vec4 uAuH; uniform float uPb; varying vec3 vQ; varying vec4 vC;
void main() { int k = int( iR.w * 3.999 ); float g = fract( iR.w * 3.999 ); vec3 B = vec3( ${BX.toFixed(1)}, ${BY.toFixed(1)}, ${BX.toFixed(1)} ), p = mod( iR.xyz * B + uO[ k ] - uMi + B * 0.5, B ) - B * 0.5 + uMi, v = uWi - vec3( 0.0, ${FA.map(f => f.toFixed(1)).join(', ').replace(/^(.*)$/, 'float[4]( $1 )')}[ k ], 0.0 ); float L = length( v ); vec3 d = v / L, e = p - cameraPosition; float l = length( e ); e /= max( l, 1e-3 );
	float w0 = mix( 0.0008, 0.0021, g * g ), p1 = l * uPb, E = max( w0 + 0.5 * p1, p1 ), a = min( 2.6 * w0 / p1, 1.0 ) * smoothstep( 0.4, 1.3, l ) * smoothstep( ${(BX * 0.5).toFixed(1)}, ${(BX * 0.36).toFixed(1)}, distance( p.xz, uMi.xz ) );
	if ( uAuH.w > 0.5 ) { vec3 q = abs( ( uAuM * vec4( p, 1.0 ) ).xyz - vec3( 0.0, uAuH.y, 0.0 ) ); if ( all( lessThan( q, uAuH.xyz ) ) ) a = 0.0; }
	if ( a > 0.002 ) a *= ccFrei( p ); vQ = vec3( position.x * 2.0 * E / p1, position.y * 2.0, E / p1 ); vC = vec4( ccTropf( p, e ), a * uK ); vec3 s = normalize( cross( d, e ) ); p += s * position.x * 2.0 * E + d * position.y * min( L * mix( 0.022, 0.034, g ), 1.5 ); gl_Position = a < 0.002 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : projectionMatrix * viewMatrix * vec4( p, 1.0 ); }`,
    /* glsl */`varying vec3 vQ; varying vec4 vC; void main() { gl_FragColor = vec4( vC.rgb, max( vC.a, 0.0 ) * clamp( vQ.z - abs( vQ.x ), 0.0, 1.0 ) * smoothstep( 1.0, 0.25, abs( vQ.y ) ) ); }`), 9);
    // Vorhänge: offene Röhren um die Kamera, Achse gegen den Regen gerichtet
    const c = new THREE.CylinderGeometry(1, 1, 2, 56, 4, true), h = new THREE.InstancedBufferGeometry(); h.index = c.index; for (const k of ['position', 'uv']) h.setAttribute(k, c.attributes[k]); h.setAttribute('iS', new THREE.InstancedBufferAttribute(new Float32Array([62, 0.10, 0.13, 13, 31, 0.13, 0.57, 14, 14.5, 0.17, 0.31, 15]), 4)); h.instanceCount = 3; this.hg = h;
    this.vorhang = netz(h, mat(/* glsl */`attribute vec4 iS; uniform mat4 uDr; varying vec3 vP; varying vec4 vS; varying vec2 vU; void main() { vec3 q = position * vec3( iS.x, iS.x * 1.5, iS.x ); vS = vec4( iS.xyz, position.y ); vU = vec2( uv.x * iS.w, q.y ); vP = cameraPosition + mat3( uDr ) * q; gl_Position = projectionMatrix * viewMatrix * vec4( vP, 1.0 ); }`,
    /* glsl */`uniform sampler2D uNoise; uniform float uZug; uniform vec3 uFogCol, uFogP; varying vec3 vP; varying vec4 vS; varying vec2 vU; void main() { float a = texture2D( uNoise, vec2( vU.x + vS.z, ( vU.y + uZug ) / ${WAND.toFixed(1)} + vS.z ) ).b, b = texture2D( uNoise, vec2( vU.x * 0.5 + vS.z * 3.0, ( vU.y + uZug * 1.17 ) / ${(WAND * 1.3).toFixed(1)} ) ).g; a = smoothstep( 0.56, 0.80, a ) * ( 0.45 + 1.1 * smoothstep( 0.35, 0.65, b ) ) * smoothstep( 1.0, 0.45, abs( vS.w ) ) * vS.y * uK; if ( a < 0.003 ) discard; if ( vS.x < 36.0 ) a *= ccFrei( vP ); vec3 e = normalize( vP - cameraPosition ); gl_FragColor = vec4( mix( ccTropf( vP, e ), uFogCol, 1.0 - exp( - uFogP.x * vS.x ) ), a ); }`, { licht: 1 }), 8);
    // Kronen: Ringpuffer, Ort und Zeitpunkt von der CPU
    const at = () => { const b = new THREE.InstancedBufferAttribute(new Float32Array(NS * 4), 4); b.setUsage(THREE.DynamicDrawUsage); return b; }; this.aP = at(); this.aS = at(); this.aP.array.fill(-1e3); this.si = 0; this.off = 0;
    this.krone = netz(quad({ iP: this.aP, iS: this.aS }, NS), mat(/* glsl */`attribute vec4 iP, iS; uniform float uTime, uPb; varying vec2 vQ; varying vec4 vS, vC; void main() { float t = ( uTime - iP.w ) / iS.z; vec3 p = iP.xyz, e = p - cameraPosition; float l = length( e ); e /= max( l, 1e-3 ); if ( t < 0.0 || t > 1.0 || iS.x <= 0.0 ) { gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 ); return; }
	float s = max( iS.x, l * uPb * 1.6 ), a = min( iS.x * iS.x / ( s * s ) * 1.2, 1.0 ) * ccFrei( p + vec3( 0.0, 0.3, 0.0 ) ) * smoothstep( 15.0, 9.0, l ); vQ = vec2( position.x * 2.0, position.y + 0.5 ); vS = vec4( t, iS.y, a * uK * 0.62, l ); vC = vec4( ccTropf( p, e ), 1.0 ); vec3 r = normalize( vec3( - e.z, 0.0, e.x ) ); p += r * vQ.x * s + vec3( 0.0, vQ.y * s * 1.5, 0.0 ); gl_Position = projectionMatrix * viewMatrix * vec4( p, 1.0 ); }`,
    /* glsl */`varying vec2 vQ; varying vec4 vS, vC; void main() { float a = 0.0, t = vS.x; for ( int i = 0; i < 6; i ++ ) { float k = float( i ), h = fract( sin( vS.y * 91.7 + k * 37.3 ) * 4373.5 ), g = fract( h * 57.3 ), w = ( k + h ) / 3.0 - 1.0, r = mix( 0.06, 0.12, g ) * ( 1.0 - 0.4 * t ); vec2 c = vec2( w * ( 0.12 + 0.78 * t ), ( 0.4 + 0.6 * g ) * 3.6 * t * ( 1.0 - t ) * ( 1.0 - 0.5 * w * w ) + 0.04 ); a += smoothstep( r, r * 0.3, length( vQ - c ) ); }
	a += ( 1.0 - t ) * ( 1.0 - t ) * smoothstep( 1.0, 0.0, length( vQ / vec2( 0.22 + 0.3 * t, 0.75 ) ) ); if ( a < 0.02 ) discard; gl_FragColor = vec4( vC.rgb, min( a, 1.0 ) * vS.z ); }`), 7);
  }
  update(dt, G) {
    const u = this.u, R = U.uRain.value, an = R > 0.02, q = G.eng?.q || {}, st = q.nass ?? 2; this.faden.visible = this.vorhang.visible = this.krone.visible = an; if (!an) { u.uK.value = 0; G.sheltered = false; return; }
    if ((this.dach = (this.dach || 0) - dt) < 0) { this.dach = 0.4; const f = G.player; if (f) G.sheltered = !!raySolids(f.x, f.y + 1.9, f.z, 0, 1, 0, 16); }
    const cam = G.cam, c = cam.position, w = U.uWind.value; u.uPb.value = 2 * Math.tan(cam.fov * 0.00872665) / (G.eng?.h || 1080); const k = Math.min(1, R * 1.15), P = G.player, v = P?.veh, kv = v ? v.rb.v : [0, 0, 0]; u.uK.value = 0.35 + 0.65 * k;
    cam.getWorldDirection(V); V.y = 0; V.normalize(); u.uMi.value.set(c.x + V.x * 6.5, c.y + 1.2, c.z + V.z * 6.5); const sx = w.x * 1.6, sz = w.y * 1.6; FA.forEach((f, i) => { const o = u.uO.value[i]; o.set((o.x + sx * dt) % BX, (o.y - f * dt) % BY, (o.z + sz * dt) % BX); });
    // im fahrenden Wagen kommt der Regen von vorn
    u.uWi.value.set(sx - kv[0], -kv[1], sz - kv[2]); W.set(sx - kv[0], -9.2 - kv[1], sz - kv[2]); const l = W.length(); W.multiplyScalar(-1 / l); u.uDr.value.makeRotationFromQuaternion(Q.setFromUnitVectors(AUF, W)); u.uZug.value = (u.uZug.value + l * dt) % (WAND * 130);
    this.faden.geometry.instanceCount = Math.round(NF * k * [0.35, 0.6, 1, 1][st]); this.hg.instanceCount = st ? 3 : 2;
    const zu = v && P.fp !== undefined && !v.s.bike && !v.s.boat, H = u.uAuH.value; if (zu) { const m = v.s.w, h = (M.cars[v.id]?.H || 1.5) + 0.1; u.uAuM.value.copy(v.mat).invert(); H.set(m[0] + 0.05, h / 2, m[2] + 0.05, 1); } else H.w = 0;
    // neue Kronen: überwiegend vor der Kamera, einige auf Dächern naher Autos
    const t = U.uTime.value, ya = Math.atan2(V.x, V.z); this.off += dt * R * [900, 1800, 3600, 4200][st]; let n = Math.min(Math.floor(this.off), 160); this.off = Math.min(this.off - n, 1); if (n < 1) return; const L = []; if (G.veh?.list) for (const a of G.veh.list) { const d = (a.x - c.x) ** 2 + (a.z - c.z) ** 2; if (d < 160 && a.s.car) L.push(a); }
    const A = this.aP.array, B = this.aS.array; for (; n > 0; n--) { const i = this.si; this.si = (i + 1) % NS; let x, y, z; if (L.length && Math.random() < 0.05 * L.length) { const a = L[Math.floor(Math.random() * L.length)], m = M.cars[a.id]; a.local(rnd(-0.5, 0.5), (m?.H || 1.4) - 0.03, rnd(-0.8, 0.5), W); x = W.x; y = W.y; z = W.z; } else { const an2 = ya + rnd(-1, 1) * (Math.random() < 0.8 ? 0.95 : Math.PI), r = 1 + 13 * Math.pow(Math.random(), 0.7); x = c.x + Math.sin(an2) * r; z = c.z + Math.cos(an2) * r; y = Math.max(groundAt(x, z, c.y), topAt(x, z, c.y + 0.4)) + 0.008; if (Math.abs(y - c.y) > 9) { B[i * 4] = 0; continue; } }
      A[i * 4] = x; A[i * 4 + 1] = y; A[i * 4 + 2] = z; A[i * 4 + 3] = t + Math.random() * Math.min(dt, 0.05); B[i * 4] = 0.016 + 0.036 * Math.random() ** 2; B[i * 4 + 1] = Math.random(); B[i * 4 + 2] = rnd(0.10, 0.19); }
    this.aP.needsUpdate = this.aS.needsUpdate = true; void clamp;
  }
}
