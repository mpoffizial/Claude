// Fahrzeug-Material: ein Shader für Lack, Glas, Chrom, Lichter usw. (Material-Nummer je Vertex, siehe tools/carkit.mjs)
import * as THREE from 'three';
import { patch } from './mat.js';
// [r,g,b, Rauheit, Metall, Klarlack]
const P = [
  [1, 1, 1, .42, .25, 1], [.012, .016, .02, .05, 0, 1], [.018, .018, .02, .5, 0, .15], [.78, .79, .8, .14, 1, 0], [.75, .8, .85, .08, .6, 1], [.3, .008, .008, .16, 0, 1],
  [.5, .17, .01, .16, 0, 1], [.008, .008, .009, .75, 0, 0], [1, 1, 1, .42, .25, 1], [.004, .004, .004, .9, 0, 0], [.85, .9, .95, .15, 0, 1], [.7, .75, .8, .03, 1, 0],
  [.022, .022, .023, .86, 0, 0], [.52, .53, .55, .24, 1, .3], [.2, .2, .21, .4, 1, 0], [.7, .7, .7, .2, 0, 1], [.03, .034, .04, .1, .3, 1], [.05, .048, .046, .8, 0, 0],
  [.75, .75, .7, .5, 0, .3], [.03, .08, .5, .15, 0, 1], [.5, .02, .02, .15, 0, 1], [.22, .1, .045, .5, 0, .4], [.02, .02, .022, .55, 0, .2], [1, 1, 1, .42, .25, 1], [1, 1, 1, .42, .25, 1],
  // 25 Klavierlack, 26 klare Abdeckung, 27 Leder, 28 Teppich, 29 Bildschirm, 30 Alu, 31 Bremsscheibe, 32 Reifenflanke, 33 Kunststoff innen, 34 Dachhimmel, 35 Reflektor rot, 36 Bremssattel, 37 Kabel, 38 Rotglas, 39 Reflektor klar, 40 Reifenlauffläche, 41 Felge dunkel
  [.006, .006, .007, .07, 0, 1], [.5, .52, .55, .03, 0, 1], [.034, .031, .029, .52, 0, .12], [.018, .018, .02, .97, 0, 0], [.004, .005, .006, .08, 0, 1], [.6, .61, .63, .3, 1, 0], [.4, .4, .41, .28, 1, 0], [.02, .02, .021, .72, 0, 0], [.022, .022, .024, .62, 0, 0], [.3, .29, .27, .96, 0, 0], [.42, .014, .012, .16, .5, .6], [.34, .015, .012, .32, .2, .8], [.01, .01, .01, .7, 0, 0], [.32, .006, .006, .04, 0, 1], [.72, .74, .77, .1, 1, .4], [.021, .021, .022, .84, 0, 0], [.045, .046, .05, .32, .7, .8],
];
export const GLAS = m => m === 1 || m === 26 || m === 38;
const pal = P.map(p => new THREE.Vector4(p[0], p[1], p[2], p[3])), pal2 = P.map(p => new THREE.Vector2(p[4], p[5]));
export function carMaterial({ glass = false, interiorView = false } = {}) {
  const m = new THREE.MeshPhysicalMaterial({ clearcoat: 1, clearcoatRoughness: 0.04, side: THREE.DoubleSide, transparent: glass, depthWrite: !glass, envMapIntensity: 1 });
  return patch(m, {
    key: 'car' + (glass ? 'g' : ''),
    uniforms: { uPal: { value: pal }, uPal2: { value: pal2 }, uIn: { value: new THREE.Vector4( 1.05, 0, 0, 0 ) } },
    vPars: /* glsl */`attribute vec4 aMat; attribute vec3 iCol; attribute vec3 iCol2; attribute vec4 iState; attribute vec4 iState2; attribute vec4 iD0; attribute vec4 iD1; attribute vec4 iD2; attribute vec4 iD3; varying float vDt;
uniform vec4 uPal[${P.length}]; uniform vec2 uPal2[${P.length}]; flat varying int vM; varying vec4 vPal; varying vec2 vPal2; varying float vAo; varying vec3 vLP; varying vec4 vSt; varying vec4 vSt2;
void ccD1( vec4 d, vec3 p, inout vec3 o, inout float a ) { float k = abs( d.x ); if ( k < 0.002 ) return; vec3 r = p - d.yzw; float f = exp( - dot( r, r ) * 1.75 ); vec3 q = d.x > 0.0 ? vec3( 0.0, - 0.14, - sign( d.w ) ) : vec3( - sign( d.y ), - 0.1, 0.0 ); float c = sin( p.x * 14.0 + p.y * 19.0 ) * sin( p.z * 16.0 + p.y * 9.0 + p.x * 5.0 ); o += q * k * f * ( 0.78 + 0.42 * c ); a += k * f; }
vec3 ccDent( vec3 p, out float a ) { vec3 o = vec3( 0.0 ); a = 0.0; ccD1( iD0, p, o, a ); ccD1( iD1, p, o, a ); ccD1( iD2, p, o, a ); ccD1( iD3, p, o, a ); return o; }`,
    vNormal: /* glsl */`float ccDa = 0.0; vec3 ccDo = vec3( 0.0 ); if ( abs( iD0.x ) + abs( iD1.x ) + abs( iD2.x ) + abs( iD3.x ) > 0.002 ) { ccDo = ccDent( position, ccDa ); if ( ccDa > 0.004 ) { vec3 t1 = normalize( cross( objectNormal, vec3( 0.31, 0.9, 0.23 ) ) ), t2 = cross( objectNormal, t1 ); float q; vec3 a = t1 * 0.05 + ccDent( position + t1 * 0.05, q ) - ccDo, b = t2 * 0.05 + ccDent( position + t2 * 0.05, q ) - ccDo; vec3 n = cross( a, b ); objectNormal = normalize( n ) * sign( dot( n, objectNormal ) + 1e-5 ); } }`,
    vMain: /* glsl */`transformed += ccDo; vDt = ccDa; float ccLv = mod( iState2.z, 8.0 ); vM = int( aMat.x + 0.5 ); vPal = uPal[ vM ]; vPal2 = uPal2[ vM ]; vAo = aMat.y / 255.0; vLP = position; vSt = iState; vSt2 = iState2;
if ( vM == 0 || vM == 23 || vM == 24 ) vPal.rgb = iCol; if ( vM == 8 || ( vM == 23 && ( ccLv == 1.0 || ccLv == 3.0 ) ) || ( vM == 24 && ccLv >= 2.0 ) ) vPal.rgb = iCol2;`,
    fPars: /* glsl */`uniform vec4 uIn; varying float vDt; float ccCrk = 0.0; vec3 ccVor( vec2 p ) { vec2 i = floor( p ), f = fract( p ); float a = 9.0, b = 9.0, id = 0.0; for ( int y = -1; y < 2; y ++ ) for ( int x = -1; x < 2; x ++ ) { vec2 g = vec2( float( x ), float( y ) ), o = vec2( hash2( i + g ), hash2( i + g + 17.3 ) ); float d = length( g + o - f ); if ( d < a ) { b = a; a = d; id = hash2( i + g + 5.1 ); } else if ( d < b ) b = d; } return vec3( a, b - a, id ); }
flat varying int vM; varying vec4 vPal; varying vec2 vPal2; varying float vAo; varying vec3 vLP; varying vec4 vSt; varying vec4 vSt2;`,
    fColor: /* glsl */`diffuseColor.rgb = vPal.rgb; ccAO = vAo; float ccDirt = 0.0; bool ccBack = ! gl_FrontFacing;
bool ccPaint = vM == 0 || vM == 8 || vM == 23 || vM == 24;
if ( ccPaint ) { float bake = vSt2.y; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.02, 0.017, 0.015 ), bake );
	ccDirt = vSt2.x * smoothstep( 0.9, 0.2, vLP.y ) * ( 0.5 + 0.7 * texture2D( uNoise, vLP.zy * 0.7 ).r ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.16, 0.13, 0.1 ), clamp( ccDirt, 0.0, 0.8 ) ); }
if ( vM == 22 ) { float gx = step( 0.35, fract( vLP.y * 28.0 ) ); diffuseColor.rgb = mix( vec3( 0.004 ), vec3( 0.045 ), gx ); }
// Reifen: Profilrillen quer, Flanke mit Ringen und erhabener Schrift
if ( vM == 40 || vM == 32 ) { float rr = length( vLP.yz ), an = atan( vLP.y, vLP.z ), fw = fwidth( an ) * 11.0;
	if ( vM == 40 ) { float t = an * 11.14 + abs( vLP.x ) * 7.0 * sign( vLP.x ); float g = smoothstep( 0.10 + fw * 0.5, 0.06, abs( fract( t ) - 0.5 ) ) * smoothstep( 0.028, 0.034, abs( vLP.x ) ), g2 = smoothstep( 0.05, 0.02, abs( fract( t * 3.0 + 0.25 ) - 0.5 ) ) * 0.4 * smoothstep( 0.3, 0.05, fw ); ccAO *= 1.0 - 0.75 * max( g, g2 ); diffuseColor.rgb *= 1.0 - 0.7 * max( g, g2 ); }
	else { float q = ( rr - 0.262 ) / 0.040, b = 0.0; float rg = smoothstep( 0.0012, 0.0003, abs( fract( ( rr - 0.24 ) * 160.0 ) - 0.5 ) / 160.0 ) * step( 0.312, rr ); float sec = mod( an + 0.7, 3.14159265 ); if ( q > 0.0 && q < 1.0 && sec < 1.35 ) { vec2 c = vec2( sec * 21.0, q * 5.0 ); vec2 id = floor( vec2( c.x, 0.0 ) ), lp = vec2( fract( c.x ) * 4.0, c.y ); float on = step( lp.x, 3.0 ) * step( 0.35, hash2( vec2( floor( min( lp.x, 5.0 - lp.x ) ), floor( abs( lp.y - 2.5 ) + 0.5 ) ) + id.x * 7.3 ) ) * step( 0.12, hash1( id.x * 3.7 + 1.0 ) ); b = on; } diffuseColor.rgb *= 1.0 + b * 0.55 - rg * 0.35; ccAO *= 1.0 - rg * 0.4; } }
if ( vM == 31 ) { float rr = length( vLP.yz ), an = atan( vLP.y, vLP.z ) * 5.7296, id = floor( an ), k = 0.0; for ( int i = 0; i < 3; i ++ ) { vec2 q = vec2( ( fract( an ) - 0.2 - 0.3 * float( i ) ) * rr / 5.7296, rr - 0.112 - 0.024 * float( i ) ); k = max( k, smoothstep( 0.0036, 0.0028, length( q ) ) ); } diffuseColor.rgb *= ( 1.0 - 0.93 * k ) * ( 0.86 + 0.14 * sin( rr * 5200.0 ) * smoothstep( 0.0012, 0.0004, fwidth( rr ) ) ) * mix( vec3( 1.0 ), vec3( 0.75, 0.6, 0.5 ), smoothstep( 0.171, 0.176, rr ) + smoothstep( 0.099, 0.094, rr ) ); }
if ( ccBack ) { float hd = smoothstep( 0.0, 0.12, vLP.y - uIn.x ); float st = 0.86 + 0.14 * step( 0.12, fract( vLP.y * 7.0 ) ); diffuseColor.rgb = vM == 1 ? vec3( 0.01 ) : mix( vec3( 0.055, 0.053, 0.052 ) * st, vec3( 0.3, 0.29, 0.27 ), hd ) * ( 1.0 - 0.8 * vSt2.y ); ccAO = 0.75; }
if ( ccPaint && vDt > 0.03 ) { float sc = smoothstep( 0.6, 0.72, texture2D( uNoise, vLP.zy * vec2( 0.9, 2.3 ) + vLP.x ).g + vDt * 0.5 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.16, 0.155, 0.15 ), sc * smoothstep( 0.03, 0.14, vDt ) * 0.8 ); }
if ( vM == 1 && ( vSt2.z > 7.5 || vDt > 0.09 ) ) { vec2 q = abs( vLP.x ) > 0.62 ? vLP.zy : vLP.xy; vec3 v = ccVor( q * 13.0 ), w = ccVor( q * 4.5 + 3.0 ); if ( w.z < ( vSt2.z > 7.5 ? 0.4 : 0.12 ) ) discard; ccCrk = max( smoothstep( 0.1, 0.02, v.y ), smoothstep( 0.05, 0.01, w.y ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.55, 0.6, 0.6 ), 0.12 + ccCrk * 0.7 ); }
${glass ? 'float ccFr = 0.0; diffuseColor.a = vM == 26 ? 0.06 : vM == 38 ? 0.62 : ccBack ? 0.12 : 0.55; diffuseColor.a = mix( diffuseColor.a, 0.85, ccCrk ); if ( vSt2.y > 0.5 ) discard;' : ''}`,
    fRough: /* glsl */`roughnessFactor = vPal.a; metalnessFactor = vPal2.x; if ( ccPaint ) { roughnessFactor = mix( roughnessFactor, 0.95, max( vSt2.y, ccDirt ) ); metalnessFactor *= 1.0 - max( vSt2.y, ccDirt ); }
if ( ccBack ) { roughnessFactor = 0.9; metalnessFactor = 0.0; }`,
    fEmis: /* glsl */`if ( ! ccBack && vSt2.y < 0.5 ) {
	if ( vM == 4 ) totalEmissiveRadiance += vec3( 1.0, 0.93, 0.8 ) * vSt.x * 26.0 * step( vDt, 0.1 ); if ( vM == 10 ) totalEmissiveRadiance += vec3( 0.85, 0.95, 1.0 ) * ( 0.5 + vSt.x * 6.0 );
	if ( vM == 5 ) totalEmissiveRadiance += vec3( 1.0, 0.02, 0.01 ) * ( 0.02 + vSt.x * 0.9 + vSt.y * 6.0 );
	if ( vM == 6 ) totalEmissiveRadiance += vec3( 1.0, 0.36, 0.02 ) * ( vLP.x > 0.0 ? vSt.z : vSt.w ) * 7.0;
	if ( vM == 19 ) totalEmissiveRadiance += vec3( 0.05, 0.2, 1.0 ) * vSt2.w * step( 0.5, fract( uTime * 2.2 + step( 0.0, vLP.x ) * 0.5 ) ) * step( 0.4, fract( uTime * 13.0 ) ) * 22.0; if ( vM == 20 ) totalEmissiveRadiance += vec3( 1.0, 0.05, 0.03 ) * vSt2.w * step( 0.5, fract( uTime * 2.2 + step( 0.0, vLP.x ) * 0.5 + 0.5 ) ) * 16.0; }
totalEmissiveRadiance += ccL * 0.12 * pow( 1.0 - abs( dot( normalize( vViewPosition ), normal ) ), 3.0 );`,
    fMat: /* glsl */`material.clearcoat *= ccBack ? 0.0 : vPal2.y * ( 1.0 - max( vSt2.y, ccDirt ) );`,
    fEnd: glass ? /* glsl */`{ float fr = pow( 1.0 - saturate( abs( dot( normal, geometryViewDir ) ) ), 4.0 ); diffuseColor.a = ccBack ? 0.1 : mix( diffuseColor.a, 1.0, vM == 26 ? fr * 0.7 : fr ); if ( ccCrk > 0.0 ) diffuseColor.a = max( diffuseColor.a, ccCrk * 0.8 ); }` : '',
  });
}
// Instanzierte Fahrzeuge: mehrere Netze (Karosserie, Glas) teilen sich dieselben Instanzdaten
const ATT = [['iCol', 3], ['iCol2', 3], ['iState', 4], ['iState2', 4], ['iD0', 4], ['iD1', 4], ['iD2', 4], ['iD3', 4]];
export class CarPool {
  constructor(scene, parts, cap, plain = false) { this.cap = cap; this.n = 0; this.a = {}; this.im = new THREE.InstancedBufferAttribute(new Float32Array(cap * 16), 16); this.im.setUsage(THREE.DynamicDrawUsage); if (!plain) for (const [k, s] of ATT) { const a = this.a[k] = new THREE.InstancedBufferAttribute(new Float32Array(cap * s), s); a.setUsage(THREE.DynamicDrawUsage); }
    this.meshes = parts.map(([geo, mat, o = {}]) => { const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); for (const k in this.a) g.setAttribute(k, this.a[k]); const m = new THREE.InstancedMesh(g, mat, 1); m.instanceMatrix = this.im; m.frustumCulled = false; m.count = 0; m.visible = false; m.castShadow = o.cast !== false; m.receiveShadow = true; m.renderOrder = o.order || 0; if (o.refl) m.layers.enable(2); m.onBeforeShadow = (r, q, cam, sc) => { const c = sc.userData.cascade ?? 0; m.count = c === 0 ? this.n0 : c === 1 ? this.n1 : this.n; }; m.onAfterShadow = () => { m.count = this.n; }; scene.add(m); return m; }); this.n0 = this.n1 = 0; }
  // Reihenfolge im Puffer: erst nahe Schattenkaskade, dann mittlere, dann der Rest
  mark(i) { if (i) this.n1 = this.n; else this.n0 = this.n1 = this.n; }
  begin() { this.n = 0; }
  add(mat, v) { if (this.n >= this.cap) return; const i = this.n++; this.im.array.set(mat.elements, i * 16); if (!v) return; const A = this.a; A.iCol.array.set(v.col, i * 3); A.iCol2.array.set(v.col2, i * 3); A.iState.array.set(v.st, i * 4); A.iState2.array.set(v.st2, i * 4); for (let k = 0; k < 4; k++) A['iD' + k].array.set(v.dents[k], i * 4); }
  end() { const n = this.n; for (const m of this.meshes) { m.count = n; m.visible = n > 0; } if (!n) return; for (const a of [this.im, ...Object.values(this.a)]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } }
}
// einfache Variante für die Modell-Werkstatt
export function carInstanced(geo, mat, cap) { const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); for (const [n, s] of ATT) g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(cap * s), s)); const im = new THREE.InstancedMesh(g, mat, cap); im.frustumCulled = false; im.count = 0; return im; }
