// Rumpfform der Möwe in Bootskoordinaten (x links, y oben, z vorn, Wasserlinie y = 0): begehbare Flächen und Verdrängung
import { clamp, lerp } from '../core/math.js';
// alle 0,6 m ab z = -3,4: Kiel y, Kimm x, Kimm y, Deckskante x, Deckskante y
export const RUMPF = [[-0.455, 0.985, -0.19, 1.12, 0.684], [-0.458, 0.996, -0.187, 1.15, 0.693], [-0.458, 1.001, -0.182, 1.173, 0.703], [-0.456, 1.005, -0.176, 1.192, 0.713], [-0.452, 1.006, -0.168, 1.202, 0.724], [-0.448, 1.0, -0.154, 1.205, 0.741], [-0.44, 0.986, -0.132, 1.206, 0.762], [-0.422, 0.948, -0.096, 1.188, 0.79], [-0.386, 0.876, -0.04, 1.146, 0.824], [-0.3, 0.742, 0.058, 1.046, 0.866], [-0.122, 0.548, 0.214, 0.868, 0.914], [0.225, 0.299, 0.451, 0.569, 0.967], [0.98, 0.016, 0.998, 0.044, 1.022]];
const MITTE = [0.774, 0.785, 0.796, 0.807, 0.82, 0.84, 0.866, 0.897, 0.932, 0.968, 1.004, 1.037, 1.056];
const an = (z, f) => { const u = clamp((z + 3.4) / 0.6, 0, 11.999), i = u | 0; return lerp(f(i), f(i + 1), u - i); };
// Höhe der Standfläche oder null neben dem Boot
export function deckY(x, z) {
  const a = Math.abs(x); if (z < -3.45 || z > 3.75) return null; const b = an(z, i => RUMPF[i][3]); if (a > b + 0.1) return null;
  if (z > -2.13 && z < 0.64 && a < 1.0) return z < -1.52 ? 0.5 : 0.112; if (z < -2.96 && a > 0.545) return 0.262; if (z < -2.79 && a < 0.44) return 0.318; if (z > 0.3 && z < 1.05 && a < 0.95) return 1.02;
  return lerp(an(z, i => MITTE[i]), an(z, i => RUMPF[i][4]), Math.min(1, (a / b) ** 2)) + (z < -2.0 && a < 0.9 ? 0.07 : 0);
}
// Wasser im Rumpf ausblenden: uBootP = Lage (xyz) und aktiv (w), uBootQ = Drehung
export const BOOT_GLSL = /* glsl */`uniform vec4 uBootP[4], uBootQ[4]; const vec4 RU[13] = vec4[13]( ${RUMPF.map(r => `vec4( ${r.slice(0, 4).map(v => v.toFixed(3)).join(', ')} )`).join(', ')} );
vec3 bootLokal( int i, vec3 p ) { vec3 d = p - uBootP[ i ].xyz; vec4 q = uBootQ[ i ]; vec3 t = 2.0 * cross( - q.xyz, d ); return d + q.w * t + cross( - q.xyz, t ); }
float imRumpf( vec3 q ) { if ( q.z < -3.36 || q.z > 3.7 || q.y > 0.68 ) return 0.0; float u = ( q.z + 3.4 ) / 0.6; int i = int( u ); vec4 r = mix( RU[ i ], RU[ i + 1 ], fract( u ) ); float w = q.y < r.z ? r.y * clamp( ( q.y - r.x ) / ( r.z - r.x ), 0.0, 1.0 ) : mix( r.y, r.w, clamp( ( q.y - r.z ) / 0.8, 0.0, 1.0 ) ); return step( abs( q.x ), w - 0.025 ); }
bool imBoot( vec3 p ) { for ( int i = 0; i < 4; i ++ ) { if ( uBootP[ i ].w < 0.5 ) break; vec3 d = p - uBootP[ i ].xyz; if ( dot( d.xz, d.xz ) < 15.0 && imRumpf( bootLokal( i, p ) ) > 0.5 ) return true; } return false; }
`;
