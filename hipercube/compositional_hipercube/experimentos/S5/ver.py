import sys
import pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
d = pd.read_csv('resultados/' + sys.argv[1])
if 'mapa' in sys.argv[1]:
    print(d.pivot_table(index='filtro', columns=['B', 'paseos', 'modelo'], values='exito', sort=False).mul(100).round(1).to_string())
else:
    print(d.pivot_table(index='filtro', columns=['n_trans', 'B'], values='recompensa', sort=False).round(2).to_string())
