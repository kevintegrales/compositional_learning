"""Resultados de la revisión: réplica con modelos entrenados aquí y prueba de presupuesto."""
import pandas as pd, numpy as np, os
from scipy.stats import t
C=["mundo","n_trans","ruido"]
def ic(x): x=x.dropna(); return "%+.1f ± %.1f"%(100*x.mean(),100*t.ppf(.975,len(x)-1)*x.std()/len(x)**.5)
r=pd.concat([pd.read_csv(f) for f in ("replicaL.csv","replicaR.csv")]); i=pd.read_csv("iman.csv")
K=C+["semilla","tarea"]; v=r[r.regla=="tolerar 1"].merge(i[i.regla=="tolerar 1"],on=K)
print("control de código: tolerar 1 en dos programas, distintas:",((v.exito_x!=v.exito_y)|(v.usadas_x!=v.usadas_y)).sum(),"de",len(v))
a=pd.concat([r,i[i.regla=="tolerar 1, meta 1"]])
def tabla(a,P,tit):
    s=a.groupby(["regla","semilla",*C]).exito.mean().unstack(C); g=s.mean(axis=1).unstack()
    print("\n==",tit,"| jobs",a.groupby(C+["semilla"]).ngroups); print((100*g.mean(axis=1)).round(1).to_dict())
    print((100*s.groupby("regla").mean()).round(1).to_string())
    for x,y in P: print(f"  {x} - {y}: {ic(g.loc[x]-g.loc[y])} |",*(f"{c[0][0]}{c[1]}/{c[2]} {ic((s.loc[x]-s.loc[y])[c])};" for c in s))
P=[("espera 2 2","igual"),("espera 2 2","tolerar 1"),("aplazar 2","igual"),("aplazar 2","tolerar 1"),("aplazar 2","tolerar 2"),("espera 2 2","tolerar 2")]
tabla(a,P+[("iman 1","tolerar 1"),("iman 1","tolerar 1, meta 1"),("tolerar 1, meta 1","tolerar 1")],"REPLICA x1, 60 tareas")
b=r[r.tarea<30]
for f,l in [(["tope4L.csv"],"LLAVES x4"),(["tope4R.csv","tope4R_b.csv"],"ROMP x4"),(["tope4L.csv","tope4R.csv","tope4R_b.csv"],"OCHO x4"),(["tope16L.csv"],"LLAVES x16")]:
    if not all(os.path.exists(q) for q in f): continue
    q=pd.concat([pd.read_csv(z) for z in f],ignore_index=True); llave=q[C+["semilla"]].drop_duplicates()
    q1=b[b.regla.isin(q.regla.unique())].merge(llave,on=C+["semilla"])
    tabla(q1,P,l+": mismas tareas con x1"); tabla(q,P,l)
    m=q.merge(q1,on=K+["regla"],suffixes=("","_1")); z=(m.exito-m.exito_1).groupby([m.regla,m.semilla]).mean().unstack(); print("ganancia por más tope:",{k:ic(z.loc[k]) for k in z.index})
    print("agotan entre fallos:",q[q.exito==0].assign(g=q.usadas>=q.cupo).groupby("regla").g.mean().round(3).to_dict())
