"""Roda a grade de experimentos (experiments/grid.py) em paralelo, um processo por execução.

    python experiments/run_all.py --workers 5
    python experiments/run_all.py --controls --workers 5
    python experiments/run_all.py --datasets read --seeds 101 --dry-run
    python experiments/run_all.py --seeds 101 --n 500 --out results/smoke

Execuções que já têm JSON na pasta de saída são puladas, então dá para retomar.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))

from grid import CONTROL_CONDITIONS, DATASETS, SEEDS, jobs  # noqa: E402

PY = sys.executable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=DATASETS)
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--out", default=None, help="padrão: results/principal (ou results/controles com --controls)")
    ap.add_argument("--n", type=int, default=0, help="limita o nº de exemplos (execuções de teste)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--controls", action="store_true",
                    help="roda só os controles adicionais (top-k φ estático e aleatório ressorteado)")
    args = ap.parse_args()
    if args.out is None:
        args.out = "results/controles" if args.controls else "results/principal"

    out_dir = ROOT / args.out
    conds = CONTROL_CONDITIONS if args.controls else None
    todo = [(n, a) for n, a in jobs(args.datasets, args.seeds, args.out, args.n, conds)
            if not (out_dir / f"{n}.json").exists()]
    # as mais caras primeiro (BRPW completo), para não sobrarem no fim
    todo.sort(key=lambda j: "_brpw_" not in j[0])
    print(f"{len(todo)} execuções pendentes", flush=True)
    if args.dry_run:
        for n, a in todo:
            print(n, " ".join(a))
        return
    log_dir = out_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    def run(job):
        name, a = job
        t0 = time.time()
        with open(log_dir / f"{name}.log", "w") as log:
            rc = subprocess.call([PY, str(ROOT / "experiments/run.py"), *a], cwd=ROOT,
                                 stdout=log, stderr=subprocess.STDOUT)
        return name, rc, time.time() - t0

    done = failed = 0
    with ThreadPoolExecutor(args.workers) as ex:
        for fut in as_completed([ex.submit(run, j) for j in todo]):
            name, rc, dt = fut.result()
            done += 1
            failed += rc != 0
            print(f"[{done}/{len(todo)}] {name} rc={rc} {dt:.0f}s", flush=True)
    print(f"fim: {done} execuções, {failed} com erro", flush=True)


if __name__ == "__main__":
    main()
