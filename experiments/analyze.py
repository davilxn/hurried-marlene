"""Análise dos experimentos: tabelas, testes pareados, custo e qualidade da seleção.

Lê os JSON da grade principal (padrão: results/principal), dos controles adicionais
(results/controles) e, se existir, a medição de tempo sequencial no modo literal
(results/tempo). Grava tudo em reports/analise/:

  tabela_<dataset>.csv / .md     média e desvio das métricas por condição e k
  contra_br_brpw.csv             cada variante contra o BR e contra o BRPW (3 métricas),
                                 com a classificação "entre BR e BRPW", "empata com o BRPW" etc.
  brpw_contra_br.csv             o BRPW completo contra o BR
  selecao.csv                    top-k φ contra aleatório e placebo contra aleatório
  custo.csv                      tempo (literal, sequencial), classificadores e chamadas à árvore
  selecao_sintetico.csv          precisão e revocação da seleção antes e depois do drift
  custo_desempenho_<dataset>.png gráfico de custo × desempenho
  selecao_sintetico.png          precisão e revocação ao longo do tempo
  resumo.md                      tudo isso em texto

Estatística (por dataset, pareada por semente): Δ = condição − referência; mediana de Δ
com IC de 95% por bootstrap percentil (10.000 reamostragens, semente fixa); Wilcoxon
signed-rank bilateral; correção de Holm dentro de cada bloco de comparações
(dataset × métrica × referência). δ = 0,01 é o menor efeito de interesse:
  equivalente  IC 95% inteiro dentro de ±δ
  superior     IC 95% inteiro acima de 0 e p de Holm < 0,05
  inferior     IC 95% inteiro abaixo de 0 e p de Holm < 0,05
  inconclusivo nos demais casos

Uso: python experiments/analyze.py [--runs results/principal] [--controls results/controles] [--timing results/tempo]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import wilcoxon  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
METRICS = ["macro_gmean", "micro_gmean", "ls_gmean"]
METRIC_LABEL = {"macro_gmean": "Macro", "micro_gmean": "Micro", "ls_gmean": "LS"}
DELTA = 0.01
N_BOOT = 10000
FAMILIES = ["topk", "random", "placebo"]
FAMILY_LABEL = {"br": "BR", "brpw": "BRPW", "topk": "top-k φ", "random": "aleatório", "placebo": "placebo",
                "topk_static": "top-k φ estático", "random_resample": "aleatório ressorteado"}
CONTROL_FAMILIES = ["topk_static", "random_resample"]
DATASET_LABEL = {"yeast": "Yeast", "read": "Read et al.", "synthetic": "Sintético"}


# --- leitura ------------------------------------------------------------------

def condition(cfg: dict) -> tuple[str, int | None]:
    m = cfg["method"]
    if m in ("br", "brpw"):
        return m, None
    if m == "random" and cfg.get("placebo"):
        return "placebo", int(cfg["k"])
    if m == "topk" and cfg.get("static"):
        return "topk_static", int(cfg["k"])
    if m == "random" and cfg.get("resample"):
        return "random_resample", int(cfg["k"])
    return m, int(cfg["k"])


def load_runs(folder: Path) -> pd.DataFrame:
    rows = []
    for f in sorted(folder.glob("*.json")):
        r = json.loads(f.read_text())
        if "config" not in r:
            continue
        fam, k = condition(r["config"])
        rows.append({
            "name": r["name"], "dataset": r["config"]["dataset"], "family": fam, "k": k,
            "seed": r["config"]["seed"], **{m: r["metrics"][m] for m in METRICS},
            "time_s": r["time_s"], "n_tree_calls": r.get("n_tree_calls"),
            "learners_final": r.get("n_learners_final"), "n_br_drifts": r.get("n_br_drifts"),
            "literal": bool(r["config"].get("literal")), "code_version": r.get("code_version"),
            "selection_quality": r.get("selection_quality"),
            "config": r["config"],
        })
    return pd.DataFrame(rows)


def random_quality_after_drift(cfg: dict) -> dict:
    """Qualidade, depois do drift, dos pares do controle aleatório no sintético.

    O seletor aleatório sorteia os pares uma única vez e nunca resseleciona, então o JSON
    só tem o registro de antes do drift. Os pares ficam os mesmos depois do drift; aqui
    eles são reconstruídos pela semente (mesmo PairSelector da execução) e comparados com
    as dependências verdadeiras da segunda fase do gerador.
    """
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from marlene.selection import PairSelector
    from streams.synthetic import make_dependency_stream

    n = cfg["syn_n"]
    _, _, info = make_dependency_stream(n=n, drift_at=n // 2, n_base=cfg["syn_base"],
                                        n_dep=cfg["syn_dep"], seed=cfg["data_seed"])
    sel = PairSelector(info["true_deps"][0].shape[0], mode="random", k=int(cfg["k"]), phi_decay=cfg["phi_decay"],
                       reselect_every=cfg["reselect_every"],
                       reselect_on_drift=not cfg["no_drift_reselect"], seed=cfg["seed"])
    active = sel._select()
    out = {}
    for phase, D in enumerate(info["true_deps"]):
        hit = int((active & D).sum())
        out[phase] = {"precision": hit / max(int(active.sum()), 1), "recall": hit / max(int(D.sum()), 1)}
    return out


def topk_static_quality_after_drift(cfg: dict) -> dict:
    """Qualidade, depois do drift, dos pares do top-k φ estático no sintético.

    O estático escolhe uma vez, em t = reselect_every, a partir do φ dos exemplos vistos
    até ali. A escolha é reconstruída alimentando o mesmo PairSelector com esses exemplos.
    """
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from marlene.selection import PairSelector
    from streams.synthetic import make_dependency_stream

    n = cfg["syn_n"]
    _, Y, info = make_dependency_stream(n=n, drift_at=n // 2, n_base=cfg["syn_base"],
                                        n_dep=cfg["syn_dep"], seed=cfg["data_seed"])
    sel = PairSelector(Y.shape[1], mode="topk", k=int(cfg["k"]), phi_decay=cfg["phi_decay"],
                       reselect_every=cfg["reselect_every"], seed=cfg["seed"], reselect=False)
    for t in range(cfg["reselect_every"]):
        sel.observe(Y[t])
        sel.step(t + 1, [])
    out = {}
    for phase, D in enumerate(info["true_deps"]):
        hit = int((sel.active & D).sum())
        out[phase] = {"precision": hit / max(int(sel.active.sum()), 1), "recall": hit / max(int(D.sum()), 1)}
    return out


def cond_label(fam: str, k) -> str:
    return FAMILY_LABEL[fam] + ("" if k is None or pd.isna(k) else f" k={int(k)}")


# --- estatística ----------------------------------------------------------------

def bootstrap_median_ci(d: np.ndarray, level: float = 0.95, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(N_BOOT, len(d)))
    meds = np.median(d[idx], axis=1)
    a = (1 - level) / 2
    return float(np.quantile(meds, a)), float(np.quantile(meds, 1 - a))


def wilcoxon_p(d: np.ndarray) -> float:
    if np.allclose(d, 0):
        return 1.0
    return float(wilcoxon(d, alternative="two-sided", zero_method="wilcox").pvalue)


def holm(p: np.ndarray) -> np.ndarray:
    """Correção de Holm (step-down), p ajustados monotônicos e limitados a 1."""
    p = np.asarray(p, dtype=float)
    n = len(p)
    order = np.argsort(p)
    adj = np.empty(n)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (n - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def verdict(lo: float, hi: float, p_holm: float) -> str:
    if -DELTA < lo and hi < DELTA:
        return "equivalente"
    if lo > 0 and p_holm < 0.05:
        return "superior"
    if hi < 0 and p_holm < 0.05:
        return "inferior"
    return "inconclusivo"


def paired(df: pd.DataFrame, a: tuple, b: tuple, metric: str) -> dict | None:
    """Compara a condição a com a referência b, pareando por semente."""
    def sel(c):
        fam, k = c
        q = df[df.family == fam]
        q = q[q.k.isna()] if k is None else q[q.k == k]
        return q.set_index("seed")[metric]
    xa, xb = sel(a), sel(b)
    common = xa.index.intersection(xb.index)
    if len(common) < 5:
        return None
    d = (xa.loc[common] - xb.loc[common]).to_numpy()
    lo, hi = bootstrap_median_ci(d)
    return {"n": len(common), "delta_med": float(np.median(d)), "delta_mean": float(d.mean()),
            "ci_lo": lo, "ci_hi": hi, "p": wilcoxon_p(d),
            "wins": int((d > 0).sum()), "losses": int((d < 0).sum())}


def block(df: pd.DataFrame, pairs: list[tuple], ref_name: str) -> pd.DataFrame:
    """Uma família de comparações (Holm aplicado dentro de dataset × métrica)."""
    rows = []
    for ds, g in df.groupby("dataset"):
        for metric in METRICS:
            part = []
            for a, b in pairs:
                r = paired(g, a, b, metric)
                if r is not None:
                    part.append({"dataset": ds, "metric": metric, "family": a[0], "k": a[1],
                                 "reference": ref_name if ref_name else cond_label(*b), **r})
            if part:
                padj = holm(np.array([r["p"] for r in part]))
                for r, pa in zip(part, padj):
                    r["p_holm"] = float(pa)
                    r["verdict"] = verdict(r["ci_lo"], r["ci_hi"], pa)
                rows += part
    return pd.DataFrame(rows)


def classify(v_br: str, v_brpw: str) -> str:
    """Posição de uma variante em relação ao BR e ao BRPW."""
    if v_br == "inferior":
        return "abaixo do BR"
    if v_brpw == "superior":
        return "acima do BRPW"
    if v_brpw == "equivalente":
        return "empata com o BRPW"
    if v_br == "superior" and v_brpw == "inferior":
        return "entre BR e BRPW"
    if v_br == "equivalente":
        return "empata com o BR"
    if v_br == "superior":
        return "acima do BR (sem conclusão contra o BRPW)"
    if v_brpw == "inferior":
        return "abaixo do BRPW (sem conclusão contra o BR)"
    return "inconclusivo"


# --- tabelas e figuras ---------------------------------------------------------------

def summary_table(g: pd.DataFrame) -> pd.DataFrame:
    order = {"br": 0, "brpw": 1, "topk": 2, "random": 3, "placebo": 4, "topk_static": 5, "random_resample": 6}
    agg = g.groupby(["family", "k"], dropna=False).agg(
        n=("seed", "count"),
        **{f"{METRIC_LABEL[m]}_media": (m, "mean") for m in METRICS},
        **{f"{METRIC_LABEL[m]}_dp": (m, "std") for m in METRICS},
        classificadores=("learners_final", "mean"),
        chamadas_arvore=("n_tree_calls", "mean"),
    ).reset_index()
    agg["ord"] = agg.family.map(order)
    agg = agg.sort_values(["ord", "k"]).drop(columns="ord")
    agg.insert(0, "condicao", [cond_label(f, k) for f, k in zip(agg.family, agg.k)])
    return agg.drop(columns=["family", "k"])


def fmt_table(t: pd.DataFrame) -> str:
    cols = ["condicao", "n"] + [f"{METRIC_LABEL[m]}" for m in METRICS] + ["classificadores"]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in t.iterrows():
        vals = [r.condicao, str(int(r.n))]
        vals += [f"{r[METRIC_LABEL[m] + '_media']:.3f} ± {r[METRIC_LABEL[m] + '_dp']:.3f}" for m in METRICS]
        vals += [f"{r.classificadores:.0f}"]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def cost_table(timing: pd.DataFrame, runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for ds, g in timing.groupby("dataset"):
        br = g[g.family == "br"].time_s.mean()
        brpw = g[g.family == "brpw"].time_s.mean()
        for _, r in g.iterrows():
            grid = runs[(runs.dataset == ds) & (runs.family == r.family) &
                        ((runs.k == r.k) | (runs.k.isna() & pd.isna(r.k)))]
            rows.append({"dataset": ds, "condicao": cond_label(r.family, r.k), "family": r.family, "k": r.k,
                         "seed": r.seed, "tempo_s": r.time_s,
                         "x_BR": r.time_s / br if br else np.nan,
                         "frac_BRPW": r.time_s / brpw if brpw else np.nan,
                         "chamadas_arvore": r.n_tree_calls, "classificadores": r.learners_final,
                         "macro_grade": grid.macro_gmean.mean() if len(grid) else np.nan})
    return pd.DataFrame(rows)


def plot_cost(runs: pd.DataFrame, cost: pd.DataFrame, out: Path) -> list[str]:
    files = []
    colors = {"br": "#444444", "brpw": "#c0392b", "topk": "#2471a3", "random": "#7d8a96", "placebo": "#b9a36b"}
    for ds, g in runs.groupby("dataset"):
        c = cost[cost.dataset == ds] if len(cost) else cost
        use_time = len(c) > 0
        fig, ax = plt.subplots(figsize=(6.4, 4.2))
        agg = g.groupby(["family", "k"], dropna=False).agg(
            macro=("macro_gmean", "mean"), learners=("learners_final", "mean")).reset_index()
        # uma linha por família (k crescente), com legenda; nos pontos, só o valor de k
        offsets = {"topk": (5, 4), "random": (5, -10), "placebo": (-14, 4)}
        xlabel = "classificadores no fim (média nas sementes, escala log)"
        for fam in ["br", "brpw"] + FAMILIES:
            pts = []
            for _, r in agg[agg.family == fam].iterrows():
                x = r.learners
                if use_time:
                    t = c[(c.family == r.family) & ((c.k == r.k) | (c.k.isna() & pd.isna(r.k)))]
                    if not len(t):
                        continue
                    x = t.tempo_s.mean()
                    xlabel = "tempo (s, escala log)"
                pts.append((r.k, x, r.macro))
            if not pts:
                continue
            pts.sort(key=lambda p: (p[0] if pd.notna(p[0]) else 0))
            xs, ys = [p[1] for p in pts], [p[2] for p in pts]
            if fam in ("br", "brpw"):
                ax.scatter(xs, ys, color=colors[fam], s=55, zorder=4, label=FAMILY_LABEL[fam])
                ax.annotate(FAMILY_LABEL[fam], (xs[0], ys[0]), textcoords="offset points",
                            xytext=(6, 4), fontsize=8, color=colors[fam], weight="bold")
                continue
            ax.plot(xs, ys, "-o", color=colors[fam], ms=6, lw=1.2, zorder=3, label=FAMILY_LABEL[fam])
            for k, x, y in pts:
                ax.annotate(f"k={int(k)}", (x, y), textcoords="offset points",
                            xytext=offsets[fam], fontsize=7, color=colors[fam])
        ax.legend(fontsize=8, loc="best")
        ax.set_xscale("log")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Macro G-Mean (média nas sementes)")
        ax.set_title(f"Custo × desempenho: {DATASET_LABEL.get(ds, ds)}")
        ax.grid(alpha=0.3, which="both", lw=0.5)
        fig.tight_layout()
        f = out / f"custo_desempenho_{ds}.png"
        fig.savefig(f, dpi=150)
        plt.close(fig)
        files.append(f.name)
    return files


def plot_controls(runs: pd.DataFrame, out: Path) -> str | None:
    """Média por k do top-k φ, do top-k φ estático e dos dois aleatórios, com BR e BRPW como referência."""
    if not runs.family.isin(CONTROL_FAMILIES).any():
        return None
    style = {"topk": ("#2471a3", "-", "o"), "topk_static": ("#2471a3", "--", "s"),
             "random": ("#7d8a96", "-", "o"), "random_resample": ("#7d8a96", "--", "s")}
    dss = [d for d in ["yeast", "read", "synthetic"] if d in set(runs.dataset)]
    fig, axes = plt.subplots(2, len(dss), figsize=(4.0 * len(dss), 6.4), squeeze=False)
    for j, ds in enumerate(dss):
        g = runs[runs.dataset == ds]
        for i, metric in enumerate(["macro_gmean", "micro_gmean"]):
            ax = axes[i, j]
            for ref, col in (("br", "#444444"), ("brpw", "#c0392b")):
                v = g[g.family == ref][metric].mean()
                ax.axhline(v, color=col, lw=1, ls=":", label=FAMILY_LABEL[ref])
            for fam, (col, ls, mk) in style.items():
                s = g[g.family == fam].groupby("k")[metric].mean()
                if len(s):
                    ax.plot(s.index.astype(int), s.values, ls=ls, marker=mk, color=col, ms=5, lw=1.3,
                            label=FAMILY_LABEL[fam])
            ax.set_xticks([1, 2, 3, 5])
            ax.grid(alpha=0.3, lw=0.5)
            if i == 0:
                ax.set_title(DATASET_LABEL[ds])
            if i == 1:
                ax.set_xlabel("k (pares por rótulo-alvo)")
            if j == 0:
                ax.set_ylabel(f"{METRIC_LABEL[metric]} G-Mean (média)")
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=6, fontsize=8, frameon=False)
    fig.suptitle("Top-k φ, top-k φ estático, aleatório e aleatório ressorteado: média por k", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    f = out / "controles.png"
    fig.savefig(f, dpi=150)
    plt.close(fig)
    return f.name


def selection_synthetic(runs: pd.DataFrame, out: Path, drift_at: int = 5000):
    syn = runs[(runs.dataset == "synthetic") & runs.family.isin(["topk", "random", "topk_static", "random_resample"])]
    rows, series = [], {}
    for (fam, k), g in syn.groupby(["family", "k"]):
        per_seed = []
        for sq, cfg in zip(g.selection_quality, g.config):
            if not sq:
                continue
            q = pd.DataFrame(sq)
            if fam == "topk_static" and not (q.t > drift_at).any():
                rq = topk_static_quality_after_drift(cfg)
                assert abs(rq[0]["precision"] - q.precision.iloc[0]) < 1e-12, "reconstrução do estático divergiu"
                q = pd.concat([q, pd.DataFrame([{"t": drift_at + 1, "precision": rq[1]["precision"],
                                                 "recall": rq[1]["recall"]}])], ignore_index=True)
            if fam == "random" and not (q.t > drift_at).any():
                # pares fixos: reavaliados contra as dependências de depois do drift
                after = random_quality_after_drift(cfg)[1]
                q = pd.concat([q, pd.DataFrame([{"t": drift_at + 1, **after}])], ignore_index=True)
            per_seed.append(q)
        if not per_seed:
            continue
        allq = pd.concat(per_seed)
        for phase, q in (("antes", allq[allq.t <= drift_at]), ("depois", allq[allq.t > drift_at])):
            rows.append({"family": fam, "k": int(k), "fase": phase,
                         "precisao_media": q.precision.mean(), "revocacao_media": q.recall.mean(),
                         "n_registros": len(q)})
        if fam == "topk":
            series[int(k)] = allq.groupby("t")[["precision", "recall"]].mean()
    tab = pd.DataFrame(rows)
    if series:
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
        for k, s in sorted(series.items()):
            axes[0].plot(s.index, s.precision, label=f"k={k}")
            axes[1].plot(s.index, s.recall, label=f"k={k}")
        for ax, t in zip(axes, ("Precisão da seleção", "Revocação da seleção")):
            ax.axvline(drift_at, color="k", ls="--", lw=0.8)
            ax.set_title(t)
            ax.set_xlabel("exemplo")
            ax.grid(alpha=0.3, lw=0.5)
        axes[0].set_ylabel("média nas sementes")
        axes[1].legend(fontsize=8)
        fig.suptitle("Top-k φ no sintético (linha tracejada: drift)", fontsize=10)
        fig.tight_layout()
        fig.savefig(out / "selecao_sintetico.png", dpi=150)
        plt.close(fig)
    return tab


# --- principal -------------------------------------------------------------------

def fmt_cmp(r) -> str:
    return (f"{r.delta_med:+.3f} [{r.ci_lo:+.3f}, {r.ci_hi:+.3f}], p_Holm={r.p_holm:.3g}, "
            f"{r.wins}V/{r.losses}D → {r.verdict}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/principal")
    ap.add_argument("--timing", default="results/tempo")
    ap.add_argument("--controls", default="results/controles",
                    help="pasta com os controles adicionais (top-k φ estático e aleatório ressorteado)")
    ap.add_argument("--out", default="reports/analise")
    args = ap.parse_args(argv)

    runs_dir = ROOT / args.runs
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    runs = load_runs(runs_dir)
    if runs.empty:
        raise SystemExit(f"nenhum JSON em {runs_dir}")
    ctrl_dir = ROOT / args.controls
    if ctrl_dir.exists():
        ctrl = load_runs(ctrl_dir)
        if len(ctrl):
            runs = pd.concat([runs, ctrl], ignore_index=True)
    timing_dir = ROOT / args.timing
    timing = load_runs(timing_dir) if timing_dir.exists() else pd.DataFrame()

    md = ["# Resultados", "",
          f"Fonte: `{args.runs}` ({len(runs)} execuções; versões do código: "
          f"{', '.join(sorted(runs.code_version.dropna().unique()))}).",
          f"Tempo: `{args.timing}` ({len(timing)} execuções no modo literal, em sequência)." if len(timing) else
          "Tempo: sem medição sequencial no modo literal ainda.", "",
          "Estatística: Δ = condição − referência, pareado por semente; mediana de Δ com IC de 95% por "
          "bootstrap; Wilcoxon bilateral com Holm por dataset × métrica × referência; δ = 0,01.", ""]

    # 1. tabelas
    for ds in ["yeast", "read", "synthetic"]:
        g = runs[runs.dataset == ds]
        if g.empty:
            continue
        t = summary_table(g)
        t.to_csv(out / f"tabela_{ds}.csv", index=False)
        md += [f"## {DATASET_LABEL[ds]}: média ± desvio nas sementes", "", fmt_table(t), ""]

    # 2. contra BR e BRPW
    variants = sorted({(f, int(k)) for f, k in zip(runs.family, runs.k) if f in FAMILIES},
                      key=lambda v: (FAMILIES.index(v[0]), v[1]))
    vs_br = block(runs, [(v, ("br", None)) for v in variants], "BR")
    vs_brpw = block(runs, [(v, ("brpw", None)) for v in variants], "BRPW")
    both = pd.concat([vs_br, vs_brpw])
    both.to_csv(out / "contra_br_brpw.csv", index=False)
    brpw_br = block(runs, [(("brpw", None), ("br", None))], "BR")
    brpw_br.to_csv(out / "brpw_contra_br.csv", index=False)

    md += ["## BRPW completo contra o BR", ""]
    for _, r in brpw_br.iterrows():
        md.append(f"- {DATASET_LABEL[r.dataset]}, {METRIC_LABEL[r.metric]}: {fmt_cmp(r)}")
    md += ["", "## Posição de cada variante em relação ao BR e ao BRPW", "",
           "Classificação a partir dos veredictos contra o BR e contra o BRPW (Δ, IC e p na tabela "
           "`contra_br_brpw.csv`).", ""]
    cls_rows = []
    for metric in METRICS:
        md += [f"### {METRIC_LABEL[metric]}", "", "| dataset | variante | contra o BR | contra o BRPW | posição |",
               "|---|---|---|---|---|"]
        for ds in ["yeast", "read", "synthetic"]:
            for fam, k in variants:
                a = vs_br[(vs_br.dataset == ds) & (vs_br.metric == metric) & (vs_br.family == fam) & (vs_br.k == k)]
                b = vs_brpw[(vs_brpw.dataset == ds) & (vs_brpw.metric == metric) & (vs_brpw.family == fam) &
                            (vs_brpw.k == k)]
                if a.empty or b.empty:
                    continue
                a, b = a.iloc[0], b.iloc[0]
                pos = classify(a.verdict, b.verdict)
                cls_rows.append({"dataset": ds, "metric": metric, "family": fam, "k": k, "posicao": pos})
                md.append(f"| {DATASET_LABEL[ds]} | {cond_label(fam, k)} | {a.delta_med:+.3f} ({a.verdict}) | "
                          f"{b.delta_med:+.3f} ({b.verdict}) | {pos} |")
        md.append("")
    pd.DataFrame(cls_rows).to_csv(out / "posicao.csv", index=False)

    # 3. seleção: top-k contra aleatório, placebo contra aleatório
    ks = sorted({int(k) for k in runs.k.dropna()})
    sel = pd.concat([
        block(runs, [(("topk", k), ("random", k)) for k in ks], "aleatório (mesmo k)").assign(comparacao="top-k φ − aleatório"),
        block(runs, [(("placebo", k), ("random", k)) for k in ks], "aleatório (mesmo k)").assign(comparacao="placebo − aleatório"),
    ])
    sel.to_csv(out / "selecao.csv", index=False)
    md += ["## A seleção importa? (Macro)", ""]
    for comp in ["top-k φ − aleatório", "placebo − aleatório"]:
        md += [f"**{comp}**", ""]
        s = sel[(sel.comparacao == comp) & (sel.metric == "macro_gmean")]
        for _, r in s.iterrows():
            md.append(f"- {DATASET_LABEL[r.dataset]}, k={int(r.k)}: {fmt_cmp(r)}")
        md.append("")

    # 3b. controles adicionais: top-k φ estático e aleatório ressorteado
    if runs.family.isin(CONTROL_FAMILIES).any():
        comps = [
            ("topk_static", "random", "top-k φ estático − aleatório"),
            ("topk", "random_resample", "top-k φ − aleatório ressorteado"),
            ("topk", "topk_static", "top-k φ − top-k φ estático"),
            ("random_resample", "random", "aleatório ressorteado − aleatório"),
        ]
        ctl = pd.concat([block(runs, [((a, k), (b, k)) for k in ks], FAMILY_LABEL[b] + " (mesmo k)").assign(comparacao=c)
                         for a, b, c in comps])
        ctl = pd.concat([ctl,
                         block(runs, [((f, k), ("brpw", None)) for f in CONTROL_FAMILIES for k in ks], "BRPW")
                         .assign(comparacao="controle − BRPW"),
                         block(runs, [((f, k), ("br", None)) for f in CONTROL_FAMILIES for k in ks], "BR")
                         .assign(comparacao="controle − BR")])
        ctl = ctl[ctl.columns] if len(ctl) else pd.DataFrame(columns=["comparacao", "metric", "dataset", "k"])
        ctl.to_csv(out / "controles.csv", index=False)
        md += ["## Controles adicionais", "",
               f"Fonte adicional: `{args.controls}` "
               f"({int(runs.family.isin(CONTROL_FAMILIES).sum())} execuções).", ""]
        for metric in METRICS:
            md += [f"### {METRIC_LABEL[metric]}", ""]
            for _, _, c in comps:
                md += [f"**{c}**", ""]
                for _, r in ctl[(ctl.comparacao == c) & (ctl.metric == metric)].iterrows():
                    md.append(f"- {DATASET_LABEL[r.dataset]}, k={int(r.k)}: {fmt_cmp(r)}")
                md.append("")
        fig_ctl = plot_controls(runs, out)
        if fig_ctl:
            md += [f"Figura: `{fig_ctl}`.", ""]

    # 4. custo
    if len(timing):
        cost = cost_table(timing, runs)
        cost.to_csv(out / "custo.csv", index=False)
        md += ["## Custo (modo literal, execução sequencial, uma semente)", "",
               "| dataset | condição | tempo (s) | × BR | fração do BRPW | chamadas à árvore | classificadores | Macro (grade) |",
               "|---|---|---|---|---|---|---|---|"]
        for _, r in cost.iterrows():
            md.append(f"| {DATASET_LABEL[r.dataset]} | {r.condicao} | {r.tempo_s:.1f} | {r.x_BR:.1f} | "
                      f"{r.frac_BRPW:.3f} | {r.chamadas_arvore:,} | {r.classificadores} | {r.macro_grade:.3f} |")
        md.append("")
    else:
        cost = pd.DataFrame()
    figs = plot_cost(runs, cost, out)
    md += ["Figuras de custo × desempenho: " + ", ".join(f"`{f}`" for f in figs), ""]

    # 5. seleção no sintético
    tab = selection_synthetic(runs, out)
    if len(tab):
        tab.to_csv(out / "selecao_sintetico.csv", index=False)
        md += ["## Sintético: precisão e revocação da seleção", "",
               "| método | k | fase | precisão | revocação |", "|---|---|---|---|---|"]
        for _, r in tab.iterrows():
            md.append(f"| {FAMILY_LABEL[r.family]} | {r.k} | {r.fase} | {r.precisao_media:.3f} | "
                      f"{r.revocacao_media:.3f} |")
        md += ["", "Figura: `selecao_sintetico.png`.", ""]

    (out / "resumo.md").write_text("\n".join(md), encoding="utf-8")
    print(f"ok: {out}")


if __name__ == "__main__":
    main()
