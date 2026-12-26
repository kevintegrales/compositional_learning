"""Buscador de términos tolerante a variantes y a los cortes que deja un PDF. Determinista.

Problema: en el texto de un PDF una palabra puede venir cortada («quanti-\\nzation»), con ligaduras
(«classiﬁcation»), con guiones raros («one‑hot») o con versalitas separadas («A BLATION S TUDY»).
Solución: los términos largos se buscan sobre el texto *comprimido* (solo letras y dígitos, sin tildes,
en minúsculas), guardando la posición original de cada carácter. Así da igual dónde esté el corte.
Las siglas cortas (MSE, VQ...) darían falsos positivos al comprimir («the mse|lves»), así que se buscan
como palabra completa sobre el texto normalizado.

Uso:
    python busqueda/terminos.py archivo.txt [...]    # fragmentos por familia
    python busqueda/terminos.py --probar             # pruebas
"""
import re
import sys
import unicodedata

# familia -> (raíces para el texto comprimido, siglas o patrones de palabra completa)
# Las raíces son expresiones regulares sobre [a-z0-9]; [sz] cubre la grafía británica y la americana.
FAMILIAS = {
    "comparacion": (
        r"ablation|ablat(?:e|ing)|withoutquanti[sz]|withandwithout|versuscontinuous|continuousversus|"
        r"vscontinuous|continuousvs|discretevs|discreteversus|insteadof(?:a)?(?:discrete|continuous|regress|classif)|"
        r"comparisonof(?:discrete|continuous|loss|latent|represent)|replac(?:e|ing)the(?:discrete|continuous|categorical|quanti)",
        r""),
    "1_capacidad": (
        r"informationbottleneck|bottleneck|codebooksize|vocabularysize|ratedistortion|bitrate|sparsecod|"
        r"sparseautoencoder|ksparse|topkactivation|sparsity|noiseinjection|capacitycontrol|bitsper(?:token|dim|code|symbol)",
        r"VIB|FTA"),
    "2_geometria": (
        r"onehot|1hot|multihot|multionehot|simplexembedding|simplicialembedding|gumbelsoftmax|softmaxrelax|"
        r"concretedistribution|embeddingtable|lookuptable|prototype",
        r"SimNorm"),
    "3_perdida": (
        r"crossentropy|crossentropies|twohot|hlgauss|histogramloss|meansquarederror|squarederror|"
        r"categoricaldistributionalrl|distributionalreinforcementlearning|regressionasclassification|"
        r"classification(?:insteadof|vs|versus|over|ratherthan)regression|regression(?:insteadof|vs|versus|ratherthan)classification|"
        r"ordinalregression|discreti[sz]edregression|valuebins",
        r"MSE|NLL|C51|CE loss|L[12] loss"),
    "4_modos": (
        r"multimodal(?:future|distribution|predict|trajector|outcome)|mixtureof(?:gaussian|expert|predictor|logistic)|"
        r"mixturedensity|multiplehypothes|multiplechoicelearning|winnertakesall|stochasticlatent|categoricallatent|"
        r"diffusionloss|flowmatching|modecollapse|modeaverag|chancenode|deterministic(?:vs|versus|predict|latent|variant)|"
        r"stochastic(?:vs|versus|predict|variant|transition)",
        r"MDN|WTA|GMM"),
    "5_redondeo": (
        r"vectorquanti[sz]|quanti[sz]ation|quanti[sz]ed|quanti[sz]er|dequanti[sz]|discreti[sz]|finitescalar|lookupfree|"
        r"residualquanti|productquanti|straightthrough|nearestneighbou?rlookup|discrete(?:latent|token|represent|code|bottleneck|state|action|embedd)|"
        r"continuous(?:latent|token|represent|code|embedd|state)|binaryspherical|semantichash|(?<!sur)(?<!g)rounding|snapto|attractor",
        r"VQ|VQ-?VAE|VQ-?GAN|FSQ|LFQ|RVQ|RQ|PQ|BSQ|STE|dVAE"),
    "6_identidad": (
        r"exactmatch|exactequality|exactcomparison|transpositiontable|countbased|visitcount|statecount|pseudocount|"
        r"dedup|duplicatestate|cycledetection|stateaggregation|statemerg|hashtable|hashcode|hashing|simhash|"
        r"memoi[sz]|tabular|cellarchive|archiveofcells|goexplore|episodicmemor|librarylearning|programsynthesis|"
        r"programinduction|symbolicprogram|equalitysaturation|observationalequivalence|caching",
        r"[eE]-?graph"),
}
RAICES = {k: re.compile(a) for k, (a, _) in FAMILIAS.items()}
SIGLAS = {k: re.compile(rf"(?<![A-Za-z0-9])(?:{b})s?(?![A-Za-z0-9])") for k, (_, b) in FAMILIAS.items() if b}


def comprimir(texto):
    """(texto solo [a-z0-9], lista con la posición original de cada carácter)."""
    car, pos = [], []
    for i, c in enumerate(texto):
        for d in unicodedata.normalize("NFKD", c).lower():   # abre ligaduras y separa tildes
            if d.isascii() and d.isalnum():
                car.append(d)
                pos.append(i)
    return "".join(car), pos


def limpiar(texto):
    t = unicodedata.normalize("NFKC", texto).replace("\u00ad", "")
    return re.sub(r"[\u2010-\u2015\u2212]", "-", t)


def buscar(texto):
    """familia -> lista de (inicio, fin) en `texto`, ordenada."""
    c, pos = comprimir(texto)
    out = {}
    for fam, rx in RAICES.items():
        h = [(pos[m.start()], pos[m.end() - 1] + 1) for m in rx.finditer(c)]
        if fam in SIGLAS:
            # sustituciones 1 a 1, para no mover las posiciones
            t = re.sub(r"[\u2010-\u2015\u2212]", "-", texto)
            h += [m.span() for m in SIGLAS[fam].finditer(t)]
        if h:
            out[fam] = sorted(set(h))
    return out


def fragmentos(texto, margen=300, maximo=12):
    """Ventanas alrededor de los hallazgos, fusionadas y priorizadas por cuántas familias reúnen."""
    marcas = sorted((a, b, f) for f, hs in buscar(texto).items() for a, b in hs)
    vent = []
    for a, b, f in marcas:
        a, b = max(0, a - margen), min(len(texto), b + margen)
        if vent and a <= vent[-1][1] and b - vent[-1][0] <= 2500:
            vent[-1][1] = max(b, vent[-1][1])
            vent[-1][2].add(f)
        else:
            vent.append([a, b, {f}])
    vent.sort(key=lambda v: (-("comparacion" in v[2]), -len(v[2]), v[0]))
    return [(sorted(v[2]), limpiar(texto[v[0]:v[1]])) for v in sorted(vent[:maximo])]


def probar():
    si = {
        "5_redondeo": ["quanti-\nzation", "quantisation", "vector-\nquantized", "V ECTOR Q UANTIZATION", "discre-\n  tization",
                       "discretised", "VQ-VAE", "VQ‑VAE", "VQVAE", "a VQ code", "ﬁnite scalar", "quan\u00adtized", "discrete la-\ntent",
                       "straight-through", "straight through", "Look-up-free"],
        "2_geometria": ["one-hot", "one hot", "onehot", "one‑hot", "one-\nhot", "1-hot", "Gumbel–Softmax", "Gumbel soft-\nmax"],
        "3_perdida": ["cross-entropy", "cross entropy", "crossentropy", "cross-\nentropy", "two-hot", "HL-Gauss", "mean-squared error",
                      "MSE", "L2 loss", "classiﬁcation instead of regression"],
        "comparacion": ["ablation", "A BLATION S TUDY", "abla-\ntion", "Ablating", "with and without", "discrete vs. continuous"],
        "6_identidad": ["exact match", "de-duplication", "transposition ta-\nbles", "count-based", "e-graph", "library learn-\ning"],
        "4_modos": ["mixture-of-Gaussians", "multi-modal futures", "multimodal fu-\ntures", "flow matching", "ﬂow matching"],
        "1_capacidad": ["information bottle-\nneck", "code-book size", "k-sparse"],
    }
    no = {"3_perdida": ["they themselves", "the mse", "ce"], "5_redondeo": ["system", "step", "surrounding", "backgrounding", "the vqa benchmark"],
          "2_geometria": ["one is hotter"], "comparacion": ["oblation"], "6_identidad": ["the graph"]}
    mal = [(f, t) for f, ts in si.items() for t in ts if f not in buscar("x " + t + " y")]
    mal += [("falso positivo " + f, t) for f, ts in no.items() for t in ts if f in buscar("x " + t + " y")]
    n = sum(map(len, si.values())) + sum(map(len, no.values()))
    print(f"pruebas: {n - len(mal)}/{n}")
    for m in mal:
        print("  FALLA", m)
    return not mal


if __name__ == "__main__":
    if sys.argv[1:] == ["--probar"]:
        sys.exit(0 if probar() else 1)
    for ruta in sys.argv[1:]:
        t = open(ruta, encoding="utf-8", errors="replace").read()
        print("==", ruta, {k: len(v) for k, v in buscar(t).items()})
        for fams, frag in fragmentos(t):
            print("--", ", ".join(fams), "\n", frag)
