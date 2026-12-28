#!/bin/bash
# Baut alle Fahrzeuge, Räder und Innenteile in allen Stufen: PY=<python mit bpy> AUS=<Ordner> tools/autos/alles.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$AUS"
J="linie lastro koloss serra bote brisa kontor obsidian falke fuchs komet"
{ for n in $J; do echo "$n $n $n@1 $n@2"; done; echo "libelle libelle libelle@1 libelle@2"; echo "moewe moewe moewe@1 moewe@2"; echo "kolibri kolibri kolibri@1 kolibri@2"; echo "segel segel segel@1 segel@2"; echo "krad rad.kradv rad.kradv@1 rad.kradv@2 rad.kradh rad.kradh@1 rad.kradh@2"; echo "raeder $(for r in multi sport steel offroad mag truck bremse; do echo -n "rad.$r rad.$r@1 $([ $r = bremse ] || echo rad.$r@2) "; done) in.lenkrad in.lenkrad_k in.lenkrad_g"; } | xargs -P "${KERNE:-4}" -L 1 bash -c 'n=$0; "$PY" bau.py "$AUS/$n.json" "$@" > "$AUS/$n.txt" 2>&1 || echo "FEHLER $n"'
cat "$AUS"/*.txt
