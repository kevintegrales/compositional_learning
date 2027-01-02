"""Cola de 4 procesos que retoma lo que falta. Uso: python3 cola.py <hora límite en segundos unix>"""
import subprocess, sys, os, time
R = "resultados/registros"; os.makedirs(R, exist_ok=True); fin = float(sys.argv[1]); N = {"e1_escondite.py": ["4pasos", "4pasos_arco", "4pasos_poco", "8pasos"], "e2_collage.py": ["800", "3000", "sin_limite"]}
cola = [(e, n, s) for tanda in (range(20, 23), range(23, 26), range(26, 30)) for s in tanda for e in reversed(N) for n in N[e]]
reg = lambda t: f"{R}/{t[0][:2]}_{t[1]}_{t[2]}.txt"; listo = lambda t: os.path.exists(reg(t)) and "\nlisto" in "\n" + open(reg(t)).read()
def subir(): subprocess.run("git add resultados && git commit -qm 'MB imagenes: avance de las corridas' -m 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_013CKyqf8bE1So1jdCbGQkwe'; git pull -q --no-rebase --no-edit origin kevintegrales-original && git push -q origin HEAD:kevintegrales-original", shell=True)
cola = [t for t in cola if not listo(t)]; vivos, fallos, ult = {}, {}, time.time()
while cola or vivos:
    for p, t in list(vivos.items()):
        if p.poll() is not None:
            del vivos[p]; ok = listo(t); print("ok" if ok else "FALLO", *t, time.strftime("%H:%M"), flush=True)
            if not ok:
                fallos[t] = fallos.get(t, 0) + 1
                if fallos[t] < 2: cola.append(t)
    while cola and len(vivos) < 4 and time.time() < fin - 2700: t = cola.pop(0); vivos[subprocess.Popen(["timeout", "9000", "python3", t[0], "final", t[1], str(t[2])], stdout=open(reg(t), "w"), stderr=subprocess.STDOUT)] = t
    if time.time() > fin: [p.terminate() for p in vivos]; break
    if not vivos and time.time() > fin - 2700: break
    if time.time() - ult > 1200: ult = time.time(); subir()
    time.sleep(5)
subir(); print("TERMINADO, quedaron", len(cola), flush=True)
