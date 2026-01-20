#!/usr/bin/env python
"""Debug LSTM training."""
import sys
sys.path.insert(0, '/d:/Mtech Main project/smartgrid-audit-base')

import numpy as np
from smartgrid_mas.run_all import generate_synthetic_training_data
from smartgrid_mas.anomaly_detection.train_lstm import train_lstm
from pathlib import Path

print("Generating training data...")
data, labels = generate_synthetic_training_data(n_samples=2000, n_features=9, anomaly_ratio=0.2, seed=42)
print(f"Data shape: {data.shape}, Labels shape: {labels.shape}")

print("\nTraining LSTM...")
try:
    result = train_lstm(
        data=data,
        labels=labels,
        window=10,
        model_path="test_lstm.pt",
        hidden_size=32,
        num_layers=2,
        dropout=0.2,
        batch_size=32,
        epochs=20,
        lr=1e-3,
        seed=42,
        verbose=True,
    )
    print(f"\nTraining successful!")
    print(f"  Train loss: {result.train_loss:.4f}")
    print(f"  Val loss: {result.val_loss:.4f}")
    print(f"  Model saved: {result.model_path}")
    
    # Check file size
    size_kb = Path("test_lstm.pt").stat().st_size / 1024
    print(f"  Model size: {size_kb:.1f} KB")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
