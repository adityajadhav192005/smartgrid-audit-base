#!/usr/bin/env python
"""Quick test runner with reduced parameters for validation."""
import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

# Override config path before importing main
os.environ['SMARTGRID_CONFIG'] = 'smartgrid_mas/config/test_config.yaml'

if __name__ == "__main__":
    print("\n" + "="*70)
    print("QUICK TEST RUN - LSTM & Optimization Verification")
    print("="*70)
    print("\nUsing test configuration:")
    print("  • 20 agents (vs 100)")
    print("  • 4-hour cycle (vs 24-hour)")
    print("  • Expected runtime: 2-3 minutes")
    print("\nObjective: Verify LSTM trains with 9 features and RL optimizations work")
    print("="*70 + "\n")
    
    # Import and run main
    from smartgrid_mas.run_all import main
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠ Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
