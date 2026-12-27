#!/bin/bash
# Rechnet alle Räume in guter Qualität (3 Vorgänge) und packt sie. Braucht: PY (Python mit bpy), MOEBEL (Ordner der CC0-Modelle), AUS_RA (Ausgabe)
H="$(cd "$(dirname "$0")" && pwd)"; export PYTHONDONTWRITEBYTECODE=1 KERNE=${KERNE:-1}
A=(mode cafe baeck bar imbiss buch technik markt apo friseur werk blumen halle spiel sport antik wohn1 wohn2 kueche schlaf essen arbeit loft jugend buero1 buero2 buero3 hotel treppe umbau atelier lager)
for m in ${ART:-gut hinten}; do printf '%s\n' "${@:-${A[@]}}" | xargs -P ${VOR:-3} -n 1 "$PY" "$H/rechne.py" $m 2>&1 | grep --line-buffered -E '  Tag|Error|line '; done
