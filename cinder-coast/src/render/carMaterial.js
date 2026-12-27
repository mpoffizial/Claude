// Fahrzeug-Material: ein Shader für Lack, Glas, Chrom, Lichter usw. (Material-Nummer je Vertex, siehe tools/carkit.mjs)
import * as THREE from 'three';
import { patch } from './mat.js';
// [r,g,b, Rauheit, Metall, Klarlack]
const P = [
  [1, 1, 1, .42, .25, 1], [.012, .016, .02, .05, 0, 1], [.018, .018, .02, .5, 0, .15], [.78, .79, .8, .14, 1, 0], [.75, .8, .85, .08, .6, 1], [.3, .008, .008, .16, 0, 1],
  [.5, .17, .01, .16, 0, 1], [.008, .008, .009, .75, 0, 0], [1, 1, 1, .42, .25, 1], [.004, .004, .004, .9, 0, 0], [.85, .9, .95, .15, 0, 1], [.7, .75, .8, .03, 1, 0],
  [.022, .022, .023, .86, 0, 0], [.52, .53, .55, .24, 1, .3], [.2, .2, .21, .4, 1, 0], [.7, .7, .7, .2, 0, 1], [.03, .034, .04, .1, .3, 1], [.05, .048, .046, .8, 0, 0],
  [.75, .75, .7, .5, 0, .3], [.03, .08, .5, .15, 0, 1], [.5, .02, .02, .15, 0, 1], [.22, .1, .045, .5, 0, .4], [.02, .02, .022, .55, 0, .2], [1, 1, 1, .42, .25, 1], [1, 1, 1, .42, .25, 1],
];
const pal = P.map(p => new THREE.Vector4(p[0], p[1], p[2], p[3])), pal2 = P.map(p => new THREE.Vector2(p[4], p[5]));
export function carMaterial({ glass = false, interiorView = false } = {}) {
  const m = new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: 0.04, side: THREE.DoubleSide, transparent: glass, depthWrite: !glass, envMapIntensity: 1 });
  return patch(m, {
    key: 'car' + (glass ? 'g' : ''),
    uniforms: { uPal: { value: pal }, uPal2: { value: pal2 } },
    vPars: /* glsl */`attribute vec4 aMat; attribute vec3 iCol; attribute vec3 iCol2; attribute vec4 iState; attribute vec4 iState2;
uniform vec4 uPal[${P.length}]; uniform vec2 uPal2[${P.length}]; flat varying int vM; varying vec4 vPal; varying vec2 vPal2; varying float vAo; varying vec3 vLP; varying vec4 vSt; varying vec4 vSt2;`,
    vMain: /* glsl */`vM = int( aMat.x + 0.5 ); vPal = uPal[ vM ]; vPal2 = uPal2[ vM ]; vAo = aMat.y / 255.0; vLP = position; vSt = iState; vSt2 = iState2;
if ( vM == 0 || vM == 23 || vM == 24 ) vPal.rgb = iCol; if ( vM == 8 || ( vM == 23 && ( iState2.z == 1.0 || iState2.z == 3.0 ) ) || ( vM == 24 && iState2.z >= 2.0 ) ) vPal.rgb = iCol2;`,
    fPars: /* glsl */`flat varying int vM; varying vec4 vPal; varying vec2 vPal2; varying float vAo; varying vec3 vLP; varying vec4 vSt; varying vec4 vSt2;`,
    fColor: /* glsl */`diffuseColor.rgb = vPal.rgb; ccAO = vAo; float ccDirt = 0.0; bool ccBack = ! gl_FrontFacing;
bool ccPaint = vM == 0 || vM == 8 || vM == 23 || vM == 24;
if ( ccPaint ) { float bake = vSt2.y; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.02, 0.017, 0.015 ), bake );
	ccDirt = vSt2.x * smoothstep( 0.9, 0.2, vLP.y ) * ( 0.5 + 0.7 * texture2D( uNoise, vLP.zy * 0.7 ).r ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.16, 0.13, 0.1 ), clamp( ccDirt, 0.0, 0.8 ) ); }
if ( vM == 22 ) { float gx = step( 0.35, fract( vLP.y * 28.0 ) ); diffuseColor.rgb = mix( vec3( 0.004 ), vec3( 0.045 ), gx ); }
if ( ccBack ) { diffuseColor.rgb = vM == 1 ? vec3( 0.01 ) : vec3( 0.035, 0.034, 0.033 ); ccAO = 0.35; }
${glass ? 'float ccFr = 0.0; diffuseColor.a = ccBack ? 0.12 : 0.62; if ( vSt2.y > 0.5 ) discard;' : ''}`,
    fRough: /* glsl */`roughnessFactor = vPal.a; metalnessFactor = vPal2.x; if ( ccPaint ) { roughnessFactor = mix( roughnessFactor, 0.95, max( vSt2.y, ccDirt ) ); metalnessFactor *= 1.0 - max( vSt2.y, ccDirt ); }
if ( ccBack ) { roughnessFactor = 0.9; metalnessFactor = 0.0; }`,
    fEmis: /* glsl */`if ( ! ccBack && vSt2.y < 0.5 ) {
	if ( vM == 4 ) totalEmissiveRadiance += vec3( 1.0, 0.93, 0.8 ) * vSt.x * 26.0; if ( vM == 10 ) totalEmissiveRadiance += vec3( 0.85, 0.95, 1.0 ) * ( 0.5 + vSt.x * 6.0 );
	if ( vM == 5 ) totalEmissiveRadiance += vec3( 1.0, 0.02, 0.01 ) * ( 0.02 + vSt.x * 0.9 + vSt.y * 6.0 );
	if ( vM == 6 ) totalEmissiveRadiance += vec3( 1.0, 0.36, 0.02 ) * ( vLP.x > 0.0 ? vSt.z : vSt.w ) * 7.0;
	if ( vM == 19 ) totalEmissiveRadiance += vec3( 0.05, 0.2, 1.0 ) * vSt2.w * step( 0.5, fract( uTime * 2.2 + step( 0.0, vLP.x ) * 0.5 ) ) * step( 0.4, fract( uTime * 13.0 ) ) * 22.0; if ( vM == 20 ) totalEmissiveRadiance += vec3( 1.0, 0.05, 0.03 ) * vSt2.w * step( 0.5, fract( uTime * 2.2 + step( 0.0, vLP.x ) * 0.5 + 0.5 ) ) * 16.0; }
totalEmissiveRadiance += ccL * 0.12 * pow( 1.0 - abs( dot( normalize( vViewPosition ), normal ) ), 3.0 );`,
    fMat: /* glsl */`material.clearcoat *= ccBack ? 0.0 : vPal2.y * ( 1.0 - max( vSt2.y, ccDirt ) );`,
    fEnd: glass ? /* glsl */`{ float fr = pow( 1.0 - saturate( abs( dot( normal, geometryViewDir ) ) ), 4.0 ); diffuseColor.a = ccBack ? 0.1 : mix( diffuseColor.a, 1.0, fr ); }` : '',
  });
}
// Instanzierte Hülle um eine Karosserie: eigene Farben und Lichtzustände je Fahrzeug
export function carInstanced(geo, mat, cap) {
  const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]);
  const mk = (n, s) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
  mk('iCol', 3); mk('iCol2', 3); mk('iState', 4); mk('iState2', 4);
  const im = new THREE.InstancedMesh(g, mat, cap); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.count = 0;
  return im;
}
