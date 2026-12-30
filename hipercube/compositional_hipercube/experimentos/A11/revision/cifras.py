import pandas as pd, numpy as np
from scipy.stats import t
B="/home/user/a11/hipercube/compositional_hipercube/"
d=pd.read_csv(B+"experimentos/A11/resultados/final.csv")
C=["mundo","n_trans","ruido"]
print(d.groupby(C+["semilla"]).size().value_counts(), d.semilla.unique(), d.groupby(["mundo"]).cupo.unique(), (d.usadas>d.cupo).sum())
d["agota"]=d.usadas>=d.cupo
f=d[d.exito==0]
print("fallos que agotan: todos / por regla\n",f.groupby("regla",sort=False).agota.mean().round(3).to_string())
print("sin hallar plan\n",f[f.hallo==0].groupby("regla",sort=False).agota.mean().round(3).to_string())
f=f.assign(tipo=np.where(f.hallo==1,"plan falso",np.where(f.agota,"agota","fila vacia")))
print(pd.crosstab([f.regla],f.tipo))
# repetidos: que parte de los nodos eran estados ya vistos
d["rep"]=d.perdidas/d.nodos; d["real"]=d.nodos-d.perdidas-d.aplazados
x=d[(d.exito==0)&d.regla.isin(["igual","tolerar 1","espera 2 2"])]
print("fraccion de nodos repetidos en fallos\n",x.pivot_table(index="regla",columns=C,values="rep").round(2).to_string())
print(x.pivot_table(index="regla",columns=C,values="real",aggfunc="median").to_string())
s=d.groupby(["regla","semilla",*C]).exito.mean().unstack(C)
def ic(x): return "%+.1f ± %.1f"%(100*x.mean(),100*t.ppf(.975,len(x)-1)*x.std()/len(x)**.5)
def dif(a,b,cols): return ic((s.loc[a]-s.loc[b])[cols].mean(axis=1))
todas=list(s.columns); util=[c for c in todas if c not in [("llaves",1500,.1),("llaves",200000,.1),("rompecabezas",5000,.1)]]
for a,b in [("espera 2 2","igual"),("espera 2 2","tolerar 1"),("aplazar 2","igual"),("aplazar 2","tolerar 1"),("iman 1","tolerar 1"),("espera 2 2","azar-espera 2 2"),("espera 4 2","igual"),("aplazar 2","reintentar 2")]:
    print(a,"-",b,"| ocho",dif(a,b,todas),"| cinco con margen",dif(a,b,util))
print("iman - tolerar 1 por situacion:",{c:ic((s.loc["iman 1"]-s.loc["tolerar 1"])[c]) for c in todas})
q=(s.loc["iman 1"]-s.loc["tolerar 1"]).mean(axis=1)*100; print(q.round(1).to_dict())
p=pd.read_csv(B+"experimentos/A11/resultados/piloto.csv")
print("PILOTO", p.semilla.unique(), (p.groupby(["regla",*C]).exito.mean().unstack(C).mean(axis=1)*100).round(1).to_dict())
o=pd.read_csv(B+"experimentos_a/resultados/idea8_final.csv")
so=o.groupby(["regla","semilla",*C]).exito.mean().groupby(["regla","semilla"]).mean().unstack()
print("IDEA8 sem",o.semilla.unique(),(so.mean(axis=1)*100).round(1).to_dict())
for a,b in [("iman 1","parecido 1"),("iman 1","igual, meta 1"),("iman 1","parecido 1, meta 1"),("parecido 1, meta 1","parecido 1")]: print(a,"-",b,ic(so.loc[a]-so.loc[b]))
# control azar: proporcion aplazada
print(d[d.aplazados>0].assign(tasa=d.aplazados/(d.nodos-1)).groupby("regla").tasa.mean())
