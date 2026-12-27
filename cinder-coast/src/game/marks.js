// Zielmarken in der Welt: Lichtsäule mit kreisenden Glutbögen; Ringe für Rennen
import * as THREE from 'three';
import { U, GLSL_COMMON } from '../render/mat.js';
import { hyp, TAU } from '../core/math.js';
void GLSL_COMMON;
const VS = 'varying vec2 vU; varying vec3 vW; void main() { vU = uv; vec4 w = modelMatrix * vec4( position, 1.0 ); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }';
const mat = (fs, o = {}) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uT: U.uTime, uC: { value: new THREE.Color(o.col || 0xf2e205) }, uA: { value: 1 } }, vertexShader: VS, fragmentShader: fs });
const PILLAR = 'uniform float uT, uA; uniform vec3 uC; varying vec2 vU; void main() { float h = 1.0 - vU.y; float s = 0.5 + 0.5 * sin( vU.x * 75.4 + uT * 1.6 ); float rise = fract( vU.y * 2.5 - uT * 0.45 + step( 0.5, fract( vU.x * 6.0 ) ) * 0.5 ); float a = h * h * ( 0.22 + 0.13 * s ) + h * smoothstep( 0.9, 1.0, rise ) * 0.35 + smoothstep( 0.94, 1.0, h ) * 0.9; gl_FragColor = vec4( uC * a * uA * 1.6, 1.0 ); }';
const RING = 'uniform float uT, uA; uniform vec3 uC; varying vec2 vU; void main() { float a = fract( vU.x * 3.0 + uT * 0.12 ); float seg = smoothstep( 0.02, 0.06, a ) * ( 1.0 - smoothstep( 0.62, 0.66, a ) ); float e = 1.0 - abs( vU.y - 0.5 ) * 2.0; gl_FragColor = vec4( uC * seg * smoothstep( 0.0, 0.4, e ) * uA * 2.2, 1.0 ); }';
const cyl = new THREE.CylinderGeometry(1, 1, 1, 40, 1, true); cyl.translate(0, 0.5, 0); const ring = new THREE.RingGeometry(0.86, 1.06, 56, 1); { const p = ring.attributes.position, u = ring.attributes.uv; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getY(i), p.getX(i)) / TAU + 0.5, r = hyp(p.getX(i), p.getY(i)); u.setXY(i, a, r > 0.95 ? 1 : 0); } } ring.rotateX(-Math.PI / 2); const gate = new THREE.TorusGeometry(1, 0.045, 10, 48);
export class Marks {
  constructor(G) { this.G = G; this.list = []; }
  // o: {x,y,z,r,col,kind 'saeule'|'tor',yaw,h,icon,label,edge,blip}
  add(o) { const m = { r: 1.4, col: 0xf2e205, kind: 'saeule', ...o, on: true }; m.g = new THREE.Group(); if (m.kind === 'tor') { m.a = mat('uniform float uA; uniform vec3 uC; varying vec2 vU; void main() { gl_FragColor = vec4( uC * uA * 2.4, 1.0 ); }', m); const t = new THREE.Mesh(gate, m.a); t.scale.setScalar(m.r); t.position.y = m.r * 0.55; m.g.add(t); m.b = m.a; } else if (m.kind !== 'nur') { m.a = mat(PILLAR, m); m.b = mat(RING, m); const p = new THREE.Mesh(cyl, m.a); p.scale.set(m.r, m.h || 2.6, m.r); const q = new THREE.Mesh(ring, m.b); q.scale.set(m.r, 1, m.r); q.position.y = 0.05; m.g.add(p, q); } for (const c of m.g.children) { c.frustumCulled = true; c.renderOrder = 4; } this.place(m, m.x, m.y, m.z, m.yaw); this.G.scene.add(m.g); m.remove = () => this.remove(m); this.list.push(m); return m; }
  place(m, x, y, z, yaw = 0) { m.x = x; m.y = y; m.z = z; m.g.position.set(x, y, z); m.g.rotation.y = yaw; }
  remove(m) { if (!m || m.gone) return; m.gone = true; this.G.scene.remove(m.g); m.a?.dispose(); m.b?.dispose(); const i = this.list.indexOf(m); if (i >= 0) this.list.splice(i, 1); }
  inside(m, R) { const P = this.G.player, y = P.veh ? P.veh.y : P.y; return hyp(P.x - m.x, P.z - m.z) < (R || m.r) + (P.veh ? 1.2 : 0.2) && Math.abs(y - m.y) < 5; }
  update() { const c = this.G.cam.position; for (const m of this.list) { const d = hyp(c.x - m.x, c.z - m.z); m.d = d; m.g.visible = !this.off && m.on && !m.hide && d < 420; const a = Math.min(1, Math.max(0.15, d / 6)); if (m.a) m.a.uniforms.uA.value = a; if (m.b) m.b.uniforms.uA.value = 1; } }
}
