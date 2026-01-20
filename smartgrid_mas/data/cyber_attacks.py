from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Tuple
import numpy as np

class AttackType(str, Enum):
    FDI = "FDI"
    DOS = "DOS"
    MITM = "MITM"
    NONE = "NONE"

@dataclass
class AttackConfig:
    seed: int = 42
    # FDI
    fdi_bias: float = 0.5          # additive bias
    fdi_drift: float = 0.01        # drift per step
    # DoS
    dos_latency_increase: float = 1.0
    dos_integrity_drop: float = 0.3
    # MITM
    mitm_noise_std: float = 0.2
    mitm_delay_steps: int = 0  # placeholder for future buffering

class AttackInjector:
    def __init__(self, cfg: AttackConfig = AttackConfig()):
        self.cfg = cfg
        self.rng = np.random.default_rng(cfg.seed)

    def apply_fdi(self, x: np.ndarray, t: int) -> np.ndarray:
        x = np.asarray(x, dtype=float)
        # bias + drift over time
        return x + self.cfg.fdi_bias + (self.cfg.fdi_drift * t)

    def apply_dos(self, y: np.ndarray) -> np.ndarray:
        """
        Apply DoS attack to cyber metrics.
        
        Enhanced Y matrix format: [latency, packet_loss, integrity, comm_frequency]
        DoS increases latency, increases packet loss, decreases integrity and frequency.
        
        Args:
            y: Cyber metrics vector (size 2 or 4)
        
        Returns:
            Modified cyber metrics with DoS effects
        """
        y = np.asarray(y, dtype=float).copy()
        if y.size >= 1:
            # Increase latency
            y[0] = y[0] + self.cfg.dos_latency_increase
        if y.size >= 2:
            # Increase packet loss
            y[1] = min(1.0, y[1] + 0.1)
        if y.size >= 3:
            # Decrease integrity
            y[2] = max(0.0, y[2] - self.cfg.dos_integrity_drop)
        if y.size >= 4:
            # Decrease communication frequency
            y[3] = max(0.0, y[3] * 0.5)
        return y

    def apply_mitm(self, x: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        # add perturbation noise to both channels
        x_t = x + self.rng.normal(0, self.cfg.mitm_noise_std, size=x.shape)
        y_t = y + self.rng.normal(0, self.cfg.mitm_noise_std, size=y.shape)
        return x_t, y_t
