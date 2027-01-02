"""Filtro por palabras antes de leer títulos: exige una palabra de sueño o de autoentrenamiento y una de aprendizaje de máquinas, y quita estudios clínicos del dormir.
-> pasan_filtro.tmp. Sin resumen, pasa si el título trae una palabra de sueño."""
import csv, json, re
s = re.compile(r"wake[- ]?sleep|sleep[- ]wake|\bsleep|dream|fantas|helmholtz machine|imagin|self-train|bootstrap|pseudo-label", re.I)
m = re.compile(r"neural net|generative|learning algorithm|machine learning|continual|reinforcement|program synth|program induct|library learn|language model|variational|inference|world model|spiking|hopfield|hebbian|autoencoder|catastrophic|inverse graphics|agent", re.I)
c = re.compile(r"polysomnog|\bEEG\b|electroencephal|apnea|insomnia|actigraph|sleep stag|wearable|patients|sleep quality|circadian", re.I)
R = [json.loads(l) for l in open("candidatos.jsonl", encoding="utf-8")]
n = 0
with open("pasan_filtro.tmp", "w") as f:
    for r in R:
        t = r["titulo"] + " " + r["resumen"]
        if s.search(t) and (m.search(t) or (not r["resumen"] and r["vias"] != "V6_oa")) and not c.search(t):
            n += 1; f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(R), "->", n)
