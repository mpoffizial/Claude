// Waffen-Material: Oberfläche je Vertex-Materialnummer (siehe tools/weapons.mjs: G)
import * as THREE from 'three';
import { patch } from './mat.js';
// [r,g,b,Rauheit], Metall
const P = [[.42, .43, .45, .3, 1], [.055, .056, .06, .42, .7], [.03, .031, .034, .62, 0], [.24, .11, .045, .42, 0], [.02, .02, .021, .9, 0], [.75, .5, .18, .25, 1], [.85, .62, .03, .45, 0], [.02, .035, .04, .04, .1], [1, .05, .02, .4, 0], [.003, .003, .003, .95, 0], [.16, .17, .13, .6, .1], [.5, .03, .02, .4, .1], [.85, .85, .8, .5, 0], [.5, .46, .38, .95, 0], [.62, .64, .67, .16, 1], [.02, .16, .17, .3, 0]];
export const WEAPON_PAINTS = { oliv: 0x3a3d2c, sand: 0xa08a62, basalt: 0x2a2926, lagune: 0x1f6f72, schwefel: 0xd8c41a, glut: 0xb0381c, schaum: 0xd8d5ca };
export function weaponMaterial(paint = 0x3a3d2c, opt = {}) {
  const pal = P.map(p => new THREE.Vector4(p[0], p[1], p[2], p[3])), met = P.map(p => p[4]), c = new THREE.Color(paint); pal[10].set(c.r, c.g, c.b, 0.55);
  const m = new THREE.MeshStandardMaterial({ envMapIntensity: 1 }); m.userData.pal = pal;
  return patch(m, {
    vm: opt.fp,
    key: 'weapon' + (opt.fp ? 'fp' : ''), uniforms: { uGp: { value: pal }, uGm: { value: met } },
    vPars: `attribute vec4 aMat; uniform vec4 uGp[${P.length}]; uniform float uGm[${P.length}]; flat varying int vM; varying vec4 vPal; varying float vMe; varying float vAo; varying vec3 vBP;`,
    vMain: 'vM = int( aMat.x + 0.5 ); vPal = uGp[ vM ]; vMe = uGm[ vM ]; vAo = aMat.y / 255.0; vBP = position;',
    fPars: 'flat varying int vM; varying vec4 vPal; varying float vMe; varying float vAo; varying vec3 vBP;',
    fColor: /* glsl */`diffuseColor.rgb = vPal.rgb; ccAO = mix( 0.2, 1.0, vAo ); float gn = texture2D( uNoise, vBP.zy * 7.0 ).b * 0.6 + texture2D( uNoise, vBP.zy * vec2( 1.3, 20.0 ) + vBP.x * 9.0 ).g * 0.4;
if ( vM == 3 ) { float r = texture2D( uNoise, vec2( vBP.z * 1.1, vBP.y * 9.0 + vBP.x * 7.0 ) ).b; diffuseColor.rgb *= 0.55 + 0.95 * r; } else if ( vM == 2 || vM == 4 || vM == 13 ) diffuseColor.rgb *= 0.8 + 0.4 * gn; else if ( vM == 10 || vM == 1 ) { float wear = smoothstep( 0.63, 0.75, gn ) * smoothstep( 0.55, 1.0, vAo ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.3 ), wear * 0.35 ); }`,
    fRough: 'roughnessFactor = clamp( vPal.a + ( gn - 0.5 ) * 0.3, 0.03, 1.0 ); metalnessFactor = vMe;',
    fEmis: 'if ( vM == 8 ) totalEmissiveRadiance += vec3( 4.0, 0.2, 0.05 ); if ( vM == 15 ) totalEmissiveRadiance += vec3( 0.1, 0.9, 0.85 ) * 1.2;',
  });
}
