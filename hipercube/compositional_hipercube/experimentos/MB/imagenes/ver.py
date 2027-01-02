import pandas as pd, sys
pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 30)
d = pd.read_csv(sys.argv[1], dtype={"version": str}); c = [x for x in ("nivel", "version", "como", "noche", "parejas") if x in d]
print(d.groupby(c, sort=False).mean(numeric_only=True).drop(columns="semilla").round(3))
