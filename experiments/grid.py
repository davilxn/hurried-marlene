"""Grade única de experimentos: condições, valores de k, datasets e sementes.

Por semente e dataset são 14 execuções: BR, BRPW completo e top-k φ, aleatório e
placebo com k ∈ {1, 2, 3, 5}. Configuração comum: Poisson com gerador persistente,
DDM-OCI portado do MOA, esquecimento do φ de 0,995 e reseleção a cada 100 exemplos.
"""

from __future__ import annotations

DATASETS = ["yeast", "read", "synthetic"]
SEEDS = list(range(101, 121))
KS = [1, 2, 3, 5]

# (nome da condição, argumentos do run.py)
CONDITIONS = [("br", ["--method", "br"]), ("brpw", ["--method", "brpw"])]
for _k in KS:
    CONDITIONS += [
        (f"topk_k{_k}", ["--method", "topk", "--k", str(_k)]),
        (f"random_k{_k}", ["--method", "random", "--k", str(_k)]),
        (f"random_placebo_k{_k}", ["--method", "random", "--placebo", "--k", str(_k)]),
    ]

# Controles adicionais da seleção: top-k φ estático (escolhe uma vez, em t = 100) e
# aleatório ressorteado (sorteia de novo sempre que o top-k φ resseleciona).
CONTROL_CONDITIONS = []
for _k in KS:
    CONTROL_CONDITIONS += [
        (f"topk_static_k{_k}", ["--method", "topk", "--static", "--k", str(_k)]),
        (f"random_resample_k{_k}", ["--method", "random", "--resample", "--k", str(_k)]),
    ]

COMMON = ["--poisson", "random", "--detector", "moa", "--phi-decay", "0.995", "--reselect-every", "100"]


def jobs(datasets=DATASETS, seeds=SEEDS, out="results/principal", n=0, conditions=None):
    """Gera (nome da execução, argumentos do run.py). O nome é o mesmo que o run.py usa no JSON."""
    for ds in datasets:
        for s in seeds:
            base = ["--dataset", ds, "--seed", str(s), "--out", out, *COMMON]
            if ds in ("synthetic", "read"):
                base += ["--data-seed", str(s)]
            if n:
                base += ["--n", str(n)]
            for cond, a in (conditions or CONDITIONS):
                yield f"{ds}_{cond}_s{s}", base + a
