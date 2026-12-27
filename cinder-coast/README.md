# Cinder Coast

Ein eigenes Open-World-Spiel für den Browser: die Vulkaninsel Porto Cinza mit Stadt, Hafen, Stränden, Bergstraßen und einer Geschichte in zehn Aufträgen. Namen, Karte, Figuren, Autos, Waffen, Musik und Oberfläche sind selbst entworfen.

## Spielen

`dist/cinder-coast.html` herunterladen und im Browser öffnen. Die Datei enthält das ganze Spiel und braucht kein Internet. Empfohlen sind ein aktueller Chrome, Edge oder Firefox und eine eigene Grafikkarte. Die Grafikstufe stellt sich beim Start selbst ein, ändern lässt sie sich unter Einstellungen → Grafik.

Beim neuen Spiel wählst du Figur und Kamera. Mit **V** wechselst du jederzeit zwischen First Person und Third Person, im Auto auch auf Motorhaube und Fahrersitz.

| Taste | Zu Fuß | Im Fahrzeug |
|---|---|---|
| W A S D | Laufen | Gas, Bremse, Lenken |
| Umschalt / Leertaste | Rennen / Springen | Nitro / Handbremse |
| F | Einsteigen | Aussteigen |
| E | Benutzen, Reden | |
| Maus links / rechts | Schießen / Zielen | Schießen / Zielen |
| R, Q, G | Nachladen, Nahkampf, Wurf | |
| Tab | Waffenrad | Waffenrad |
| C | Ducken | |
| V / X | Kamera / Zurückschauen | Kamera / Zurückschauen |
| L | Taschenlampe | Licht |
| H / B | | Hupe / Radiosender |
| ↑ / M / K / Esc | Handy / Karte / Fotomodus / Pause | ebenso |

Alle Tasten lassen sich umbelegen. Gamepad und Touch gehen auch.

## Selbst bauen

```
npm install
node build.mjs
```

Das Ergebnis liegt in `dist/`: die Einzeldatei und dieselbe Fassung in Einzelteilen für einen Webserver.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `src/core` | Eingabe, Einstellungen, Ton, Laden der Modelle |
| `src/render` | Bildaufbau, Materialien, Menschen, Straßenmöbel, Räume hinter Fenstern, Spiegelungen |
| `src/world` | Insel, Straßen, Häuser, Pflanzen, Meer, Himmel, Wetter |
| `src/game` | Spieler, Fahrphysik, Waffen, Passanten, Polizei, Aufträge |
| `src/ui` | Menüs, Anzeigen, Handy, Karte, Fotomodus |
| `tools` | Werkstätten: Autos, Menschen, Straßenmöbel, Pflanzen, Oberflächen und Räume (Python, teils Blender) |

Der Entwurf steht in [docs/DESIGN.md](docs/DESIGN.md), freie Vorlagen und ihre Urheber in [docs/QUELLEN.md](docs/QUELLEN.md).
