"""Separa por palabras los trabajos que podrían aprender dormidos. No decide: solo evita leer lo que no da ninguna señal.
Uso: python3 2_filtro.py  ->  datos/filtro.csv; muestra cuántos de los 101 de sueño-vigilia reconoce y sortea 30 descartados."""
import csv, random, re
from pathlib import Path

A = Path(__file__).resolve().parent
FUERTE = re.compile(r"\bdream|\basleep|\bsleep|wake.sleep|imagin(?:ed|ation|ary|ing)|\bdyna\b|generative replay|pseudo.?rehears|simulated (?:experience|rollout|trajector|transition|episode)|model.generated|synthetic (?:experience|rollout|trajector|transition)|prioriti[sz]ed sweeping|hallucinat\w* (?:rollout|trajector|state|transition)|value iteration|policy iteration|offline planning|background planning|model.based (?:rl|reinforcement|policy|value)|world.model|learned (?:dynamics|transition|simulator|environment)|experience replay|fantas(?:y|ies)|consolidat|self.generated|wake phase", re.I)
if __name__ == "__main__":
    U = list(csv.DictReader(open(A / "datos/universo.csv", encoding="utf-8")))
    F = []
    for u in U:
        f = A / f"textos/{u['clave']}.txt"
        if not f.exists():
            continue
        t = re.split(r"\n\s*(?:references|bibliography)\s*\n", f.read_text(errors="replace"), flags=re.I)
        t = " ".join(t[:1] + [x[-0:] for x in t[1:]]) if len(t) < 2 else t[0] + " " + t[-1][len(t[-1]) // 2:]
        h = [m.group(0).lower().replace("\n", " ") for m in FUERTE.finditer(t)]
        F.append(dict(clave=u["clave"], grupo=u["grupo"], titulo=u["titulo"], n=len(h), palabras=";".join(sorted(set(h)))[:200]))
    csv.DictWriter(o := open(A / "datos/filtro.csv", "w", newline="", encoding="utf-8"), F[0]).writeheader()
    csv.DictWriter(o, F[0]).writerows(F)
    for g in ("sueno", "general", "ampliacion", "direccion_a"):
        x = [r for r in F if r["grupo"] == g]
        print(g, len(x), "con señal:", sum(r["n"] > 0 for r in x), " con 3 o más:", sum(r["n"] > 2 for r in x))
    print("sueño-vigilia sin señal:", [r["clave"] for r in F if r["grupo"] == "sueno" and r["n"] == 0])
    print("con menos de 3:", [(r["clave"],r["palabras"]) for r in F if r["grupo"] == "sueno" and 0< r["n"] <3])
    d = [r["clave"] for r in F if r["grupo"] != "sueno" and r["n"] == 0]
    random.seed(0)
    print("descartados al azar:", random.sample(d, min(30, len(d))))
