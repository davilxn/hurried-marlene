# BRPW-MARLENE Seletivo

Projeto final de *Machine Learning em Ambientes Não Estacionários* (CIn/UFPE), Prof. Adriano Lorena Inácio.
Autor: Davi Santos Alexandrino.

**O entregável principal é o relatório: [`reports/relatorio_final.md`](reports/relatorio_final.md).** Este repositório contém o código, os resultados brutos e as instruções para reproduzi-los.

## O projeto

Reimplementação em Python do BR-MARLENE e do BRPW-MARLENE (Du et al., ICDM 2025) e a variante **top-k φ**: cada rótulo mantém classificadores pairwise só para os k rótulos de maior |φ| em relação a ele, com φ estimado online com esquecimento e reseleção periódica e no drift. A variante é comparada com o BR-MARLENE (sem pares), o BRPW-MARLENE completo, k pares aleatórios (sorteados uma vez ou de novo a cada reseleção), o top-k φ estático (seleção única) e um placebo (os pares do aleatório, com a informação do rótulo trocada por ruído). A avaliação usa o Yeast, fluxos sintéticos de Read et al. (2012) e um sintético com dependências conhecidas (SynthDep).

**Principais resultados** (detalhes, testes estatísticos e ressalvas no relatório):
- **Custo:** com k = 3, o top-k φ custa de 13% a 23% do tempo do BRPW completo.
- **H1** (alcançar o BRPW a uma fração do custo): atendida no Yeast e no Read, mas só onde o próprio BRPW não supera o BR; no SynthDep, não.
- **H2** (escolher por φ supera o sorteio): parcialmente suportada; não contra o aleatório fixo, mas sim contra os controles adicionais no Yeast e, em parte, no Read.
- **H3** (os pares ajudam pela informação do outro rótulo): refutada nos pares sorteados; o ganho vem do efeito de ensemble.

## Documentos (`reports/`)

| Arquivo | Conteúdo |
|---|---|
| `relatorio_final.md` | o relatório do projeto |
| `implementacao.md` | o algoritmo como implementado: correspondência com cada arquivo Java, DDM-OCI, método proposto, divergências D1 a D9 e o que cada teste cobre |
| `validacao.md` | comparação com os números do artigo no Yeast |
| `analise/` | tabelas (CSV), figuras e `resumo.md` gerados por `experiments/analyze.py` |
| `proposta.pdf`, `proposta.tex` | a proposta original entregue no início da disciplina (o título provisório falava em "poda de dependências"; a poda por contribuição ficou como extensão não realizada) |

## Instalação

Python 3.11 ou mais recente (os experimentos rodaram em Python 3.13).

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt     # river 0.27.0, numpy, scipy, pandas, matplotlib, pytest
.venv\Scripts\python -m pytest                              # 65 testes
```

Os comandos estão no formato do Windows; em Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`.

## Dados

- **Yeast** (formato MEKA): baixar `src/main/data/Yeast.arff.bz2` de https://github.com/Waikato/meka, descompactar e salvar como `data/raw/Yeast.arff` (fora do git).
- **Read et al. (2012)**: gerados pelo `MetaMultilabelGenerator` do MOA 2024.07.0, um fluxo por semente, em `data/read/s{semente}.arff` (fora do git). Exigem um JDK 17 e o release do MOA:

  ```bash
  set MLANE_JAVA=C:\caminho\para\java.exe
  set MLANE_MOA=C:\caminho\para\moa-release-2024.07.0
  .venv\Scripts\python experiments/gen_read.py --seeds 101-120
  ```

  O comando exato do MOA está no cabeçalho do script. O script regrava `data/read/SHA256SUMS`; se `git diff data/read/SHA256SUMS` não mostrar diferença, os fluxos são os mesmos dos experimentos.
- **SynthDep**: gerado em memória por `src/streams/synthetic.py`, a partir de `--data-seed`.

## Como reproduzir

```bash
# 1. grade principal: 14 condições, modo normal (Yeast e SynthDep com sementes 101-120; Read com 101-110)
.venv\Scripts\python experiments/run_all.py --workers 4 --datasets yeast synthetic
.venv\Scripts\python experiments/run_all.py --workers 4 --datasets read --seeds 101 102 103 104 105 106 107 108 109 110

# 2. controles adicionais: top-k φ estático e aleatório ressorteado, mesmas sementes
.venv\Scripts\python experiments/run_all.py --controls --workers 4 --datasets yeast synthetic
.venv\Scripts\python experiments/run_all.py --controls --workers 4 --datasets read --seeds 101 102 103 104 105 106 107 108 109 110

# 3. medição de tempo: modo literal, uma execução por vez, semente 101 (máquina sem outra carga)
.venv\Scripts\python experiments/timing.py

# 4. análise: tabelas, testes estatísticos e figuras em reports/analise/
.venv\Scripts\python experiments/analyze.py
```

**Tempo de computação** (Intel i5-10210U): somando as execuções, a grade principal levou cerca de 25 horas de processamento, os controles cerca de 12 horas e a medição de tempo cerca de 2,8 horas em sequência. Com 4 processos em paralelo, as etapas 1 e 2 levam algumas horas cada; a maior parte do custo é o BRPW completo no Read (cerca de 1h40 por semente no modo literal). A etapa 4 leva poucos minutos.

O `run_all.py` pula as execuções cujo JSON já existe, então pode ser interrompido e retomado; `--dry-run` lista as execuções sem rodar. A regra de quantas sementes do Read entrariam na análise foi fixada antes dos resultados e está em `results/principal/REGRA_SEMENTES_READ.md`.

**Validação contra o artigo** (Yeast, reamostragem como no Java), resultados em `results/validation_moa/` e leitura em `reports/validacao.md`:

```bash
.venv\Scripts\python experiments/run.py --dataset yeast --method br   --seed S --poisson java --out results/validation_moa      # S = 1, 2, 3
.venv\Scripts\python experiments/run.py --dataset yeast --method br   --seed S --poisson random --tag rng --out results/validation_moa
.venv\Scripts\python experiments/run.py --dataset yeast --method brpw --seed 1 --poisson java --out results/validation_moa
.venv\Scripts\python experiments/run.py --dataset yeast --method brpw --seed 1 --poisson java --pw-bug --tag javabug --out results/validation_moa
```

### Uma execução isolada

```bash
.venv\Scripts\python experiments/run.py --dataset yeast --method topk --k 3 --seed 101
.venv\Scripts\python experiments/run.py --dataset read --data-seed 101 --method brpw --seed 101 --literal
.venv\Scripts\python experiments/run.py --dataset synthetic --data-seed 101 --method random --placebo --k 2 --seed 101
.venv\Scripts\python experiments/run.py --dataset yeast --method topk --static --k 3 --seed 101
.venv\Scripts\python experiments/run.py --dataset yeast --method random --resample --k 3 --seed 101
```

| Opção | Efeito |
|---|---|
| `--method` | `br`, `brpw` (todos os pares), `topk` (k pares por \|φ\|), `random` (k pares sorteados uma vez) |
| `--placebo` | com `random`: a entrada extra dos pares vira ruído Bernoulli |
| `--static` | com `topk`: seleciona só em t = 100, sem reseleção |
| `--resample` | com `random`: sorteia de novo sempre que o top-k resselecionaria |
| `--k` | pares por rótulo-alvo |
| `--phi-decay`, `--reselect-every`, `--no-drift-reselect` | parâmetros da seleção |
| `--literal` | chama a árvore tantas vezes quanto o código Java (mesmas predições; tempo comparável ao do artigo) |
| `--poisson` | `random` (padrão, gerador persistente) ou `java` (como no Java oficial, só para a validação) |
| `--pw-bug` | reproduz o erro de ponderação dos pares do Java (só para a validação) |
| `--detector` | `moa` (padrão, DDM-OCI portado) ou `reconstruido` (versão inicial do detector, mantida só para reproduzir `results/validation/`) |

Cada execução grava, em `--out`, um JSON com a configuração, a semente, a versão do código, as métricas, o tempo, o número de chamadas à árvore, o número de classificadores e, no SynthDep, a precisão e a revocação da seleção (as predições vão num NPZ, fora do git).

## Estrutura

```
reports/          relatorio_final.md, implementacao.md, validacao.md, proposta, analise/
src/marlene/      perf.py (calibração e pesos), sublearner.py, br_marlene.py,
                  brpw_marlene.py (inclui o placebo), selection.py (φ, top-k, aleatório e controles),
                  ddm_oci.py, java_random.py
src/streams/      arff.py (Yeast e Read), synthetic.py (SynthDep)
src/evaluation/   metrics.py (Macro/Micro/LS-G-Mean em janela), prequential.py
experiments/      run.py, run_all.py, grid.py, timing.py, analyze.py, gen_read.py
data/             raw/Yeast.arff e read/ (fora do git; hashes do Read em read/SHA256SUMS)
results/          principal/ (700 execuções), controles/ (400), tempo/ (32, modo literal),
                  triagem_read/ (escolha da configuração do Read), validation*/ (validação)
tests/
```
