# Exploración: promedio por mundo, en el CSV de A11 y en la réplica
import pandas as pd
from final import ic,C
o=pd.read_csv("/home/user/a11/hipercube/compositional_hipercube/experimentos/A11/resultados/final.csv")
r=pd.concat([pd.read_csv(f) for f in ("replicaL.csv","replicaR.csv")])
for n,d in (("A11",o),("replica",r)):
    for w in ("llaves","rompecabezas"):
        g=d[d.mundo==w].groupby(["regla","semilla",*C]).exito.mean().groupby(["regla","semilla"]).mean().unstack()
        print(n,w,{f"{x}-{y}":ic(g.loc[x]-g.loc[y]) for x in("aplazar 2","espera 2 2") for y in("igual","tolerar 1","tolerar 2")})
f=r[(r.exito==0)&r.regla.isin(["igual","tolerar 1"])]; print("replica: agotan",(f.usadas>=f.cupo).mean(), "repetidos", (f.perdidas/f.nodos).groupby([f.mundo,f.n_trans,f.ruido]).mean().round(2).to_dict())
