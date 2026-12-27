#!/bin/bash
# Repite todos los experimentos (unas 7 a 10 horas con 4 núcleos; la idea 8 toma cerca de 4). Requisitos: pip install -r requisitos.txt
set -e
cd "$(dirname "$0")"
for x in "idea1_busqueda.py reglas" idea3_mapa.py idea7_partes.py "idea1_busqueda.py barrido" idea4_arbol.py "idea4_arbol.py tamano" idea5_curiosidad.py idea6_libreta.py idea8_reconocer.py idea9_reconocer_azar.py comparar.py figuras.py; do
  echo "== $x"; python $x
done
