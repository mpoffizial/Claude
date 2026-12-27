# Cinder Coast – Design & Konventionen

Eigenes Open-World-Spiel (kein Nachbau): Vulkaninsel im Atlantik, Stadt **Porto Cinza** liegt
fächerförmig um eine geflutete Kraterbucht. Eigene Figuren, Autos, Waffen, Karte, Musik.

## Konventionen
- Einheiten Meter, y oben, x = Ost, z = Süd. Weltursprung = Mitte der Kraterbucht.
- Vorwärtsrichtung aller Objekte: lokal +z. `yaw` dreht um y: fwd = (sin yaw, 0, cos yaw). Links = lokal +x.
- Stadt in Polarkoordinaten: r = Abstand vom Ursprung, theta ab Norden im Uhrzeigersinn: x = r sin, z = -r cos.
- Modelle: `tools/bake.mjs` erzeugt `src/generated/models.json` (SDF -> Mesh, eigene Formen, keine fremden Assets).
- `npm run build` -> `dist/index.html` + `dist/game.js` (Web) und `dist/cinder-coast.html` (eine Datei, offline).
