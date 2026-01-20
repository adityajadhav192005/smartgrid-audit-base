from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Optional
import pandas as pd
import numpy as np

@dataclass
class CSVAdapterConfig:
    phys_cols: List[str]
    cyber_cols: List[str]
    label_col: Optional[str] = None  # if None, create labels later from attack injection

class CSVAdapter:
    def __init__(self, cfg: CSVAdapterConfig):
        self.cfg = cfg

    def load(self, path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        df = pd.read_csv(path)
        X = df[self.cfg.phys_cols].to_numpy(dtype=np.float32)
        Y = df[self.cfg.cyber_cols].to_numpy(dtype=np.float32)
        if self.cfg.label_col and self.cfg.label_col in df.columns:
            labels = df[self.cfg.label_col].to_numpy(dtype=np.float32)
        else:
            labels = np.zeros((len(df),), dtype=np.float32)
        return X, Y, labels
