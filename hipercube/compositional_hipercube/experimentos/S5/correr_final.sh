#!/bin/bash
# La comparación completa. Se puede cortar y volver a lanzar: retoma lo que falte.
cd "$(dirname "$0")"
export MODELOS_A=${MODELOS_A:-/tmp/modelos_a}
python3 libreta.py final 20 30 && python3 mapa.py final 20 30 && python3 diagnostico.py final 20 30 && python3 analizar.py final
