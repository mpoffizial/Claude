// Belichtung wie bei einer Kamera: Aus dem fertigen Lichtbild wird die mittlere Helligkeit gemessen (Bildmitte zählt mehr; Himmel, Lampen und alles näher als anderthalb Meter weniger),
// daraus folgt träge ein Zuschlag in Blendenstufen auf die Grundbelichtung aus Tageszeit und Wetter. Alles bleibt auf der Grafikkarte, nichts wird zurückgelesen.
import * as THREE from 'three';

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }', BX = 40, BY = 24;
const ziel = (w, h) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const pass = (fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + fs, uniforms, depthTest: false, depthWrite: false });
export const BEL = 'uniform sampler2D tBel;\n#define CC_EXP ( uExp * exp2( texelFetch( tBel, ivec2( 0 ), 0 ).r ) )\n';

export class Belichtung {
  constructor() {
    this.feld = ziel(BX, BY); this.ab = [ziel(1, 1), ziel(1, 1)]; this.i = 0; this.sofort = 3; this.nacht = 0; this.trueb = 0; this.an = 1; const t = () => ({ value: null });
    this.mFeld = pass(/* glsl */`uniform sampler2D tA, tDepth; uniform float uExp; void main() { vec2 z = vec2( 1.0 / ${BX}.0, 1.0 / ${BY}.0 ), s = vec2( 0.0 );
	for ( int i = 0; i < 4; i ++ ) for ( int j = 0; j < 4; j ++ ) { vec2 u = vUv + ( ( vec2( float( i ), float( j ) ) + 0.5 ) / 4.0 - 0.5 ) * z; vec3 c = textureLod( tA, u, 0.0 ).rgb; float l = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) * uExp, d = textureLod( tDepth, u, 0.0 ).x, w = d > 0.99999 ? 0.35 : d < 0.87 ? 0.15 : 1.0; if ( ! ( l < 1e5 ) ) continue; s += vec2( clamp( log2( max( l, 1e-5 ) ), - 9.0, 1.0 ), 1.0 ) * w; }
	vec2 q = ( vUv - vec2( 0.5, 0.46 ) ) * vec2( 1.0, 0.8 ); gl_FragColor = vec4( s / 16.0 * ( 0.25 + 0.75 * exp( - dot( q, q ) * 9.0 ) ), 0.0, 1.0 ); }`, { tA: t(), tDepth: t(), uExp: { value: 1 } });
    // Ziel: Tags ein mittleres Grau, nachts bleibt es dunkel. Nur ein Teil des Unterschieds wird ausgeglichen
    this.mAb = pass(/* glsl */`uniform sampler2D tA, tAlt; uniform vec4 uZ; uniform vec2 uG; void main() { vec2 s = vec2( 0.0 ); for ( int i = 0; i < ${BX}; i ++ ) for ( int j = 0; j < ${BY}; j ++ ) s += texelFetch( tA, ivec2( i, j ), 0 ).rg;
	float m = s.x / max( s.y, 1e-3 ), z = clamp( ( uZ.x - m ) * uZ.y, uG.x, uG.y ), a = texelFetch( tAlt, ivec2( 0 ), 0 ).r; if ( ! ( abs( a ) < 20.0 ) ) a = z; gl_FragColor = vec4( mix( a, z, z < a ? uZ.z : uZ.w ), m, z, 1.0 ); }`, { tA: t(), tAlt: t(), uZ: { value: new THREE.Vector4() }, uG: { value: new THREE.Vector2(-0.7, 1.2) } });
  }
  // eng: Zeichenwerk mit fertigem Lichtbild in eng.rt; liefert die Textur mit dem Zuschlag
  miss(eng, dt) {
    const f = this.mFeld.uniforms, a = this.mAb.uniforms, n = this.nacht, k = v => this.sofort > 0 ? 1 : 1 - Math.exp(-dt * v), alt = this.ab[this.i], neu = this.ab[this.i ^= 1];
    f.tA.value = eng.rt.texture; f.tDepth.value = eng.rt.depthTexture; f.uExp.value = eng.exposure; eng.blit(this.mFeld, this.feld);
    a.tA.value = this.feld.texture; a.tAlt.value = alt.texture; a.uZ.value.set(-1.35 - 0.5 * this.trueb * (1 - n) - 2.35 * n, 0.55 - 0.05 * n, k(2.4), k(1.1)); a.uG.value.set(this.an ? -0.7 : 0, this.an ? 1.1 - 0.1 * n : 0); eng.blit(this.mAb, neu); if (this.sofort > 0) this.sofort--; return neu.texture;
  }
  // nur für Messungen: [Zuschlag, gemessene Helligkeit, Ziel] in Blendenstufen
  lies(r) { const b = new Uint16Array(4); r.readRenderTargetPixels(this.ab[this.i], 0, 0, 1, 1, b); return [...b.slice(0, 3)].map(v => +THREE.DataUtils.fromHalfFloat(v).toFixed(2)); }
}
