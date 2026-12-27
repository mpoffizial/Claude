// Brandung: Wellen werden zum Strand hin langsamer und steiler, brechen und laufen als dünner Film aus. Dieselbe Formel in JS und GLSL.
import { sstep } from '../core/math.js';
const W = 0.92, K = 8.4, A = 0.62, S = 0.18, TAU = 6.2831853;
export const BRAND_GLSL = /* glsl */`
float brU( float D, vec2 p, float t ) { return fract( ( ${W} * t + ${K} * sqrt( max( D, 0.0 ) ) + 1.7 * sin( p.x * 0.0131 + p.y * 0.0092 ) + 1.3 * sin( p.y * 0.0173 - p.x * 0.0208 + 2.0 ) + 0.5 * sin( p.x * 0.071 + p.y * 0.053 ) ) / ${TAU} ); }
float brK( vec2 p, float t, float steil, float rau ) { return ( 0.72 + 0.28 * sin( p.x * 0.019 - p.y * 0.027 + t * 0.11 ) ) * ( 0.55 + 0.45 * rau ) * smoothstep( 0.34, 0.16, steil ); }
float brH( float D, float u ) { float a = 0.5 + 0.5 * cos( u * ${TAU} ), c = mix( exp( - u * 3.4 ), 1.0, smoothstep( 0.9, 1.0, u ) ), f = mix( a * a, c, smoothstep( 2.4, 1.1, D ) ) - 0.3; return min( ${A} * smoothstep( 4.2, 1.1, D ) * smoothstep( 0.0, 0.7, D ), 0.6 * D ) * f + ${S} * smoothstep( 0.6, 0.0, D ) * smoothstep( 0.0, 0.22, u ) * smoothstep( 0.95, 0.25, u ); }
// Wie hoch der Sand eben noch überspült war: läuft schnell voll und trocknet langsam
float brFilm( float u ) { return ${S} * max( smoothstep( 0.0, 0.22, u ), 1.0 - 0.9 * fract( u + 0.78 ) ); }
`;
// h = Geländehöhe, steil = Neigung des Grunds
export function brandH(x, z, t, h, steil, rau) {
  if (h > 0.4 || h < -4.2) return 0; const D = Math.max(-h, 0); let u = (W * t + K * Math.sqrt(D) + 1.7 * Math.sin(x * 0.0131 + z * 0.0092) + 1.3 * Math.sin(z * 0.0173 - x * 0.0208 + 2) + 0.5 * Math.sin(x * 0.071 + z * 0.053)) / TAU; u -= Math.floor(u);
  const k = (0.72 + 0.28 * Math.sin(x * 0.019 - z * 0.027 + t * 0.11)) * (0.55 + 0.45 * rau) * sstep(0.34, 0.16, steil), a = 0.5 + 0.5 * Math.cos(u * TAU), q = sstep(0.9, 1, u), c = Math.exp(-u * 3.4) * (1 - q) + q, m = sstep(2.4, 1.1, D), f = a * a * (1 - m) + c * m - 0.3;
  return k * (Math.min(A * sstep(4.2, 1.1, D) * sstep(0, 0.7, D), 0.6 * D) * f + S * sstep(0.6, 0, D) * sstep(0, 0.22, u) * sstep(0.95, 0.25, u));
}
