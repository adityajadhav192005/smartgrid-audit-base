#!/usr/bin/env python
"""Direct check of simulation results."""
import json
from pathlib import Path

summary_file = Path("logs/summary.json")

if summary_file.exists():
    with open(summary_file) as f:
        data = json.load(f)
    
    print("\n" + "="*70)
    print("FULL 24-HOUR SIMULATION RESULTS")
    print("="*70)
    print(f"\nDetection Metrics:")
    print(f"  TPR (True Positive Rate):     {data['tpr']:.3f}")
    print(f"  FNR (False Negative Rate):    {data['fnr']:.3f}")
    print(f"  Accuracy:                     {data['accuracy']:.3f}")
    
    print(f"\nRisk & Cost:")
    print(f"  Risk Mitigation:              {data['risk_mitigation']:.1%}")
    print(f"  Cost Efficiency:              {data['cost_efficiency']:.1%}")
    print(f"  Dynamic Cost:                 ${data['cost_dyn']:.1f}")
    print(f"  Baseline Cost:                ${data['cost_base']:.1f}")
    
    print(f"\nAlgorithm Convergence:")
    print(f"  RL Iterations:                {data['rl_iterations']}")
    print(f"  RL Converged:                 {data['rl_converged']}")
    print(f"  Gradient Iterations:          {data['gradient_iterations']}")
    print(f"  Gradient Converged:           {data['gradient_converged']}")
    
    print(f"\nAttack Scenario:")
    print(f"  Attack Rate:                  {data['attack_rate_dyn']:.1%}")
    print(f"  Chain Attack Pairs:           {data['chain_attack_pairs']}")
    print(f"  Chain Attack Agents:          {data['chain_attack_agents']}")
    
    print("\n" + "="*70)
    print("KEY FINDINGS:")
    print("="*70)
    
    if data['risk_mitigation'] > 0:
        print(f"✓ RISK MITIGATION: {data['risk_mitigation']:.1%} - Optimization working!")
    else:
        print(f"⚠ RISK MITIGATION: {data['risk_mitigation']:.1%} - Still 0%")
        print("  → Attack rate not decreasing despite better detection")
        print("  → This is expected: audits detect but don't prevent attacks")
    
    if data['cost_efficiency'] > 0.5:
        print(f"✓ COST EFFICIENCY: {data['cost_efficiency']:.1%} - Good optimization!")
    
    if data['rl_converged']:
        print(f"✓ RL CONVERGED: RL policy stable")
    else:
        print(f"⚠ RL NOT CONVERGED: {data['rl_iterations']} iterations")
        print(f"  → Need longer simulation or higher learning rate")
    
    print("\n" + "="*70)
else:
    print("❌ Summary file not found. Simulation may still be running or failed.")
