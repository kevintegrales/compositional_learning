"""Cola de la noche: 4 procesos, retoma lo que falta, tope 7,5 h. Uso: python3 noche.py [hora_limite_unix]
Una corrida cuenta como hecha si su registro termina con «listo». Si se cortó, se repite y analizar_dificil.py usa la última fila."""
import subprocess, sys, os, time
os.makedirs("resultados/dificil/registros", exist_ok=True)
N = {3: ("d3_recetas.py", ["h5", "h6", "h7", "h6r", "p8"]), 4: ("d4_contar.py", ["n10", "n20", "n30", "n20e"]), 6: ("d6_palabras.py", ["r20", "r30"]),
     5: ("d5_balbuceo.py", ["6d", "6d_ruido"]), 1: ("d1_escondite.py", ["2d_3", "2d_6"]), 2: ("d2_enfoque.py", ["8bocas", "8bocas_600"])}
# primero tres semillas de todo, para tener algo parcial de los seis; después el resto con Recetas y Contar por delante
cola = [(m, n, s) for tanda in (range(20, 23), range(23, 26), range(26, 30)) for m in (3, 4, 6, 5, 1, 2) for n in N[m][1] for s in tanda]
reg = lambda t: f"resultados/dificil/registros/d{t[0]}_{t[1]}_{t[2]}.txt"
listo = lambda t: os.path.exists(reg(t)) and "\nlisto" in "\n" + open(reg(t)).read()
fin = float(sys.argv[1]) if len(sys.argv) > 1 else time.time() + 7.5 * 3600
vivos, fallos, ult = {}, {}, time.time()
def subir():
    subprocess.run("git add resultados/dificil && git commit -qm 'MB: avance de la noche' -m 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_013CKyqf8bE1So1jdCbGQkwe' && git push -q origin HEAD:kevintegrales/project-thread-7arlcd", shell=True)
cola = [t for t in cola if not listo(t)]
while cola or vivos:
    for p, t in list(vivos.items()):
        if p.poll() is not None:
            del vivos[p]
            if not listo(t):
                fallos[t] = fallos.get(t, 0) + 1; print("FALLO", t, fallos[t], flush=True)
                if fallos[t] < 2: cola.append(t)
            else: print("ok", t, flush=True)
    while cola and len(vivos) < 4 and time.time() < fin - 1800:
        t = cola.pop(0); vivos[subprocess.Popen(["timeout", "9000", "python3", N[t[0]][0], "noche", t[1], str(t[2])], stdout=open(reg(t), "w"), stderr=subprocess.STDOUT)] = t
    if time.time() >= fin:
        for p in vivos: p.terminate()
        break
    if not vivos and time.time() >= fin - 1800: break
    if time.time() - ult > 1200: ult = time.time(); subir()
    time.sleep(5)
subir(); print("TERMINADO, quedaron", len(cola) + len(vivos), flush=True)
