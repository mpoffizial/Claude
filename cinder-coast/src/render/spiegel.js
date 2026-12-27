// Lokale Spiegelung: kleine Würfelkarte rund um den Spieler, je Bild eine Seite erneuert.
// Lack, Scheiben, Metall und nasse Straßen zeigen dadurch die Häuser und Bäume der Umgebung statt nur Himmel.
import * as THREE from 'three';
import { U } from './mat.js';
export const SPIEGEL_LAGE = 3; // Layer: was in der Spiegelkarte zu sehen ist
const S = [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[0, 1, 0], [0, 0, -1]], [[0, -1, 0], [0, 0, 1]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]]];
export class Spiegel {
  constructor(sky) { this.sky = sky; this.n = 0; this.f = 0; this.t = 0; this.pos = new THREE.Vector3(1e9, 0, 0); this.neu = new THREE.Vector3(); this.y0 = 0; this.cams = S.map(([d, u]) => { const c = new THREE.PerspectiveCamera(-90, 1, 0.35, 1600); c.layers.set(SPIEGEL_LAGE); c.up.set(...u); c.lookAt(...d); c.updateMatrixWorld(); c.matrixWorldAutoUpdate = false; return c; }); }
  groesse(n) { if (n === this.n) return; this.n = n; for (const t of this.rt || []) t.dispose(); this.rt = null; U.uProbeP.value.w = 0; U.uProbe.value = null; this.f = 0; this.pos.set(1e9, 0, 0); if (n) this.rt = [0, 1].map(() => new THREE.WebGLCubeRenderTarget(n, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter })); U.uProbeB.value.z = n ? Math.log2(n) : 0; }
  seite(eng, i) { const r = eng.r, t = this.rt[0], c = this.cams[i], e = c.matrixWorld.elements; e[12] = this.neu.x; e[13] = this.neu.y; e[14] = this.neu.z; c.position.copy(this.neu); c.matrixWorldInverse.copy(c.matrixWorld).invert(); t.texture.generateMipmaps = i === 5; r.setRenderTarget(t, i); r.render(eng.scene, c); }
  update(eng, p, boden, force) {
    const n = eng.q.probe || 0; this.groesse(n); if (!n || (eng.r.shadowMap.enabled && eng.lights.some(l => !l.shadow.map))) return; // erst wenn die Schattenkarten einmal gerechnet sind
    const weit = this.pos.distanceTo(p) > 30, alle = force || weit; this.t++; if (!alle && n < 100 && this.t % 2) return; const r = eng.r, sc = eng.scene, au = sc.matrixWorldAutoUpdate, disc = this.sky.u.uSunDisc.value; r.shadowMap.autoUpdate = false; sc.matrixWorldAutoUpdate = false; this.sky.u.uSunDisc.value = 0; if (alle) { sc.updateMatrixWorld(); this.f = 0; } const auto = r.autoClear; r.autoClear = true;
    for (let k = alle ? 6 : 1; k > 0; k--) { if (this.f === 0) { this.neu.copy(p); this.y1 = boden; } this.seite(eng, this.f); if (++this.f === 6) { this.f = 0; this.rt.reverse(); this.pos.copy(this.neu); U.uProbe.value = this.rt[1].texture; U.uProbeP.value.set(this.neu.x, this.neu.y, this.neu.z, 1); U.uProbeB.value.x = this.y1; } }
    r.setRenderTarget(null); this.sky.u.uSunDisc.value = disc; sc.matrixWorldAutoUpdate = au; r.shadowMap.autoUpdate = true; r.autoClear = auto;
  }
}

// Rückspiegel in der Fahrersicht: eine Kamera am Heck blickt nach hinten, alle drei Spiegel holen sich daraus ihre Blickrichtung
export const uRueck = { uMirT: { value: null }, uMirM: { value: new THREE.Matrix4() }, uMirOn: { value: 0 }, uMirN: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uMirR: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uMirQ: { value: new THREE.Vector4() } };
const A = new THREE.Vector3(), B = new THREE.Vector3(), Q = new THREE.Quaternion();
export class Rueck {
  constructor() { this.cam = new THREE.PerspectiveCamera(20, 2.645, 0.25, 900); this.cam.matrixWorldAutoUpdate = false; this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.n = 0; this.on = false; this.t = 0; this.gerade = false; }
  groesse(n, ms) { if (n === this.n) return; this.n = n; this.rt?.dispose(); this.rt = n ? new THREE.WebGLRenderTarget(n, Math.round(n / 2.645), { type: THREE.HalfFloatType, samples: ms, depthBuffer: true }) : null; uRueck.uMirT.value = this.rt?.texture || null; this.neu = 1; }
  // Kamera stellen: v = eigener Wagen, auge = Augpunkt im Wagen, sp = Spiegelmitten [links, rechts, innen] im Wagen, heck = Heckscheibe vorhanden
  stell(G, v, auge, sp, heck) {
    const n = G.set.v.mirror === false ? 0 : G.eng.q.mir ?? 640; this.on = !!(v && sp && n); uRueck.uMirOn.value = 0; if (!this.on) { if (!v) this.neu = 1; return; } this.groesse(n, G.eng.q.msaa ? 4 : 0);
    const c = this.cam, h = v.rb.h, H = v.meta.H; Q.setFromRotationMatrix(v.mat); v.local(0, H * 0.74, -h[2] - 0.25, A); c.position.copy(A); c.quaternion.copy(Q); c.rotateX(-0.035); c.updateMatrix(); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrixWorld).invert(); this.pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm);
    // Spiegelebenen: so gestellt, dass die Mitte jeweils gerade nach hinten (außen leicht nach außen) zeigt
    for (let i = 0; i < 3; i++) { const m = sp[i], w = i === 0 ? 0.115 : i === 1 ? -0.115 : 0; if (!m) { uRueck.uMirN.value[i].set(0, 0, 0, 0); continue; } B.set(auge[0] - m[0], auge[1] - m[1], auge[2] - m[2]).normalize(); A.set(Math.sin(w), i < 2 ? -0.02 : 0.004, -Math.cos(w)).normalize(); uRueck.uMirR.value[i].set(A.x, A.y, A.z, 0); B.add(A).normalize(); const N = uRueck.uMirN.value[i]; N.set(B.x, B.y, B.z, i === 2 ? 1 : 1.55); A.applyQuaternion(Q); uRueck.uMirR.value[i].set(A.x, A.y, A.z, 0); A.set(B.x, B.y, B.z).applyQuaternion(Q); N.x = A.x; N.y = A.y; N.z = A.z; }
    A.set(1, 0, 0).applyQuaternion(Q); uRueck.uMirQ.value.set(A.x, A.y, A.z, heck ? 1 : 0); this.on = true; uRueck.uMirOn.value = this.neu ? 0 : 1; }
  render(eng, sky) {
    this.gerade = false; if (!this.on || !this.rt || (eng.r.shadowMap.enabled && eng.lights.some(l => !l.shadow.map))) return; this.t++; if (!this.neu && this.t % 2) return; this.gerade = true; const r = eng.r, sc = eng.scene, au = sc.matrixWorldAutoUpdate, auto = r.autoClear, c = this.cam;
    uRueck.uMirOn.value = 0; uRueck.uMirT.value = null; r.shadowMap.autoUpdate = false; if (this.neu) sc.updateMatrixWorld(); sc.matrixWorldAutoUpdate = false; r.autoClear = true; r.setRenderTarget(this.rt); r.render(sc, c); r.setRenderTarget(null); sc.matrixWorldAutoUpdate = au; r.shadowMap.autoUpdate = true; r.autoClear = auto;
    uRueck.uMirT.value = this.rt.texture; uRueck.uMirM.value.copy(c.projectionMatrix).multiply(this.pm.extractRotation(c.matrixWorldInverse)); uRueck.uMirOn.value = 1; this.neu = 0; }
}
