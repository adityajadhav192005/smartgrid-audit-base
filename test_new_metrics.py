"""Quick test for new confusion matrix and risk mitigation metrics"""
from smartgrid_mas.simulation.eval_suite import confusion_matrix, build_summary

# Test confusion matrix
y_true = [1, 1, 1, 0, 0, 0, 1, 0]
y_pred = [1, 0, 1, 0, 1, 0, 1, 0]

cm = confusion_matrix(y_true, y_pred)
print("Confusion Matrix Metrics:")
print(f"  TPR (Sensitivity): {cm['tpr']:.3f}")
print(f"  TNR (Specificity): {cm['tnr']:.3f}")
print(f"  FPR: {cm['fpr']:.3f}")
print(f"  FNR: {cm['fnr']:.3f}")
print(f"  Accuracy: {cm['accuracy']:.3f}")

# Test build_summary with risk
dyn_records = [{"attack_rate": 0.1, "total_spend": 5.0}]
base_records = [{"attack_rate": 0.1, "total_spend": 5.0}]
y_true_test = [1, 1, 0, 0]
y_pred_test = [1, 0, 0, 0]
initial_risk = 100.0
final_risk = 50.0

summary = build_summary(dyn_records, base_records, y_true_test, y_pred_test, initial_risk, final_risk)

print("\nSummary Metrics:")
print(f"  Precision: {summary['precision']:.3f}")
print(f"  Recall: {summary['recall']:.3f}")
print(f"  F1: {summary['f1']:.3f}")
print(f"  TPR: {summary['tpr']:.3f}")
print(f"  TNR: {summary['tnr']:.3f}")
print(f"  FPR: {summary['fpr']:.3f}")
print(f"  FNR: {summary['fnr']:.3f}")
print(f"  Accuracy: {summary['accuracy']:.3f}")
print(f"  Risk Mitigation: {summary['risk_mitigation']:.3f}")

print("\n✓ All new metrics computed successfully!")
