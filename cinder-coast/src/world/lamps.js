// Laternenlicht: alle festen Lichtquellen werden einmal von oben in eine Karte gemalt (Farbe + Bodenhöhe)
import * as THREE from 'three';
import { U } from '../render/mat.js';
import { BRIDGE } from './layout.js';
export const lampList = []; // {x, z, r, c:[r,g,b], k}
export const addLight = (x, z, r, c, k = 1) => { const l = { x, z, r, c, k, on: 1 }; lampList.push(l); return l; };
const RECT = [-1010, -1010, 2020, 2020];
export class LampMap {
  constructor(renderer, terrain) {
    this.r = renderer; const S = 1024, o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.a = new THREE.WebGLRenderTarget(S, S, o); this.b = new THREE.WebGLRenderTarget(S, S, { ...o, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cam = new THREE.OrthographicCamera(RECT[0], RECT[0] + RECT[2], RECT[1] + RECT[3], RECT[1], -1, 1); // z wächst mit v
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.g = g;
    this.mat = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'attribute vec4 iP; attribute vec3 iC; varying vec2 vQ; varying vec3 vC; void main(){ vQ = position.xy; vC = iC; gl_Position = projectionMatrix * viewMatrix * vec4( iP.xy + position.xy * iP.z, 0.0, 1.0 ); }', fragmentShader: 'varying vec2 vQ; varying vec3 vC; void main(){ float d = dot( vQ, vQ ); if ( d > 1.0 ) discard; float a = 1.0 - d; gl_FragColor = vec4( vC * 1.25 * a * a * pow( 1.0 + d * 7.0, - 1.35 ), 0.0 ); }' });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh);
    // Brückendeck als eigene Höhe
    const P = [], I = []; const e = BRIDGE.edge.pts; e.forEach((p, i) => { const a = e[Math.max(0, i - 1)], b = e[Math.min(e.length - 1, i + 1)], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz), w = 13; P.push(p[0] - dz / l * w, p[2] + dx / l * w, p[1], p[0] + dz / l * w, p[2] - dx / l * w, p[1]); if (i) I.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2); }); const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); bg.setIndex(I);
    this.bm = new THREE.Mesh(bg, new THREE.ShaderMaterial({ depthTest: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor, transparent: true, vertexShader: 'varying float vH; void main(){ vH = position.z; gl_Position = projectionMatrix * viewMatrix * vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying float vH; void main(){ gl_FragColor = vec4( 0.0, 0.0, 0.0, vH ); }' })); this.bm.frustumCulled = false; this.sb = new THREE.Scene(); this.sb.add(this.bm);
    this.cp = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tA: { value: this.a.texture }, tH: { value: terrain.tex }, uHR: { value: terrain.rect }, uR: { value: new THREE.Vector4(...RECT) } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: 'varying vec2 vUv; uniform sampler2D tA, tH; uniform vec4 uHR, uR; void main(){ vec2 p = uR.xy + vUv * uR.zw; gl_FragColor = vec4( texture2D( tA, vUv ).rgb, texture2D( tH, ( p - uHR.xy ) * uHR.zw ).r ); }' })); this.cp.frustumCulled = false; this.sp = new THREE.Scene(); this.sp.add(this.cp);
    U.uLampMap.value = this.b.texture; U.uLampRect.value.set(RECT[0], RECT[1], 1 / RECT[2], 1 / RECT[3]); this.dirty = true;
  }
  bake() {
    this.dirty = false; const L = lampList.filter(l => l.on), n = L.length, A = new Float32Array(n * 4), C = new Float32Array(n * 3); L.forEach((l, i) => { A.set([l.x, l.z, l.r, 0], i * 4); C.set(l.c.map(v => v * l.k), i * 3); }); this.g.setAttribute('iP', new THREE.InstancedBufferAttribute(A, 4)); this.g.setAttribute('iC', new THREE.InstancedBufferAttribute(C, 3)); this.g.instanceCount = n;
    const r = this.r, ac = r.autoClear, t = r.getRenderTarget(); r.autoClear = false; r.setClearColor(0, 0); r.setRenderTarget(this.a); r.clear(); r.render(this.sc, this.cam); r.setRenderTarget(this.b); r.clear(); r.render(this.sp, this.cam); r.render(this.sb, this.cam); r.setRenderTarget(t); r.autoClear = ac;
  }
  update() { if (this.dirty) this.bake(); }
}
