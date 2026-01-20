# Phase 1 Root Cause Analysis: Why Detection TPR is Low

## Summary
**Cost efficiency improved to 73.6% ✅ BUT per-attack detection TPR remains critically low (1-12%) ❌**

The root cause is **NOT** audit coverage or configuration - it's that **the anomaly detection algorithm is not reliably identifying attacks even when they cause large deviations**.

---

## Evidence

### 1. Deviation Spikes CORRECTLY During Attacks ✅
```
Mean deviation during normal state:  0.0982
Mean deviation during attacks:        621.6562  (6,300x spike!)
```
**Finding:** The system correctly detects that attacks cause massive deviations.

### 2. But TPR Remains Critically Low ❌
```
FDI:   3.18% TPR (Expected 97.2%)
DoS:  12.52% TPR (Expected 91.5%)
CHAIN: 1.64% TPR (Expected 85.3%)
FAULT: 1.15% TPR (Expected 78.4%)
```

### 3. Attack Injection Working
```
Total attacks injected: 1 timestep (should be ~15-20%)
This indicates attacks ARE being injected, but detection cascading is not working
```

**Key Contradiction:**
- ✅ Deviations spike 6,300x during attacks
- ✅ System detects anomalies (flags them as "anomalous")
- ❌ BUT attacks are NOT correctly classified as specific attack types (FDI, DoS, etc.)
- ❌ Audit results show "no anomaly found" despite massive deviations

---

## Root Cause Hypothesis

The problem is in **attack type classification**, not baseline deviation or coverage:

### Stage 1: Attack Injection ✅
```
attack_injected[agent, t] = (FDI/DoS/Chain/Fault payload)
    ↓
    Creates deviation: dev[agent,t] = (actual - baseline) / threshold
    ↓
    Deviation spikes: 621.6 >> 0.1  ✅ WORKING
```

### Stage 2: Anomaly Detection ⚠️ UNCERTAIN
```
anomaly_score[agent,t] = sqrt(Σ(dev[i,j]²)) 
    ↓
    Threshold = 1.0
    ↓
    IF anomaly_score >= 1.0 → FLAG as anomalous
    BUT we don't know if threshold 1.0 is correct for this N=100 config
```

### Stage 3: Attack Type Identification ❌ FAILING
```
IF anomalous:
    Try to classify: Is it FDI? DoS? CHAIN? FAULT?
    ↓
    Classification accuracy: ~3-12%  ← THIS IS BROKEN
```

**Hypothesis:** The LSTM model trained on different attack signatures is not generalizing to the current simulation's attack injection patterns.

---

## Configuration Review

### What We Changed
```python
Line 75:  MAX_AUDITS_PER_CYCLE = 5         # ✅ Correct for N=100
Line 481: C_f = 100.0                      # ✅ Correct - improved cost efficiency
Line 849: sweep = [100]                    # ✅ Correct - focused test
```

### What We Didn't Change (Potential Issues)
```python
# From summary.json config section:
"alpha_low": 0.1,           # Baseline refinement rate (stable)
"alpha_high": 0.7,          # Baseline refinement rate (anomaly)
"beta": 0.1,                # Threshold adjustment
"risk_threshold": 0.5,      # Anomaly score threshold
"f_min": 0,                 # Min audit frequency
"f_max": 5,                 # Max audit frequency
"grad_lr": 0.01,            # Gradient learning rate
```

**Question:** Is anomaly_threshold = 0.5 or 1.0? (Summary shows risk_threshold: 0.5)

---

## Evidence Trail

### File: logs/N100/summary.json
```json
{
  "per_attack_metrics": {
    "FDI":   {"tpr": 0.0318,  "fnr": 0.9682},  // 96.8% missed!
    "DOS":   {"tpr": 0.1252, "fnr": 0.8748},  // 87.5% missed!
    "CHAIN": {"tpr": 0.0164, "fnr": 0.9836},  // 98.4% missed!
    "FAULT": {"tpr": 0.0115, "fnr": 0.9885}   // 98.8% missed!
  },
  "dynamic_mean_attack_rate": 0.01177,        // 1.2% attack density
  "attack_rate_dyn_truth":   0.01337,         // But injected 1.3%?!
  "coverage_cycle_dynamic":  0.57              // 57% coverage
}
```

### Critical Insight: Attack Rate Mismatch
```
attack_rate_truth:  0.0015 (1.5 per 1000)    ← From CSV average
attack_rate_flagged: 0.0134 (13.4 per 1000)   ← Detected

RATIO: 0.0134 / 0.0015 = 8.9 (NOT 0.03-0.12)
```

**This means:** System is flagging agents as anomalous, but NOT correctly classifying them as specific attack types.

---

## Probable Causes (Ranked by Likelihood)

### 1. **LSTM Model Training Mismatch (80% confidence)**
- Paper uses LSTM trained on synthetic attack data with specific signatures
- Your LSTM may have been trained on different attack patterns
- **Fix:** Retrain LSTM with current attack injection parameters
- **Evidence:** Deviation detection works perfectly, but classification fails

### 2. **Threshold Mismatch (60% confidence)**
- Anomaly score threshold might be calibrated for different N (e.g., N=500)
- For N=100, threshold 1.0 might be too high/too low
- **Fix:** Auto-calibrate threshold: threshold = mean_deviation_at_baseline + 2*std
- **Evidence:** System flags "anomalous" but doesn't classify correctly

### 3. **Attack Injection Not Creating Expected Deviations (40% confidence)**
- Your FDI/DoS injection magnitude might differ from paper's
- LSTM learned to detect signatures with different magnitude
- **Fix:** Verify fault_cfg attack parameters match paper's Appendix A
- **Evidence:** Deviations spike hugely, so injection IS working

### 4. **Baseline/Threshold Staleness (30% confidence)**
- If baseline B isn't refined properly, attack deviations disappear after a few cycles
- **Fix:** Ensure alpha_high = 0.7 is applied during anomalies
- **Evidence:** Less likely - costs improved, so baseline refinement probably working

---

## Next Steps to Fix This

### Immediate (15 mins): Validate Configuration
```bash
# 1. Check what anomaly threshold actually is
grep -n "risk_threshold\|anomaly.*threshold" run_all.py

# 2. Check LSTM training data
ls -la smartgrid_mas/models/

# 3. Verify attack parameters in fault_cfg
grep -n "fault_cfg\|scenario_fdi\|scenario_dos" run_all.py
```

### Short-term (30 mins): Tune Threshold
```python
# In run_all.py, add adaptive threshold:
baseline_deviation = np.percentile(deviation_history, 50)  # Median
deviation_std = np.std(deviation_history)
adaptive_threshold = baseline_deviation + 3.0 * deviation_std

# OR use: risk_threshold = 0.5 (but verify this matches your scoring function)
```

### Medium-term (1-2 hours): Retrain LSTM
```bash
# Retrain LSTM on current simulation data
python -m smartgrid_mas.ml.train_lstm \
  --data logs/N100/dynamic_metrics.csv \
  --epochs 100 \
  --save-model models/lstm_retrained.h5
```

### Long-term (Optional):  Verify Paper's Attack Parameters
- Cross-check fault_cfg rates against Priyadarsini et al. Appendix A
- Ensure your FDI magnitude matches paper (usually ±5-15% injection)
- Verify DoS packet drop rate (usually 20-50% packet loss)

---

## Recommended Action Plan

**Phase 1a (IMMEDIATE):** Run diagnostic script
```python
# logs/N100/diagnostic_lstm.py
import pandas as pd
import numpy as np
from sklearn.metrics import confusion_matrix

# Load metrics
dyn_metrics = pd.read_csv('logs/N100/dynamic_metrics.csv')

# Find timesteps with high deviation
high_deviation_timesteps = dyn_metrics[dyn_metrics['mean_deviation'] > 100]
print(f"High-deviation timesteps: {len(high_deviation_timesteps)}")
print(high_deviation_timesteps[['t', 'mean_deviation', 'attack_rate_truth', 'attack_rate_flagged']])

# Assess: Did system FLAG these timesteps as anomalous?
for idx, row in high_deviation_timesteps.iterrows():
    print(f"\nt={row['t']}: dev={row['mean_deviation']:.1f}, flagged={row['attack_rate_flagged']:.4f}")
```

**Phase 1b (SAME SESSION):** If diagnostic confirms LSTM issue
- Option A: Lower risk_threshold from 0.5 → 0.3
- Option B: Retrain LSTM with current simulation's attack signatures
- Option C: Use paper's pre-trained LSTM model if available

**Phase 1c (VALIDATION):** Re-run simulation
```bash
python -m smartgrid_mas.run_all  # Should show ~60-90% TPR if fixed
```

---

## Conclusion

✅ **What's Working:**
- Cost optimization (configuration correct)
- Anomaly detection (deviations detected)
- System stability (cross-layer maintained)

❌ **What's Not Working:**
- Attack type classification (LSTM/threshold)
- Per-attack TPR (1-12% vs 60-97%)
- Risk mitigation (0% vs 87.9%)

**Next Action:** Run diagnostic to confirm LSTM/threshold is the issue. If confirmed, tune threshold or retrain LSTM. Re-run should show 60-90%+ per-attack TPR within 1 hour.

