"""Triagem de configurações do gerador de Read et al. (MOA) em várias sementes.

Para cada semente: gera o stream (mesmo desenho do experiments/gen_read.py, com A, z,
nº de centróides do RBF, -r do drift e N configuráveis; drift abrupto em N/2), e avalia
só o cara ou coroa e a Hoeffding Tree online por rótulo com a reamostragem Poisson do
MARLENE (prequencial, janela N/10, mesmas métricas do projeto). O MARLENE fica de fora
de propósito: a configuração não pode ser escolhida pelo resultado dele.

Uso: python triage.py ROOT OUTDIR A z n_centroids r N seed [seed ...]
"""
import sys, os, json, time, subprocess, tempfile, shutil
import numpy as np

ROOT, OUTDIR = sys.argv[1], sys.argv[2]
A, Z, NC, R, N = int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
SEEDS = [int(s) for s in sys.argv[8:]]
sys.path.insert(0, ROOT + "/src")
from streams.arff import load_meka_arff
from evaluation.metrics import summarize
from river import tree

JAVA = "C:/Users/davia/tools/jdk-17.0.21.1+2/bin/java.exe"
CP = "C:/Users/davia/tools/moa/moa-release-2024.07.0/lib/*"
L = 15
TAG = f"A{A}_z{Z}_n{NC}_r{R}_N{N}"


def task(s, fname):
    def meta(inst, extra=""):
        return (f"(generators.multilabel.MetaMultilabelGenerator "
                f"-s (generators.RandomRBFGenerator -r {s} -i {inst} -c 2 -a {A} -n {NC}) "
                f"-m {s} -c {L} -z {Z} -u 0.25{extra})")
    return (f"WriteStreamToARFFFile -s (ConceptDriftStream -s {meta(s)} -d {meta(s + 1000, f' -r {R}')} "
            f"-p {N // 2} -w 1) -f {fname} -m {N}")


def ht_online(X, Y, seed):
    n, l = Y.shape
    xs = [dict(enumerate(r)) for r in X]
    rng = np.random.default_rng(seed)
    P = np.zeros((n, l), dtype=np.int8)
    for j in range(l):
        m = tree.HoeffdingTreeClassifier(); nP = nN = 0
        for t in range(n):
            p = m.predict_proba_one(xs[t]); P[t, j] = 1 if p.get(1, 0) > p.get(0, 0) else 0
            y = int(Y[t, j])
            if y: nP += 1
            else: nN += 1
            k = int(rng.poisson(max(nP, nN) / (nP if y else nN)))
            for _ in range(k):
                m.learn_one(xs[t], y)
    return P


os.makedirs(OUTDIR, exist_ok=True)
for s in SEEDS:
    name = f"{TAG}_s{s}"
    out_json = os.path.join(OUTDIR, name + ".json")
    if os.path.exists(out_json):
        continue
    t0 = time.time()
    arff = os.path.join(OUTDIR, name + ".arff")
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run([JAVA, "-cp", CP, "moa.DoTask", task(s, "x.arff")], cwd=tmp,
                           capture_output=True, text=True)
        if p.returncode != 0 or not os.path.exists(os.path.join(tmp, "x.arff")):
            print(name, "FALHOU", p.stderr[-300:], flush=True); continue
        shutil.move(os.path.join(tmp, "x.arff"), arff)
    t_gen = time.time() - t0
    X, Y, _ = load_meka_arff(arff)
    W = N // 10
    h = N // 2
    rng = np.random.default_rng(7)
    coin = summarize(Y, (rng.random(Y.shape) < 0.5).astype(np.int8), W)
    t1 = time.time()
    ht = summarize(Y, ht_online(X, Y, s), W)
    res = {"config": TAG, "seed": s, "A": A, "z": Z, "n_centroids": NC, "r": R, "N": N,
           "pos_rate_min_antes": float(Y[:h].mean(0).min()), "pos_rate_min_depois": float(Y[h:].mean(0).min()),
           "card_antes": float(Y[:h].sum(1).mean()), "card_depois": float(Y[h:].sum(1).mean()),
           "coin": coin, "ht": ht, "t_gen_s": t_gen, "t_ht_s": time.time() - t1}
    json.dump(res, open(out_json, "w"), indent=1)
    os.remove(arff)  # o stream é reproduzível pela semente; não guardar
    print(f"{name}: HT macro={ht['macro_gmean']:.3f} micro={ht['micro_gmean']:.3f} ls={ht['ls_gmean']:.3f} "
          f"| coin macro={coin['macro_gmean']:.3f} | pos_min={res['pos_rate_min_antes']:.3f}/{res['pos_rate_min_depois']:.3f} "
          f"| gen {t_gen:.0f}s ht {res['t_ht_s']:.0f}s", flush=True)
