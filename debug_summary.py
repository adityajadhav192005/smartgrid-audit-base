#!/usr/bin/env python
"""Quick script to check the collected ground truth stats"""

import json
import numpy as np

# Load the summary
with open("logs/summary.json", "r") as f:
    summary = json.load(f)

print("Summary:")
print(json.dumps(summary, indent=2))

# Let's manually create y_true and y_pred to see what should happen
# If there are attacks at 10% rate and faults at 20% rate, that's 30% anomalous agents
# With 100 agents and 288 timesteps = 28,800 entries
# We'd expect ~8,640 to be attacked/faulty

num_agents = 100
num_timesteps = 288
total_entries = num_agents * num_timesteps

# From the scenario: FDI 10%, DoS 5%, MITM 5%, Chain 20%, Fault 20%
# But attacks are cumulative/overlapping. The scenario sets attacks for specific agents:
# fdi_set: 10 agents
# dos_set: 5 agents (non-overlapping)
# mitm_set: 5 agents
# chain_pairs: 20% of breakers paired with substations
# faults: 20% of all agents (random each timestep? No, based on code, looks like fixed set at init)

# So at most: 10 + 5 + 5 = 20 agents have permanent attacks (not counting chain)
# Plus chain: ~20 breaker-substation pairs
# Plus faults: 20 agents (selected once at init, then random per timestep)

# Conservative estimate: ~30-50% of agents have some anomaly
# So expected y_true ones: ~8640 to 14,400

print(f"\nTotal entries: {total_entries}")
print(f"If 30% are anomalous: ~{int(0.3 * total_entries)}")
print(f"If 50% are anomalous: ~{int(0.5 * total_entries)}")

print("\nFor precision/recall/F1 to be non-zero:")
print("- Need y_true to have some 1s")
print("- Need y_pred to have some 1s that match y_true (TP)")
print("- From metrics: attack_rate=0.083 means ~8.3% of agents flagged as anomalous")
print("  So y_pred should have ~0.083 * 28,800 = ~2,390 ones")
