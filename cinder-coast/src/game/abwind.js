// Rotorabwind über Wasser und losem Boden: flacher Ring aus feinem Nebel oder Staub, der strahlenförmig nach außen zieht und am Rand hochrollt
import * as THREE from 'three';
import { U, GLSL_COMMON } from '../render/mat.js';
const NA = 80, NR = 16, NL = 5;
export class Abwind {
  constructor(G) {
    const g = new THREE.BufferGeometry(), P = [], I = [], w = NR + 1; for (let l = 0; l < NL; l++) for (let i = 0; i <= NA; i++) for (let j = 0; j <= NR; j++) P.push(i / NA, j / NR, l); for (let l = 0; l < NL; l++) for (let i = 0; i < NA; i++) for (let j = 0; j < NR; j++) { const a = l * (NA + 1) * w + i * w + j, b = a + w; I.push(a, b, a + 1, b, b + 1, a + 1); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    const f = G.fx.mat.uniforms; this.u = { ...U, uAmb: f.uAmb, uSunCol2: f.uSunCol2, uO: { value: new THREE.Vector4() }, uN: { value: new THREE.Vector4(0, 0, 4.9, 0) }, uC: { value: new THREE.Color(1, 1, 1) } };
    // uO Ort + Stärke, uN Bodenneigung x/z, Rotorradius, 1 = Wasser
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, uniforms: this.u,
      vertexShader: /* glsl */`uniform float uTime; uniform sampler2D uNoise; uniform vec4 uO, uN; varying vec4 vQ; varying vec3 vW; varying float vH;
void main() { float a = position.x, q = position.y, l = position.z, an = a * 6.2831853, r = uN.z * ( 0.6 + 2.5 * q ) * ( 1.0 + 0.05 * l ); float n = textureLod( uNoise, vec2( a * 3.0 + l * 0.27, q * 0.42 - uTime * 0.5 + l * 0.41 ), 1.0 ).r, m = textureLod( uNoise, vec2( a * 7.0 + l * 0.61, q * 0.9 - uTime * 0.95 ), 1.0 ).g;
	vH = ( 0.05 + 0.34 * l ) * pow( q, 0.8 ) * ( 0.1 + 1.5 * n + 0.7 * m ) * ( 0.45 + 0.55 * uO.w ) * ( 1.0 + 0.9 * smoothstep( 0.45, 0.8, q ) ); vec2 d = vec2( sin( an ), cos( an ) ) * r; vW = uO.xyz + vec3( d.x, dot( d, uN.xy ) + 0.05 + vH, d.y ); vQ = vec4( a, r, q, l ); gl_Position = projectionMatrix * viewMatrix * vec4( vW, 1.0 ); }`,
      fragmentShader: /* glsl */`${GLSL_COMMON} varying vec4 vQ; varying vec3 vW; varying float vH; uniform vec3 uAmb, uSunCol2, uC; uniform vec4 uO, uN;
void main() { float l = vQ.w, t = uTime, a = vQ.x + t * 0.012; float n = texture2D( uNoise, vec2( a * 5.0 + l * 0.31, vQ.y * 0.042 - t * 0.36 ) ).r, f = texture2D( uNoise, vec2( a * 13.0 + l * 0.73, vQ.y * 0.095 - t * 0.82 ) ).g, d = texture2D( uNoise, vec2( a * 29.0 + l * 0.17, vQ.y * 0.24 - t * 2.0 ) ).b;
	float m = n * 0.42 + f * 0.36 + d * 0.22, e = smoothstep( 0.0, 0.2, vQ.z ) * smoothstep( 1.0, 0.3, vQ.z ); vec3 D = vW - cameraPosition; float dl = length( D ); D /= dl; float o = smoothstep( 0.40, 0.74, m ) * e * uO.w * ( 0.62 - 0.09 * l ); o = 1.0 - exp( - o * 0.62 / max( abs( D.y ), 0.16 ) ); o *= smoothstep( 0.4, 4.0, dl ); o = min( o, 0.7 ); if ( o < 0.004 ) discard;
	float fw = pow( max( dot( D, uSunDir ), 0.0 ), 5.0 ); vec3 c = uC * ( uAmb * ( 0.85 + 0.3 * f ) + uSunCol2 * ( 0.45 + 0.25 * d + ( 0.4 + 0.8 * uN.w ) * fw ) + ccLamp( vW, vec3( 0.0, 1.0, 0.0 ) ) * 0.5 ); gl_FragColor = vec4( ccFog( c, vW ) * o, o ); }` });
    this.mesh = new THREE.Mesh(g, this.m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.visible = false; G.scene.add(this.mesh); this.k = 0;
  }
  // je Bild: Ort, Neigung, Radius, Dichte 0…1, Farbe; ohne W klingt der Ring ab
  update(W, dt) { const z = W ? W.dicht : 0; this.k += (z - this.k) * Math.min(1, dt * (z > this.k ? 2.2 : 1.3)); if (W) { this.u.uO.value.set(W.x, W.y, W.z, 0); this.u.uN.value.set(W.nx, W.nz, W.R, W.w ? 1 : 0); this.u.uC.value.setRGB(...W.c); } this.u.uO.value.w = this.k; this.mesh.visible = this.k > 0.015; }
}
