// Figuren-Material: Farbpalette je Person, Stoff-/Haut-/Haarstruktur im Shader
import * as THREE from 'three';
import { patch } from './mat.js';
export const PN = 20; // Anzahl Palettenplätze, siehe tools/people.mjs (H)
const ROUGH = [.52, .38, .5, .12, .1, .08, .85, .85, .88, .6, .8, .55, .3, .7, .6, .6, .56, .06, .8, .35];
export const PAL_DEFAULT = { skin: 0xc98d6b, lip: 0xa8584c, hair: 0x2a1b12, eye: 0xe9e6e0, iris: 0x4a3420, pupil: 0x050505, top: 0x3a4a5a, top2: 0xd8d4c8, pants: 0x2b3546, shoe: 0x33302e, sole: 0xd0cdc4, belt: 0x2a1c12, metal: 0xb8bcc0, accent: 0xb03a2e, brow: 0x2a1b12, lash: 0x120c0a, stubble: 0xb27a5c, glass: 0x0a0c10, inner: 0x1a1c20, reflect: 0xdfe6d8 };
export const PAL_KEYS = Object.keys(PAL_DEFAULT);
export function palette(o = {}) {
  const c = { ...PAL_DEFAULT, ...o }, t = new THREE.Color(), s = new THREE.Color(c.skin), h = new THREE.Color(c.hair);
  if (!o.lip) c.lip = '#' + s.clone().lerp(t.set(0x8a2f2f), 0.32).multiplyScalar(0.86).getHexString(); if (!o.brow) c.brow = '#' + h.clone().multiplyScalar(0.7).getHexString(); if (!o.stubble) c.stubble = '#' + s.clone().lerp(h, c.beard ?? 0.16).getHexString();
  return PAL_KEYS.map((k, i) => { t.set(c[k]); return new THREE.Vector4(t.r, t.g, t.b, ROUGH[i]); });
}
export function personMaterial(pal, vm = false) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.7, sheen: 1, sheenRoughness: 0.55, sheenColor: new THREE.Color(0.08, 0.08, 0.08), specularIntensity: 0.6 });
  m.userData.uPc = { value: pal };
  return patch(m, {
    vm,
    key: 'person', uniforms: { uPc: m.userData.uPc },
    vPars: `attribute vec4 aMat; uniform vec4 uPc[${PN}]; flat varying int vM; varying vec4 vPal; varying float vAo; varying vec3 vBP; varying vec3 vBN;`,
    vMain: 'vM = int( aMat.x + 0.5 ); vPal = uPc[ vM ]; vAo = 0.34 + 0.66 * pow( aMat.y / 255.0, 0.62 ); vBP = position; vBN = normal;',
    fPars: /* glsl */`flat varying int vM; varying vec4 vPal; varying float vAo; varying vec3 vBP; varying vec3 vBN;
float triN( float s, int ch ) { vec3 w = abs( vBN ); w /= w.x + w.y + w.z; vec4 a = texture2D( uNoise, vBP.zy * s ) * w.x + texture2D( uNoise, vBP.xz * s ) * w.y + texture2D( uNoise, vBP.xy * s ) * w.z; return ch == 0 ? a.r : ch == 1 ? a.g : a.b; }`,
    fColor: /* glsl */`diffuseColor.rgb = vPal.rgb; ccAO = mix( 0.3, 1.0, vAo ) * 1.4; float ccH = 0.5; bool ccSkin = vM == 0 || vM == 1 || vM == 16; bool ccHair = vM == 2 || vM == 14;
if ( ccSkin ) { ccH = triN( 6.0, 2 ); float b = triN( 1.3, 0 ); diffuseColor.rgb *= 0.94 + 0.12 * ccH; diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 1.12, 0.86, 0.8 ), smoothstep( 0.45, 0.8, b ) * 0.55 ); diffuseColor.rgb *= mix( vec3( 0.8, 0.58, 0.52 ), vec3( 1.0 ), smoothstep( 0.0, 0.7, vAo ) ); }
else if ( ccHair ) { vec3 w = pow( abs( vBN ), vec3( 3.0 ) ); w /= w.x + w.y + w.z; ccH = texture2D( uNoise, vec2( vBP.z * 5.0, vBP.y * 0.35 ) ).b * w.x + texture2D( uNoise, vec2( vBP.x * 5.0, vBP.z * 0.35 ) ).b * w.y + texture2D( uNoise, vec2( vBP.x * 5.0, vBP.y * 0.35 ) ).b * w.z; diffuseColor.rgb *= 0.62 + 0.8 * ccH; }
else if ( vM == 6 || vM == 7 || vM == 8 || vM == 13 ) { ccH = triN( 9.0, 2 ); float wv = 0.5 + 0.5 * sin( ( vBP.y + vBP.x * 0.6 ) * 1400.0 ); diffuseColor.rgb *= ( 0.82 + 0.36 * ccH ) * ( vM == 8 ? 0.93 + 0.14 * wv : 1.0 ) * ( 0.9 + 0.25 * triN( 1.1, 0 ) ); diffuseColor.rgb *= mix( 0.6, 1.0, vAo ); }`,
    fRough: 'roughnessFactor = vPal.a; metalnessFactor = vM == 12 ? 0.9 : 0.0; if ( ccSkin ) roughnessFactor += ( ccH - 0.5 ) * 0.25; if ( ccHair ) roughnessFactor = 0.38 + 0.4 * ccH;',
    fNormal: /* glsl */`if ( vM != 3 && vM != 4 && vM != 5 && vM != 17 ) { float dd = ccSkin ? 0.35 : ccHair ? 1.6 : 0.9; vec3 dpx = dFdx( vWPos ), dpy = dFdy( vWPos ); float hx = dFdx( ccH ), hy = dFdy( ccH ); vec3 nw = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz ); vec3 r1 = cross( dpy, nw ), r2 = cross( nw, dpx ); float det = dot( dpx, r1 ); vec3 gr = sign( det ) * ( hx * r1 + hy * r2 ); float fd = 1.0 / ( 1.0 + length( vViewPosition ) * 0.25 ); nw = normalize( max( abs( det ), 1e-9 ) * nw - 0.0011 * dd * fd * gr ); normal = normalize( ( viewMatrix * vec4( nw, 0.0 ) ).xyz ); }`,
    fEmis: 'if ( vM == 19 ) totalEmissiveRadiance += diffuseColor.rgb * uNight * 0.12;',
    fMat: 'if ( ccSkin ) { material.sheenColor = vec3( 0.16, 0.05, 0.03 ); } else if ( vM == 3 || vM == 4 || vM == 5 || vM == 17 ) material.sheenColor = vec3( 0.0 );',
  });
}
