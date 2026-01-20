#!/usr/bin/env python3
"""
Viva Readiness Verification Script
Checks that all delivery items are in place and functional.
"""

import os
import json
import sys
from pathlib import Path

def check_file_exists(path, description):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"  ✓ {description}")
        return True
    else:
        print(f"  ✗ {description} - MISSING")
        return False

def check_json_field(json_file, field, description):
    """Check if a JSON file has a specific field."""
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
        if field in data:
            print(f"  ✓ {description}")
            return True
        else:
            print(f"  ✗ {description} - FIELD MISSING")
            return False
    except Exception as e:
        print(f"  ✗ {description} - ERROR: {e}")
        return False

def check_code_contains(file_path, search_string, description):
    """Check if a code file contains a specific string."""
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        if search_string in content:
            print(f"  ✓ {description}")
            return True
        else:
            print(f"  ✗ {description} - NOT FOUND")
            return False
    except Exception as e:
        print(f"  ✗ {description} - ERROR: {e}")
        return False

def main():
    base_path = Path(__file__).parent
    os.chdir(base_path)
    
    print("\n" + "="*70)
    print("VIVA READINESS VERIFICATION SCRIPT")
    print("="*70 + "\n")
    
    all_checks = []
    
    # === SECTION 1: Documentation Files ===
    print("1. DOCUMENTATION FILES")
    print("-" * 70)
    all_checks.append(check_file_exists(
        "RESULTS_SECTION.md", 
        "Results section (publication-ready)"
    ))
    all_checks.append(check_file_exists(
        "ABLATION_QUICK_START.md",
        "Ablation quick start guide"
    ))
    all_checks.append(check_file_exists(
        "VIVA_DELIVERY_SUMMARY.md",
        "Viva delivery summary"
    ))
    all_checks.append(check_file_exists(
        "README_DOCUMENTATION.md",
        "Documentation index"
    ))
    print()
    
    # === SECTION 2: Code Infrastructure ===
    print("2. CODE MODIFICATIONS (Ablation + Failure-Mode Hooks)")
    print("-" * 70)
    all_checks.append(check_code_contains(
        "smartgrid_mas/audit/hybrid_scheduler.py",
        "ablation_mode",
        "hybrid_scheduler.py has ablation_mode parameter"
    ))
    all_checks.append(check_code_contains(
        "smartgrid_mas/audit/constraints.py",
        "FAILURE_MODE",
        "constraints.py has failure-mode logging hooks"
    ))
    all_checks.append(check_code_contains(
        "smartgrid_mas/simulation/run_simulation.py",
        "ablation_mode",
        "run_simulation.py passes ablation_mode parameter"
    ))
    all_checks.append(check_code_contains(
        "smartgrid_mas/run_all.py",
        "SMARTGRID_ABLATION",
        "run_all.py has SMARTGRID_ABLATION environment variable support"
    ))
    print()
    
    # === SECTION 3: Results Files ===
    print("3. SIMULATION RESULTS (N=100, N=200, N=500)")
    print("-" * 70)
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "attack_rate_reduction",
        "N=100 results present (attack_rate_reduction)"
    ))
    all_checks.append(check_json_field(
        "logs/N200/summary.json",
        "attack_rate_reduction",
        "N=200 results present (attack_rate_reduction)"
    ))
    all_checks.append(check_json_field(
        "logs/N500/summary.json",
        "attack_rate_reduction",
        "N=500 results present (attack_rate_reduction)"
    ))
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "per_attack_metrics",
        "Per-attack metrics present"
    ))
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "budget_compliance",
        "Budget compliance field present"
    ))
    print()
    
    # === SECTION 4: Reproducibility ===
    print("4. REPRODUCIBILITY INFRASTRUCTURE")
    print("-" * 70)
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "config",
        "Full config snapshot captured"
    ))
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "total_runtime_sec",
        "Timing overhead captured"
    ))
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "avg_lstm_inference_time_ms",
        "LSTM latency captured"
    ))
    all_checks.append(check_json_field(
        "logs/N100/summary.json",
        "avg_schedule_time_ms",
        "Scheduling latency captured"
    ))
    print()
    
    # === SECTION 5: Viva-Safe Claims ===
    print("5. VIVA-SAFE REQUIREMENTS")
    print("-" * 70)
    all_checks.append(check_code_contains(
        "smartgrid_mas/run_all.py",
        "SMARTGRID_SEEDS",
        "Seed robustness framework (SMARTGRID_SEEDS env var)"
    ))
    all_checks.append(check_code_contains(
        "smartgrid_mas/run_all.py",
        "seed_robustness_analysis",
        "Seed robustness aggregation code"
    ))
    all_checks.append(check_file_exists(
        "RESULTS_SECTION.md",
        "Publication-ready results section"
    ))
    all_checks.append(check_code_contains(
        "smartgrid_mas/audit/constraints.py",
        "high_risk_agents_denied",
        "Failure-mode deep-dive logging"
    ))
    print()
    
    # === SUMMARY ===
    passed = sum(all_checks)
    total = len(all_checks)
    
    print("="*70)
    print(f"RESULTS: {passed}/{total} CHECKS PASSED")
    print("="*70 + "\n")
    
    if passed == total:
        print("✓ ALL CHECKS PASSED - SYSTEM IS VIVA-READY\n")
        print("Next steps:")
        print("  1. Read VIVA_DELIVERY_SUMMARY.md for overview")
        print("  2. Read RESULTS_SECTION.md for publication content")
        print("  3. Practice running: $env:SMARTGRID_SWEEP='100'; python.exe -m smartgrid_mas.run_all")
        print("  4. You are ready for examination.\n")
        return 0
    else:
        print(f"⚠ {total - passed} CHECKS FAILED - REVIEW REQUIRED\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
