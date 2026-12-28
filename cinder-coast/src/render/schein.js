// Lichthöfe: kleine, zur Kamera gedrehte Leuchtflecken um helle Lampen (Scheinwerfer, Rücklichter, Blaulicht, Laternen).
// Ort + Größe, Hauptrichtung + Bündelung, Farbe · Stärke. Im Nebel und Regen werden die Höfe größer und weicher.
import * as THREE from 'three';
import { U } from './mat.js';
export const uDunst = { value: 0 };
let mat = null;
const material = () => mat ||= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uDunst, uNight: U.uNight },
  vertexShader: /* glsl */`attribute vec4 iA; attribute vec4 iB; attribute vec3 iC; varying vec2 vQ; varying vec3 vC; uniform float uDunst; uniform float uNight;
void main() { vec3 V = cameraPosition - iA.xyz; float d = length( V ); V /= max( d, 1e-3 ); float c = dot( V, iB.xyz ), k = iB.w > 0.0 ? 0.86 * pow( max( c, 0.0 ), iB.w ) + 0.14 * smoothstep( 0.05, 0.75, c ) : 1.0; k *= smoothstep( 0.6, 4.0, d ) * mix( 0.12, 1.0, uNight );
	vec4 p = viewMatrix * vec4( iA.xyz + V * min( 0.6, d * 0.25 ), 1.0 ); float s = iA.w * ( 0.4 + 0.6 * k ) * ( 1.0 + uDunst * 1.1 ); s = max( s, - p.z * 0.0075 * ( 0.5 + 0.5 * k ) ); s = min( s, - p.z * 0.35 ); p.xy += position.xy * s; vQ = position.xy; vC = iC * k * exp( - d * ( 0.0012 + 0.008 * uDunst ) );
	gl_Position = k < 0.004 || p.z > - 0.2 ? vec4( 0.0, 0.0, 2.0, 1.0 ) : projectionMatrix * p; }`,
  fragmentShader: /* glsl */`varying vec2 vQ; varying vec3 vC; uniform float uDunst;
void main() { float r = length( vQ ); if ( r > 1.0 ) discard; float w = 1.0 - r, a = atan( vQ.y, vQ.x ); float g = exp( - r * r * 42.0 ) + ( 0.075 + 0.075 * uDunst ) * w * w * w + 0.09 * w * w * pow( abs( cos( a * 3.0 + 0.5 ) ), 40.0 ) * exp( - r * 2.5 );
	gl_FragColor = vec4( vC * g, 1.0 ); }` });
export class Schein {
  constructor(scene, cap, o = {}) { const q = new THREE.PlaneGeometry(2, 2), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); this.cap = cap; this.n = 0; const at = (k, s) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * s), s); if (!o.fest) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; }; this.A = at('iA', 4); this.B = at('iB', 4); this.C = at('iC', 3); g.instanceCount = 0; this.g = g; const m = this.m = new THREE.Mesh(g, material()); m.frustumCulled = false; m.renderOrder = 6; m.castShadow = m.receiveShadow = false; m.layers.set(4); if (o.refl) m.layers.enable(2); scene.add(m); }
  begin() { this.n = 0; }
  add(x, y, z, size, dx, dy, dz, buendel, r, g, b) { if (this.n >= this.cap) return; const i = this.n++; this.A.setXYZW(i, x, y, z, size); this.B.setXYZW(i, dx, dy, dz, buendel); this.C.setXYZ(i, r, g, b); }
  end() { const n = this.n; this.g.instanceCount = n; this.m.visible = n > 0; if (!n) return; for (const a of [this.A, this.B, this.C]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } }
}
