"""Los 8 trabajos de Rompecabezas x4 que el límite de 2 horas dejó fuera."""
from rev import *
if __name__=="__main__":
    F=[]; T=[{**BASE[w],"n_trans":n,"ruido":u,"semilla":s,"n_tareas":30,"cupo":80000,"reglas":RT} for c,S in ((7,[29]),(6,[26,28,29]),(5,[26,27,28,29])) for s in S for w,n,u in [CASOS[c]]]
    for r in paralelo(correr,T): F+=r; pd.DataFrame(F).to_csv("tope4R_b.csv",index=False)
