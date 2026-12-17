"""DDM-OCI: detector de drift para aprendizado online com classes desbalanceadas.

Referência: S. Wang, L. L. Minku, D. Ghezzi, D. Caltabiano, P. Tino, X. Yao,
"Concept drift detection for online class imbalance learning", IJCNN 2013.

A classe DDM_OCI usada pelos autores do MARLENE não está no repositório
oficial. Este módulo tem duas versões:

* `DDMOCI` (padrão): porte linha a linha da implementação Java do MOA
  mantida no grupo do L. Minku (repositório michaelchiucw/CDCMS.CIL,
  classes DDM_OCI -> DDM_GMean -> DDM), que tem exatamente a interface
  `input(prediction ? 0.0 : 1.0, inst)` chamada pelo BLearner.java do MARLENE.
* `DDMOCIReconstructed`: a reconstrução feita a partir do artigo, usada nos
  primeiros experimentos (mantida para reproduzir a primeira validação; ver reports/implementacao.md, D3).
"""

from __future__ import annotations

import math

IN_CONTROL = 0
WARNING = 1
DRIFT = 2


class DDMOCIReconstructed:
    """Reconstrução a partir do artigo (versão usada até 22/11/2026)."""

    def __init__(
        self,
        class_decay: float = 0.99,
        recall_decay: float = 0.99,
        warning_level: float = 2.0,
        drift_level: float = 3.0,
        min_instances: int = 30,
    ):
        self.class_decay = class_decay
        self.recall_decay = recall_decay
        self.warning_level = warning_level
        self.drift_level = drift_level
        self.min_instances = min_instances
        self.reset()

    def reset(self) -> None:
        self.w = [0.0, 0.0]
        self.seen = [False, False]
        self.recall = [1.0, 1.0]
        self.n = [0, 0]
        self.p_max = -math.inf
        self.s_max = 0.0
        self.p_minus_s_max = -math.inf

    def _minority(self) -> int | None:
        if not (self.seen[0] and self.seen[1]):
            return None
        return 0 if self.w[0] < self.w[1] else 1

    def update(self, correct: bool, y: int) -> int:
        """Recebe o resultado de uma predição e retorna IN_CONTROL, WARNING ou DRIFT."""
        y = int(y)
        self.seen[y] = True
        for k in (0, 1):
            self.w[k] = self.class_decay * self.w[k] + (1 - self.class_decay) * (1.0 if y == k else 0.0)
        # revocação por classe com decaimento (mantida para as duas classes,
        # pois a classe minoritária pode mudar ao longo do stream)
        self.recall[y] = self.recall_decay * self.recall[y] + (1 - self.recall_decay) * (1.0 if correct else 0.0)
        self.n[y] += 1

        minority = self._minority()
        if minority is None or y != minority:
            return IN_CONTROL
        n_min = self.n[minority]
        if n_min < self.min_instances:
            return IN_CONTROL
        p = self.recall[minority]
        s = math.sqrt(max(p * (1 - p), 0.0) / n_min)
        # com revocação exatamente 0 ou 1, s = 0 e o teste fica degenerado
        # (qualquer erro dispararia drift); só registramos o máximo com s > 0
        if s > 0 and p - s > self.p_minus_s_max:
            self.p_minus_s_max = p - s
            self.p_max = p
            self.s_max = s
        if self.s_max == 0:
            return IN_CONTROL
        if p - s <= self.p_max - self.drift_level * self.s_max:
            self.reset()
            return DRIFT
        if p - s <= self.p_max - self.warning_level * self.s_max:
            return WARNING
        return IN_CONTROL


class DDMOCI:
    """Porte fiel do DDM_OCI do MOA (DDM_OCI -> DDM_GMean -> DDM).

    Parâmetros padrão do Java: theta (tamanho de classe) = 0,99; fadingFactor
    (revocação) = 0,999; minNumInstances = 30; warningLevel = 2;
    outcontrolLevel = 3.
    """

    def __init__(self, theta: float = 0.99, fading: float = 0.999, min_instances: int = 30,
                 warning_level: float = 2.0, outcontrol_level: float = 3.0):
        self.theta = theta
        self.fading = fading
        self.min_instances = min_instances
        self.warning_level = warning_level
        self.outcontrol_level = outcontrol_level
        self.is_initialized = False
        self.is_change_detected = False
        self.reset()

    def reset(self) -> None:
        # DDM_OCI.resetLearning + DDM_GMean.resetLearning
        self.class_size_est = None
        self.class_size_b = None
        self.recall_est = None
        self.recall_b = None
        self.n = 0
        self.ps_max = 5e-324  # Double.MIN_VALUE
        self.p_max = 5e-324
        self.s_max = 5e-324
        self.is_change_detected = False
        self.is_warning = False

    def _class_size(self, k: int) -> float:
        b = self.class_size_b[k]
        return self.class_size_est[k] / b if b > 0.0 else 0.0

    def _minority(self) -> int:
        idx = 0
        for i in range(1, 2):
            if self._class_size(i) <= self._class_size(idx):  # empate -> índice maior (como no Java)
                idx = i
        return idx

    def update(self, correct: bool, y: int) -> int:
        """Equivale a input(prediction, inst) com prediction = 0 se acertou, 1 se errou."""
        if self.is_change_detected or not self.is_initialized:
            self.reset()
            self.is_initialized = True
        y = int(y)
        if self.recall_est is None:
            self.recall_est = [0.0, 0.0]
            self.recall_b = [0.0, 0.0]
        # updateClassSize
        if self.class_size_est is None:
            self.class_size_est = [0.5, 0.5]
            self.class_size_b = [0.5, 0.5]
        for i in range(2):
            self.class_size_est[i] = self.theta * self.class_size_est[i] + (1.0 if y == i else 0.0)
            self.class_size_b[i] = self.theta * self.class_size_b[i] + 1.0
        # updatePrequentialGMean (só a classe verdadeira)
        self.recall_est[y] = self.fading * self.recall_est[y] + (1.0 if correct else 0.0)
        self.recall_b[y] = self.fading * self.recall_b[y] + 1.0

        m = self._minority()
        b = self.recall_b[m]
        p = self.recall_est[m] / b if b > 0.0 else 0.0
        num = p * (1 - p)
        if b > 0.0:
            s = math.sqrt(num / b)
        else:
            s = math.nan if num == 0 else math.inf  # 0/0 = NaN no Java
        self.n += 1
        self.is_change_detected = False
        self.is_warning = False
        if self.n <= self.min_instances:
            return IN_CONTROL
        if p + s >= self.ps_max:  # comparações com NaN são falsas, como no Java
            self.p_max = p
            self.s_max = s
            self.ps_max = p + s
        if p - s <= self.p_max - self.outcontrol_level * self.s_max:
            self.is_change_detected = True
            return DRIFT
        if p - s <= self.p_max - self.warning_level * self.s_max:
            self.is_warning = True
            return WARNING
        return IN_CONTROL
