// Drehende Rotoren mit Bewegungsunschärfe: Statt einzelner Blätter wird der Anteil gezeigt, den sie während einer Belichtung an jeder Stelle verdecken
import * as THREE from 'three';
import { std } from './mat.js';
// Instanzdaten: iRa = Drehwinkel, überstrichener Winkel, Radius, Blattzahl; iRb = Blatttiefe, Kegelwinkel, Deckkraft, Wurzelradius
export class Rotorscheibe {
  constructor(scene, cap = 24) {
    const nr = 10, na = 72, p = [], n = [], u = [], I = []; for (let i = 0; i <= nr; i++) for (let k = 0; k <= na; k++) { const r = i / nr, a = k / na * Math.PI * 2; p.push(Math.sin(a), r, Math.cos(a)); n.push(0, 1, 0); u.push(r, k / na); } for (let i = 0; i < nr; i++) for (let k = 0; k < na; k++) { const a = i * (na + 1) + k, b = a + na + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(I);
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); for (const q of [this.a, this.b]) q.setUsage(THREE.DynamicDrawUsage); g.setAttribute('iRa', this.a); g.setAttribute('iRb', this.b);
    const m = std({ color: 0xffffff, roughness: 0.55, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide }, {
      key: 'rotor', vPars: 'attribute vec4 iRa; attribute vec4 iRb; varying vec3 vRo; flat varying vec4 vRa; flat varying vec2 vRb;',
      vMain: 'float ccR = mix( iRb.w, iRa.z, position.y ); transformed = vec3( position.x * ccR, ccR * iRb.y * ( 0.55 + 0.45 * position.y ), position.z * ccR ); vRo = vec3( position.x * ccR, position.z * ccR, ccR ); vRa = iRa; vRb = iRb.xz;',
      fPars: 'varying vec3 vRo; flat varying vec4 vRa; flat varying vec2 vRb; float ccRb( float a, float b, float c, float h ) { return max( 0.0, min( b, c + h ) - max( a, c - h ) ); }',
      fColor: /* glsl */`float rr = length( vRo.xy ), te = 6.2831853 / vRa.w, th = mod( atan( vRo.x, vRo.y ) - vRa.x + 0.5 * te, te ) - 0.5 * te, dl = max( vRa.y, 0.02 ), hb = vRb.x * 0.5 / max( rr, 0.05 ), al = 0.0;
for ( int i = - 1; i < 2; i ++ ) al += ccRb( th - dl * 0.5, th + dl * 0.5, float( i ) * te, hb ); al = min( al / dl, 1.0 );
float cv = abs( dot( normalize( vViewPosition ), normalize( vNormal ) ) ); al *= 1.0 + 0.13 * sqrt( max( 0.0, 1.0 - cv * cv ) ) / max( cv, 0.012 ); al *= smoothstep( vRa.z, vRa.z - 0.012, rr ) * vRb.y;
float q = rr / vRa.z, sp = step( 0.945, q ) * step( q, 0.965 ); diffuseColor.rgb = mix( vec3( 0.020, 0.020, 0.021 ), vec3( 0.62 ), sp ); diffuseColor.a = clamp( al, 0.0, 0.96 ); if ( diffuseColor.a < 0.002 ) discard;`,
    });
    this.m = new THREE.InstancedMesh(g, m, cap); this.m.frustumCulled = false; this.m.count = 0; this.m.visible = false; this.m.renderOrder = 4; this.m.castShadow = false; this.m.receiveShadow = false; this.cap = cap; this.n = 0; scene.add(this.m);
  }
  begin() { this.n = 0; }
  add(M, winkel, weit, R, blaetter, tiefe, kegel, stark, wurzel) { if (this.n >= this.cap) return; const i = this.n++, a = this.a.array, b = this.b.array, k = i * 4; this.m.instanceMatrix.array.set(M.elements, i * 16); a[k] = winkel; a[k + 1] = weit; a[k + 2] = R; a[k + 3] = blaetter; b[k] = tiefe; b[k + 1] = kegel; b[k + 2] = stark; b[k + 3] = wurzel; }
  end() { const m = this.m; m.count = this.n; m.visible = this.n > 0; if (this.n) { m.instanceMatrix.needsUpdate = true; this.a.needsUpdate = true; this.b.needsUpdate = true; } }
}
