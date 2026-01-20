#!/usr/bin/env python3
import json
import pandas as pd

# Load summary
with open('logs/N100/summary.json') as f:
    summary = json.load(f)

print("="*60)
print("CURRENT PER-ATTACK METRICS")
print("="*60)
for attack_type, metrics in summary['per_attack_metrics'].items():
    tpr = metrics.get('tpr', 0.0)
    print(f"{attack_type:6} TPR: {tpr*100:6.2f}%  (Target: 60-97%)")

print("\nGlobal Metrics:")
print(f"  Recall (Overall TPR): {summary.get('recall', 0)*100:.2f}%")
print(f"  Cost Efficiency: {summary.get('cost_efficiency', 0)*100:.2f}%")
print(f"  Accuracy: {summary.get('accuracy', 0)*100:.2f}%")
