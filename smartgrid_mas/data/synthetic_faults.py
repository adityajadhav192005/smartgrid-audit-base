from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import numpy as np

class FaultType(str, Enum):
    VOLTAGE_SAG = "VOLTAGE_SAG"
    VOLTAGE_SURGE = "VOLTAGE_SURGE"
    OVERCURRENT = "OVERCURRENT"
    FREQ_DEV = "FREQ_DEV"
    NONE = "NONE"

@dataclass
class PhysIndexMap:
    voltage_idx: int = 0
    current_idx: int = 1
    freq_idx: int = 2

@dataclass
class FaultConfig:
    sag_pct: float = 0.15
    surge_pct: float = 0.10
    overcurrent_pct: float = 0.25
    freq_delta: float = 0.5


def apply_fault(x: np.ndarray, fault: FaultType, idx: PhysIndexMap = PhysIndexMap(), cfg: FaultConfig = FaultConfig()) -> np.ndarray:
    x = np.asarray(x, dtype=float).copy()
    if fault == FaultType.VOLTAGE_SAG:
        x[idx.voltage_idx] = x[idx.voltage_idx] * (1.0 - cfg.sag_pct)
    elif fault == FaultType.VOLTAGE_SURGE:
        x[idx.voltage_idx] = x[idx.voltage_idx] * (1.0 + cfg.surge_pct)
    elif fault == FaultType.OVERCURRENT:
        x[idx.current_idx] = x[idx.current_idx] * (1.0 + cfg.overcurrent_pct)
    elif fault == FaultType.FREQ_DEV:
        x[idx.freq_idx] = x[idx.freq_idx] + cfg.freq_delta
    return x
