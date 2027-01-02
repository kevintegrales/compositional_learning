"""Ejemplos dibujados para el PDF (semilla 0, de ajuste): usa el mismo código de e1 y e2 y se detiene a mirar. python3 muestras.py"""
import sys, subprocess, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
cual_ = sys.argv[1] if len(sys.argv) > 1 else None
if cual_ is None: [subprocess.run([sys.executable, __file__, c]) for c in ("collage", "escondite")]; sys.exit()
sys.argv = ["x", "muestra", "sin_limite" if cual_ == "collage" else "4pasos", "0"]
plt.rcParams.update({"font.family": "sans-serif", "font.size": 8})
if cual_ == "collage":
    s = open("e2_collage.py").read(); s = s.split('if __name__')[0]; s = s.replace("        for tipo in NOCHES:\n", "        MIRA(locals()); return\n        for tipo in NOCHES:\n", 1)
    def MIRA(v):
        import jax, jax.numpy as jnp
        pd, cod, dib, X, flecha, noche = (v[c] for c in ("pd", "cod", "dib", "X", "flecha", "noche")); p = noche("mezcla")
        ti, td = np.array(v["ti"]), np.array(v["td"]); r = np.random.default_rng(3); a = r.choice(len(X), 400, False); b = r.choice(len(X), 400, False)
        ok = [(i, j) for i, j in zip(a, b) if (td[j] - ti[i]) % 8 > 1][:6]; A_ = X[jnp.array([i for i, _ in ok])]; B_ = X[jnp.array([j for _, j in ok])]; D = G["D"]
        z = jnp.concatenate([cod(pd, A_)[:, :D], cod(pd, B_)[:, D:]], 1); S = dib(pd, z)
        fig, ax = plt.subplots(3, 6, figsize=(6.3, 3.3))
        for f, (im, t) in enumerate(((A_, "Recuerdo 1"), (B_, "Recuerdo 2"), (S, "Sueño: izquierda del 1,\nderecha del 2"))):
            for c in range(6): ax[f, c].imshow(np.array(im[c]).reshape(24, 24), cmap="Blues", vmin=0, vmax=1); ax[f, c].set_xticks([]); ax[f, c].set_yticks([])
            ax[f, 0].set_ylabel(t, rotation=0, ha="right", va="center")
        plt.tight_layout(pad=.4); plt.savefig("pdf/suenos.pdf"); plt.close()
        k = jax.random.PRNGKey(8); i = jnp.array([5, 6, 0]); j = jnp.array([2, 0, 4]); x, _, _ = G["escena"](k, i, j); yy, xx = np.mgrid[0:24, 0:24]
        m = jnp.array(np.stack([((xx >= 12) & (yy >= 12)), ((xx < 12) & (yy < 12)), ((xx >= 12) & (yy < 12))]).reshape(3, -1).astype(float)); cond = jnp.concatenate([x * (1 - m), m], 1)
        fig, ax = plt.subplots(3, 8, figsize=(6.3, 2.6)); ims = [x * (1 - m), x]
        for q in range(6):
            z = jax.random.normal(jax.random.PRNGKey(q), (3, 2 * D))
            for e in range(25): z = z + flecha(p, z, cond, jnp.full(3, (e + .5) / 25)) / 25
            ims.append(dib(p, z))
        for c, im in enumerate(ims):
            for f in range(3): w = np.array(im[f]).reshape(24, 24); ax[f, c].imshow(np.where((c == 0) & (np.array(m[f]).reshape(24, 24) > 0), np.nan, w), cmap="Blues", vmin=0, vmax=1); ax[f, c].set_facecolor("#b5b3a8"); ax[f, c].set_xticks([]); ax[f, c].set_yticks([])
        ax[0, 0].set_title("Lo que ve", fontsize=8); ax[0, 1].set_title("Lo real", fontsize=8); ax[0, 4].set_title("Seis ideas del modelo", fontsize=8); plt.tight_layout(pad=.4); plt.savefig("pdf/ideas.pdf")
else:
    s = open("e1_escondite.py").read(); s = s.split('if __name__')[0]; s = s.replace("        r = np.array(jax.lax.map(pregunta", "        MIRA(locals()); return\n        r = np.array(jax.lax.map(pregunta", 1)
    def MIRA(v):
        import jax, jax.numpy as jnp
        tiembla, cod, cadena, ve, sortear, intu, q = (v[c] for c in ("tiembla", "cod", "cadena", "ve", "sortear", "intu", "uno")); mundo, foto, ondas = G["mundo"], G["foto"], G["ondas"]
        x0 = jnp.array([-.5, .2]); ts = jnp.array([1, 0, 2, 0]); n = 2000; k = jax.random.PRNGKey(4); x = jnp.tile(x0, (n, 1))
        for i in range(4): x = mundo(jax.random.fold_in(k, i), x, jnp.full(n, ts[i]))
        z = jnp.tile(tiembla(k, cod(foto(k, x0[None]))), (n, 1)); T = jnp.tile(ts, (n, 1)); a = ve(cadena(k, z, T)); b = ve(sortear(intu["noche"], jnp.concatenate([ondas(z), q(T)], -1), k))
        fig, ax = plt.subplots(1, 4, figsize=(6.6, 2.3))
        for e, (p, t) in zip(ax, ((x, "La verdad"), (a[:16], "De día: 16 recorridos\n(64 predicciones)"), (a[:256], "De día: 256 recorridos\n(1.024 predicciones)"), (b, "Intuición de la noche\n(1 predicción)"))): e.scatter(*np.array(p).T, s=3, color="#2A78D6", alpha=.35 if len(p) > 300 else .8, lw=0); e.set_xlim(-1.05, 1.05); e.set_ylim(-1.05, 1.05); e.set_xticks([]); e.set_yticks([]); e.set_aspect("equal"); e.set_title(t, fontsize=8)
        plt.tight_layout(pad=.4); plt.savefig("pdf/nubes.pdf", bbox_inches="tight")
G = {"__name__": "muestra", "MIRA": MIRA}; exec(compile(s, cual_, "exec"), G); G["correr"](0, sys.argv[2])
