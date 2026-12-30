"""Segunda red del filtro. Se agregó al ver que Latplan (AMA2) entrena un discriminador con transiciones que inventa su propio modelo sin usar
ninguna palabra de sueño. Busca esa señal en los descartados por la primera red. Uso: python3 2b_filtro_ampliado.py -> datos/filtro_ampliado.csv"""
import csv, re
from importlib import import_module
from pathlib import Path
A = Path(__file__).resolve().parent
RED2 = re.compile(r"PU.?learning|positive.unlabell?ed|action discriminator|mixed examples|(?:negative|invalid) (?:examples|samples|transitions|states)[^.]{0,80}generat|self.training|pseudo.?label|back.?translation|(?:train|learn|fine.?tun|updat)\w*[^.]{0,60}(?:on|with|from|using) (?:its own|their own|the)?\s?(?:generated|synthetic|sampled|predicted|simulated|imagined|hallucinated) (?:data|samples|states|transitions|trajector|programs|examples|successors|rollouts|sequences|pairs|observations|images)|(?:generated|synthetic|simulated|predicted) (?:data|samples|transitions|trajectories|programs|examples|successors)[^.]{0,60}(?:to train|for training)|model.?based|reanaly[sz]e|scheduled sampling|self.play|random programs|sampled programs", re.I)
if __name__ == "__main__":
    d = [r for r in csv.DictReader(open(A / "datos/filtro.csv", encoding="utf-8")) if r["grupo"] != "sueno" and int(r["n"]) == 0]
    F = []
    for r in d:
        t = re.sub(r"\s+", " ", (A / f"textos/{r['clave']}.txt").read_text(errors="replace"))
        h = [t[max(0, m.start() - 110):m.end() + 130] for m in RED2.finditer(t) if not re.search(r"arXiv preprint|Proceedings|Conference on|Advances in", t[max(0, m.start() - 110):m.end() + 130])]
        F.append(dict(clave=r["clave"], titulo=r["titulo"], n=len(h), pasaje=" || ".join(h[:2])))
    w = csv.DictWriter(open(A / "datos/filtro_ampliado.csv", "w", newline="", encoding="utf-8"), F[0])
    w.writeheader(); w.writerows(F)
    print(len(F), "descartados;", sum(r["n"] > 0 for r in F), "con señal en la segunda red")
    for r in F:
        if r["n"]:
            print("##", r["clave"], r["titulo"][:55], r["n"], "|", r["pasaje"][:520])
