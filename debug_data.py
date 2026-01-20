#!/usr/bin/env python
"""Debug LSTM training issue."""
import numpy as np
import sys
sys.path.insert(0, '/d:/Mtech Main project/smartgrid-audit-base')

from smartgrid_mas.run_all import generate_synthetic_training_data

print("Testing synthetic data generation...")
data, labels = generate_synthetic_training_data(n_samples=100, n_features=9, anomaly_ratio=0.2, seed=42)

print(f"Data shape: {data.shape}")
print(f"Labels shape: {labels.shape}")
print(f"Expected: (100, 9) and (100,)")
print(f"Data dtype: {data.dtype}")
print(f"Labels dtype: {labels.dtype}")

if data.shape != (100, 9):
    print(f"ERROR: Wrong data shape! Got {data.shape}, expected (100, 9)")
    sys.exit(1)

if labels.shape != (100,):
    print(f"ERROR: Wrong labels shape! Got {labels.shape}, expected (100,)")
    sys.exit(1)

print("\n✓ Data generation correct!")
print(f"Sample row 0: {data[0]}")
print(f"Sample label 0: {labels[0]}")
