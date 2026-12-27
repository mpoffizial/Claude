#!/bin/bash
# Alle Oberflächen neu berechnen (4 Prozesse) und nach src/generated/t/ legen
# Umgebung: PY (Python mit numpy, scipy, opencv, PIL), AUS_FL (Arbeitsordner), QUELLE (package/asset aus aframe-enviropacks)
cd "$(dirname "$0")"; mkdir -p "$AUS_FL"
($PY boden.py asphalt altasphalt bitumen beton; $PY wand.py granit putz) & ($PY boden.py platten mosaik kies sand) & ($PY wand.py ziegel naturstein stoff blech; $PY boden.py basalt) & ($PY wand.py dachziegel fliesen putzalt; $PY natur.py rasen wiese scans) & wait
for f in "$AUS_FL"*_[an].webp; do cp "$f" "../../src/generated/t/o_$(basename "$f")"; done; du -ch ../../src/generated/t/o_*.webp | tail -1
