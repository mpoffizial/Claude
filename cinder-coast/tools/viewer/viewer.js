import * as THREE from 'three';
import { U } from '../../src/render/mat.js';
import { Sky, sunTransmit, skyColor } from '../../src/world/sky.js';
import { noiseTexture } from '../../src/render/textures.js';
import { decode, toGeometry } from '../../src/render/models.js';
import { carMaterial, carInstanced, GLAS } from '../../src/render/carMaterial.js';
import { std } from '../../src/render/mat.js';
import { personMaterial, palette } from '../../src/render/personMaterial.js';
import { weaponMaterial } from '../../src/render/weaponMaterial.js';

const W = 1500, H = 1000;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.style.margin = 0; document.body.append(r.domElement);
r.shadowMap.enabled = true; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.62;
U.uNoise.value = noiseTexture();
const scene = new THREE.Scene(), sky = new Sky(r); scene.add(sky.dome);
const sunLight = new THREE.DirectionalLight(0xffffff, 3); sunLight.castShadow = true; sunLight.shadow.mapSize.set(2048, 2048); Object.assign(sunLight.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 60 }); sunLight.shadow.normalBias = 0.02; scene.add(sunLight, sunLight.target);
export function setSun(el, az = 0.8, haze = 1) {
  const s = [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)]; U.uSunDir.value.set(...s); sky.sunDir.set(...s); sky.haze = haze; sky.renderLut();
  const t = sunTransmit(s[1], haze); U.uSunCol.value.setRGB(...t); sunLight.color.setRGB(...t); sunLight.intensity = 9.5; sunLight.position.set(...s).multiplyScalar(30);
  const f = [0, 1, 2].map(i => (skyColor([1, 0.03, 0], s, haze)[i] + skyColor([-1, 0.03, 0], s, haze)[i] + skyColor([0, 0.03, 1], s, haze)[i] + skyColor([0, 0.03, -1], s, haze)[i]) / 4); U.uFogCol.value.setRGB(...f); U.uFogSun.value.setRGB(...f);
  sky.renderEnv(scene);
}
const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 48).rotateX(-Math.PI / 2), std({ color: 0x5a5a5c, roughness: 0.9 })); ground.receiveShadow = true; scene.add(ground);
const cam = new THREE.PerspectiveCamera(32, 1.5, 0.05, 200);
const grp = new THREE.Group(); scene.add(grp);
window.V = { THREE,
  THREE, scene, cam, grp, r, setSun, U, decode, toGeometry, std, personMaterial, palette, weaponMaterial,
  car(m, o = {}) {
    const d = decode(m), body = carInstanced(toGeometry(d, v => !GLAS(v)), carMaterial(), 1), glass = carInstanced(toGeometry(d, GLAS), carMaterial({ glass: true }), 1);
    for (const im of [body, glass]) { im.count = 1; im.setMatrixAt(0, o.m ? new THREE.Matrix4().fromArray(o.m) : new THREE.Matrix4().makeRotationY(o.yaw || 0).setPosition(o.x || 0, o.y || 0, o.z || 0)); const a = im.geometry.attributes; a.iCol.setXYZ(0, ...(o.col || [0.35, 0.02, 0.02])); a.iCol2.setXYZ(0, ...(o.col2 || [0.02, 0.02, 0.02])); a.iState.setXYZW(0, o.light || 0, o.brake || 0, 0, 0); a.iState2.setXYZW(0, o.dirt || 0, 0, o.liv || 0, o.siren || 0); grp.add(im); }
    body.castShadow = true; body.receiveShadow = true; glass.renderOrder = 2;
    if (o.wh) { const wd = decode(o.wh), n = o.wheels.length, wi = carInstanced(toGeometry(wd), carMaterial(), n); wi.count = n; wi.castShadow = wi.receiveShadow = true; const q = new THREE.Object3D(); o.wheels.forEach(([x, y, z, R, w = 1], i) => { q.position.set((o.x || 0) + x, y, (o.z || 0) + z); q.rotation.set(0.3 * i, x < 0 ? Math.PI : 0, 0, 'YXZ'); q.scale.set(w, R / 0.335, R / 0.335); q.updateMatrix(); wi.setMatrixAt(i, q.matrix); wi.geometry.attributes.iCol.setXYZ(i, 1, 1, 1); }); grp.add(wi); }
    else if (o.wheels) for (const [x, y, z, R] of o.wheels) { const w = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 0.24, 40).rotateZ(Math.PI / 2), std({ color: 0x0c0c0d, roughness: 0.85 })); const h = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.68, R * 0.68, 0.25, 30).rotateZ(Math.PI / 2), std({ color: 0x8a8c90, roughness: 0.25, metalness: 1 })); for (const q of [w, h]) { q.position.set((o.x || 0) + x, y, (o.z || 0) + z); q.castShadow = true; grp.add(q); } }
  },
  mesh(m, mat, p = [0, 0, 0]) { const o = new THREE.Mesh(toGeometry(decode(m)), mat); o.position.set(...p); o.castShadow = o.receiveShadow = true; grp.add(o); return o; },
  clear() { grp.clear(); },
  sheet(views) { // mehrere Ansichten in ein Bild
    const n = views.length, cols = n > 4 ? 3 : n > 1 ? 2 : 1, rows = Math.ceil(n / cols), w = W / cols, h = H / rows; r.setScissorTest(true);
    views.forEach((v, i) => { const x = (i % cols) * w, y = H - (Math.floor(i / cols) + 1) * h; r.setViewport(x, y, w, h); r.setScissor(x, y, w, h); cam.aspect = w / h; cam.fov = v.fov || 32; cam.updateProjectionMatrix(); cam.position.set(...v.p); cam.lookAt(...v.t); r.render(scene, cam); }); r.setScissorTest(false);
  },
};
setSun(0.6);
window.ready = true;
