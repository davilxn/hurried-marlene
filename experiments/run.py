"""Executa um método MARLENE em um dataset e salva o resultado (JSON + NPZ).

Métodos: br, brpw (todos os pares), topk (k pares por φ), random (k pares sorteados;
com --placebo, a entrada extra do par vira ruído). Controles adicionais: topk --static
(seleção só em t = 100) e random --resample (sorteio refeito quando o top-k resselecionaria).

Exemplos:
    python experiments/run.py --dataset yeast --method br --seed 101 --poisson random
    python experiments/run.py --dataset read --data-seed 101 --method topk --k 3 --seed 101 --poisson random
    python experiments/run.py --dataset synthetic --data-seed 101 --method random --k 2 --placebo --seed 101 --poisson random
    python experiments/run.py --dataset yeast --method topk --static --k 3 --seed 101

Validação contra o artigo (reports/validacao.md): --poisson java, --pw-bug e --detector reconstruido.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evaluation.prequential import run_prequential  # noqa: E402
from marlene.br_marlene import BRMarlene  # noqa: E402
from marlene.brpw_marlene import BRPWMarlene  # noqa: E402
from marlene.ddm_oci import DDMOCI, DDMOCIReconstructed  # noqa: E402
from marlene.selection import PairSelector  # noqa: E402
from marlene.sublearner import LearnerConfig, SubLearner  # noqa: E402
from streams.arff import load_meka_arff  # noqa: E402
from streams.synthetic import make_dependency_stream  # noqa: E402


def git_version() -> str:
    try:
        h = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = subprocess.call(["git", "diff", "--quiet", "--", "src"], cwd=ROOT) != 0
        return h + ("-dirty" if dirty else "")
    except Exception:
        return "unknown"


def load_dataset(args):
    info = {}
    if args.dataset == "yeast":
        X, Y, _ = load_meka_arff(ROOT / "data/raw/Yeast.arff")
    elif args.dataset == "read":
        path = ROOT / f"data/read/s{args.data_seed}.arff"
        if not path.exists():
            raise FileNotFoundError(f"{path} não existe: gere com experiments/gen_read.py")
        X, Y, _ = load_meka_arff(path)
    elif args.dataset == "synthetic":
        X, Y, info = make_dependency_stream(n=args.syn_n, drift_at=args.syn_n // 2,
                                            n_base=args.syn_base, n_dep=args.syn_dep, seed=args.data_seed)
    else:
        raise ValueError(args.dataset)
    if args.n:
        X, Y = X[: args.n], Y[: args.n]
    return X, Y, info


def build_model(args, L):
    cfg = LearnerConfig(
        poisson_mode=args.poisson,
        seed=args.seed,
        literal=args.literal,
        make_detector=(lambda: DDMOCI()) if args.detector == "moa" else
        (lambda: DDMOCIReconstructed(recall_decay=args.recall_decay, class_decay=args.class_decay)),
    )
    if args.method == "br":
        return BRMarlene(L, cfg)
    mode = {"brpw": "all", "topk": "topk", "random": "random"}[args.method]
    reselect = None
    if args.static:
        reselect = False
    elif args.resample:
        reselect = True
    sel = PairSelector(L, mode=mode, k=args.k, phi_decay=args.phi_decay,
                       reselect_every=args.reselect_every, reselect_on_drift=not args.no_drift_reselect,
                       seed=args.seed, reselect=reselect)
    return BRPWMarlene(L, cfg, selector=sel, faithful_pw_bug=args.pw_bug, placebo=args.placebo)


def selection_quality(model, info, n):
    """Precisão/revocação da seleção ao longo do tempo (só no sintético)."""
    if not info or not hasattr(model, "selector") or model.selector.mode == "all":
        return None
    out = []
    for t, active in model.selector.history:
        phase = 1 if (info["drift_at"] is not None and t > info["drift_at"]) else 0
        D = info["true_deps"][phase]
        hit = int((active & D).sum())
        out.append({"t": t, "precision": hit / max(int(active.sum()), 1), "recall": hit / max(int(D.sum()), 1)})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=["yeast", "synthetic", "read"], required=True)
    ap.add_argument("--method", choices=["br", "brpw", "topk", "random"], required=True)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n", type=int, default=0, help="limita o nº de exemplos (0 = todos)")
    ap.add_argument("--poisson", choices=["java", "random"], default="random",
                    help="random: Poisson com gerador persistente (experimentos); java: como no Java original (validação)")
    ap.add_argument("--pw-bug", action="store_true", help="reproduz o bug de ponderação PW do Java")
    ap.add_argument("--detector", choices=["moa", "reconstruido"], default="moa",
                    help="moa: porte fiel do DDM_OCI Java; reconstruido: versão antiga (até 22/11)")
    ap.add_argument("--recall-decay", type=float, default=0.99, help="só para --detector reconstruido")
    ap.add_argument("--class-decay", type=float, default=0.99)
    ap.add_argument("--phi-decay", type=float, default=0.995)
    ap.add_argument("--reselect-every", type=int, default=100)
    ap.add_argument("--no-drift-reselect", action="store_true")
    ap.add_argument("--literal", action="store_true",
                    help="modo tradicional: sem cache de votos e uma chamada da árvore por rótulo de origem em cada PW, "
                         "como no Java (mesmas predições, custo comparável ao do artigo)")
    ap.add_argument("--placebo", action="store_true", help="random: a entrada extra do PW vira ruído Bernoulli")
    ap.add_argument("--static", action="store_true",
                    help="topk: seleção por phi só uma vez (t = reselect_every), sem resseleção (controle)")
    ap.add_argument("--resample", action="store_true",
                    help="random: novo sorteio no mesmo calendário do top-k (a cada reselect_every e no drift; controle)")
    ap.add_argument("--syn-n", type=int, default=10000)
    ap.add_argument("--syn-base", type=int, default=6)
    ap.add_argument("--syn-dep", type=int, default=4)
    ap.add_argument("--data-seed", type=int, default=1, help="sintético: semente do gerador; read: usa data/read/s{data_seed}.arff")
    ap.add_argument("--out", default="results/runs")
    ap.add_argument("--tag", default="")
    ap.add_argument("--progress", action="store_true")
    args = ap.parse_args(argv)

    X, Y, info = load_dataset(args)
    N, L = Y.shape
    window = max(1, N // 10)
    if args.placebo and args.method != "random":
        raise SystemExit("--placebo só se aplica a --method random")
    if args.static and args.method != "topk":
        raise SystemExit("--static só se aplica a --method topk")
    if args.resample and (args.method != "random" or args.placebo):
        raise SystemExit("--resample só se aplica a --method random sem --placebo")
    model = build_model(args, L)
    SubLearner.model_calls = 0

    name = f"{args.dataset}_{args.method}" + ("_placebo" if args.placebo else "")
    name += ("_static" if args.static else "") + ("_resample" if args.resample else "")
    name += (f"_k{args.k}" if args.method in ("topk", "random") else "")
    name += (f"_{args.tag}" if args.tag else "") + f"_s{args.seed}"
    print(f"[{time.strftime('%H:%M:%S')}] {name}: N={N} L={L}", flush=True)
    res = run_prequential(model, X, Y, window, progress=args.progress)

    out_dir = ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "name": name,
        "config": vars(args),
        "code_version": git_version(),
        "n_examples": N,
        "n_labels": L,
        "window": window,
        "metrics": res["metrics"],
        "time_s": res["time_s"],
        "n_tree_calls": SubLearner.model_calls,
        "n_learners_final": model.n_learners(),
        "n_br_drifts": model.br.n_drifts if hasattr(model, "br") else model.n_drifts,
        "n_dep_drifts": getattr(model, "n_dep_drifts", 0),
        "n_reselections": model.selector.n_reselections if hasattr(model, "selector") else 0,
        "active_pairs_final": int(model.selector.active.sum()) if hasattr(model, "selector") else 0,
        "track": res["track"],
        "selection_quality": selection_quality(model, info, N),
    }
    (out_dir / f"{name}.json").write_text(json.dumps(record, indent=1))
    np.savez_compressed(out_dir / f"{name}.npz", preds=res["preds"])
    m = res["metrics"]
    print(f"  macro={m['macro_gmean']:.4f} micro={m['micro_gmean']:.4f} ls={m['ls_gmean']:.4f} "
          f"time={res['time_s']:.1f}s learners={model.n_learners()} tree_calls={SubLearner.model_calls}", flush=True)
    return record


if __name__ == "__main__":
    main()
