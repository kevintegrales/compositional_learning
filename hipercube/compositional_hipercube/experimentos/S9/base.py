"""S9: lo que comparten el mapa y la libreta. Reutiliza `esfuerzo.py` de S1 sin cambiarlo."""
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
os.environ.setdefault("MODELOS_A", str(AQUI / "modelos"))
sys.path.insert(0, str(AQUI.parent / "S1"))
import esfuerzo as e  # noqa: E402

e.AQUI = AQUI      # las partes y los resultados van a esta carpeta
# Los programas de aquí no se llaman mapa.py ni libreta.py: con ese nombre, los procesos en paralelo cargarían los de S1.


def tanda(correr, trabajos, salida):
    (AQUI / "resultados").mkdir(exist_ok=True)
    e.por_partes(correr, trabajos, salida)
