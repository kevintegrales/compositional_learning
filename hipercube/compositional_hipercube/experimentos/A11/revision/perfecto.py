# ¿Cuántas predicciones gasta la misma búsqueda con reconocimiento y modelo perfectos?
import sys; sys.path.insert(0,"/home/user/a11/hipercube/compositional_hipercube/experimentos_a")
import numpy as np
from mundos import MUNDOS
from idea1_busqueda import BASE,tareas
for w in ("llaves","rompecabezas"):
    m=MUNDOS[w](); b=BASE[w]; u=[]
    for s0,sg,k in tareas(m,300,b["pasos"],np.random.default_rng(0)):
        D=m.distancias(s0); u.append(m.n_acc*((D>=0)&(D<k)).sum())
    print(w,"tope",b["cupo"],"mediana",np.median(u),"p90",np.percentile(u,90),"max",max(u),"nunca alcanza",np.mean(np.array(u)>b["cupo"]))
