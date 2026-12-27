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
