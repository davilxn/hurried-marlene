"""Medição de tempo no modo literal (--literal), em sequência, uma execução por vez.

Yeast e sintético: as 14 condições da grade. Read: BR, BRPW, top-k k=3 e aleatório k=3.
Semente 101. Mesmos argumentos comuns da grade (experiments/grid.py), mais --literal.
Execuções que já têm JSON são puladas.

Uso: python experiments/timing.py [OUT]   (padrão: results/tempo)
"""
import subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = sys.argv[1] if len(sys.argv) > 1 else "results/tempo"
sys.path.insert(0, str(ROOT / "experiments"))
from grid import jobs

KEEP_READ = {"br", "brpw", "topk_k3", "random_k3"}
todo = []
for ds in ("yeast", "synthetic", "read"):
    for name, a in jobs([ds], [101], OUT):
        cond = name[len(ds) + 1:].rsplit("_s", 1)[0]
        if ds == "read" and cond not in KEEP_READ:
            continue
        todo.append((name, a + ["--literal"]))

out_dir = ROOT / OUT
(out_dir / "logs").mkdir(parents=True, exist_ok=True)
print(f"{len(todo)} execuções", flush=True)
for i, (name, a) in enumerate(todo, 1):
    if (out_dir / f"{name}.json").exists():
        continue
    t0 = time.time()
    with open(out_dir / "logs" / f"{name}.log", "w") as log:
        rc = subprocess.call([sys.executable, str(ROOT / "experiments/run.py"), *a], cwd=ROOT,
                             stdout=log, stderr=subprocess.STDOUT)
    print(f"[{i}/{len(todo)}] {name} rc={rc} {time.time() - t0:.0f}s", flush=True)
print("fim", flush=True)
