// Spritzwasser am gleitenden Boot: dünne Wasserschleier, die an der Kimm abreißen, in Fäden zerfallen und neben dem Rumpf einschlagen
import * as THREE from 'three';
import { U, GLSL_COMMON } from '../render/mat.js';
import { sstep } from '../core/math.js';
const NB = 4, NA = 40, NQ = 14;
export class Gischt {
  constructor(G) {
    this.G = G; const g = new THREE.InstancedBufferGeometry(), P = [], I = []; for (let l = 0; l < 3; l++) for (let i = 0; i <= NA; i++) for (let j = 0; j <= NQ; j++) P.push(i / NA, j / NQ, l); for (let l = 0; l < 3; l++) for (let i = 0; i < NA; i++) for (let j = 0; j < NQ; j++) { const a = l * (NA + 1) * (NQ + 1) + i * (NQ + 1) + j, b = a + NQ + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(NB * 2 * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; }; this.L = at('iL', 4); this.F = at('iF', 4); this.O = at('iO', 4); this.W = at('iW', 4); g.instanceCount = 0; this.g = g;
    const f = G.fx.mat.uniforms; this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, uniforms: { ...U, uAmb: f.uAmb, uSunCol2: f.uSunCol2 },
      // iL links + Tempo, iF vorn + Gleiten, iO Ort + Seite, iW Wasserhöhe, Zufall, Vorderkante der Spritzwurzel, Schräglage
      vertexShader: /* glsl */`attribute vec4 iL, iF, iO, iW; uniform float uTime; uniform sampler2D uNoise; varying vec4 vQ; varying vec3 vW; varying float vA, vY;
void main() { float a = position.x, t = position.y, l = position.z, v = iL.w, g = iF.w, s = iO.w, zf = iW.z; float z0 = mix( zf, -3.34, a * a * 0.4 + a * 0.6 ); float n = textureLod( uNoise, vec2( z0 * 0.09 + iW.y, uTime * 0.7 + l * 0.37 ), 0.0 ).r * 0.65 + textureLod( uNoise, vec2( z0 * 0.31 - iW.y, uTime * 1.9 + l * 0.71 ), 0.0 ).g * 0.35;
	float vl = ( l < 0.5 ? 3.9 : l < 1.5 ? 2.9 : 1.8 ) * ( 0.55 + 0.9 * n ), vu = ( l < 0.5 ? 1.45 : l < 1.5 ? 2.35 : 3.0 ) * ( 0.35 + 1.3 * n ) * ( 0.45 + 0.55 * g ) * ( 1.0 + iW.w * s ), T = vu / 4.9 + 0.05, q = t * T; float x = 0.985 - 0.09 * z0 * step( 0.0, z0 ) + vl * q, y = -0.06 + vu * q - 4.9 * q * q, z = z0 - v * 0.62 * q;
	vec3 u = normalize( cross( iF.xyz, iL.xyz ) ), w = iO.xyz + iL.xyz * ( s * x ) + iF.xyz * z; w.y = max( mix( w.y + u.y * y, iW.x + y, 0.75 ), iW.x - 0.08 ); vY = w.y - iW.x; vW = w; vQ = vec4( z0, q, t, l ); vA = g * exp( - a * 1.7 ) * smoothstep( 0.0, 0.04, a + 0.02 ) * ( 0.55 + 0.9 * n ); gl_Position = projectionMatrix * viewMatrix * vec4( w, 1.0 ); }`,
      fragmentShader: /* glsl */`${GLSL_COMMON} varying vec4 vQ; varying vec3 vW; varying float vA, vY; uniform vec3 uAmb, uSunCol2;
void main() { float e = uTime - vQ.y, l = vQ.w * 0.37; vec2 q = vec2( vQ.x, e * 5.2 ); float n = texture2D( uNoise, q * vec2( 0.42, 0.21 ) + l ).r, f = texture2D( uNoise, q * vec2( 1.5, 0.75 ) + l * 2.0 ).g, d = texture2D( uNoise, q * vec2( 4.6, 3.1 ) + l * 3.0 ).b; float m = n * 0.42 + f * 0.36 + d * 0.22, th = mix( 0.3, 0.6, vQ.z );
	float a = smoothstep( th, th + mix( 0.3, 0.12, vQ.z ), m ) * vA * smoothstep( 1.0, 0.72, vQ.z ) * mix( 0.55, 1.0, smoothstep( 0.0, 0.18, vQ.z ) ) * smoothstep( -0.02, 0.09, vY ); a = min( a * 1.25, 0.92 ); if ( a < 0.006 ) discard;
	vec3 V = normalize( vW - cameraPosition ); float fw = pow( max( dot( V, uSunDir ), 0.0 ), 6.0 ); vec3 c = vec3( 0.86, 0.93, 0.95 ) * ( uAmb * ( 0.9 + 0.35 * f ) + uSunCol2 * ( 0.5 + 0.3 * d + 1.3 * fw ) + ccLamp( vW, vec3( 0.0, 1.0, 0.0 ) ) * 0.5 ); gl_FragColor = vec4( ccFog( c, vW ) * a, a ); }` });
    this.mesh = new THREE.Mesh(g, this.m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.visible = false; G.scene.add(this.mesh);
  }
  update(list) {
    let n = 0; for (const b of list) { const v = b.v, g = sstep(4.2, 12, b.sp); if (g < 0.02) continue; const R = v.rb, e = v.mat.elements, ro = R.l[1]; for (const s of [1, -1]) { this.L.array.set([R.l[0], R.l[1], R.l[2], b.sp], n * 4); this.F.array.set([R.f[0], R.f[1], R.f[2], g], n * 4); this.O.array.set([e[12], e[13], e[14], s], n * 4); this.W.array.set([e[13] - b.y, (b.id * 0.37 + (s > 0 ? 0.5 : 0)) % 1, 1.75 - 0.9 * g + 0.5 * Math.max(0, -b.f) * 10, -ro * 1.8], n * 4); n++; } }
    this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) for (const a of [this.L, this.F, this.O, this.W]) a.needsUpdate = true;
  }
}
