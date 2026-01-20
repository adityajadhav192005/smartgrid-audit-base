#!/usr/bin/env python
"""Debug script to test PRF1 collection"""

from smartgrid_mas.simulation.eval_suite import prf1

# Test case 1: All zeros (no attacks detected)
y_true = [0] * 1000
y_pred = [0] * 1000
result = prf1(y_true, y_pred)
print(f"All zeros: {result}")

# Test case 2: Some attacks and detections
y_true = [1]*50 + [0]*950
y_pred = [1]*50 + [0]*950
result = prf1(y_true, y_pred)
print(f"Perfect detection: {result}")

# Test case 3: Some detections but no ground truth
y_true = [0] * 1000
y_pred = [1] * 100 + [0] * 900
result = prf1(y_true, y_pred)
print(f"False positives only: {result}")

# Test case 4: Ground truth but no detection
y_true = [1] * 100 + [0] * 900
y_pred = [0] * 1000
result = prf1(y_true, y_pred)
print(f"Missed attacks: {result}")

# Test case 5: Empty
result = prf1([], [])
print(f"Empty: {result}")
