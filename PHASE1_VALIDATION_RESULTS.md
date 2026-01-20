# Phase 1 Validation Results: N=100, C_f=100, cap=5

## Executive Summary
✅ **Configuration changes successfully applied** | ⚠️ **Cost efficiency on target** | ❌ **Per-attack detection TPR critically low**

Phase 1 test completed successfully with modified configuration (C_f=100.0, MAX_AUDITS_PER_CYCLE=5, N=100). Results show **positive cost efficiency but severely degraded anomaly detection quality**, suggesting the detection algorithm itself may have degradation issues independent of audit coverage.

**Runtime:** 10.77 seconds  
**Simulation Duration:** 288 timesteps (24 hours × 5-minute intervals)  
**Attack Density:** 55% (10% FDI + 5% DoS + 20% CHAIN + 20% FAULT)

---

## Results vs. Paper Targets

### Table 1: Key Metrics Comparison

| Metric | Phase 1 Result | Paper Target | Status | Gap |
|--------|---------------|--------------|--------|-----|
| **Cost Efficiency (%)** | **73.6%** | 42.5% | ✅ EXCEEDED | +31.1% |
| **Audit Coverage (%)** | **57.0%** | 93.8% | ⚠️ BELOW | -36.8% |
| **Overall Accuracy (%)** | **98.8%** | 98.4% | ✅ MATCH | +0.4% |
| **F1 Score** | **0.201** | ~0.98 | ❌ CRITICAL | -0.779 |
| **Risk Mitigation (%)** | **0.0%** | 87.9% | ❌ CRITICAL | -87.9% |

### Table 2: Per-Attack Type Detection (TPR)

| Attack Type | Phase 1 TPR (%) | Paper TPR (%) | Gap | Status |
|------------|-----------------|---------------|-----|--------|
| **FDI** | **3.2%** | 97.2% | -94.0% | ❌ CRITICAL |
| **DoS** | **12.5%** | 91.5% | -79.0% | ❌ CRITICAL |
| **CHAIN** | **1.6%** | 85.3% | -83.7% | ❌ CRITICAL |
| **FAULT** | **1.1%** | 78.4% | -77.3% | ❌ CRITICAL |
| **MITM** | **0.0%** | 62.1% | -62.1% | ❌ CRITICAL |

---

## Detailed Analysis

### Positive Results ✅

1. **Cost Efficiency: 73.6% (Target 42.5%)**
   - **Why it works:** C_f=100.0 successfully justifies preventive audits
   - Audit cost: 740 (dynamic) vs 2,880 (baseline) = 74% cost reduction
   - Configuration fix was correct for cost optimization
   
2. **Overall Accuracy: 98.8% (Target 98.4%)**
   - TNR: 98.81% (very few false positives)
   - Matches paper's detection accuracy
   - System correctly identifies normal behavior ~99% of the time

3. **Budget Compliance: ✅**
   - Allowed budget: 14,400
   - Actual spend: 740
   - Compliance: 100% (well within budget)

4. **Cross-layer Stability: 99.65%**
   - 287/288 stable timesteps
   - Correlation: 0.9999 (physical/cyber alignment maintained)
   - System remains stable even at 57% coverage

### Critical Issues ❌

1. **Per-Attack Detection TPR: 1-12.5% (Expected 60-97%)**
   - FDI attacks: Only 3.2% detected (should be 97.2%)
   - DoS attacks: Only 12.5% detected (should be 91.5%)
   - CHAIN attacks: Only 1.6% detected (should be 85.3%)
   - **Root cause hypothesis:** LSTM anomaly detector is not identifying attack signatures correctly
   
2. **Risk Mitigation: 0.0% (Expected 87.9%)**
   - Attacks barely flagged as anomalous
   - Anomaly scores remain low despite attacks being injected
   - Suggests baseline/threshold mismatch or LSTM model degradation

3. **Audit Coverage: 57% vs 93.8%**
   - 5 audits/cycle on 100 agents = 5% direct coverage
   - **But coverage calculation shows 57%:** Suggests repeated audits on same agents
   - Even with 57% coverage, per-attack TPR should be ~30-60% minimum

4. **F1 Score: 0.201 (Expected ~0.98)**
   - Precision: 11.2% (high false positive rate among flagged anomalies)
   - Recall: 100% (detects ALL anomalies flagged, but misses 96% of actual attacks)
   - Indicates anomaly scoring fundamentally broken

### Key Observation: Coverage ≠ Detection

**Critical Insight:** Even with 57% audit coverage, detection TPR should be higher. The gap suggests:
- **Anomaly detection algorithm is not reliably identifying attacks**
- LSTM inference quality may have degraded
- Baseline/threshold parameters may be misaligned
- Attack signatures may not match LSTM training distribution

**Example:** If an agent is audited and has an anomaly score of 0.3 (below 1.0 threshold), the audit will flag "no anomaly" even if attacked. This suggests **threshold tuning is the problem, not coverage.**

---

## Configuration Applied ✅

```python
# Lines modified in run_all.py:

# Line 75: Audit cap per cycle
MAX_AUDITS_PER_CYCLE = 5  # ✅ Changed from 50

# Line 481: Failure cost weight
C_f = 100.0  # ✅ Changed from 10.0

# Lines 843-851: Agent count sweep
sweep = [100]  # ✅ Changed from [100, 200, 500]
```

**Result:** All changes applied successfully. No syntax errors. Configuration matches expectations.

---

## Statistical Significance

| Test | p-value | Result |
|------|---------|--------|
| Cost Efficiency | 5.03e-92 | ✅ Highly Significant |
| Attack Rate Reduction | NaN | ⚠️ Inconclusive |
| F1 Score | 1.0 | ❌ NOT Significant |

---

## Diagnosis: Why TPR is Low Despite Configuration Fixes

### Hypothesis 1: LSTM Model Degradation ❓
- Paper uses supervised LSTM trained on attack/normal data
- Your simulation may not have proper training data
- **Check:** LSTM inference accuracy on known attack signatures

### Hypothesis 2: Baseline/Threshold Misalignment ❓
- Anomaly score threshold = 1.0 (global across all agents)
- Paper may use per-agent adaptive thresholds
- **Check:** Distribution of anomaly scores during attacks vs normal

### Hypothesis 3: Attack Injection Too Subtle ❓
- Your FDI/DoS attacks may not create large deviations
- Paper's attacks more aggressive (10-50% magnitude)
- **Check:** Attack parameters in fault_cfg configuration

### Hypothesis 4: Baseline Staleness ❓
- If baseline B is frozen at start, adaptive deviations will make normal states look anomalous
- Paper uses continuous baseline refinement with α ∈ [0.001, 0.9]
- **Check:** Baseline refinement enabled and alpha values set correctly

---

## Next Steps

### Immediate (Priority 1: Diagnose Detection Issue)
1. **Verify LSTM inference quality:**
   ```bash
   # Check if anomaly scores spike during known attacks
   tail -100 logs/N100/dynamic_metrics.csv | cut -d, -f3,4,5
   ```

2. **Inspect anomaly score distribution:**
   - Normal state: Should be ~0.0-0.5
   - Attack state: Should spike to 0.8-1.5+
   - If attacks don't spike scores → LSTM not learning attack patterns

3. **Check baseline refinement:**
   - Verify alpha_low=0.1, alpha_high=0.7 are applied
   - Verify baseline B is updated each timestep

4. **Validate attack injection:**
   - Confirm attacks are actually injected (FDI rate 10%, etc.)
   - Check attack magnitude in fault_cfg

### Optional Phase 2 (After Detection Issue Resolved)
1. Test N=500 with cap=50 (scalability)
2. Multi-seed validation (robustness)
3. Tune baseline/threshold for optimal detection

---

## Conclusion

**Status:** ⚠️ **Partial Success**

✅ **What worked:**
- Cost efficiency now positive (73.6%)
- System stability maintained
- Budget compliance achieved
- Configuration changes applied correctly

❌ **What failed:**
- Per-attack detection TPR critically low (1-12% vs 60-97%)
- Risk mitigation not achieved (0% vs 87.9%)
- F1 score collapsed (0.201 vs 0.98)

**Recommendation:**
Before retesting, diagnose why LSTM/threshold is failing to detect attacks despite 57% coverage. The cost function works, but the anomaly detector does not. This is independent of audit scheduling.

**Estimated Fix Effort:** 30 mins to diagnose + tune, then re-run Phase 1.

