# BRPW-MARLENE seletivo: seleção online de dependências entre pares de rótulos em fluxos multi-rótulo não estacionários

**Relatório final de projeto**
**Disciplina:** Machine Learning em Ambientes Não Estacionários (CIn/UFPE)
**Professor:** Adriano Lorena
**Aluno:** Davi Santos Alexandrino
**Data:** dezembro de 2026

---

## 1. Introdução

### 1.1 Contexto

Na classificação multi-rótulo, cada exemplo pode pertencer a vários rótulos ao mesmo tempo: uma notícia pode tratar de economia e de política, e um gene pode ter várias funções. Quando os exemplos chegam em fluxo, o modelo precisa aprender continuamente, e a distribuição dos dados pode mudar com o tempo (*concept drift*). No caso multi-rótulo, cada rótulo pode mudar em um momento diferente, a proporção de positivos de cada rótulo pode mudar e a dependência entre os rótulos também pode mudar. Além disso, os rótulos costumam ser fortemente desbalanceados.

Du et al. (ICDM 2025) tratam esse cenário com transferência de conhecimento entre rótulos. No **BR-MARLENE**, os classificadores de cada rótulo votam também nos demais, com pesos aprendidos online. O **BRPW-MARLENE** acrescenta classificadores de pares de rótulos, que aprendem como a presença de um rótulo informa sobre outro. No artigo, o BRPW-MARLENE tem o melhor desempenho preditivo, mas foi avaliado apenas no Yeast (14 rótulos) e foi cerca de 53 vezes mais lento que o BR-MARLENE. Os autores apontam a escalabilidade como o principal desafio em aberto.

### 1.2 Problema

O BRPW-MARLENE mantém um classificador para cada par ordenado de rótulos (i → j), ou seja, |L|·(|L|−1) pares. Para atualizar os pesos, cada classificador de par é avaliado em todas as |L|·(|L|−1) dependências, o que gera uma contabilidade da ordem de O(|L|⁴) por exemplo. As chamadas aos classificadores crescem com |L|³, porque cada classificador de par é consultado uma vez por rótulo de origem. No Yeast, são 14·13 = 182 pares e 182 dependências, ou 182² = 33.124 combinações por exemplo.

Em muitos problemas, porém, só uma fração pequena dos pares de rótulos é de fato dependente. Se for possível identificar esses pares online, grande parte do custo pode ser cortada.

### 1.3 Perguntas de pesquisa

**Pergunta principal.** O BRPW-MARLENE top-k φ alcança desempenho equivalente (diferença menor que δ = 0,01) ou superior ao do BRPW-MARLENE completo, a uma fração do custo?

**Perguntas secundárias:**
1. **A escolha importa?** Escolher os pares por dependência é melhor que sortear o mesmo número de pares?
2. **Por que os pares ajudam?** Pela informação do outro rótulo, ou só por acrescentar classificadores ao ensemble?

As perguntas secundárias existem para evitar uma conclusão enganosa. Se o top-k φ chegasse perto do BRPW e um sorteio de pares também chegasse, o mérito não seria da escolha. E se os pares ajudam sem carregar a informação do outro rótulo, a premissa de selecioná-los por dependência perde o sentido.

### 1.4 Contribuições

1. Uma reimplementação documentada em Python do BR-MARLENE e do BRPW-MARLENE, a partir do código Java oficial, com as divergências registradas e um modo de execução que reproduz o número de chamadas aos classificadores do código original.
2. O BRPW-MARLENE top-k φ: seleção online de pares por correlação com esquecimento, reseleção após drift e congelamento dos pares que saem.
3. Um desenho experimental com controles para o efeito da escolha, do número de classificadores e da informação de dependência: k pares aleatórios (fixos ou ressorteados), o top-k φ estático e um placebo.
4. Uma avaliação em três datasets (um real e dois sintéticos, um deles da literatura), com testes pareados e medição de custo.

---

## 2. Revisão do projeto após a apresentação

Na apresentação, o professor apontou quatro pontos: necessidade de análise de custo de tempo; comparação coerente entre o método proposto e a versão mais simples da contribuição do artigo, o BR-MARLENE; o dado sintético deveria vir da literatura; e a implementação estava pouco clara.

A partir desses apontamentos, a metodologia foi reavaliada por completo. Tudo o que havia sido feito antes foi mantido (as condições, os datasets Yeast e SynthDep, as hipóteses e a análise estatística), e foram acrescentados:
- **um dataset sintético da literatura**, gerado com o framework de Read et al. (2012) (seção 5.1);
- **dois controles novos** para a pergunta sobre a escolha dos pares: o top-k φ estático e o aleatório ressorteado (seção 3.2);
- **a comparação entre BRPW e BR e de ambos com o método proposto** nos três datasets (seção 6.5);
- **a medição de custo** em execução sequencial, num modo que reproduz as chamadas aos classificadores do código Java (seções 4.4 e 6.1);
- **a descrição da implementação**, com a correspondência entre o código Java e o Python e as divergências (seção 4).

Todos os experimentos foram refeitos do zero, com sementes novas. Os números deste relatório substituem os da apresentação.

---

## 3. Proposta: BRPW-MARLENE top-k φ

### 3.1 O método

Para cada rótulo-alvo j, ficam ativos apenas os pares i → j dos k rótulos i com maior |φ(y_i, y_j)|, em que φ é o coeficiente de correlação de Pearson entre dois rótulos binários. O valor absoluto é usado porque uma dependência negativa também informa. As contagens são atualizadas a cada exemplo com fator de esquecimento 0,995, o que dá uma memória efetiva de cerca de 200 exemplos:

```
n ← 0,995·n + 1        n_i ← 0,995·n_i + y_i        n_ij ← 0,995·n_ij + y_i·y_j
φ_ij = (n·n_ij − n_i·n_j) / sqrt(n_i(n − n_i) · n_j(n − n_j))
```

A primeira seleção acontece em t = 100; até lá, nenhum par está ativo e o modelo se comporta como o BR-MARLENE. Depois, a seleção é refeita a cada 100 exemplos e sempre que o BR-MARLENE detecta drift em algum rótulo. Um par que sai da seleção não treina, não vota e não entra na atualização de pesos, mas guarda o que aprendeu; se voltar, retoma de onde parou. Um par selecionado pela primeira vez começa com um classificador novo.

Com k pares por alvo, há no máximo k·|L| pares ativos, contra |L|·(|L|−1) no BRPW completo. O custo de treino cai na proporção k/(|L|−1), e o da atualização de pesos, que avalia só os pares ativos nas dependências ativas, cai na proporção (k/(|L|−1))². Escolher por top-k, e não por um limiar de φ, torna o custo previsível. Foram avaliados k ∈ {1, 2, 3, 5}.

### 3.2 Controles

- **Aleatório:** em t = 100, sorteia k rótulos i para cada alvo j e mantém o sorteio até o fim do fluxo.
- **Aleatório ressorteado:** refaz o sorteio nos mesmos momentos em que o top-k φ refaz a seleção (a cada 100 exemplos e após drift), com as mesmas regras de congelamento.
- **Top-k φ estático:** escolhe os k pares de maior |φ| em t = 100, como o top-k φ, e os mantém até o fim do fluxo.
- **Placebo:** usa os mesmos pares do aleatório, mas a entrada extra do classificador de par deixa de carregar a informação do rótulo i: no treino e na predição, recebe um sorteio Bernoulli com a taxa de positivos de y_i, estimada com esquecimento a partir dos exemplos anteriores. O placebo mantém tudo o que um par acrescenta ao BR-MARLENE (mais um classificador por alvo, com reamostragem e peso próprios), menos a informação do rótulo.

Os três primeiros respondem à primeira pergunta secundária; o placebo, comparado ao aleatório, responde à segunda.

### 3.3 Hipóteses

A predição testada usa a Macro-G-Mean, a métrica principal, e compara condições com o mesmo k.

| Hipótese | Afirmação | Predição testada |
|---|---|---|
| **H1** | O top-k φ alcança o BRPW completo a uma fração do custo | IC 95% de (top-k φ − BRPW) dentro de ±δ ou acima de 0, em algum k, com tempo menor |
| **H2** | Escolher os pares pela correlação supera o sorteio | seleção por φ − sorteio ≥ +δ |
| **H3** | Os pares ajudam pela informação do outro rótulo | placebo − aleatório ≤ −δ |

---

## 4. Implementação

### 4.1 Do código Java para o Python

O BR-MARLENE e o BRPW-MARLENE foram reimplementados a partir do código Java oficial dos autores (github.com/nino2222/MARLENE). Onde o código diverge do artigo, o código foi seguido. O Java serviu apenas como referência de leitura; não foi executado nem modificado.

| Java (repositório oficial) | Python | Conteúdo |
|---|---|---|
| `BLearner.java`, `DLearner.java` | `sublearner.py` | sub-classificador: árvore, reamostragem Poisson, detector de drift, classificador reserva |
| `LPerformance.java` | `perf.py` | calibração PPV/NPV com correção de classe e atualização de λ_sc, λ_sw e α |
| `BRMarlene.java` | `br_marlene.py` | listas por rótulo, ordem de treino, reinício de desempenho no drift, predição |
| `BRPWMarlene.java` | `brpw_marlene.py` | pares, pesos por dependência, predição combinada; o placebo |
| `java.util.Random` + `MiscUtils.poisson` (MOA) | `java_random.py` | reprodução exata do gerador do Java, usada na validação |
| `HoeffdingTree` (MOA) | `river.tree.HoeffdingTreeClassifier` | modelo base, com os parâmetros padrão |
| `SWEvaluation.java` | `metrics.py`, `prequential.py` | avaliação prequencial em janela deslizante e as três G-Means |
| — | `selection.py` | φ com esquecimento, top-k e os controles de seleção (contribuição do projeto) |

No Java, as contagens e os pesos são atualizados em laços aninhados por classificador e por dependência. Aqui, ficam em arrays numpy (classificadores × alvos) e são atualizados em bloco, com as mesmas operações aritméticas; um teste automatizado compara a versão vetorizada com uma tradução literal, laço a laço, do `LPerformance.update`.

### 4.2 O detector DDM-OCI

O MARLENE detecta drift em cada rótulo com o DDM-OCI (S. Wang, L. L. Minku, D. Ghezzi, D. Caltabiano, P. Tino, X. Yao, "Concept drift detection for online class imbalance learning", *International Joint Conference on Neural Networks (IJCNN)*, 2013), que monitora a revocação da classe minoritária em vez da taxa de erro global: com desbalanceamento, a taxa de erro quase não muda quando a minoritária passa a ser errada, mas a revocação dela muda.

O código do MARLENE importa uma classe `DDM_OCI` que não existe no MOA público nem no repositório dos autores. A implementação com a mesma interface está no repositório público do grupo da L. Minku, coautora do MARLENE e do DDM-OCI (`michaelchiucw/CDCMS.CIL`), e foi portada linha a linha. A cada exemplo, o detector estima o tamanho das classes com esquecimento (θ = 0,99), atualiza a revocação da minoritária (fator 0,999) e, a partir de 30 exemplos, compara p − s com o melhor p_max + s_max já visto: sinaliza **aviso** a 2 desvios e **drift** a 3. Como no `BLearner.java`, no aviso um classificador reserva começa a treinar; no drift, o reserva entra na lista do rótulo e as tabelas de desempenho daquele rótulo são zeradas; se o detector volta ao normal, o reserva é descartado.

### 4.3 Divergências em relação ao código Java

| Código | Divergência | Motivo |
|---|---|---|
| D1 | Reamostragem Poisson. O Java recria o gerador com a mesma semente a cada chamada, e o número de cópias de cada exemplo fica determinístico. Nos experimentos, o gerador é persistente; o modo do Java é usado só na validação | Com o modo do Java, a semente quase não afetaria o modelo, e as repetições não teriam variabilidade real. O gerador persistente é o que o artigo descreve |
| D2 | O Java grava o voto calibrado dos pares duas vezes na mesma posição (`BRPWMarlene.java:283-284`), o que distorce os pesos α | Usada a versão corrigida; o erro pode ser reproduzido só para validação |
| D3 | DDM-OCI portado de uma implementação pública do grupo dos autores | Seção 4.2 |
| D4, D5 | Cache de votos e dois votos por classificador de par (o atributo extra só vale 0 ou 1) | Desempenho, sem efeito nas predições (seção 4.4) |
| D6 | Seleção de pares | Contribuição do projeto |
| D7 | Micro-G-Mean com denominador 0 vale 0 (no Java, NaN); a avaliação começa no primeiro exemplo | Robustez |
| D8 | O Macro-G-Mean no Yeast difere do artigo por causa da reamostragem (D1) | Seção 4.5 |
| D9 | Controle placebo | Contribuição do projeto |

### 4.4 Modo normal e modo literal

O código tem dois modos de execução com predições idênticas, bit a bit, o que é verificado por teste automatizado em todas as condições. O **modo normal** usa as otimizações D4 e D5 e é bem mais rápido; dele vêm as métricas de desempenho. O **modo literal** desliga o cache e consulta cada classificador de par uma vez por rótulo de origem, como no laço do `BRPWMarlene.java`, de modo que o número de chamadas à árvore fica igual ao do código original; dele vêm os tempos.

### 4.5 Validação contra o artigo

A validação usou o Yeast, com a reamostragem do Java (D1), em 3 sementes.

| BR-MARLENE no Yeast | Macro | Micro | LS |
|---|---|---|---|
| Artigo (Tabela II) | 0,539 | 0,644 | 0,606 |
| Esta implementação, reamostragem do Java | 0,491 | 0,650 | 0,605 |
| Esta implementação, reamostragem persistente | 0,563 | 0,618 | 0,583 |

Com a reamostragem do Java, Micro e LS reproduzem o artigo, com diferença de até 0,01. O Macro fica abaixo do artigo com a reamostragem do Java e acima com a persistente; o valor do artigo fica entre os dois, o que indica que a diferença vem da reamostragem (D8). A Hoeffding Tree do River no lugar da do MOA e o ponto de início da avaliação são outras fontes de diferença, de efeito menor.

---

## 5. Metodologia experimental

### 5.1 Dados

| Dataset | Rótulos | Atributos | Exemplos | Papel |
|---|---|---|---|---|
| **Yeast** | 14 | 103 | 2.417 | Dado real. É o único em que o artigo avalia o BRPW-MARLENE |
| **Read et al. (2012)** | 15 | 80 | 20.000 | Sintético da literatura, com drift abrupto no exemplo 10.000 |
| **SynthDep** | 10 | 10 | 10.000 | Sintético próprio, com os pares dependentes conhecidos e drift da estrutura de dependência no exemplo 5.000 |

O **Yeast** foi obtido do repositório oficial do MEKA, no formato MEKA, na ordem do arquivo.

**Read et al. (2012).** O framework de Read, Bifet, Holmes e Pfahringer é a referência da área para fluxos multi-rótulo com drift e está implementado no MOA como `MetaMultilabelGenerator`; foi usado o código original, sem modificação, no MOA 2024.07.0. Entre os geradores da literatura, é um dos poucos em que a dependência entre rótulos é um parâmetro controlado e pode sofrer drift, que é o que a seleção de pares precisa. O sintético do artigo do MARLENE foi descartado porque tem só 5 rótulos (com k = 4, já seria o modelo completo) e, pela construção, a dependência entre os rótulos é quase uniforme.

O gerador sorteia os rótulos a partir de probabilidades a priori e de uma matriz de dependência par a par, e depois gera os atributos condicionados às combinações de rótulos mais frequentes, com o RandomRBF. A configuração usada tem 15 rótulos, 80 atributos numéricos, 10 centróides, cardinalidade-alvo z = 1,5 e grau de dependência u = 0,25 (padrão). No exemplo 10.000, um drift abrupto troca o gerador por outro em que cada dependência par a par e a taxa de positivos de cada rótulo mudam com probabilidade 0,5, e as combinações de rótulos mais frequentes são recalculadas, de modo que o significado dos atributos também muda. Cada semente gera um fluxo diferente.

Como o gerador admite configurações em que alguns rótulos ficam sem relação com os atributos, a configuração foi escolhida antes do experimento, entre 4 candidatas, usando só modelos de referência e não o MARLENE: um classificador cara ou coroa e uma Hoeffding Tree online por rótulo. Na configuração escolhida, a árvore teve Macro-G-Mean mediana de 0,615, contra 0,499 do cara ou coroa, e ficou acima dele nas 20 sementes.

**SynthDep.** Tem 6 rótulos-base, definidos por hiperplanos sobre 10 atributos gaussianos, com cerca de 30% de positivos, e 4 rótulos dependentes, cada um copiando um rótulo-base (o "pai") com probabilidade 0,9. No exemplo 5.000, os pais são permutados e todos os pares dependentes verdadeiros mudam. São 8 pares dependentes conhecidos em cada fase, o que permite medir se a seleção encontra os pares certos.

### 5.2 Condições

| Condição | Como escolhe os pares de cada alvo | Papel |
|---|---|---|
| BR-MARLENE | nenhum par | referência sem pares |
| BRPW-MARLENE | todos os pares | modelo a alcançar (H1) |
| top-k φ | os k de maior \|φ\|, com reseleção | proposta |
| aleatório | k pares sorteados uma vez (t = 100) | controle de H2 |
| aleatório ressorteado | k pares sorteados de novo a cada reseleção | controle de H2 |
| top-k φ estático | os k de maior \|φ\| em t = 100, sem reseleção | controle de H2 |
| placebo | os pares do aleatório, com ruído no lugar do outro rótulo | controle de H3 |

Com k ∈ {1, 2, 3, 5} nas cinco últimas, são 22 condições por dataset e semente. Configuração comum: Hoeffding Tree do River com parâmetros padrão, DDM-OCI portado, reamostragem Poisson persistente, versão corrigida dos pesos dos pares, φ com esquecimento 0,995 e, nas condições que resselecionam, reseleção a cada 100 exemplos e após drift.

### 5.3 Sementes e execução

O Yeast e o SynthDep foram executados com 20 sementes (101 a 120). O Read foi executado com 10 sementes (101 a 110), porque custa cerca de 20 vezes mais por execução: o BRPW-MARLENE leva até uma hora por semente. A regra para incluir as sementes 111 a 120 foi fixada antes dos resultados (só entrariam se terminassem até um horário definido), e elas não terminaram a tempo.

Todas as condições de uma mesma semente veem exatamente o mesmo fluxo, e as comparações são pareadas por semente. No Yeast, a semente controla só o modelo; no Read e no SynthDep, controla também os dados. Foram 1.100 execuções no modo normal: 700 das condições originais e 400 dos dois controles novos, com as mesmas sementes e os mesmos fluxos. Cada execução grava a configuração completa, a semente e a versão do código junto com os resultados.

### 5.4 Métricas e análise estatística

As três métricas do artigo são variações da G-Mean, a média geométrica das revocações das classes positiva e negativa. A avaliação é prequencial (cada exemplo é predito antes de ser usado no treino), com janela deslizante de 10% do fluxo, e o valor reportado é a média da série.
- **Macro-G-Mean, a métrica principal:** G-Mean de cada rótulo, com média sobre os rótulos; é sensível aos rótulos raros.
- **Micro-G-Mean:** soma as contagens de todos os rótulos antes do cálculo.
- **LS-G-Mean:** G-Mean do vetor de rótulos de cada exemplo, com média sobre os exemplos.

Nas três, um classificador que sorteia cada rótulo ao acaso fica em torno de 0,5. Também foram registrados o tempo, o número de classificadores no fim do fluxo e, no SynthDep, a precisão e a revocação dos pares selecionados.

Para cada comparação, calcula-se Δ = condição − referência, pareado por semente. A estimativa é a mediana de Δ, com intervalo de confiança de 95% por bootstrap percentil (10.000 reamostragens). O teste é o Wilcoxon signed-rank bilateral, com correção de Holm dentro de cada bloco (dataset × métrica × referência), e o menor efeito de interesse é δ = 0,01.

| Veredicto | Critério |
|---|---|
| **equivalente** | IC 95% inteiro dentro de ±0,01 |
| **superior** | IC 95% inteiro acima de 0 e p de Holm < 0,05 |
| **inferior** | IC 95% inteiro abaixo de 0 e p de Holm < 0,05 |
| **inconclusivo** | demais casos |

Testes de ranking como Friedman e Nemenyi não foram usados porque as perguntas são comparações específicas entre pares de condições, e o critério de equivalência permite distinguir "equivalente" de "inconclusivo".

### 5.5 Medição de custo

A grade roda 4 execuções em paralelo, e a disputa de CPU distorce os tempos. Por isso o custo foi medido à parte, em execuções feitas uma de cada vez, no modo literal (4.4), com a semente 101: no Yeast e no SynthDep, as 14 condições originais; no Read, o BR, o BRPW, o top-k φ e o aleatório com k = 3. A máquina tem um Intel i5-10210U, 7,8 GB de RAM e Python 3.13. Uma semente basta porque o custo depende de quantos classificadores existem e de quantas vezes cada um é consultado, e isso varia pouco entre sementes: no Yeast, o BRPW termina com 312 ± 13 classificadores e o top-k φ com k = 3, com 136 ± 7.

---

## 6. Resultados

### 6.1 Custo

| Dataset | Condição | Tempo (s) | × BR | Fração do BRPW |
|---|---|---|---|---|
| Yeast | BR | 3,1 | 1 | 1,2% |
| Yeast | **BRPW** | **269,8** | **86** | 100% |
| Yeast | top-k φ k = 1 / 2 / 3 / 5 | 13,8 / 30,3 / 39,7 / 77,9 | 4,4 / 9,7 / 12,7 / 24,8 | 5% / 11% / 15% / 29% |
| Yeast | aleatório k = 1 / 2 / 3 / 5 | 14,3 / 28,6 / 48,0 / 84,1 | 4,6 / 9,1 / 15,3 / 26,8 | 5% / 11% / 18% / 31% |
| SynthDep | BR | 8,6 | 1 | 2,6% |
| SynthDep | **BRPW** | **329,3** | **38** | 100% |
| SynthDep | top-k φ k = 1 / 2 / 3 / 5 | 26,4 / 51,8 / 76,3 / 135,8 | 3,1 / 6,0 / 8,8 / 15,7 | 8% / 16% / 23% / 41% |
| SynthDep | aleatório k = 1 / 2 / 3 / 5 | 37,1 / 76,4 / 100,3 / 173,6 | 4,3 / 8,9 / 11,6 / 20,1 | 11% / 23% / 30% / 53% |
| Read | BR | 40,2 | 1 | 0,7% |
| Read | **BRPW** | **6.085,5** | **151** | 100% |
| Read | top-k φ k = 3 | 770,2 | 19,2 | 13% |
| Read | aleatório k = 3 | 1.042,8 | 25,9 | 17% |

O placebo custa praticamente o mesmo que o aleatório. Os dois controles novos (aleatório ressorteado e top-k φ estático) não tiveram o tempo medido: a medição sequencial no modo literal não coube no prazo de entrega.

Com k = 3, o top-k φ corta de 77% a 87% do tempo do BRPW, e o custo cresce com k de forma regular. A fração do tempo do BRPW fica abaixo da proporção de pares mantidos, k/(|L|−1) (Yeast: 15% contra 23%; SynthDep: 23% contra 33%; Read: 13% contra 21%), porque a atualização de pesos cai com o quadrado dessa proporção (3.1). O custo relativo do BRPW cresce com o tamanho do problema: 38 vezes o BR no SynthDep, 86 vezes no Yeast e 151 vezes no Read, onde o detector dispara mais (cerca de 67 drifts por execução no BR, contra 9 no Yeast) e os classificadores se acumulam (1.308 ± 461 no fim, contra 312 ± 13 no Yeast).

**Comparação com o artigo.** O artigo relata, no Yeast, 1.562 ms para o BR-MARLENE e 82.604 ms para o BRPW-MARLENE, uma razão de 52,9 vezes; aqui, a razão é de 86 vezes. No modo literal, esta implementação faz as mesmas chamadas à árvore que o código Java, e o BRPW faz 133 vezes mais chamadas que o BR. A razão de tempo, nos dois códigos, fica abaixo dessa razão de chamadas, porque parte do custo por exemplo não depende do número de classificadores. Quanto ela fica abaixo depende de quanto custa cada chamada à árvore em cada linguagem e biblioteca (River e MOA); como o código Java não foi executado, não é possível decompor a diferença entre 53 e 86 vezes. O que a comparação garante é que a implementação não torna o BRPW mais barato que o original, e a economia do top-k φ é medida sobre essa mesma estrutura de custo.

![Custo × desempenho no Yeast](analise/custo_desempenho_yeast.png)

![Custo × desempenho no SynthDep](analise/custo_desempenho_synthetic.png)

![Custo × desempenho no Read](analise/custo_desempenho_read.png)

### 6.2 H1: o top-k φ alcança o BRPW completo?

Mediana de Δ (top-k φ − BRPW) na Macro-G-Mean, com IC de 95%, vitórias e derrotas nas sementes e veredicto:

| Dataset | k | Δ Macro [IC 95%] | V/D | Veredicto | Tempo (fração do BRPW) |
|---|---|---|---|---|---|
| Yeast | 1 | −0,004 [−0,008, −0,000] | 6/14 | **equivalente** | 5% |
| Yeast | 2 | −0,001 [−0,004, +0,006] | 10/10 | **equivalente** | 11% |
| Yeast | 3 | −0,013 [−0,015, −0,007] | 1/19 | inferior | 15% |
| Yeast | 5 | −0,023 [−0,025, −0,017] | 0/20 | inferior | 29% |
| SynthDep | 1 | −0,027 [−0,029, −0,024] | 0/20 | inferior | 8% |
| SynthDep | 2 | −0,020 [−0,023, −0,019] | 0/20 | inferior | 16% |
| SynthDep | 3 | −0,018 [−0,019, −0,014] | 0/20 | inferior | 23% |
| SynthDep | 5 | −0,010 [−0,012, −0,009] | 0/20 | inferior | 41% |
| Read | 1 | +0,092 [+0,036, +0,122] | 9/1 | **superior** | — |
| Read | 2 | +0,054 [+0,012, +0,090] | 9/1 | **superior** | — |
| Read | 3 | +0,026 [+0,001, +0,053] | 8/2 | inconclusivo | 13% |
| Read | 5 | +0,000 [−0,025, +0,027] | 5/5 | inconclusivo | — |

O top-k φ alcança o BRPW no Yeast, com k = 1 e k = 2 (a 5% e 11% do custo), e no Read, com k = 1 e k = 2. No SynthDep, fica abaixo do BRPW em todo k e em todas as sementes; o mais perto é −0,010, com k = 5. Nas métricas secundárias do Yeast, o quadro é mais favorável: com k = 3 e k = 5, o top-k φ é equivalente ao BRPW no Micro e no LS.

O resultado tem uma ressalva importante. Nos dois datasets em que H1 é atendida, o próprio BRPW não é melhor que o BR na Macro-G-Mean (6.5): alcançar o BRPW, nesses casos, significa alcançar um modelo que não supera a referência sem pares. No único dataset em que os pares claramente ajudam, o SynthDep, o top-k φ não alcança o BRPW. H1 é, portanto, **suportada só formalmente**.

O top-k φ estático leva a mesma comparação um pouco mais longe: na Macro-G-Mean, é equivalente ao BRPW no Yeast com k = 1, 2 e 3 (Δ de −0,005, +0,004 e −0,002) e superior no Read com k = 1, 2 e 3 (+0,095, +0,073 e +0,052, com 10, 9 e 10 vitórias em 10 sementes). No SynthDep, fica abaixo do BRPW com k ≤ 3 e equivalente com k = 5. A ressalva acima vale igualmente para ele.

### 6.3 H2: a escolha importa?

Mediana de Δ (top-k φ − aleatório), com o mesmo k:

| Dataset | k | Macro | Micro | LS |
|---|---|---|---|---|
| Yeast | 1 | −0,001, equivalente | −0,032, inferior | −0,038, inferior |
| Yeast | 2 | +0,010 [+0,006, +0,013], superior | −0,013, inferior | −0,017, inferior |
| Yeast | 3 | +0,005, equivalente | −0,013, inferior | −0,016, inferior |
| Yeast | 5 | +0,002, equivalente | −0,007, inferior | −0,011, inferior |
| SynthDep | 1 | −0,018, inferior (0/20) | −0,017, inferior | −0,021, inferior |
| SynthDep | 2 | −0,014, inferior (0/20) | −0,014, inferior | −0,017, inferior |
| SynthDep | 3 | −0,012, inferior (0/20) | −0,012, inferior | −0,014, inferior |
| SynthDep | 5 | −0,005, equivalente | −0,005, equivalente | −0,007, equivalente |
| Read | 1 | +0,021, inconclusivo | −0,024, inferior | −0,025, inconclusivo |
| Read | 2 | +0,006, inconclusivo | −0,012, inferior | −0,009, inconclusivo |
| Read | 3 | −0,002, inconclusivo | −0,041, inferior | −0,051, inferior |
| Read | 5 | −0,017, inconclusivo | −0,036, inferior | −0,049, inferior |

Contra o aleatório, o top-k φ não supera o sorteio por δ na Macro-G-Mean. O caso mais próximo é o Yeast com k = 2, com intervalo de +0,006 a +0,013, que não fica inteiro acima de δ. No SynthDep, com k até 3, perde nas 20 sementes, e nas métricas secundárias é inferior em quase todas as comparações.

Com os dois controles novos, Macro-G-Mean, mediana de Δ com IC de 95%, vitórias e derrotas e veredicto. Em negrito, os casos com o intervalo inteiro acima de +δ:

| Dataset | k | top-k φ − aleatório ressorteado | top-k φ estático − aleatório |
|---|---|---|---|
| Yeast | 1 | **+0,039 [+0,032, +0,047], 20/0, superior** | −0,002 [−0,009, +0,000], 6/14, equivalente |
| Yeast | 2 | **+0,064 [+0,061, +0,070], 20/0, superior** | +0,013 [+0,009, +0,019], 19/1, superior |
| Yeast | 3 | **+0,056 [+0,049, +0,059], 20/0, superior** | **+0,015 [+0,013, +0,017], 20/0, superior** |
| Yeast | 5 | **+0,034 [+0,032, +0,038], 20/0, superior** | +0,010 [+0,003, +0,015], 17/3, superior |
| Read | 1 | +0,025 [+0,000, +0,057], 8/2, inconclusivo | +0,023 [+0,005, +0,038], 9/1, superior |
| Read | 2 | +0,025 [+0,002, +0,043], 8/2, inconclusivo | +0,023 [+0,003, +0,039], 8/2, inconclusivo |
| Read | 3 | +0,005 [−0,012, +0,032], 6/4, inconclusivo | **+0,019 [+0,014, +0,040], 9/1, superior** |
| Read | 5 | +0,007 [−0,016, +0,022], 7/3, inconclusivo | +0,005 [−0,017, +0,025], 5/5, inconclusivo |
| SynthDep | 1 | −0,001 [−0,002, +0,000], 7/13, equivalente | −0,011 [−0,016, −0,008], 1/19, inferior |
| SynthDep | 2 | −0,004 [−0,005, −0,002], 1/19, equivalente | −0,006 [−0,009, −0,005], 1/19, equivalente |
| SynthDep | 3 | −0,006 [−0,008, −0,004], 1/19, equivalente | −0,006 [−0,007, −0,005], 3/17, equivalente |
| SynthDep | 5 | −0,004 [−0,005, −0,003], 0/20, equivalente | −0,002 [−0,004, −0,002], 4/16, equivalente |

Nas métricas secundárias, as duas comparações são inferiores no Yeast em todo k (Micro de −0,043 a −0,011). No Read, o top-k φ estático supera o aleatório também no Micro e no LS com k = 1, 2 e 3, e a comparação com o ressorteado fica inconclusiva. No SynthDep, ficam equivalentes na maioria dos casos, com algumas exceções inferiores, sobretudo com k = 1.

![Top-k φ, top-k φ estático, aleatório e aleatório ressorteado: média por k, com BR e BRPW como referência](analise/controles.png)

No SynthDep, cuja estrutura de dependência é conhecida, a seleção por φ encontra os pares certos: a precisão fica praticamente no teto possível (0,80 com k = 1, o máximo para este fluxo) e, depois do drift, a seleção volta a encontrar de 95% a 99% dos pares dependentes verdadeiros, enquanto pares sorteados ficam no nível do acaso (precisão de cerca de 0,09).

**H2 é suportada parcialmente.** Contra o aleatório, a predição não é atendida. Contra os controles novos, é atendida na Macro-G-Mean no Yeast (top-k φ contra o ressorteado, em todo k; top-k φ estático contra o aleatório, com k = 3) e no Read (top-k φ estático contra o aleatório, com k = 3), com mediana positiva na maioria dos demais casos desses dois datasets. Não é atendida no SynthDep, onde a seleção acerta os pares mas o desempenho fica equivalente ao do sorteio. No Yeast, a vantagem na métrica principal vem acompanhada de desvantagem no Micro e no LS.

### 6.4 H3: por que os pares ajudam?

Mediana de Δ (placebo − aleatório), com o mesmo k:

| Dataset | Macro | Micro | LS |
|---|---|---|---|
| Yeast (k = 1, 2, 3, 5) | +0,001 a +0,005, equivalente nos 4 | equivalente nos 4 | equivalente nos 4 |
| SynthDep (k = 1, 2, 3, 5) | +0,003 a +0,005, equivalente nos 4 | equivalente nos 4 | equivalente nos 4 |
| Read (k = 1, 2, 3, 5) | −0,003 a +0,017; superior com k = 3 (10/0), inconclusivo nos demais | inconclusivo nos 4, mediana positiva | inconclusivo nos 4, mediana positiva |

O placebo não fica δ abaixo do aleatório em nenhum caso: no Yeast e no SynthDep, os dois são equivalentes nas três métricas e em todo k, e no Read o placebo tende a ficar acima. **H3 é refutada:** retirar a informação do outro rótulo dos pares sorteados não piora o modelo, e o que esses pares acrescentam ao BR-MARLENE vem de haver mais classificadores votando (efeito de ensemble).

### 6.5 Análises complementares

**BRPW completo contra BR.** Mediana de Δ (BRPW − BR), IC 95%, vitórias e derrotas, veredicto:

| Dataset | Macro | Micro | LS |
|---|---|---|---|
| Yeast | −0,008 [−0,013, −0,005], 2/18, inferior | +0,010 [+0,008, +0,014], 19/1, superior | +0,009 [+0,007, +0,015], 17/3, superior |
| SynthDep | +0,014 [+0,012, +0,017], 20/0, superior | +0,013 [+0,012, +0,017], 20/0, superior | +0,015 [+0,014, +0,017], 20/0, superior |
| Read | −0,087 [−0,117, −0,039], 1/9, inferior | −0,043 [−0,068, −0,007], 2/8, inferior | −0,086 [−0,126, −0,039], 1/9, inferior |

No SynthDep, os pares ajudam nas três métricas e em todas as sementes. No Yeast, ajudam no Micro e no LS, como no artigo, mas pioram levemente o Macro, ao contrário do artigo. No Read, pioram as três métricas, por margem grande. Médias no Yeast, comparadas com o artigo:

| Yeast | Macro | Micro | LS |
|---|---|---|---|
| BR, esta implementação | 0,554 | 0,626 | 0,587 |
| BR, artigo | 0,539 | 0,644 | 0,606 |
| BRPW, esta implementação | 0,544 | 0,636 | 0,597 |
| BRPW, artigo | 0,567 | 0,663 | 0,636 |

**Posição do top-k φ entre o BR e o BRPW.** Em cada célula, o veredicto contra o BR e contra o BRPW: acima (superior), abaixo (inferior), empata (equivalente) ou inconclusivo.

| Dataset | k | Macro | Micro | LS |
|---|---|---|---|---|
| Yeast | 1 | BR: abaixo; BRPW: empata | BR: abaixo; BRPW: abaixo | BR: abaixo; BRPW: abaixo |
| Yeast | 2 | BR: abaixo; BRPW: empata | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo |
| Yeast | 3 | BR: abaixo; BRPW: abaixo | BR: empata; BRPW: empata | BR: empata; BRPW: empata |
| Yeast | 5 | BR: abaixo; BRPW: abaixo | BR: acima; BRPW: empata | BR: acima; BRPW: empata |
| SynthDep | 1 | BR: abaixo; BRPW: abaixo | BR: abaixo; BRPW: abaixo | BR: abaixo; BRPW: abaixo |
| SynthDep | 2 | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo | BR: abaixo; BRPW: abaixo |
| SynthDep | 3 | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo |
| SynthDep | 5 | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo | BR: empata; BRPW: abaixo |
| Read | 1 | BR: inconclusivo; BRPW: acima | BR: inconclusivo; BRPW: inconclusivo | BR: inconclusivo; BRPW: inconclusivo |
| Read | 2 | BR: inconclusivo; BRPW: acima | BR: abaixo; BRPW: inconclusivo | BR: abaixo; BRPW: inconclusivo |
| Read | 3 | BR: abaixo; BRPW: inconclusivo | BR: abaixo; BRPW: inconclusivo | BR: abaixo; BRPW: inconclusivo |
| Read | 5 | BR: abaixo; BRPW: inconclusivo | BR: inconclusivo; BRPW: inconclusivo | BR: abaixo; BRPW: inconclusivo |

No SynthDep, o top-k φ não acrescenta ganho mensurável ao BR: empata com ele a partir de k = 2 e fica abaixo do BRPW. No Yeast, alcança o BRPW no Micro e no LS com k ≥ 3, mas não passa o BR no Macro, assim como o próprio BRPW.

---

## 7. Discussão

| Hipótese | Yeast | SynthDep | Read | Leitura |
|---|---|---|---|---|
| **H1** | atendida (k = 1, 2) | não atendida (mais perto: −0,010, k = 5) | atendida (k = 1, 2) | suportada só onde o BRPW não supera o BR |
| **H2** | não atendida contra o aleatório; atendida no Macro contra os controles novos; Micro e LS no sentido oposto | não atendida | não atendida contra o aleatório; atendida com o top-k φ estático, k = 3 | suportada parcialmente |
| **H3** | refutada | refutada | refutada | placebo ≈ aleatório: efeito de ensemble |

A redução de custo, pré-requisito de H1, ficou acima do esperado: com k = 3, o top-k φ custa de 13% a 23% do tempo do BRPW, abaixo da proporção de pares mantidos.

**Acertar os pares não basta.** No SynthDep, a seleção por φ encontra os pares dependentes e os reencontra depois do drift, e mesmo assim o desempenho fica equivalente ao do sorteio. O φ mede a associação marginal entre dois rótulos, enquanto o classificador de par explora a dependência condicional P(y_j | x, y_i); a proposta já apontava essa diferença como limitação. No SynthDep, o rótulo dependente copia o pai em 90% dos casos, e o pai é uma função dos atributos: o próprio x já informa sobre y_j quase tudo o que y_i informaria. Na predição, além disso, a entrada extra é o ŷ_i previsto pelo BR-MARLENE, de modo que o par tende a repetir a informação do BR, e também os seus erros.

**O que o placebo mostra.** Nos pares sorteados, a informação do outro rótulo não importa: o ganho que eles trazem vem do efeito de ensemble. O placebo, porém, foi aplicado só a esses pares, cujos rótulos de origem em geral têm pouca dependência com o alvo; ele não mede o valor da informação nos pares escolhidos por φ. Os resultados de H2 no Yeast e no Read sugerem que, ali, os pares escolhidos por φ acrescentam algo à métrica principal.

**Quando os pares ajudam.** O BRPW supera o BR com clareza apenas no SynthDep, onde a dependência é forte e explícita. No Yeast, ajuda no Micro e no LS e atrapalha levemente no Macro; no Read, atrapalha nas três métricas. Isso relativiza o resultado do artigo, que avaliou o BRPW apenas no Yeast: a vantagem dos pares não é geral.

**O caso do Read.** No Read, o BR-MARLENE fica no nível do cara ou coroa no Macro (0,486) e abaixo de uma Hoeffding Tree simples por rótulo (0,605). Uma explicação compatível com o método é a diluição do voto: todo classificador vota em todos os rótulos, ponderado pelo peso α, e quando o sinal dos atributos é fraco e muda no drift, os pesos não separam bem os classificadores úteis dos inúteis. O detector também dispara com frequência, o que zera as tabelas de desempenho e acumula classificadores. No BRPW há ainda mais classificadores votando, o que é coerente com ele perder para o BR por margem grande e, no top-k, com k pequeno ser melhor que k grande. Isso não compromete a comparação entre as variantes, que compartilham a mesma base, mas mostra um limite do método base.

---

## 8. Limitações

**Valores absolutos diferentes do artigo.** No Yeast, o Macro do BR fica acima do artigo e o Micro e o LS ficam abaixo, por causa da reamostragem (D8). A comparação entre BR, BRPW e as variantes é interna (mesmo código, mesma árvore, mesmo detector, mesmas sementes) e não depende desses valores.

**Componentes não idênticos aos originais.** A Hoeffding Tree do River não é idêntica à do MOA, e não há garantia de que o DDM-OCI portado seja a classe que os autores executaram.

**Medição de tempo.** Os tempos absolutos não são comparáveis aos do artigo; só as razões são. Vêm de uma semente por condição, e os dois controles novos não tiveram o tempo medido.

**Read com 10 sementes** e variância alta entre elas, porque cada semente gera um fluxo diferente. Vários veredictos no Read ficam inconclusivos por isso.

**Uma única medida de dependência.** A seleção usou só o coeficiente φ, que mede a correlação linear marginal entre dois rótulos. Não foram testadas outras medidas de dependência ou de conexão, como a informação mútua, medidas condicionais aos atributos ou medidas baseadas no desempenho dos próprios pares. Os resultados sobre H2 valem para o φ.

**Alcance do placebo.** O placebo foi aplicado só aos pares do aleatório; o valor da informação dos pares escolhidos por φ não foi testado da mesma forma.

**Parâmetros sem análise de sensibilidade:** o esquecimento do φ (0,995), o período de reseleção (100) e os parâmetros do gerador de Read.

**Extensões não realizadas:** poda por contribuição, TMC2007 e um método externo de comparação.

---

## 9. Conclusão

O BRPW-MARLENE top-k φ reduz o custo do BRPW-MARLENE de forma substancial e previsível: com k = 3, custa entre 13% e 23% do tempo do modelo completo, medido com as mesmas chamadas aos classificadores do código original.

O top-k φ alcança o BRPW completo no Yeast (com k = 1 e 2, a 5% e 11% do custo) e no Read, mas justamente onde o BRPW não supera o BR na métrica principal; no SynthDep, o único em que os pares claramente ajudam, não o alcança. A escolha dos pares por φ não supera o aleatório, mas supera os dois controles novos na Macro-G-Mean no Yeast e, em parte, no Read; no SynthDep, a seleção encontra os pares verdadeiros sem que isso melhore o desempenho. Nos pares sorteados, o ganho vem do efeito de ensemble, e não da informação do outro rótulo.

A seleção por dependência reduz o custo e tem valor na métrica principal em dois dos três datasets, mas o ganho de desempenho não é geral. Os próximos passos naturais são aplicar o placebo aos pares escolhidos por φ, testar medidas de dependência condicionais aos atributos e avaliar datasets com mais rótulos, como o TMC2007.
