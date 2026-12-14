# REA-Projekte: Apps, Spiele, Websites und Programme nachbauen

Hier landen Projekte, bei denen eine bestehende Software als Vorlage dient:
Mit REA (Reverse Engineer Anything) wird untersucht, wie die gewünschten
Funktionen arbeiten, danach entsteht ein eigener Nachbau.

## Werkzeuge

Eingerichtet durch die Cloud-Umgebung „REA Reverse Engineering (Claude)“
(Setup-Skript läuft bei jedem frischen Container).

| Werkzeug | Ort | Wofür |
| --- | --- | --- |
| `rea` (CLI) | `~/.local/bin/rea` (Wrapper, setzt JDK 25) | Alle Analysen: `rea --help`, `rea guidance` |
| REA-MCP-Server | `~/.claude.json` → `mcpServers.rea` | Lädt beim Start der Session, 285 Werkzeuge |
| REA-Skill | `~/.claude/skills/reverse-engineer-anything` | Arbeitsablauf für Analysen |
| Ghidra 12.2 + JDK 25 | `/opt/ghidra_12.2_PUBLIC` | Native Programme (ELF, PE/EXE, Mach-O) zurückübersetzen |
| JADX | `/opt/jadx/jadx-headless-mcp-0.8.0-all.jar` | Android-Apps (APK) zurückübersetzen |
| Chrome | `/usr/bin/google-chrome` | Websites über CDP (`--remote-debugging-port`, nur 127.0.0.1) |

Nicht vorhanden: Hopper, IDA, Kuna, Android-Gerät/adb, macOS- oder
Windows-Laufzeit. Fremde Programme werden statisch analysiert; ausgeführt
werden nur Linux-Programme.

Ghidra über die CLI: `rea decompile-all /abs/pfad/programm --output /abs/pfad/out --provider ghidra`

## Netzwerk

Erreichbar sind nur Paketquellen und GitHub. Für eine Website als Vorlage
muss ihr Host erst in der Umgebung freigegeben werden (`update_environment`,
der Nutzer bestätigt die Freigabe).

## Ablauf pro Projekt

Jedes Projekt bekommt einen eigenen Ordner `rea-projekte/<projekt>/`.

1. **Idee klären:** Was soll das Ergebnis können? Welche Vorlage, welche Features?
2. **Vorlage beschaffen:** Datei (APK, EXE, ZIP, Electron-App …) nach
   `<projekt>/vorlage/` legen oder den Website-Host freigeben lassen.
   `vorlage/` wird nicht committet.
3. **Analyse mit REA:** Wie arbeiten die gewünschten Features? Mit Belegen
   (Adressen, Code-Stellen, Netzwerk-Aufrufe, Werte) in `<projekt>/analyse.md`.
4. **Spezifikation:** Verhalten in eigenen Worten (Regeln, Zahlen, Abläufe,
   Datenformate) in `<projekt>/spezifikation.md`.
5. **Eigener Nachbau** in `<projekt>/app/`: eigener Code, eigener Name,
   eigene Grafik und eigener Sound.
6. **Prüfen:** Tests gegen die Werte aus der Analyse, im Browser oder
   Terminal ausführen, Screenshots machen.
7. **Committen und pushen.**

## Grenzen

- Mechaniken, Regeln, Abläufe und Schnittstellen verstehen und nachbauen: ja.
- Keine 1:1-Kopien bestehender Spiele (Name, Figuren, Grafik, Musik, Levels,
  Look) und keine Apps oder Websites, die sich als die echte Marke ausgeben.
  Der Nachbau bekommt ein eigenes Design.
- Keinen Original-Code und keine Original-Assets der Vorlage übernehmen.
- Keine Lizenzprüfungen, Kopierschutz oder Bezahlschranken umgehen, keine
  Zugangsdaten abgreifen.
- Nur Software analysieren, die der Nutzer besitzt oder untersuchen darf.
