# Resultados

Fonte: `results/principal` (1100 execuções; versões do código: 072581f, 39e5d9e, 402cf46, 8bc2b63, ce601b2).
Tempo: `results/tempo` (32 execuções no modo literal, em sequência).

Estatística: Δ = condição − referência, pareado por semente; mediana de Δ com IC de 95% por bootstrap; Wilcoxon bilateral com Holm por dataset × métrica × referência; δ = 0,01.

## Yeast: média ± desvio nas sementes

| condicao | n | Macro | Micro | LS | classificadores |
|---|---|---|---|---|---|
| BR | 20 | 0.554 ± 0.012 | 0.626 ± 0.007 | 0.587 ± 0.009 | 23 |
| BRPW | 20 | 0.544 ± 0.006 | 0.636 ± 0.003 | 0.597 ± 0.003 | 312 |
| top-k φ k=1 | 20 | 0.541 ± 0.008 | 0.605 ± 0.009 | 0.562 ± 0.011 | 46 |
| top-k φ k=2 | 20 | 0.545 ± 0.007 | 0.628 ± 0.007 | 0.586 ± 0.008 | 102 |
| top-k φ k=3 | 20 | 0.533 ± 0.006 | 0.632 ± 0.007 | 0.592 ± 0.008 | 136 |
| top-k φ k=5 | 20 | 0.524 ± 0.007 | 0.642 ± 0.007 | 0.602 ± 0.009 | 202 |
| aleatório k=1 | 20 | 0.541 ± 0.010 | 0.636 ± 0.006 | 0.599 ± 0.007 | 45 |
| aleatório k=2 | 20 | 0.535 ± 0.010 | 0.642 ± 0.008 | 0.605 ± 0.009 | 68 |
| aleatório k=3 | 20 | 0.528 ± 0.009 | 0.646 ± 0.006 | 0.610 ± 0.007 | 90 |
| aleatório k=5 | 20 | 0.523 ± 0.007 | 0.650 ± 0.006 | 0.614 ± 0.007 | 133 |
| placebo k=1 | 20 | 0.544 ± 0.011 | 0.637 ± 0.007 | 0.600 ± 0.008 | 45 |
| placebo k=2 | 20 | 0.536 ± 0.011 | 0.643 ± 0.007 | 0.607 ± 0.008 | 69 |
| placebo k=3 | 20 | 0.532 ± 0.010 | 0.646 ± 0.004 | 0.610 ± 0.005 | 89 |
| placebo k=5 | 20 | 0.526 ± 0.006 | 0.651 ± 0.006 | 0.615 ± 0.007 | 135 |
| top-k φ estático k=1 | 20 | 0.539 ± 0.008 | 0.604 ± 0.009 | 0.562 ± 0.010 | 41 |
| top-k φ estático k=2 | 20 | 0.549 ± 0.009 | 0.623 ± 0.007 | 0.580 ± 0.009 | 64 |
| top-k φ estático k=3 | 20 | 0.542 ± 0.008 | 0.631 ± 0.008 | 0.590 ± 0.010 | 86 |
| top-k φ estático k=5 | 20 | 0.532 ± 0.008 | 0.639 ± 0.006 | 0.601 ± 0.007 | 128 |
| aleatório ressorteado k=1 | 20 | 0.502 ± 0.011 | 0.648 ± 0.007 | 0.606 ± 0.008 | 218 |
| aleatório ressorteado k=2 | 20 | 0.482 ± 0.010 | 0.655 ± 0.005 | 0.611 ± 0.007 | 247 |
| aleatório ressorteado k=3 | 20 | 0.478 ± 0.009 | 0.658 ± 0.005 | 0.613 ± 0.007 | 261 |
| aleatório ressorteado k=5 | 20 | 0.489 ± 0.008 | 0.659 ± 0.005 | 0.617 ± 0.007 | 280 |

## Read et al.: média ± desvio nas sementes

| condicao | n | Macro | Micro | LS | classificadores |
|---|---|---|---|---|---|
| BR | 10 | 0.486 ± 0.120 | 0.626 ± 0.073 | 0.518 ± 0.097 | 82 |
| BRPW | 10 | 0.407 ± 0.149 | 0.585 ± 0.102 | 0.432 ± 0.139 | 1308 |
| top-k φ k=1 | 10 | 0.487 ± 0.118 | 0.591 ± 0.089 | 0.472 ± 0.113 | 302 |
| top-k φ k=2 | 10 | 0.460 ± 0.126 | 0.582 ± 0.095 | 0.454 ± 0.123 | 466 |
| top-k φ k=3 | 10 | 0.438 ± 0.135 | 0.564 ± 0.106 | 0.424 ± 0.138 | 580 |
| top-k φ k=5 | 10 | 0.410 ± 0.147 | 0.557 ± 0.114 | 0.407 ± 0.152 | 784 |
| aleatório k=1 | 10 | 0.470 ± 0.128 | 0.617 ± 0.083 | 0.497 ± 0.112 | 166 |
| aleatório k=2 | 10 | 0.451 ± 0.138 | 0.604 ± 0.091 | 0.473 ± 0.123 | 242 |
| aleatório k=3 | 10 | 0.437 ± 0.137 | 0.602 ± 0.092 | 0.468 ± 0.122 | 342 |
| aleatório k=5 | 10 | 0.427 ± 0.144 | 0.596 ± 0.097 | 0.455 ± 0.132 | 503 |
| placebo k=1 | 10 | 0.473 ± 0.127 | 0.630 ± 0.072 | 0.516 ± 0.097 | 152 |
| placebo k=2 | 10 | 0.465 ± 0.130 | 0.628 ± 0.073 | 0.508 ± 0.101 | 230 |
| placebo k=3 | 10 | 0.470 ± 0.127 | 0.626 ± 0.078 | 0.499 ± 0.109 | 327 |
| placebo k=5 | 10 | 0.451 ± 0.136 | 0.618 ± 0.080 | 0.486 ± 0.112 | 476 |
| top-k φ estático k=1 | 10 | 0.494 ± 0.120 | 0.637 ± 0.073 | 0.532 ± 0.097 | 158 |
| top-k φ estático k=2 | 10 | 0.473 ± 0.121 | 0.628 ± 0.077 | 0.512 ± 0.104 | 236 |
| top-k φ estático k=3 | 10 | 0.460 ± 0.130 | 0.621 ± 0.084 | 0.496 ± 0.114 | 337 |
| top-k φ estático k=5 | 10 | 0.434 ± 0.138 | 0.598 ± 0.093 | 0.458 ± 0.126 | 513 |
| aleatório ressorteado k=1 | 10 | 0.463 ± 0.105 | 0.580 ± 0.087 | 0.454 ± 0.113 | 448 |
| aleatório ressorteado k=2 | 10 | 0.438 ± 0.116 | 0.567 ± 0.096 | 0.432 ± 0.126 | 566 |
| aleatório ressorteado k=3 | 10 | 0.426 ± 0.123 | 0.566 ± 0.100 | 0.425 ± 0.131 | 673 |
| aleatório ressorteado k=5 | 10 | 0.406 ± 0.135 | 0.566 ± 0.104 | 0.419 ± 0.139 | 814 |

## Sintético: média ± desvio nas sementes

| condicao | n | Macro | Micro | LS | classificadores |
|---|---|---|---|---|---|
| BR | 20 | 0.841 ± 0.011 | 0.842 ± 0.011 | 0.716 ± 0.040 | 36 |
| BRPW | 20 | 0.856 ± 0.009 | 0.857 ± 0.009 | 0.732 ± 0.045 | 312 |
| top-k φ k=1 | 20 | 0.828 ± 0.012 | 0.830 ± 0.012 | 0.701 ± 0.045 | 79 |
| top-k φ k=2 | 20 | 0.835 ± 0.011 | 0.836 ± 0.011 | 0.707 ± 0.046 | 132 |
| top-k φ k=3 | 20 | 0.839 ± 0.011 | 0.840 ± 0.011 | 0.711 ± 0.045 | 172 |
| top-k φ k=5 | 20 | 0.847 ± 0.011 | 0.848 ± 0.011 | 0.721 ± 0.045 | 230 |
| aleatório k=1 | 20 | 0.845 ± 0.011 | 0.846 ± 0.011 | 0.722 ± 0.040 | 68 |
| aleatório k=2 | 20 | 0.849 ± 0.011 | 0.850 ± 0.010 | 0.726 ± 0.042 | 102 |
| aleatório k=3 | 20 | 0.850 ± 0.010 | 0.851 ± 0.010 | 0.726 ± 0.042 | 128 |
| aleatório k=5 | 20 | 0.852 ± 0.010 | 0.853 ± 0.010 | 0.728 ± 0.043 | 190 |
| placebo k=1 | 20 | 0.849 ± 0.010 | 0.850 ± 0.010 | 0.726 ± 0.039 | 72 |
| placebo k=2 | 20 | 0.852 ± 0.011 | 0.853 ± 0.010 | 0.729 ± 0.039 | 108 |
| placebo k=3 | 20 | 0.855 ± 0.010 | 0.856 ± 0.010 | 0.732 ± 0.039 | 145 |
| placebo k=5 | 20 | 0.856 ± 0.009 | 0.857 ± 0.009 | 0.733 ± 0.039 | 213 |
| top-k φ estático k=1 | 20 | 0.833 ± 0.010 | 0.835 ± 0.010 | 0.708 ± 0.047 | 64 |
| top-k φ estático k=2 | 20 | 0.841 ± 0.012 | 0.842 ± 0.012 | 0.716 ± 0.048 | 95 |
| top-k φ estático k=3 | 20 | 0.844 ± 0.011 | 0.845 ± 0.011 | 0.720 ± 0.045 | 124 |
| top-k φ estático k=5 | 20 | 0.849 ± 0.010 | 0.850 ± 0.010 | 0.725 ± 0.044 | 186 |
| aleatório ressorteado k=1 | 20 | 0.830 ± 0.010 | 0.831 ± 0.010 | 0.701 ± 0.041 | 166 |
| aleatório ressorteado k=2 | 20 | 0.839 ± 0.010 | 0.840 ± 0.010 | 0.712 ± 0.042 | 185 |
| aleatório ressorteado k=3 | 20 | 0.845 ± 0.010 | 0.846 ± 0.010 | 0.719 ± 0.043 | 213 |
| aleatório ressorteado k=5 | 20 | 0.851 ± 0.010 | 0.852 ± 0.010 | 0.726 ± 0.044 | 254 |

## BRPW completo contra o BR

- Read et al., Macro: -0.087 [-0.117, -0.039], p_Holm=0.00391, 1V/9D → inferior
- Read et al., Micro: -0.043 [-0.068, -0.007], p_Holm=0.0137, 2V/8D → inferior
- Read et al., LS: -0.086 [-0.126, -0.039], p_Holm=0.00586, 1V/9D → inferior
- Sintético, Macro: +0.014 [+0.012, +0.017], p_Holm=1.91e-06, 20V/0D → superior
- Sintético, Micro: +0.013 [+0.012, +0.017], p_Holm=1.91e-06, 20V/0D → superior
- Sintético, LS: +0.015 [+0.014, +0.017], p_Holm=1.91e-06, 20V/0D → superior
- Yeast, Macro: -0.008 [-0.013, -0.005], p_Holm=0.000851, 2V/18D → inferior
- Yeast, Micro: +0.010 [+0.008, +0.014], p_Holm=1.91e-05, 19V/1D → superior
- Yeast, LS: +0.009 [+0.007, +0.015], p_Holm=0.000322, 17V/3D → superior

## Posição de cada variante em relação ao BR e ao BRPW

Classificação a partir dos veredictos contra o BR e contra o BRPW (Δ, IC e p na tabela `contra_br_brpw.csv`).

### Macro

| dataset | variante | contra o BR | contra o BRPW | posição |
|---|---|---|---|---|
| Yeast | top-k φ k=1 | -0.012 (inferior) | -0.004 (equivalente) | abaixo do BR |
| Yeast | top-k φ k=2 | -0.010 (inferior) | -0.001 (equivalente) | abaixo do BR |
| Yeast | top-k φ k=3 | -0.021 (inferior) | -0.013 (inferior) | abaixo do BR |
| Yeast | top-k φ k=5 | -0.031 (inferior) | -0.023 (inferior) | abaixo do BR |
| Yeast | aleatório k=1 | -0.011 (inferior) | -0.004 (equivalente) | abaixo do BR |
| Yeast | aleatório k=2 | -0.017 (inferior) | -0.009 (inferior) | abaixo do BR |
| Yeast | aleatório k=3 | -0.029 (inferior) | -0.017 (inferior) | abaixo do BR |
| Yeast | aleatório k=5 | -0.035 (inferior) | -0.020 (inferior) | abaixo do BR |
| Yeast | placebo k=1 | -0.009 (inferior) | -0.002 (equivalente) | abaixo do BR |
| Yeast | placebo k=2 | -0.017 (inferior) | -0.010 (inferior) | abaixo do BR |
| Yeast | placebo k=3 | -0.021 (inferior) | -0.014 (inferior) | abaixo do BR |
| Yeast | placebo k=5 | -0.030 (inferior) | -0.018 (inferior) | abaixo do BR |
| Read et al. | top-k φ k=1 | +0.003 (inconclusivo) | +0.092 (superior) | acima do BRPW |
| Read et al. | top-k φ k=2 | -0.031 (inconclusivo) | +0.054 (superior) | acima do BRPW |
| Read et al. | top-k φ k=3 | -0.061 (inferior) | +0.026 (inconclusivo) | abaixo do BR |
| Read et al. | top-k φ k=5 | -0.091 (inferior) | +0.000 (inconclusivo) | abaixo do BR |
| Read et al. | aleatório k=1 | -0.015 (inconclusivo) | +0.076 (superior) | acima do BRPW |
| Read et al. | aleatório k=2 | -0.038 (inferior) | +0.042 (superior) | abaixo do BR |
| Read et al. | aleatório k=3 | -0.054 (inferior) | +0.027 (superior) | abaixo do BR |
| Read et al. | aleatório k=5 | -0.065 (inferior) | +0.011 (inconclusivo) | abaixo do BR |
| Read et al. | placebo k=1 | -0.014 (inconclusivo) | +0.060 (superior) | acima do BRPW |
| Read et al. | placebo k=2 | -0.020 (inconclusivo) | +0.072 (superior) | acima do BRPW |
| Read et al. | placebo k=3 | -0.002 (inconclusivo) | +0.051 (superior) | acima do BRPW |
| Read et al. | placebo k=5 | -0.038 (inconclusivo) | +0.035 (inconclusivo) | inconclusivo |
| Sintético | top-k φ k=1 | -0.013 (inferior) | -0.027 (inferior) | abaixo do BR |
| Sintético | top-k φ k=2 | -0.006 (equivalente) | -0.020 (inferior) | empata com o BR |
| Sintético | top-k φ k=3 | -0.002 (equivalente) | -0.018 (inferior) | empata com o BR |
| Sintético | top-k φ k=5 | +0.005 (equivalente) | -0.010 (inferior) | empata com o BR |
| Sintético | aleatório k=1 | +0.005 (equivalente) | -0.009 (inferior) | empata com o BR |
| Sintético | aleatório k=2 | +0.008 (equivalente) | -0.008 (equivalente) | empata com o BRPW |
| Sintético | aleatório k=3 | +0.008 (superior) | -0.006 (equivalente) | empata com o BRPW |
| Sintético | aleatório k=5 | +0.010 (superior) | -0.005 (equivalente) | empata com o BRPW |
| Sintético | placebo k=1 | +0.009 (superior) | -0.006 (equivalente) | empata com o BRPW |
| Sintético | placebo k=2 | +0.011 (superior) | -0.003 (equivalente) | empata com o BRPW |
| Sintético | placebo k=3 | +0.013 (superior) | -0.001 (equivalente) | empata com o BRPW |
| Sintético | placebo k=5 | +0.014 (superior) | +0.000 (equivalente) | empata com o BRPW |

### Micro

| dataset | variante | contra o BR | contra o BRPW | posição |
|---|---|---|---|---|
| Yeast | top-k φ k=1 | -0.021 (inferior) | -0.031 (inferior) | abaixo do BR |
| Yeast | top-k φ k=2 | +0.003 (equivalente) | -0.009 (inferior) | empata com o BR |
| Yeast | top-k φ k=3 | +0.007 (equivalente) | -0.004 (equivalente) | empata com o BRPW |
| Yeast | top-k φ k=5 | +0.017 (superior) | +0.006 (equivalente) | empata com o BRPW |
| Yeast | aleatório k=1 | +0.011 (superior) | -0.001 (equivalente) | empata com o BRPW |
| Yeast | aleatório k=2 | +0.016 (superior) | +0.006 (equivalente) | empata com o BRPW |
| Yeast | aleatório k=3 | +0.020 (superior) | +0.010 (superior) | acima do BRPW |
| Yeast | aleatório k=5 | +0.025 (superior) | +0.014 (superior) | acima do BRPW |
| Yeast | placebo k=1 | +0.013 (superior) | +0.000 (equivalente) | empata com o BRPW |
| Yeast | placebo k=2 | +0.019 (superior) | +0.006 (superior) | acima do BRPW |
| Yeast | placebo k=3 | +0.020 (superior) | +0.011 (superior) | acima do BRPW |
| Yeast | placebo k=5 | +0.025 (superior) | +0.016 (superior) | acima do BRPW |
| Read et al. | top-k φ k=1 | -0.027 (inconclusivo) | +0.007 (inconclusivo) | inconclusivo |
| Read et al. | top-k φ k=2 | -0.036 (inferior) | +0.004 (inconclusivo) | abaixo do BR |
| Read et al. | top-k φ k=3 | -0.059 (inferior) | -0.019 (inconclusivo) | abaixo do BR |
| Read et al. | top-k φ k=5 | -0.064 (inconclusivo) | -0.020 (inconclusivo) | inconclusivo |
| Read et al. | aleatório k=1 | -0.006 (inconclusivo) | +0.030 (inconclusivo) | inconclusivo |
| Read et al. | aleatório k=2 | -0.020 (inconclusivo) | +0.014 (inconclusivo) | inconclusivo |
| Read et al. | aleatório k=3 | -0.027 (inconclusivo) | +0.017 (inconclusivo) | inconclusivo |
| Read et al. | aleatório k=5 | -0.028 (inconclusivo) | +0.006 (inconclusivo) | inconclusivo |
| Read et al. | placebo k=1 | +0.005 (inconclusivo) | +0.044 (inconclusivo) | inconclusivo |
| Read et al. | placebo k=2 | +0.002 (inconclusivo) | +0.042 (inconclusivo) | inconclusivo |
| Read et al. | placebo k=3 | +0.005 (inconclusivo) | +0.040 (inconclusivo) | inconclusivo |
| Read et al. | placebo k=5 | -0.014 (inconclusivo) | +0.017 (inconclusivo) | inconclusivo |
| Sintético | top-k φ k=1 | -0.012 (inferior) | -0.026 (inferior) | abaixo do BR |
| Sintético | top-k φ k=2 | -0.006 (equivalente) | -0.020 (inferior) | empata com o BR |
| Sintético | top-k φ k=3 | -0.002 (equivalente) | -0.017 (inferior) | empata com o BR |
| Sintético | top-k φ k=5 | +0.005 (equivalente) | -0.010 (inferior) | empata com o BR |
| Sintético | aleatório k=1 | +0.006 (equivalente) | -0.009 (inferior) | empata com o BR |
| Sintético | aleatório k=2 | +0.007 (equivalente) | -0.008 (equivalente) | empata com o BRPW |
| Sintético | aleatório k=3 | +0.008 (superior) | -0.006 (equivalente) | empata com o BRPW |
| Sintético | aleatório k=5 | +0.010 (superior) | -0.004 (equivalente) | empata com o BRPW |
| Sintético | placebo k=1 | +0.009 (superior) | -0.006 (equivalente) | empata com o BRPW |
| Sintético | placebo k=2 | +0.011 (superior) | -0.003 (equivalente) | empata com o BRPW |
| Sintético | placebo k=3 | +0.013 (superior) | -0.001 (equivalente) | empata com o BRPW |
| Sintético | placebo k=5 | +0.014 (superior) | +0.000 (equivalente) | empata com o BRPW |

### LS

| dataset | variante | contra o BR | contra o BRPW | posição |
|---|---|---|---|---|
| Yeast | top-k φ k=1 | -0.025 (inferior) | -0.034 (inferior) | abaixo do BR |
| Yeast | top-k φ k=2 | -0.001 (equivalente) | -0.011 (inferior) | empata com o BR |
| Yeast | top-k φ k=3 | +0.004 (equivalente) | -0.006 (equivalente) | empata com o BRPW |
| Yeast | top-k φ k=5 | +0.013 (superior) | +0.005 (equivalente) | empata com o BRPW |
| Yeast | aleatório k=1 | +0.013 (superior) | +0.002 (equivalente) | empata com o BRPW |
| Yeast | aleatório k=2 | +0.017 (superior) | +0.008 (superior) | acima do BRPW |
| Yeast | aleatório k=3 | +0.021 (superior) | +0.011 (superior) | acima do BRPW |
| Yeast | aleatório k=5 | +0.027 (superior) | +0.016 (superior) | acima do BRPW |
| Yeast | placebo k=1 | +0.014 (superior) | +0.001 (equivalente) | empata com o BRPW |
| Yeast | placebo k=2 | +0.020 (superior) | +0.010 (superior) | acima do BRPW |
| Yeast | placebo k=3 | +0.022 (superior) | +0.013 (superior) | acima do BRPW |
| Yeast | placebo k=5 | +0.027 (superior) | +0.018 (superior) | acima do BRPW |
| Read et al. | top-k φ k=1 | -0.045 (inconclusivo) | +0.036 (inconclusivo) | inconclusivo |
| Read et al. | top-k φ k=2 | -0.061 (inferior) | +0.026 (inconclusivo) | abaixo do BR |
| Read et al. | top-k φ k=3 | -0.091 (inferior) | -0.011 (inconclusivo) | abaixo do BR |
| Read et al. | top-k φ k=5 | -0.104 (inferior) | -0.021 (inconclusivo) | abaixo do BR |
| Read et al. | aleatório k=1 | -0.017 (inconclusivo) | +0.066 (superior) | acima do BRPW |
| Read et al. | aleatório k=2 | -0.047 (inconclusivo) | +0.032 (superior) | acima do BRPW |
| Read et al. | aleatório k=3 | -0.050 (inconclusivo) | +0.039 (inconclusivo) | inconclusivo |
| Read et al. | aleatório k=5 | -0.061 (inconclusivo) | +0.015 (superior) | acima do BRPW |
| Read et al. | placebo k=1 | +0.003 (inconclusivo) | +0.081 (superior) | acima do BRPW |
| Read et al. | placebo k=2 | -0.010 (inconclusivo) | +0.075 (superior) | acima do BRPW |
| Read et al. | placebo k=3 | -0.011 (inconclusivo) | +0.061 (superior) | acima do BRPW |
| Read et al. | placebo k=5 | -0.044 (inconclusivo) | +0.031 (inconclusivo) | inconclusivo |
| Sintético | top-k φ k=1 | -0.016 (inferior) | -0.031 (inferior) | abaixo do BR |
| Sintético | top-k φ k=2 | -0.009 (inferior) | -0.026 (inferior) | abaixo do BR |
| Sintético | top-k φ k=3 | -0.007 (equivalente) | -0.022 (inferior) | empata com o BR |
| Sintético | top-k φ k=5 | +0.004 (equivalente) | -0.011 (inferior) | empata com o BR |
| Sintético | aleatório k=1 | +0.007 (equivalente) | -0.008 (inferior) | empata com o BR |
| Sintético | aleatório k=2 | +0.008 (superior) | -0.007 (inferior) | entre BR e BRPW |
| Sintético | aleatório k=3 | +0.010 (superior) | -0.007 (equivalente) | empata com o BRPW |
| Sintético | aleatório k=5 | +0.011 (superior) | -0.004 (equivalente) | empata com o BRPW |
| Sintético | placebo k=1 | +0.009 (superior) | -0.008 (equivalente) | empata com o BRPW |
| Sintético | placebo k=2 | +0.012 (superior) | -0.004 (equivalente) | empata com o BRPW |
| Sintético | placebo k=3 | +0.013 (superior) | -0.002 (equivalente) | empata com o BRPW |
| Sintético | placebo k=5 | +0.014 (superior) | -0.001 (equivalente) | empata com o BRPW |

## A seleção importa? (Macro)

**top-k φ − aleatório**

- Read et al., k=1: +0.021 [-0.003, +0.032], p_Holm=0.422, 8V/2D → inconclusivo
- Read et al., k=2: +0.006 [-0.010, +0.033], p_Holm=0.75, 6V/4D → inconclusivo
- Read et al., k=3: -0.002 [-0.011, +0.014], p_Holm=0.77, 3V/7D → inconclusivo
- Read et al., k=5: -0.017 [-0.042, +0.008], p_Holm=0.48, 2V/8D → inconclusivo
- Sintético, k=1: -0.018 [-0.019, -0.017], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=2: -0.014 [-0.015, -0.012], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=3: -0.012 [-0.013, -0.009], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=5: -0.005 [-0.006, -0.004], p_Holm=7.63e-06, 0V/20D → equivalente
- Yeast, k=1: -0.001 [-0.004, +0.003], p_Holm=0.812, 8V/12D → equivalente
- Yeast, k=2: +0.010 [+0.006, +0.013], p_Holm=3.81e-05, 18V/2D → superior
- Yeast, k=3: +0.005 [+0.003, +0.008], p_Holm=0.00305, 17V/3D → equivalente
- Yeast, k=5: +0.002 [-0.002, +0.004], p_Holm=0.589, 13V/7D → equivalente

**placebo − aleatório**

- Read et al., k=1: -0.003 [-0.021, +0.018], p_Holm=1, 4V/6D → inconclusivo
- Read et al., k=2: +0.012 [+0.001, +0.027], p_Holm=0.193, 8V/2D → inconclusivo
- Read et al., k=3: +0.017 [+0.005, +0.066], p_Holm=0.00781, 10V/0D → superior
- Read et al., k=5: +0.009 [-0.000, +0.059], p_Holm=0.193, 8V/2D → inconclusivo
- Sintético, k=1: +0.003 [+0.002, +0.007], p_Holm=0.000164, 16V/4D → equivalente
- Sintético, k=2: +0.004 [+0.002, +0.006], p_Holm=0.000483, 15V/5D → equivalente
- Sintético, k=3: +0.005 [+0.003, +0.007], p_Holm=3.81e-05, 19V/1D → equivalente
- Sintético, k=5: +0.005 [+0.004, +0.007], p_Holm=0.000109, 18V/2D → equivalente
- Yeast, k=1: +0.003 [-0.001, +0.007], p_Holm=0.33, 13V/7D → equivalente
- Yeast, k=2: +0.002 [-0.002, +0.003], p_Holm=0.409, 13V/7D → equivalente
- Yeast, k=3: +0.005 [-0.000, +0.007], p_Holm=0.0377, 13V/7D → equivalente
- Yeast, k=5: +0.001 [+0.000, +0.005], p_Holm=0.0459, 15V/5D → equivalente

## Controles adicionais

Fonte adicional: `results/controles` (400 execuções).

### Macro

**top-k φ estático − aleatório**

- Read et al., k=1: +0.023 [+0.005, +0.038], p_Holm=0.0176, 9V/1D → superior
- Read et al., k=2: +0.023 [+0.003, +0.039], p_Holm=0.0547, 8V/2D → inconclusivo
- Read et al., k=3: +0.019 [+0.014, +0.040], p_Holm=0.0156, 9V/1D → superior
- Read et al., k=5: +0.005 [-0.017, +0.025], p_Holm=0.432, 5V/5D → inconclusivo
- Sintético, k=1: -0.011 [-0.016, -0.008], p_Holm=1.53e-05, 1V/19D → inferior
- Sintético, k=2: -0.006 [-0.009, -0.005], p_Holm=1.53e-05, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.007, -0.005], p_Holm=9.54e-05, 3V/17D → equivalente
- Sintético, k=5: -0.002 [-0.004, -0.002], p_Holm=0.000395, 4V/16D → equivalente
- Yeast, k=1: -0.002 [-0.009, +0.000], p_Holm=0.154, 6V/14D → equivalente
- Yeast, k=2: +0.013 [+0.009, +0.019], p_Holm=1.72e-05, 19V/1D → superior
- Yeast, k=3: +0.015 [+0.013, +0.017], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=5: +0.010 [+0.003, +0.015], p_Holm=0.00079, 17V/3D → superior

**top-k φ − aleatório ressorteado**

- Read et al., k=1: +0.025 [+0.000, +0.057], p_Holm=0.148, 8V/2D → inconclusivo
- Read et al., k=2: +0.025 [+0.002, +0.043], p_Holm=0.148, 8V/2D → inconclusivo
- Read et al., k=3: +0.005 [-0.012, +0.032], p_Holm=0.551, 6V/4D → inconclusivo
- Read et al., k=5: +0.007 [-0.016, +0.022], p_Holm=0.625, 7V/3D → inconclusivo
- Sintético, k=1: -0.001 [-0.002, +0.000], p_Holm=0.0637, 7V/13D → equivalente
- Sintético, k=2: -0.004 [-0.005, -0.002], p_Holm=5.34e-05, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.008, -0.004], p_Holm=1.14e-05, 1V/19D → equivalente
- Sintético, k=5: -0.004 [-0.005, -0.003], p_Holm=7.63e-06, 0V/20D → equivalente
- Yeast, k=1: +0.039 [+0.032, +0.047], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=2: +0.064 [+0.061, +0.070], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=3: +0.056 [+0.049, +0.059], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=5: +0.034 [+0.032, +0.038], p_Holm=7.63e-06, 20V/0D → superior

**top-k φ − top-k φ estático**

- Read et al., k=1: -0.007 [-0.024, +0.012], p_Holm=0.275, 4V/6D → inconclusivo
- Read et al., k=2: -0.018 [-0.025, +0.010], p_Holm=0.129, 3V/7D → inconclusivo
- Read et al., k=3: -0.023 [-0.033, -0.015], p_Holm=0.0156, 1V/9D → inferior
- Read et al., k=5: -0.023 [-0.049, -0.002], p_Holm=0.0586, 1V/9D → inconclusivo
- Sintético, k=1: -0.005 [-0.007, -0.002], p_Holm=0.00315, 3V/17D → equivalente
- Sintético, k=2: -0.007 [-0.009, -0.004], p_Holm=9.54e-05, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.007, -0.004], p_Holm=1.53e-05, 1V/19D → equivalente
- Sintético, k=5: -0.003 [-0.004, -0.001], p_Holm=8.01e-05, 3V/17D → equivalente
- Yeast, k=1: +0.002 [-0.000, +0.004], p_Holm=0.0583, 13V/7D → equivalente
- Yeast, k=2: -0.004 [-0.006, -0.001], p_Holm=0.0017, 5V/15D → equivalente
- Yeast, k=3: -0.009 [-0.012, -0.007], p_Holm=0.000189, 2V/18D → inferior
- Yeast, k=5: -0.007 [-0.008, -0.004], p_Holm=3.81e-05, 2V/18D → equivalente

**aleatório ressorteado − aleatório**

- Read et al., k=1: +0.007 [-0.038, +0.017], p_Holm=0.826, 6V/4D → inconclusivo
- Read et al., k=2: -0.024 [-0.041, +0.018], p_Holm=0.826, 3V/7D → inconclusivo
- Read et al., k=3: -0.010 [-0.029, +0.009], p_Holm=0.826, 3V/7D → inconclusivo
- Read et al., k=5: -0.021 [-0.037, +0.012], p_Holm=0.109, 3V/7D → inconclusivo
- Sintético, k=1: -0.016 [-0.018, -0.014], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=2: -0.010 [-0.012, -0.008], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=3: -0.005 [-0.006, -0.003], p_Holm=7.63e-06, 1V/19D → equivalente
- Sintético, k=5: -0.000 [-0.001, +0.001], p_Holm=0.277, 8V/12D → equivalente
- Yeast, k=1: -0.042 [-0.045, -0.034], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=2: -0.052 [-0.058, -0.044], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=3: -0.050 [-0.051, -0.044], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=5: -0.034 [-0.038, -0.029], p_Holm=7.63e-06, 0V/20D → inferior

### Micro

**top-k φ estático − aleatório**

- Read et al., k=1: +0.016 [+0.008, +0.033], p_Holm=0.0156, 9V/1D → superior
- Read et al., k=2: +0.023 [+0.008, +0.033], p_Holm=0.0195, 8V/2D → superior
- Read et al., k=3: +0.017 [+0.007, +0.033], p_Holm=0.0176, 9V/1D → superior
- Read et al., k=5: -0.000 [-0.011, +0.011], p_Holm=0.922, 5V/5D → inconclusivo
- Sintético, k=1: -0.011 [-0.015, -0.008], p_Holm=1.53e-05, 1V/19D → inferior
- Sintético, k=2: -0.006 [-0.009, -0.005], p_Holm=1.53e-05, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.007, -0.005], p_Holm=9.54e-05, 3V/17D → equivalente
- Sintético, k=5: -0.002 [-0.004, -0.002], p_Holm=0.000261, 3V/17D → equivalente
- Yeast, k=1: -0.033 [-0.036, -0.030], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=2: -0.018 [-0.020, -0.017], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=3: -0.013 [-0.018, -0.012], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=5: -0.011 [-0.014, -0.006], p_Holm=7.63e-06, 0V/20D → inferior

**top-k φ − aleatório ressorteado**

- Read et al., k=1: +0.009 [-0.015, +0.042], p_Holm=0.967, 6V/4D → inconclusivo
- Read et al., k=2: +0.014 [+0.007, +0.024], p_Holm=0.195, 9V/1D → inconclusivo
- Read et al., k=3: -0.007 [-0.026, +0.023], p_Holm=0.967, 4V/6D → inconclusivo
- Read et al., k=5: -0.008 [-0.023, +0.012], p_Holm=0.967, 4V/6D → inconclusivo
- Sintético, k=1: -0.001 [-0.002, +0.001], p_Holm=0.294, 9V/11D → equivalente
- Sintético, k=2: -0.004 [-0.004, -0.002], p_Holm=7.25e-05, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.008, -0.004], p_Holm=1.14e-05, 1V/19D → equivalente
- Sintético, k=5: -0.004 [-0.005, -0.003], p_Holm=7.63e-06, 0V/20D → equivalente
- Yeast, k=1: -0.043 [-0.045, -0.041], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=2: -0.028 [-0.030, -0.025], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=3: -0.026 [-0.027, -0.024], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=5: -0.017 [-0.019, -0.015], p_Holm=7.63e-06, 0V/20D → inferior

**top-k φ − top-k φ estático**

- Read et al., k=1: -0.045 [-0.064, -0.027], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=2: -0.047 [-0.066, -0.026], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=3: -0.056 [-0.081, -0.036], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=5: -0.043 [-0.065, -0.019], p_Holm=0.00781, 1V/9D → inferior
- Sintético, k=1: -0.005 [-0.007, -0.001], p_Holm=0.00315, 3V/17D → equivalente
- Sintético, k=2: -0.007 [-0.009, -0.004], p_Holm=0.000109, 1V/19D → equivalente
- Sintético, k=3: -0.006 [-0.007, -0.004], p_Holm=1.53e-05, 1V/19D → equivalente
- Sintético, k=5: -0.003 [-0.004, -0.001], p_Holm=0.000109, 3V/17D → equivalente
- Yeast, k=1: +0.001 [+0.000, +0.002], p_Holm=0.216, 14V/6D → equivalente
- Yeast, k=2: +0.004 [+0.004, +0.007], p_Holm=7.63e-06, 20V/0D → equivalente
- Yeast, k=3: +0.002 [-0.000, +0.002], p_Holm=0.0306, 14V/6D → equivalente
- Yeast, k=5: +0.003 [+0.001, +0.004], p_Holm=0.000629, 16V/4D → equivalente

**aleatório ressorteado − aleatório**

- Read et al., k=1: -0.031 [-0.052, -0.019], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=2: -0.034 [-0.053, -0.016], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=3: -0.032 [-0.049, -0.018], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=5: -0.029 [-0.040, -0.014], p_Holm=0.00781, 0V/10D → inferior
- Sintético, k=1: -0.016 [-0.018, -0.014], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=2: -0.010 [-0.012, -0.008], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=3: -0.005 [-0.006, -0.003], p_Holm=7.63e-06, 1V/19D → equivalente
- Sintético, k=5: -0.000 [-0.001, +0.001], p_Holm=0.277, 8V/12D → equivalente
- Yeast, k=1: +0.012 [+0.009, +0.013], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=2: +0.014 [+0.012, +0.017], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=3: +0.011 [+0.009, +0.015], p_Holm=7.63e-06, 20V/0D → superior
- Yeast, k=5: +0.009 [+0.007, +0.011], p_Holm=7.63e-06, 20V/0D → superior

### LS

**top-k φ estático − aleatório**

- Read et al., k=1: +0.028 [+0.013, +0.056], p_Holm=0.00781, 10V/0D → superior
- Read et al., k=2: +0.043 [+0.016, +0.057], p_Holm=0.0117, 9V/1D → superior
- Read et al., k=3: +0.027 [+0.012, +0.046], p_Holm=0.0117, 9V/1D → superior
- Read et al., k=5: -0.001 [-0.015, +0.017], p_Holm=0.846, 5V/5D → inconclusivo
- Sintético, k=1: -0.015 [-0.019, -0.010], p_Holm=0.000145, 2V/18D → inferior
- Sintético, k=2: -0.008 [-0.012, -0.005], p_Holm=0.00117, 4V/16D → inferior
- Sintético, k=3: -0.006 [-0.009, -0.003], p_Holm=0.000315, 3V/17D → equivalente
- Sintético, k=5: -0.002 [-0.004, -0.000], p_Holm=0.00271, 4V/16D → equivalente
- Yeast, k=1: -0.039 [-0.040, -0.035], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=2: -0.024 [-0.027, -0.021], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=3: -0.018 [-0.022, -0.016], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=5: -0.014 [-0.016, -0.009], p_Holm=7.63e-06, 0V/20D → inferior

**top-k φ − aleatório ressorteado**

- Read et al., k=1: +0.013 [-0.015, +0.058], p_Holm=0.826, 5V/5D → inconclusivo
- Read et al., k=2: +0.022 [+0.010, +0.049], p_Holm=0.148, 9V/1D → inconclusivo
- Read et al., k=3: -0.010 [-0.039, +0.033], p_Holm=1, 4V/6D → inconclusivo
- Read et al., k=5: -0.010 [-0.029, +0.012], p_Holm=0.826, 3V/7D → inconclusivo
- Sintético, k=1: -0.002 [-0.005, +0.005], p_Holm=0.956, 9V/11D → equivalente
- Sintético, k=2: -0.004 [-0.006, -0.001], p_Holm=0.0242, 5V/15D → equivalente
- Sintético, k=3: -0.009 [-0.011, -0.004], p_Holm=4.01e-05, 2V/18D → inferior
- Sintético, k=5: -0.005 [-0.007, -0.004], p_Holm=2.29e-05, 1V/19D → equivalente
- Yeast, k=1: -0.044 [-0.046, -0.040], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=2: -0.026 [-0.028, -0.022], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=3: -0.022 [-0.024, -0.019], p_Holm=7.63e-06, 0V/20D → inferior
- Yeast, k=5: -0.015 [-0.017, -0.012], p_Holm=7.63e-06, 0V/20D → inferior

**top-k φ − top-k φ estático**

- Read et al., k=1: -0.061 [-0.089, -0.035], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=2: -0.059 [-0.081, -0.038], p_Holm=0.00781, 1V/9D → inferior
- Read et al., k=3: -0.068 [-0.102, -0.047], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=5: -0.056 [-0.079, -0.025], p_Holm=0.00781, 1V/9D → inferior
- Sintético, k=1: -0.006 [-0.013, -0.002], p_Holm=0.00558, 5V/15D → inferior
- Sintético, k=2: -0.010 [-0.012, -0.007], p_Holm=0.000126, 2V/18D → inferior
- Sintético, k=3: -0.008 [-0.011, -0.006], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=5: -0.005 [-0.006, -0.003], p_Holm=7.63e-06, 0V/20D → equivalente
- Yeast, k=1: +0.001 [-0.001, +0.002], p_Holm=0.571, 12V/8D → equivalente
- Yeast, k=2: +0.005 [+0.004, +0.009], p_Holm=7.63e-06, 20V/0D → equivalente
- Yeast, k=3: +0.002 [-0.001, +0.004], p_Holm=0.0983, 13V/7D → equivalente
- Yeast, k=5: +0.001 [-0.000, +0.002], p_Holm=0.461, 12V/8D → equivalente

**aleatório ressorteado − aleatório**

- Read et al., k=1: -0.038 [-0.064, -0.016], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=2: -0.039 [-0.066, -0.012], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=3: -0.036 [-0.060, -0.022], p_Holm=0.00781, 0V/10D → inferior
- Read et al., k=5: -0.038 [-0.049, -0.012], p_Holm=0.00781, 0V/10D → inferior
- Sintético, k=1: -0.022 [-0.023, -0.021], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=2: -0.015 [-0.016, -0.011], p_Holm=7.63e-06, 0V/20D → inferior
- Sintético, k=3: -0.008 [-0.009, -0.004], p_Holm=7.63e-06, 1V/19D → equivalente
- Sintético, k=5: -0.001 [-0.003, +0.000], p_Holm=0.0328, 8V/12D → equivalente
- Yeast, k=1: +0.006 [+0.004, +0.008], p_Holm=0.000839, 18V/2D → equivalente
- Yeast, k=2: +0.007 [+0.003, +0.010], p_Holm=0.000967, 17V/3D → superior
- Yeast, k=3: +0.003 [+0.002, +0.008], p_Holm=0.0121, 16V/4D → equivalente
- Yeast, k=5: +0.004 [+0.002, +0.005], p_Holm=0.00731, 17V/3D → equivalente

Figura: `controles.png`.

## Custo (modo literal, execução sequencial, uma semente)

| dataset | condição | tempo (s) | × BR | fração do BRPW | chamadas à árvore | classificadores | Macro (grade) |
|---|---|---|---|---|---|---|---|
| Read et al. | BR | 40.2 | 1.0 | 0.007 | 2,748,024 | 108 | 0.486 |
| Read et al. | BRPW | 6085.5 | 151.4 | 1.000 | 489,730,719 | 1573 | 0.407 |
| Read et al. | aleatório k=3 | 1042.8 | 25.9 | 0.171 | 94,670,109 | 375 | 0.437 |
| Read et al. | top-k φ k=3 | 770.2 | 19.2 | 0.127 | 70,449,107 | 650 | 0.438 |
| Sintético | BR | 8.6 | 1.0 | 0.026 | 567,749 | 37 | 0.841 |
| Sintético | BRPW | 329.3 | 38.2 | 1.000 | 41,894,889 | 347 | 0.856 |
| Sintético | aleatório k=1 | 37.1 | 4.3 | 0.113 | 3,992,071 | 73 | 0.845 |
| Sintético | aleatório k=2 | 76.4 | 8.9 | 0.232 | 9,766,879 | 102 | 0.849 |
| Sintético | aleatório k=3 | 100.3 | 11.6 | 0.305 | 13,387,719 | 128 | 0.850 |
| Sintético | aleatório k=5 | 173.6 | 20.1 | 0.527 | 22,549,199 | 190 | 0.852 |
| Sintético | placebo k=1 | 37.5 | 4.4 | 0.114 | 3,957,512 | 70 | 0.849 |
| Sintético | placebo k=2 | 76.1 | 8.8 | 0.231 | 9,647,979 | 110 | 0.852 |
| Sintético | placebo k=3 | 125.0 | 14.5 | 0.380 | 16,594,329 | 155 | 0.855 |
| Sintético | placebo k=5 | 186.4 | 21.6 | 0.566 | 24,758,589 | 221 | 0.856 |
| Sintético | top-k φ k=1 | 26.4 | 3.1 | 0.080 | 2,429,743 | 83 | 0.828 |
| Sintético | top-k φ k=2 | 51.8 | 6.0 | 0.157 | 6,115,173 | 139 | 0.835 |
| Sintético | top-k φ k=3 | 76.3 | 8.8 | 0.232 | 9,480,756 | 175 | 0.839 |
| Sintético | top-k φ k=5 | 135.8 | 15.7 | 0.412 | 17,845,314 | 229 | 0.847 |
| Yeast | BR | 3.1 | 1.0 | 0.012 | 132,740 | 24 | 0.554 |
| Yeast | BRPW | 269.8 | 86.0 | 1.000 | 17,622,338 | 322 | 0.544 |
| Yeast | aleatório k=1 | 14.3 | 4.6 | 0.053 | 878,738 | 45 | 0.541 |
| Yeast | aleatório k=2 | 28.6 | 9.1 | 0.106 | 2,143,884 | 63 | 0.535 |
| Yeast | aleatório k=3 | 48.0 | 15.3 | 0.178 | 3,823,462 | 84 | 0.528 |
| Yeast | aleatório k=5 | 84.1 | 26.8 | 0.312 | 6,612,388 | 133 | 0.523 |
| Yeast | placebo k=1 | 14.4 | 4.6 | 0.053 | 935,906 | 47 | 0.544 |
| Yeast | placebo k=2 | 33.2 | 10.6 | 0.123 | 2,494,764 | 69 | 0.536 |
| Yeast | placebo k=3 | 55.8 | 17.8 | 0.207 | 4,387,508 | 99 | 0.532 |
| Yeast | placebo k=5 | 88.0 | 28.0 | 0.326 | 6,846,468 | 145 | 0.526 |
| Yeast | top-k φ k=1 | 13.8 | 4.4 | 0.051 | 1,004,006 | 46 | 0.541 |
| Yeast | top-k φ k=2 | 30.3 | 9.7 | 0.112 | 2,367,411 | 99 | 0.545 |
| Yeast | top-k φ k=3 | 39.7 | 12.7 | 0.147 | 3,155,860 | 126 | 0.533 |
| Yeast | top-k φ k=5 | 77.9 | 24.8 | 0.289 | 6,238,737 | 210 | 0.524 |

Figuras de custo × desempenho: `custo_desempenho_read.png`, `custo_desempenho_synthetic.png`, `custo_desempenho_yeast.png`

## Sintético: precisão e revocação da seleção

| método | k | fase | precisão | revocação |
|---|---|---|---|---|
| aleatório | 1 | antes | 0.090 | 0.113 |
| aleatório | 1 | depois | 0.100 | 0.125 |
| aleatório | 2 | antes | 0.090 | 0.225 |
| aleatório | 2 | depois | 0.083 | 0.206 |
| aleatório | 3 | antes | 0.082 | 0.306 |
| aleatório | 3 | depois | 0.078 | 0.294 |
| aleatório | 5 | antes | 0.085 | 0.531 |
| aleatório | 5 | depois | 0.086 | 0.537 |
| aleatório ressorteado | 1 | antes | 0.094 | 0.117 |
| aleatório ressorteado | 1 | depois | 0.090 | 0.113 |
| aleatório ressorteado | 2 | antes | 0.091 | 0.228 |
| aleatório ressorteado | 2 | depois | 0.091 | 0.228 |
| aleatório ressorteado | 3 | antes | 0.091 | 0.343 |
| aleatório ressorteado | 3 | depois | 0.090 | 0.337 |
| aleatório ressorteado | 5 | antes | 0.090 | 0.560 |
| aleatório ressorteado | 5 | depois | 0.090 | 0.562 |
| top-k φ | 1 | antes | 0.800 | 1.000 |
| top-k φ | 1 | depois | 0.756 | 0.945 |
| top-k φ | 2 | antes | 0.400 | 1.000 |
| top-k φ | 2 | depois | 0.392 | 0.981 |
| top-k φ | 3 | antes | 0.267 | 1.000 |
| top-k φ | 3 | depois | 0.263 | 0.987 |
| top-k φ | 5 | antes | 0.160 | 1.000 |
| top-k φ | 5 | depois | 0.159 | 0.994 |
| top-k φ estático | 1 | antes | 0.800 | 1.000 |
| top-k φ estático | 1 | depois | 0.010 | 0.013 |
| top-k φ estático | 2 | antes | 0.400 | 1.000 |
| top-k φ estático | 2 | depois | 0.055 | 0.138 |
| top-k φ estático | 3 | antes | 0.267 | 1.000 |
| top-k φ estático | 3 | depois | 0.070 | 0.263 |
| top-k φ estático | 5 | antes | 0.160 | 1.000 |
| top-k φ estático | 5 | depois | 0.073 | 0.456 |

Figura: `selecao_sintetico.png`.
