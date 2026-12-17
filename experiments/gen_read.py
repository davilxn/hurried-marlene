"""Gera os streams sintéticos de Read et al. (2012) com o código Java original do MOA.

Um stream por semente, em data/read/s{semente}.arff (fora do git), e o arquivo
data/read/SHA256SUMS (versionado) para conferir que os streams são os mesmos.

Gerador: moa.streams.generators.multilabel.MetaMultilabelGenerator (Jesse Read),
MOA release 2024.07.0. Para cada semente s, o comando é:

    WriteStreamToARFFFile
      -s (ConceptDriftStream
          -s (generators.multilabel.MetaMultilabelGenerator
              -s (generators.RandomRBFGenerator -r s -i s -c 2 -a 80 -n 10)
              -m s -c 15 -z 1.5 -u 0.25)
          -d (generators.multilabel.MetaMultilabelGenerator
              -s (generators.RandomRBFGenerator -r s -i s+1000 -c 2 -a 80 -n 10)
              -m s -c 15 -z 1.5 -u 0.25 -r 0.5)
          -p 10000 -w 1)
      -f s{s}.arff -m 20000

- 15 rótulos, 80 atributos numéricos (RandomRBF com 10 centróides), 20.000 exemplos,
  cardinalidade-alvo 1,5 (a efetiva fica em torno de 2 antes do drift e de 3 depois:
  o gerador só garante soma dos priors >= z, e o drift sorteia de novo parte deles).
- -u 0.25: grau de dependência entre rótulos (padrão do gerador).
- Drift abrupto no exemplo 10.000: os dois trechos têm a mesma semente do meta-processo
  (-m) e o mesmo RBF (-r); o segundo altera cada dependência par a par, e a taxa de
  positivos de cada rótulo, com probabilidade 0,5 (-r 0.5). Como o gerador liga cada
  atributo a uma das combinações de rótulos mais frequentes, e essas combinações são
  recalculadas no segundo trecho, o drift muda também o significado dos atributos.

Por que esta configuração (e não a anterior, 20 atributos, z = 3, 50 centróides, 10.000
exemplos): na anterior, a Hoeffding Tree online ficava abaixo do cara ou coroa na Macro
em todas as 20 sementes; vários rótulos não estavam ligados a nenhum atributo, e os 50
centróides diluíam o sinal de cada atributo. A escolha foi feita por uma triagem de
configurações nas 20 sementes, avaliando só o cara ou coroa e a Hoeffding Tree online,
sem olhar o MARLENE (ver reports/implementacao.md, seção 8).

O Java e o MOA vêm de variáveis de ambiente ou de argumentos:
    MLANE_JAVA  caminho do java.exe (JDK 17)
    MLANE_MOA   pasta do release do MOA (a que contém lib/moa.jar)

Uso:
    python experiments/gen_read.py --seeds 101-120
    python experiments/gen_read.py --seeds 101 --java ... --moa ...
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "read"

N_EXAMPLES = 20000
DRIFT_AT = 10000
N_LABELS = 15
N_ATTRS = 80
N_CENTROIDS = 10
CARDINALITY = 1.5
DEPENDENCY = 0.25
DEP_CHANGE = 0.5


def task(seed: int, filename: str) -> str:
    def meta(instance_seed: int, extra: str = "") -> str:
        return (f"(generators.multilabel.MetaMultilabelGenerator "
                f"-s (generators.RandomRBFGenerator -r {seed} -i {instance_seed} -c 2 -a {N_ATTRS} -n {N_CENTROIDS}) "
                f"-m {seed} -c {N_LABELS} -z {CARDINALITY} -u {DEPENDENCY}{extra})")
    return (f"WriteStreamToARFFFile -s (ConceptDriftStream -s {meta(seed)} "
            f"-d {meta(seed + 1000, f' -r {DEP_CHANGE}')} -p {DRIFT_AT} -w 1) "
            f"-f {filename} -m {N_EXAMPLES}")


def parse_seeds(text: str) -> list[int]:
    seeds: list[int] = []
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            seeds.extend(range(int(a), int(b) + 1))
        else:
            seeds.append(int(part))
    return seeds


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="101-120", help="ex.: 101-120 ou 101,105")
    ap.add_argument("--java", default=os.environ.get("MLANE_JAVA"))
    ap.add_argument("--moa", default=os.environ.get("MLANE_MOA"))
    ap.add_argument("--force", action="store_true", help="regera streams que já existem")
    args = ap.parse_args(argv)
    if not args.java or not args.moa:
        sys.exit("Informe o Java e o MOA (--java/--moa ou MLANE_JAVA/MLANE_MOA).")
    classpath = str(Path(args.moa) / "lib" / "*")

    OUT.mkdir(parents=True, exist_ok=True)
    for s in parse_seeds(args.seeds):
        dest = OUT / f"s{s}.arff"
        if dest.exists() and not args.force:
            print(f"s{s}: já existe, pulando")
            continue
        # O MOA não aceita espaços no caminho do -f; gera numa pasta temporária e move.
        with tempfile.TemporaryDirectory() as tmp:
            name = f"s{s}.arff"
            subprocess.run([args.java, "-cp", classpath, "moa.DoTask", task(s, name)],
                           cwd=tmp, check=True, capture_output=True, text=True)
            shutil.move(str(Path(tmp) / name), dest)
        print(f"s{s}: ok ({dest.stat().st_size / 1e6:.1f} MB)")

    sums = sorted(OUT.glob("s*.arff"), key=lambda p: int(p.stem[1:]))
    (OUT / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in sums), encoding="utf-8")
    print(f"SHA256SUMS: {len(sums)} arquivos")


if __name__ == "__main__":
    main()
