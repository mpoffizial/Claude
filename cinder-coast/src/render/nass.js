// Regen und Nässe im Bild.
// Vorbild: verkleinerte Kopie des letzten Bildes mit Tiefe. Nasse Böden suchen darin den gespiegelten Strahl (Shader CC_VOR in mat.js),
// deshalb stehen Häuser, Autos, Menschen und Lampen als senkrecht verwischte Spiegelbilder auf dem Asphalt.
import * as THREE from 'three';
import { U } from './mat.js';

const EB = 7; // Ebenen 0…6: jede halbiert Breite und Höhe, die Tiefe behält den nächsten Punkt
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }';
const pass = (fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + fs, uniforms, depthTest: false, depthWrite: false });
const leer = () => { const t = new THREE.DataTexture(new Float32Array([0, 0, 0, 0]), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
const A = new THREE.Vector3(), B = new THREE.Vector3(), MA = new THREE.Matrix4(), NUL = new THREE.Vector3();
const RW = 42, HOCH = 15, TIEF = 60; // Regenkarte: halbe Breite, Höhe über und Tiefe unter der Kamera in Metern

// Regenkarte: feste Dinge (Ebene 5), aus der Richtung gesehen, aus der der Regen fällt. Was darin verdeckt ist, bleibt trocken.
export class Regenkarte {
  constructor(eng) {
    this.eng = eng; const l = this.l = new THREE.DirectionalLight(0xffffff, 1), c = l.shadow.camera; l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.autoUpdate = false; Object.assign(c, { left: -RW, right: RW, top: RW, bottom: -RW, near: 0.5, far: HOCH + TIEF }); c.updateProjectionMatrix(); c.userData.cascade = 1; this.t = 2 * RW / 1024;
    this.cam = new THREE.PerspectiveCamera(); this.pos = new THREE.Vector3(1e9, 0, 0); this.dir = new THREE.Vector3(); this.glas = []; this.an = 0;
    // three zeichnet Schattenkarten nur innerhalb eines laufenden Bildes: Ein leeres Hilfsbild stößt die Karte an
    const h = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ colorWrite: false, depthTest: false, depthWrite: false })); h.frustumCulled = false; h.onBeforeRender = r => { r.shadowMap.needsUpdate = true; r.shadowMap.render([l], eng.scene, this.cam); }; this.hilf = new THREE.Scene(); this.hilf.add(h);
    const t = this.leer = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: true, stencilBuffer: false }); t.depthTexture = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType); t.depthTexture.format = THREE.DepthFormat; t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter; const r = eng.r, a = r.getRenderTarget(); r.setRenderTarget(t); r.clear(); r.setRenderTarget(a); U.uReS.value = t.depthTexture;
  }
  // einmal nach dem Aufbau der Welt: alles Feste, was Schatten wirft, hält auch Regen ab; glas: Vordächer aus Glas
  merke(scene, glas = []) { scene.traverse(o => { if (o.isMesh && o.castShadow) o.layers.enable(5); }); this.glas = glas; for (const g of glas) g.layers.enable(5); }
  update(f) {
    const e = this.eng, r = e.r, g = U.uReg.value, an = U.uWet.value > 0.01 && e.q.shadow > 0; if (!an) { g.w = 0; this.pos.x = 1e9; return; }
    // Böen treiben Regen auch unter Dächer; die Karte bleibt fast senkrecht, sonst lägen lange trockene Streifen hinter Hochhäusern
    const w = U.uWind.value; A.set(-w.x * 0.5, 10.5, -w.y * 0.5).normalize(); this.an++; if (this.pos.distanceTo(f) > 5 || this.dir.dot(A) < 0.9996 || this.an > 900) {
      this.an = 0; this.pos.copy(f); this.dir.copy(A); const l = this.l, t = this.t; MA.lookAt(A, NUL, THREE.Object3D.DEFAULT_UP); const m = MA.elements, a = f.x * m[0] + f.y * m[1] + f.z * m[2], b = f.x * m[4] + f.y * m[5] + f.z * m[6], da = Math.round(a / t) * t - a, db = Math.round(b / t) * t - b; B.copy(f); B.x += m[0] * da + m[4] * db; B.y += m[1] * da + m[5] * db; B.z += m[2] * da + m[6] * db; l.target.position.copy(B); l.position.copy(B).addScaledVector(A, HOCH); l.updateMatrixWorld(); l.target.updateMatrixWorld();
      const c = this.cam, s = r.shadowMap, au = s.autoUpdate; c.fov = 60; c.position.copy(f); c.quaternion.copy(e.cam.quaternion); c.updateMatrixWorld(); c.layers.set(5); for (const q of this.glas) q.castShadow = true; l.shadow.needsUpdate = true; s.autoUpdate = false; const ziel = r.getRenderTarget(); r.setRenderTarget(this.leer); r.render(this.hilf, e.qc); r.setRenderTarget(ziel); s.autoUpdate = au; for (const q of this.glas) q.castShadow = false; U.uReS.value = l.shadow.map.depthTexture; U.uReM.value.copy(l.shadow.matrix);
    }
    g.set(A.x, A.y, A.z, 1);
  }
}

export class Vorbild {
  constructor(eng) {
    this.eng = eng; this.gut = false; this.w = this.h = 0; this.vp = new THREE.Matrix4(); this.p = new THREE.Vector3(1e9, 0, 0); this.f = new THREE.Vector3(); U.uVor.value = this.leer = leer();
    // Alpha: 1 / Entfernung entlang der Blickachse, Himmel 0, Boden negativ (steht keinem Spiegelstrahl im Weg). Auf Ebenen im Raum verläuft dieser Wert im Bild gerade.
    this.m0 = pass(/* glsl */`uniform sampler2D tA, tDepth; uniform vec2 uNF; void main() { float d = texture2D( tDepth, vUv ).x; vec4 q = texture2D( tA, vUv ); vec3 c = q.rgb; float bo = texelFetch( tA, ivec2( vUv * vec2( textureSize( tA, 0 ) ) ), 0 ).a; if ( ! ( c.x + c.y + c.z < 1e5 ) ) c = vec3( 0.0 ); gl_FragColor = vec4( min( c, vec3( 30.0 ) ), d > 0.99999 ? 0.0 : ( uNF.y - d * ( uNF.y - uNF.x ) ) / ( uNF.x * uNF.y ) * ( bo < 0.97 ? -1.0 : 1.0 ) ); }`, { tA: { value: null }, tDepth: { value: null }, uNF: { value: new THREE.Vector2() } });
    this.m1 = pass(/* glsl */`uniform sampler2D tA; uniform vec2 uPx; void main() { ivec2 i = ivec2( gl_FragCoord.xy ) * 2; float k = max( max( texelFetch( tA, i, 0 ).a, texelFetch( tA, i + ivec2( 1, 0 ), 0 ).a ), max( texelFetch( tA, i + ivec2( 0, 1 ), 0 ).a, texelFetch( tA, i + ivec2( 1, 1 ), 0 ).a ) ); vec3 c = textureLod( tA, vUv + uPx, 0.0 ).rgb + textureLod( tA, vUv - uPx, 0.0 ).rgb + textureLod( tA, vUv + vec2( uPx.x, - uPx.y ), 0.0 ).rgb + textureLod( tA, vUv + vec2( - uPx.x, uPx.y ), 0.0 ).rgb; gl_FragColor = vec4( c * 0.25, k ); }`, { tA: { value: null }, uPx: { value: new THREE.Vector2() } });
  }
  groesse(w, h) {
    w = Math.ceil(w / 128) * 64; h = Math.ceil(h / 128) * 64; if (w === this.w && h === this.h) return; this.t?.dispose(); this.w = w; this.h = h; this.gut = false; if (!w) { this.t = null; U.uVor.value = this.leer; return; }
    this.t = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }); this.t.texture.anisotropy = 16; this.t.texture.mipmaps = Array.from({ length: EB }, (_, i) => ({ width: w >> i, height: h >> i }));
    // unveränderlicher Speicher: nur so darf eine Ebene gezeichnet werden, während die nächstfeinere gelesen wird
    const r = this.eng.r, gl = r.getContext(), p = r.properties, tex = gl.createTexture(); r.state.activeTexture(gl.TEXTURE0); r.state.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, EB, gl.RGBA16F, w, h); p.get(this.t.texture).__webglTexture = tex; p.get(this.t).__hasExternalTextures = true; r.setRenderTarget(this.t, 0, 0); p.get(this.t).__hasExternalTextures = false;
  }
  // vor dem Hauptbild: Spiegelungen einschalten, wenn das letzte Bild zur Kamera passt
  vorher(c) {
    const e = this.eng, an = this.an = e.q.nass > 0 && U.uWet.value > 0.02; c.getWorldDirection(A); const nah = this.gut && this.p.distanceTo(c.position) < 4 && this.f.dot(A) > 0.86; U.uVorP.value.set(this.w, this.h, an && nah ? 1 : 0, [0, 26, 44, 64][e.q.nass || 0]); U.uVorQ.value.x = c.projectionMatrix.elements[5] * 0.5 * this.h; U.uVorQ.value.y = 1 / Math.max(e.scene.environmentIntensity ?? 1, 0.05); U.uVorM.value.copy(this.vp); if (!an && this.t) this.groesse(0, 0);
  }
  // nach dem Hauptbild (Waffe und Hände noch nicht gezeichnet): Kopie und Ebenen anlegen
  nachher(c) {
    U.uVorP.value.z = 0; if (!this.an) return; const e = this.eng, r = e.r, gl = r.getContext(), q = e.quad; this.groesse(e.w, e.h); const t = this.t, v = t.viewport; this.m0.uniforms.tA.value = e.rt.texture; this.m0.uniforms.tDepth.value = e.rt.depthTexture; this.m0.uniforms.uNF.value.set(c.near, c.far);
    U.uVor.value = this.leer; q.material = this.m0; v.set(0, 0, this.w, this.h); r.setRenderTarget(t, 0, 0); r.render(e.qs, e.qc); const tex = r.properties.get(t.texture).__webglTexture, stufe = (a, b) => { r.state.activeTexture(gl.TEXTURE0); r.state.bindTexture(gl.TEXTURE_2D, tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_BASE_LEVEL, a); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAX_LEVEL, b); };
    q.material = this.m1; this.m1.uniforms.tA.value = t.texture; for (let i = 1; i < EB; i++) { stufe(i - 1, i - 1); this.m1.uniforms.uPx.value.set(1 / (this.w >> (i - 1)), 1 / (this.h >> (i - 1))); v.set(0, 0, this.w >> i, this.h >> i); r.setRenderTarget(t, 0, i); r.render(e.qs, e.qc); }
    stufe(0, EB - 1); v.set(0, 0, this.w, this.h); this.m1.uniforms.tA.value = null; U.uVor.value = t.texture; this.vp.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.p.copy(c.position); c.getWorldDirection(this.f); this.gut = true;
  }
}
