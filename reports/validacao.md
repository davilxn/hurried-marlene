# Validação da reimplementação no Yeast

Arquivos de origem: `results/validation/*.json`. Configuração: Poisson em modo "java" (como no Java oficial), DDM-OCI com decaimentos 0,99/0,99 (`reports/implementacao.md`, D3), Hoeffding Tree do River, janela de 241 exemplos (10% de |D|), avaliação desde o primeiro exemplo.

| Método | Macro-G-Mean | Micro-G-Mean | LS-G-Mean | Tempo |
|---|---|---|---|---|
| BR-MARLENE, artigo (Tabela II) | 0,539 | 0,644 | 0,606 | 1,6 s (Java) |
| BR-MARLENE, nosso (seeds 1–3) | 0,494 / 0,490 / 0,492 | 0,647 / 0,651 / 0,647 | 0,609 / 0,614 / 0,608 | 3–5 s |
| BRPW-MARLENE, artigo | 0,567 | 0,663 | 0,636 | 82,6 s (Java) |
| BRPW-MARLENE, nosso (corrigido, seed 1) | 0,485 | 0,662 | 0,623 | 204 s |
| BRPW-MARLENE, nosso (com o bug do Java, seed 1) | 0,508 | 0,647 | 0,606 | 336 s |

## Leitura

- **Micro e LS-G-Mean do BR-MARLENE reproduzem o artigo** (diferença ≤ 0,01).
- **O Macro-G-Mean fica cerca de 0,045 abaixo.** As causas mais prováveis:
  1. o DDM-OCI reconstruído ainda dispara mais drifts que o original, o que reinicia os pesos (sem detecção, o Macro sobe para 0,509);
  2. diferenças entre a Hoeffding Tree do River e a do MOA;
  3. o rótulo 14 do Yeast (1,4% de positivos) tem revocação 0 na nossa execução, e sozinho vale até 0,07 do Macro;
  4. o artigo começa a avaliação depois do primeiro bloco dos métodos GO.
- **O BRPW é cerca de 60× mais caro que o BR** (o artigo relata 53×), o que confirma que a estrutura de custo foi reproduzida.
- **Com a ponderação corrigida, o BRPW melhora o Micro e o LS-G-Mean em relação ao BR**, como no artigo, mas não o Macro. Reproduzindo o bug do Java, o efeito se inverte: o Macro melhora e o Micro e o LS pioram. Nenhuma das duas versões reproduz os três ganhos ao mesmo tempo.

## Consequência para o projeto

A reimplementação é fiel o suficiente para a pergunta do projeto: todas as variantes (BR, BRPW completo, top-k e aleatório) usam a mesma base de código. A comparação entre elas é, portanto, interna e justa, mesmo que os valores absolutos de Macro difiram do artigo. Os experimentos principais usam a versão corrigida e o Poisson com RNG real.

---

# Revalidação com o DDM-OCI portado do Java (29/11/2026)

Arquivos: `results/validation_moa/*.json`. A única mudança em relação à validação acima é o detector: a versão atual é um porte linha a linha da implementação Java do MOA (`reports/implementacao.md`, D3).

| Método (Yeast) | Poisson | Macro | Micro | LS | Drifts no BR | Classificadores no fim | Tempo |
|---|---|---|---|---|---|---|---|
| BR-MARLENE, artigo | — | 0,539 | 0,644 | 0,606 | — | — | 1,6 s (Java) |
| BR-MARLENE (seeds 1–3) | java | 0,497 / 0,487 / 0,490 | 0,649 / 0,650 / 0,650 | 0,604 / 0,605 / 0,605 | 14 | 28 | 4–6 s |
| BR-MARLENE (seeds 1–3) | random | 0,561 / 0,574 / 0,553 | 0,607 / 0,620 / 0,628 | 0,570 / 0,587 / 0,592 | — | 19–24 | 4–5 s |
| BRPW-MARLENE, artigo | — | 0,567 | 0,663 | 0,636 | — | — | 82,6 s (Java) |
| BRPW-MARLENE, corrigido (seed 1) | java | 0,488 | 0,654 | 0,609 | 14 (+183 nos pares) | 393 | 121 s* |
| BRPW-MARLENE, com o bug do Java (seed 1) | java | 0,520 | 0,648 | 0,604 | 14 (+183 nos pares) | 393 | 121 s* |

\* As duas execuções do BRPW rodaram em paralelo.

## O que mudou com o detector correto

- **Muito menos falsos alarmes.** No BR, os drifts caíram de ~52 para 14. No BRPW, os classificadores acumulados caíram de 878 para 393, e o tempo de 204 s para 121 s.
- **Micro e LS do BR continuam reproduzindo o artigo**, e o **Macro continua ~0,05 abaixo**. O detector não era a causa da diferença.
- **A diferença no Macro vem da reamostragem Poisson** (`reports/implementacao.md`, D8). Os três números do artigo ficam entre o modo "java" (Macro 0,491, Micro 0,650) e o modo "random" (Macro 0,563, Micro 0,618).
- **BRPW contra BR (seed 1, modo "java"):**
  - na versão corrigida, o BRPW melhora Micro (+0,005) e LS (+0,005) e piora o Macro (−0,009);
  - com o bug do Java, ele melhora o Macro (+0,023), na direção do artigo (+0,028), mas não o Micro nem o LS.
  - Nenhuma versão reproduz os três ganhos do artigo (+0,028, +0,019 e +0,030).
