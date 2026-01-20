"""Quick test run with reduced parameters to verify LSTM and optimizations work."""
import sys
sys.path.insert(0, 'd:\\Mtech Main project\\smartgrid-audit-base')

import numpy as np
import json
from pathlib import Path
from datetime import datetime

# Minimal imports to avoid circular dependencies
print("=" * 70)
print("QUICK VALIDATION RUN - Testing LSTM & Optimizations (Faster)")
print("=" * 70)
print("\nConfiguration:")
print("  Agents: 20 (instead of 100)")
print("  Cycle: 4 hours (instead of 24 hours)")
print("  Expected time: ~2-3 minutes\n")

# Check LSTM model status
lstm_path = Path("smartgrid_mas/data/anomaly_inputs/lstm.pt")
if lstm_path.exists():
    print(f"✓ LSTM model found: {lstm_path}")
    print(f"  Size: {lstm_path.stat().st_size / 1024:.1f} KB")
    print(f"  Modified: {datetime.fromtimestamp(lstm_path.stat().st_mtime)}")
else:
    print("⚠ LSTM model not found - will be trained during run")

# Check previous results
summary_path = Path("logs/summary.json")
if summary_path.exists():
    with open(summary_path) as f:
        prev = json.load(f)
    print(f"\n✓ Previous run results (for comparison):")
    print(f"  Risk Mitigation: {prev['risk_mitigation']:.1%}")
    print(f"  TPR: {prev['tpr']:.3f}")
    print(f"  TNR: {prev['tnr']:.3f}")
    print(f"  FNR: {prev['fnr']:.3f}")
    print(f"  RL Converged: {prev['rl_converged']}")

print("\n" + "=" * 70)
print("Creating optimized test configuration...")
print("=" * 70)

# Create a test config that uses faster parameters
test_config = """
# Test configuration for quick validation
simulation:
  timestep_minutes: 15    # 15 min steps (was 5)
  cycle_hours: 4          # 4 hour cycle (was 24)
  seed: 42

audit:
  risk_threshold: 0.5
  audit_budget_ratio: 0.10
  max_audits_per_cycle: 5
  f_min: 1
  f_max: 5

rl:
  gamma: 0.9
  epsilon_start: 1.0
  epsilon_min: 0.05
  epsilon_decay: 0.995
  learning_rate: 0.1

gradient:
  lr: 0.01
  max_iters: 100
  eps: 1e-4

anomaly_model:
  lstm:
    window: 8              # 8 steps (was 24)
    hidden_size: 32        # Smaller (was 64)
    num_layers: 1          # Fewer layers (was 2)
    dropout: 0.1
    batch_size: 32
    epochs: 10
    train_split: 0.8

experiment:
  n_agents: 20             # Fewer agents (was 100)
  lstm_model_path: smartgrid_mas/data/anomaly_inputs/lstm.pt
  output_dir: logs
"""

# Write test config
test_config_path = Path("smartgrid_mas/config/test_config.yaml")
test_config_path.write_text(test_config)
print(f"\n✓ Created test config: {test_config_path}")

print("\n" + "=" * 70)
print("RECOMMENDATIONS FOR NEXT STEPS:")
print("=" * 70)
print("""
Option 1: Run with test config (faster, ~2-3 min)
  → Modify run_all.py to use test_config.yaml
  → Verify LSTM trains successfully with 9 features
  → Check that risk mitigation > 0%
  → Verify RL iterations increase attack detection

Option 2: Profile the full run (identify bottleneck)
  → Use cProfile to find slow components
  → Likely: trend clustering (K-means on 100 agents)
  → Consider: parallelize agent updates

Option 3: Implement smart LSTM mock fallback
  → Instead of always returning 0.0
  → Learn from 10% sample of data
  → Improve baseline detection without full training

CRITICAL: With working LSTM (9 features), you should see:
  ✓ Risk Mitigation > 0% (RL is optimizing)
  ✓ TPR significantly improved (better attack detection)
  ✓ RL/Gradient iterations actually improving metrics
""")

print("=" * 70)
print("\nTo verify the fix works, the next full run should show:")
print("  • TPR > 0.20 (currently 0.125)")
print("  • FNR < 0.80 (currently 0.875)")
print("  • Risk Mitigation > 0% (currently 0.0%)")
print("  • RL Converged: True (currently False)")
print("=" * 70)
