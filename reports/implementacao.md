# Implementação: de onde vem cada parte e onde ela diverge da fonte

Este documento descreve a implementação em Python (`src/`) e responde a três perguntas para cada parte:

1. **De onde vem?** Qual arquivo e qual trecho do código de referência ela reproduz.
2. **É fiel?** Onde ela reproduz a fonte exatamente e como isso foi verificado.
3. **Onde diverge, e por quê?** Cada divergência tem um código (D1 a D9) e uma justificativa.

Fontes de referência:

- **MARLENE:** código Java oficial dos autores, github.com/nino2222/MARLENE, consultado localmente em `referencia/MARLENE/` (somente leitura, fora deste repositório). Onde o código diverge do artigo (Du et al., ICDM 2025), **vale o código**.
- **DDM-OCI:** a classe não está no repositório do MARLENE (os autores usaram um MOA modificado). A referência é a implementação Java do MOA mantida no grupo da L. Minku, repositório público `michaelchiucw/CDCMS.CIL` (seção 4).
- **Gerador de Read et al. (2012):** o `MetaMultilabelGenerator` do próprio MOA 2024.07.0, executado sem modificação (seção 8).

---

## 1. Visão geral do algoritmo

Notação: L rótulos binários y₀, …, y_{L−1}; x é o vetor de atributos. Os exemplos chegam um a um, e cada um é **primeiro testado e depois usado no treino** (protocolo prequencial).

**BR-MARLENE.** Para cada rótulo j existe uma lista de sub-classificadores binários (Hoeffding Trees). A lista começa com um elemento e ganha um novo a cada drift detectado; nada é removido. Cada sub-classificador h guarda, **para cada rótulo-alvo j**, uma tabela de desempenho: as contagens TP/FP/TN/FN e os acumuladores λ_sc e λ_sw, que definem o peso α = λ_sc / (λ_sc + λ_sw). O voto de h para o rótulo j é calibrado pelas contagens de h em j (seção 5), e a predição de j é a soma dos votos calibrados de **todos** os sub-classificadores, ponderados pelo α de cada um em j. É assim que um classificador de um rótulo transfere conhecimento para outro.

**BRPW-MARLENE.** Acrescenta classificadores de pares (PW). O classificador do par i → j recebe x mais **um atributo extra com a informação do rótulo i** e prevê y_j:

- no treino, o atributo extra é o y_i verdadeiro;
- na predição, é o ŷ_i previsto pelo BR.

A predição final do rótulo i é

  F[i] = V[i] + Σ_{j ≠ i} max(V[j]) · D[j][i],

em que V é o voto do BR e D[j][i] é o voto combinado dos classificadores PW na dependência j → i (Eq. 14 do artigo). Há L·(L−1) pares, e cada classificador PW é avaliado em todas as L·(L−1) dependências-alvo para atualizar os pesos. É daí que vem o custo O(L²·L²) por exemplo.

**Variantes deste projeto (seção 7).** Mantêm ativos só k pares por rótulo-alvo: o top-k por |φ| (proposta), k aleatórios (controle) e k aleatórios com a entrada extra trocada por ruído (placebo).

---

## 2. Mapa Java → Python

| Java (`referencia/MARLENE/`) | Python (`src/`) | Conteúdo |
|---|---|---|
| `learners/BLearner.java`, `learners/DLearner.java` | `marlene/sublearner.py` (`SubLearner`) | sub-classificador: árvore, reamostragem Poisson, detector, classificador reserva |
| `learners/LPerformance.java` | `marlene/perf.py` (`PerfTable`, `calibrate`, `correction_weights`) | calibração PPV/NPV e atualização de λ_sc, λ_sw e α, vetorizadas numa tabela (sub-classificadores × alvos) |
| `learners/BRMarlene.java` | `marlene/br_marlene.py` (`BRMarlene`) | listas por rótulo, ordem de treino, reinício de desempenho no drift, predição |
| `learners/BRPWMarlene.java` | `marlene/brpw_marlene.py` (`BRPWMarlene`) | pares, ponderação por dependência, predição combinada |
| `moa.classifiers.core.driftdetection.DDM_OCI` (CDCMS.CIL) | `marlene/ddm_oci.py` (`DDMOCI`) | detector de drift (seção 4) |
| `java.util.Random` + `moa.core.MiscUtils.poisson` | `marlene/java_random.py` | gerador do Java, para reproduzir a reamostragem original (D1) |
| `moa.classifiers.trees.HoeffdingTree` | `river.tree.HoeffdingTreeClassifier` | modelo base, com os parâmetros padrão das duas bibliotecas |
| `evaluation/SWEvaluation.java`, `evaluation/Evaluation.java` | `evaluation/metrics.py`, `evaluation/prequential.py` | prequencial, janela deslizante, Macro/Micro/LS-G-Mean |
| — (contribuição do projeto) | `marlene/selection.py` (`PhiTracker`, `PairSelector`) e o placebo em `brpw_marlene.py` | seleção de pares |
| — | `streams/arff.py`, `streams/synthetic.py`, `experiments/gen_read.py` | leitura de ARFF, nosso sintético, geração dos streams de Read |

---

## 3. Sub-classificador (`sublearner.py` ← `BLearner.java` / `DLearner.java`)

**Treino com reamostragem Poisson** (`BLearner.java:150-160`). Ao receber (x, y):

```
se y == 0: nN += 1, senão: nP += 1
m = max(nN, nP)
λ = m/nN se y == 0, senão m/nP
k = Poisson(λ);  treinar a árvore com peso k
```

A classe minoritária recebe λ > 1 e é sobreamostrada. No Python: `SubLearner.learn`. A divergência na forma de sortear k está em D1.

**Voto.** O voto da árvore é normalizado para somar 1; se a soma é 0, os dois votos ficam 0 (`BLearner.getVotesForInstance`, linha 51). No Python: `SubLearner.vote`.

**Detecção de drift** (`BLearner.java:76-115`). Antes do treino, o sub-classificador **mais recente** do rótulo informa ao detector se acertou o exemplo (`correctlyClassifies`, `input(prediction ? 0.0 : 1.0, inst)`):

- **aviso:** cria um classificador reserva, se ainda não existe, e o treina com o exemplo;
- **drift:** o reserva entra na lista e passa a ser o mais recente;
- **em controle:** o reserva é descartado.

No Python: `SubLearner.detect_drift`, com a mesma máquina de estados. Diferença: se o drift vem sem aviso prévio, o Java devolveria `null`; aqui cria-se um sub-classificador novo (D4).

O `DLearner.java` (classificador PW) tem exatamente o mesmo mecanismo (linhas 44-80). Por isso, no Python, BR e PW usam a mesma classe `SubLearner`; a diferença está só na entrada (x com ou sem o atributo extra).

---

## 4. DDM-OCI (`ddm_oci.py`)

**O que é.** Detector de drift para fluxos desbalanceados (Wang, Minku et al., IJCNN 2013). Em vez de monitorar a taxa de erro global, como o DDM, ele monitora a **revocação da classe minoritária**, porque com desbalanceamento a taxa de erro global quase não muda quando a minoritária passa a ser errada.

**De onde vem.** O `BLearner.java` importa `moa.classifiers.core.driftdetection.DDM_OCI` e chama `input(prediction ? 0.0 : 1.0, inst)`, mas essa classe não existe no MOA público nem no repositório do MARLENE. A implementação Java com exatamente essa interface está no repositório público do grupo da L. Minku, coautora do MARLENE e do DDM-OCI (`michaelchiucw/CDCMS.CIL`, cadeia `DDM_OCI` → `DDM_GMean` → `DDM`). A classe `DDMOCI` é um porte linha a linha dessa cadeia. **Não há garantia de que seja idêntica à que os autores executaram;** é a candidata mais próxima disponível.

**O que ele faz, a cada exemplo** (`DDMOCI.update`):

1. **Tamanho de cada classe**, com esquecimento θ = 0,99: `est_c ← θ·est_c + 1[y = c]`, `b_c ← θ·b_c + 1`. A minoritária é a classe de menor `est_c / b_c`. Em caso de empate, fica o índice maior, como no Java.
2. **Revocação da classe verdadeira**, com fator de esquecimento 0,999: `R_y ← 0,999·R_y + 1[acertou]`, `B_y ← 0,999·B_y + 1`. Só a classe do exemplo é atualizada.
3. Para a minoritária m: `p = R_m / B_m` e `s = sqrt(p(1−p) / B_m)`.
4. Depois de 30 exemplos (contados sobre todos), registra (p_max, s_max) sempre que p + s ≥ (p + s)_max.
5. **Drift** se p − s ≤ p_max − 3·s_max; **aviso** se p − s ≤ p_max − 2·s_max. Depois de um drift, o detector reinicia no exemplo seguinte.

Peculiaridade do Java, mantida: com revocação exatamente 1, s = 0, e o teste vira 1 ≤ 1, ou seja, sinaliza drift. Há um teste unitário para isso (seção 10).

**Versão reconstruída (`DDMOCIReconstructed`).** Antes de encontrarmos o porte acima (29/11/2026), o detector foi reconstruído a partir do artigo do DDM-OCI. Ela fica disponível com `--detector reconstruido`, só para reproduzir a primeira validação (seção 9). Nenhum experimento atual a usa. Ver D3.

---

## 5. Calibração e pesos (`perf.py` ← `LPerformance.java`)

Para um sub-classificador h e um alvo j, com as contagens de h em j:

```
n = tp + fp + tn + fn
c_pos = n/(tp+fn) se tp+fn > 0, senão 1        c_neg = n/(fp+tn) se fp+tn > 0, senão 1
TPW = tp·c_pos / (tp·c_pos + fp·c_neg)          FPW = fp·c_neg / (tp·c_pos + fp·c_neg)
TNW = tn·c_neg / (tn·c_neg + fn·c_pos)          FNW = fn·c_pos / (tn·c_neg + fn·c_pos)
```

com 0 quando o numerador é 0 (`x == 0 ? 0 : x/y`, como no Java). TPW é o PPV corrigido pelo desbalanceamento e TNW, o NPV corrigido. O artigo escreve os fatores como n/(2n₊) e n/(2n₋); o 1/2 se cancela.

**Voto calibrado** (`BRMarlene.java:154-155`): dado o voto bruto [v₀, v₁],

```
P_neg = v₀·TNW + v₁·FPW
P_pos = v₀·FNW + v₁·TPW
```

**Atualização** (`LPerformance.update`, linhas 48-85), feita só com o stream-alvo e com os votos **após** o treino:

1. S[j] = Σ_h [P_neg, P_pos], somado **sem** ponderar por α; sc = S[j][y_j] e sw = S[j][1 − y_j].
2. Para cada h: `w = sw/sc`, `λ_sc += w · r[y_j]/sc`, `λ_sw += w · r[1−y_j]/sw` e `α = λ_sc/(λ_sc + λ_sw)`. Aqui r = [P_neg, P_pos] de h em j, e cada divisão por zero vale 0.
3. As contagens TP/FP/TN/FN são atualizadas com o argmax do voto **bruto**, com empate indo para a classe 0 (`Utils.maxIndex`). A ordem é a do Java: α é recalculado com as contagens anteriores e só depois as contagens mudam.

O Python faz isso para todos os sub-classificadores e alvos de uma vez (`PerfTable.update`, arrays numpy). O teste `test_perf_update_matches_java_reference` compara a versão vetorizada com uma tradução literal, laço a laço, do `LPerformance.update`, nas versões com e sem o bug D2.

**Reinício no drift** (`BRMarlene.resetAllPerfOnLabel`, linha 65): quando o rótulo j sofre drift no stream-alvo, **todos** os sub-classificadores zeram a tabela de desempenho do alvo j. No Python: `PerfTable.reset_column(j)`.

---

## 6. BR e BRPW (`br_marlene.py`, `brpw_marlene.py`)

**Ordem por exemplo** (`BRMarlene.trainOnInstanceImpl`): para cada rótulo, primeiro a detecção de drift no sub-classificador mais recente e depois o treino dele; em seguida, se o exemplo é do stream-alvo, a atualização dos pesos. O Python segue a mesma ordem (`BRMarlene.learn`).

**Predição BR** (`BRMarlene.java:209-244`): V[j] = Σ_h α_hj·[P_neg, P_pos], normalizado; antes do primeiro exemplo, [0, 0].

**Treino PW** (`BRPWMarlene.java:162-193`): para cada par (i, j), i ≠ j, a entrada é x mais `labels[i]` (o y_i verdadeiro, linha 166) e o alvo é y_j; detecção e treino como no BR. Drift num par zera a dependência (i, j) em todos os classificadores PW (`resetAllPerfOnDependence`).

**Pesos PW** (`BRPWMarlene.java:255-300`): cada classificador PW, **de qualquer par**, é avaliado em **todas** as dependências-alvo (ti, tj), recebendo `labels[ti]` como atributo extra (linha 275) e sendo comparado com y_tj. No Python, isso é a submatriz `rows × cols` da `PerfTable` de dependências (`BRPWMarlene.learn`).

**Predição PW** (`BRPWMarlene.java:480-550`): o atributo extra é o ŷ_ti do BR (`weighted_lc_votes[ti].maxIndex()`, linha 488); D[ti][tj] é a soma ponderada por α, normalizada; e a combinação é `max(V[j])·D[j][i]` (linhas 547-548). No Python: `BRPWMarlene.predict_proba`.

**Streams-fonte.** O Java (e o Python, pelo argumento `stream`) aceita streams-fonte para transferência entre domínios. Nos dados reais, o artigo usa um único stream e a transferência acontece entre rótulos. Todos os experimentos deste projeto usam só o stream-alvo.

---

## 7. O método proposto: seleção de pares (`selection.py`)

O BRPW completo mantém todos os L·(L−1) pares. As variantes mantêm **ativos** só k pares por rótulo-alvo j, ou seja, k rótulos i cujos pares i → j existem.

**Par congelado.** Um par fora da seleção não treina, não detecta drift, não vota e não entra na atualização de pesos; seus classificadores e tabelas ficam guardados. Se voltar à seleção, retoma de onde parou. Um par selecionado pela primeira vez começa com um classificador novo. Só os classificadores de pares ativos são avaliados, e só nas dependências-alvo ativas. Assim, a seleção corta as **duas** fontes de custo: o número de classificadores PW treinados e o número de dependências em que cada um é avaliado.

**Top-k φ (proposta).** Para cada rótulo-alvo j, ficam ativos os k rótulos i de maior |φ(y_i, y_j)|.

- φ é o coeficiente de correlação entre dois rótulos binários, calculado sobre contagens com esquecimento exponencial (fator 0,995, memória efetiva de cerca de 200 exemplos):
  `n ← 0,995·n + 1`, `n_i ← 0,995·n_i + y_i`, `n_ij ← 0,995·n_ij + y_i·y_j`,
  `φ_ij = (n·n_ij − n_i·n_j) / sqrt(n_i(n − n_i)·n_j(n − n_j))`, com 0 quando o denominador é ≈ 0 e corte em [−1, 1].
- Usa-se |φ| porque uma dependência negativa também informa.
- Empates são resolvidos por um ruído fixo de ordem 10⁻⁹, sorteado uma vez com a semente, para não depender da ordem dos rótulos.
- **Reseleção:** a primeira seleção acontece em t = 100; antes disso, nenhum par está ativo e o modelo se comporta como o BR. Depois, a seleção é refeita a cada 100 exemplos e também sempre que o BR detecta drift em algum rótulo-alvo (aí refaz-se a seleção de todos os alvos).

**Aleatório (controle).** Em t = 100, sorteia k rótulos i para cada alvo j e **mantém o sorteio até o fim**. Pergunta que ele responde: escolher pela correlação é melhor do que escolher ao acaso?

**Aleatório ressorteado (controle adicional, `--method random --resample`).** Refaz o sorteio nos mesmos momentos em que o top-k φ refaz a seleção (a cada 100 exemplos e no drift do BR), com as mesmas regras de congelamento.

**Top-k φ estático (controle adicional, `--method topk --static`).** Escolhe os k pares de maior |φ| em t = 100, como o top-k φ, e os mantém até o fim.

Os dois controles adicionais são o parâmetro `reselect` do `PairSelector`, cujo valor padrão (`None`) mantém o comportamento original de cada modo: o top-k resseleciona e o aleatório não.

**Placebo (controle).** Ver D9.

**Custo.** Com k pares por alvo há no máximo k·L pares ativos, contra L·(L−1) no BRPW. A avaliação de pesos cai de (L·(L−1))² para (k·L)² combinações por exemplo, se cada par ativo tiver um único classificador.

---

## 8. Avaliação e dados

**Prequencial com janela deslizante** (`SWEvaluation.java` → `metrics.py`, `prequential.py`): cada exemplo é predito e só depois usado no treino. A cada exemplo, as métricas são calculadas sobre os últimos N/10 exemplos, e o valor reportado é a média da série. A avaliação começa no primeiro exemplo.

- **Macro-G-Mean:** média, sobre os rótulos, de sqrt(revocação dos positivos × revocação dos negativos).
- **Micro-G-Mean:** o mesmo, com as contagens somadas sobre os rótulos.
- **LS-G-Mean:** G-Mean do vetor de rótulos de cada exemplo, com média sobre os exemplos.

**Dados.**

| Dataset | L | De onde vem |
|---|---|---|
| Yeast | 14 | MEKA (`Waikato/meka`, `src/main/data/Yeast.arff.bz2`), em `data/raw/Yeast.arff` |
| Read et al. (2012) | 15 | `MetaMultilabelGenerator` do MOA 2024.07.0, gerado por `experiments/gen_read.py`: 80 atributos (RandomRBF com 10 centróides), cardinalidade-alvo 1,5, 20.000 exemplos, um stream por semente, drift abrupto em t = 10.000 (`-r 0.5`); arquivos em `data/read/`, fora do git, com os hashes em `data/read/SHA256SUMS` |
| SynthDep | 10 | `src/streams/synthetic.py`: 6 rótulos-base e 4 dependentes, cada dependente copia um pai com probabilidade 0,9; no meio do stream os pais são permutados. É o único com os pares verdadeiros conhecidos, o que permite medir a precisão e a revocação da seleção |

**Configuração do stream de Read, e por que mudou.**

- **Como o gerador liga atributos a rótulos** (`MetaMultilabelGenerator.java`, `generateMLInstance` e `getTopCombinations`): cada atributo é associado a uma das combinações de rótulos mais frequentes. O atributo recebe o valor de uma instância positiva do RBF quando o exemplo contém todos os rótulos da combinação, e o de uma negativa caso contrário. Um rótulo que não aparece em nenhuma combinação não tem relação direta com os atributos.
- **A configuração anterior** (20 atributos, cardinalidade 3, 50 centróides no RBF, 10.000 exemplos) deixava rótulos fora do mapa: na semente 101, 2 antes do drift e 5 depois. Os 50 centróides diluíam o sinal de cada atributo. Resultado: a Hoeffding Tree online, com a mesma reamostragem do MARLENE, ficou abaixo do cara ou coroa na Macro em todas as 20 sementes (mediana 0,448 contra cerca de 0,50).
- **A escolha da atual** veio de uma triagem de 4 configurações nas 20 sementes, avaliando **só** o cara ou coroa e a Hoeffding Tree online. O MARLENE não entrou na escolha. Com a atual, a árvore supera o cara ou coroa na Macro em todas as 20 sementes (mediana 0,615), e no Micro e no LS por pelo menos 0,13.
- **O drift muda também os atributos.** O segundo trecho recalcula as combinações mais frequentes, então o significado de cada atributo muda junto com a dependência e com as taxas de positivos. Não é um drift só na estrutura de dependência.
- **Rótulos raros.** Nas sementes 105 e 108, algum rótulo tem menos de 1% de positivos num dos trechos. Elas não foram excluídas.

---

## 9. Validação contra o artigo

Detalhes em `reports/validacao.md`; arquivos em `results/validation/` e `results/validation_moa/`.

- **BR-MARLENE no Yeast:** Micro e LS-G-Mean reproduzem o artigo (diferença ≤ 0,01). O Macro fica cerca de 0,05 abaixo com a Poisson do Java e acima com a Poisson de gerador persistente, e os números do artigo ficam entre as duas (D8).
- **BRPW-MARLENE:** nenhuma das duas versões (corrigida ou com o bug D2) reproduz os três ganhos do artigo sobre o BR ao mesmo tempo.
- **Custo:** o artigo relata o BRPW cerca de 53 vezes mais lento que o BR (82,6 s contra 1,6 s, em Java).
  - Na primeira validação, com o detector reconstruído, a razão foi de cerca de 60 vezes (204 s contra 3,4 s).
  - A medição de tempo dos experimentos finais foi feita à parte, em sequência e no modo literal (`experiments/timing.py`, semente 101): no Yeast, 3,1 s para o BR e 269,8 s para o BRPW, uma razão de 86 vezes, com 133 vezes mais chamadas à árvore no BRPW.

**Como reproduzir** (os resultados dependem só destes comandos; a refatoração que unificou o seletor não alterou nenhuma predição):

```bash
# results/validation_moa: detector atual
python experiments/run.py --dataset yeast --method br   --seed S --poisson java   --out results/validation_moa           # S = 1, 2, 3
python experiments/run.py --dataset yeast --method br   --seed S --poisson random --tag rng --out results/validation_moa
python experiments/run.py --dataset yeast --method brpw --seed 1 --poisson java   --out results/validation_moa
python experiments/run.py --dataset yeast --method brpw --seed 1 --poisson java   --pw-bug --tag javabug --out results/validation_moa

# results/validation: detector reconstruído (primeira validação)
# os mesmos comandos, com --detector reconstruido e --out results/validation (só com Poisson java)
```

Em 15/12/2026, 9 dessas execuções foram repetidas com o código atual e deram métricas idênticas às guardadas: as 8 de `validation_moa` e a do BR, semente 1, de `validation`, com `--detector reconstruido`.

---

## 10. Divergências em relação à fonte

### D1. Reamostragem Poisson: modo "java" e modo "random"

No `BLearner.java` (linhas 156 e 159), cada treino chama `MiscUtils.poisson(λ, new Random(seed))`: o gerador é **recriado com a mesma semente a cada chamada**, e todos os sub-classificadores recebem a mesma semente. Com isso, k é uma função determinística de λ.

- `--poisson java` reproduz isso exatamente: `java_random.py` implementa o gerador do `java.util.Random` e o `MiscUtils.poisson` do MOA, com testes contra valores conhecidos do JDK.
- `--poisson random` (padrão) usa um gerador persistente, que é o que o artigo descreve (Eq. 1).

**Por quê:** a validação contra o artigo usa o modo "java". Os experimentos usam o modo "random", porque com o modo "java" a semente quase não teria efeito sobre o modelo e as repetições não teriam variabilidade real.

### D2. Bug na ponderação dos classificadores PW

Em `BRPWMarlene.java:283-284`:

```java
vote2[ti][tj][0] = tempN;
vote2[ti][tj][0] = tempP;   // deveria ser [1]
```

O voto calibrado salvo fica [P_pos, 0] em vez de [P_neg, P_pos]. Com isso, λ_sc cresce só em exemplos negativos (com a massa da classe errada) e λ_sw só em positivos, o que distorce os pesos α dos classificadores PW. As somas sc e sw continuam corretas; o bug afeta só o vetor de cada classificador.

**Decisão:** o padrão é a versão **corrigida**. `--pw-bug` reproduz o bug, só para a validação.

### D3. DDM-OCI: porte do MOA (padrão) e versão reconstruída

Explicado na seção 4. O padrão é o porte (`--detector moa`). A reconstrução (`--detector reconstruido`, com decaimentos 0,99/0,99 e mínimo de 30 exemplos da minoritária) foi usada só até 22/11/2026. Os resultados obtidos com ela estão em `results/validation/`.

No Yeast (BR, Poisson "java", sementes 1 a 3), trocar a reconstrução pelo porte reduziu os drifts de cerca de 52 para 14 por execução, sem mudar o Micro, o LS nem o Macro de forma relevante (`reports/validacao.md`).

### D4. Ordem e cache dos votos

- A detecção de drift usa o voto **antes** do treino (como o `correctlyClassifies`); a atualização dos pesos usa votos **depois** do treino (como no Java).
- Votos de sub-classificadores que não treinaram no passo vêm de um cache (o modelo deles não mudou); o resultado é o mesmo do Java, com menos chamadas ao modelo.
- Drift sem aviso prévio: o Java adicionaria `null` à lista; aqui cria-se um sub-classificador novo.

### D5. Classificadores PW: dois votos por exemplo

Um classificador PW recebe x mais um rótulo binário, então só há duas entradas possíveis por exemplo (atributo extra = 0 ou 1). O Java chama o modelo L vezes por classificador, uma por `ti`. Aqui, os dois votos são calculados uma vez e indexados pelo valor de y_ti (treino) ou ŷ_ti (predição). O resultado é idêntico, com custo constante por classificador.

**Modo tradicional (`--literal`).** As otimizações D4 (cache) e D5 (dois votos) mudam o tempo, não o resultado. Mas, com elas, o tempo do nosso BRPW deixa de ser comparável ao do artigo. Por isso existe o modo tradicional:
- o cache fica desligado;
- cada classificador PW é consultado uma vez por rótulo de origem ti, como no laço `for ti` do `BRPWMarlene.java`.

O número de chamadas à árvore passa a ser o do Java, e cada execução registra esse número no JSON (`n_tree_calls`). O teste `tests/test_literal.py` verifica que os dois modos dão predições idênticas, bit a bit, em todas as condições (BR, BRPW, top-k, aleatório e placebo) e com os dois tipos de Poisson. Também verifica que, no BRPW completo, cada classificador PW é consultado L vezes por predição. As contas de peso continuam vetorizadas em numpy: são as mesmas operações aritméticas do Java, feitas em bloco.

### D6. Seleção de pares

É a contribuição do projeto, sem equivalente no Java; descrita na seção 7. As escolhas que exigem justificativa:

- **|φ| com esquecimento 0,995:** acompanha mudanças na dependência com memória de cerca de 200 exemplos;
- **reseleção a cada 100 exemplos e no drift do BR:** a seleção se adapta sem um detector próprio para a dependência;
- **pares congelados, não apagados:** um par que volta não recomeça do zero;
- **aleatório sorteado uma única vez,** com o aleatório ressorteado e o top-k φ estático como controles adicionais (seção 7).

### D7. Métricas

Seguem o `SWEvaluation.java`, exceto num detalhe: quando um denominador do Micro-G-Mean é 0, o Java retornaria NaN; aqui retornamos 0. A avaliação começa no primeiro exemplo. O artigo começa depois que os métodos GO preenchem o primeiro bloco, o que eleva um pouco os valores do artigo em relação aos nossos.

### D8. A diferença no Macro-G-Mean vem da reamostragem Poisson

BR-MARLENE no Yeast, média de 3 sementes, com o detector portado (`results/validation_moa`):

| Variante | Macro | Micro | LS |
|---|---|---|---|
| Poisson "java" | 0,491 | 0,650 | 0,605 |
| Artigo (Tabela II) | 0,539 | 0,644 | 0,606 |
| Poisson "random" | 0,563 | 0,618 | 0,583 |

Com o gerador recriado a cada chamada, o k sorteado para cada λ é sempre o mesmo, e a minoritária é sobreamostrada de forma fixa e moderada: Macro mais baixo, Micro mais alto. Com o gerador persistente, a variância da Poisson muda o efeito. Os números do artigo ficam entre os dois. Não é possível confirmar qual combinação os autores executaram sem o ambiente original. Outras causas, de efeito menor: a Hoeffding Tree do River no lugar da do MOA e o início da avaliação (D7).

### D9. Controle placebo

Sem equivalente no Java; é um controle do projeto. Usa **os mesmos pares do aleatório** (mesmo seletor e mesma semente), mas o atributo extra do classificador PW deixa de carregar a informação do rótulo i: no treino e na predição, ele recebe um sorteio Bernoulli com a taxa de positivos de y_i. A taxa é estimada com esquecimento 0,995 a partir dos exemplos **anteriores** (o sorteio do exemplo t não usa y_t). Os sorteios vêm de um gerador próprio (semente + 104729), para não alterar os demais sorteios do modelo.

**Por quê:** o placebo mantém tudo o que o par acrescenta, menos a informação do rótulo i: mais um classificador por alvo, treinado com outra reamostragem, com peso próprio e somado ao voto do BR. Se o placebo desempenha como o aleatório, o ganho dos pares não vem da dependência entre rótulos, e sim do efeito de ensemble. Implementação: `BRPWMarlene(placebo=True)`, opção `--method random --placebo`.

---

## 11. Testes (`tests/`)

Rodar com `python -m pytest`. Os testes da matemática central usam casos calculados à mão ou comparam com uma tradução literal do Java.

| Arquivo | O que verifica |
|---|---|
| `test_core.py` | gerador do `java.util.Random` contra valores do JDK; Poisson do Java determinística por λ; fatores de correção (balanceado, desbalanceado, contagens zero); voto calibrado num caso à mão; `PerfTable.update` contra a tradução literal do `LPerformance.update`, com e sem o bug D2, e num caso à mão; reinício de coluna; Macro/Micro/LS-G-Mean à mão; janela deslizante contra força bruta; DDM-OCI portado (primeiro passo igual ao Java, estatística de revocação, detecção de queda na revocação da minoritária, poucos falsos alarmes num fluxo estacionário, drift com revocação 1 como no Java); DDM-OCI reconstruído |
| `test_selection.py` | φ calculado à mão; esquecimento dando mais peso aos exemplos recentes; k pares por alvo e nenhum par (i, i); top-k encontrando os rótulos copiados; calendário de reseleção (periódica e no drift); aleatório sorteado uma vez; top-k estático selecionando só em t = 100; aleatório ressorteado seguindo a reseleção do top-k; modo "all" com todos os pares; placebo com os mesmos pares do aleatório |
| `test_integration.py` | BR melhor que o classificador trivial; BRPW com todos os pares; top-k encontrando os pares verdadeiros do sintético; seleção aleatória fixa |
| `test_arff.py` | leitura de ARFF denso, esparso e com a vírgula final gravada pelo MOA |
| `test_literal.py` | predições idênticas nos modos normal e literal; número de consultas por classificador de par |
| `test_analyze.py` | correção de Holm, veredictos e classificação de posição, à mão |

---

## 12. O que não está garantido

- **DDM-OCI:** o porte é fiel à implementação do CDCMS.CIL, mas não sabemos se é a mesma classe que os autores do MARLENE executaram.
- **Hoeffding Tree:** a do River não é idêntica à do MOA (critérios de divisão, folhas, tratamento de atributos numéricos). Isso afeta os valores absolutos, não a comparação entre as variantes, que usam todas a mesma árvore.
- **Valores absolutos do Macro-G-Mean:** diferem do artigo pelas razões de D8. A comparação entre BR, BRPW e as variantes seletivas é interna: mesmo código, mesma árvore, mesmo detector e mesmas sementes.
