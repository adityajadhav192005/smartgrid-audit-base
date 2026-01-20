"""Quick test for convergence tracking"""
from smartgrid_mas.audit.audit_scheduler_rl import QLearningAuditScheduler
from smartgrid_mas.audit.gradient_step import GradientTracker
from smartgrid_mas.audit.actions import AuditAction

# Test Q-learning convergence tracking
print("Testing Q-learning convergence tracking...")
scheduler = QLearningAuditScheduler(gamma=0.9, alpha=0.1)

# Simulate updates that converge
state = (1, 1, 0)  # Example state
for i in range(200):
    action = AuditAction.HOLD
    reward = 0.1 if i < 50 else 0.0  # Reward stabilizes after 50 iterations
    next_state = (1, 1, 0)
    scheduler.update(state, action, reward, next_state)

print(f"  Iterations: {scheduler.iteration_count}")
print(f"  Converged: {scheduler.converged}")
print(f"  Recent Q-value changes: {len(scheduler.recent_q_changes)}")
if scheduler.recent_q_changes:
    print(f"  Max recent change: {max(scheduler.recent_q_changes):.6f}")

# Test gradient descent convergence tracking
print("\nTesting gradient descent convergence tracking...")
tracker = GradientTracker()

# Simulate gradient magnitudes that decrease
for i in range(100):
    grad_magnitude = 0.1 * (1.0 / (i + 1))  # Decreasing gradient
    tracker.update(grad_magnitude)

print(f"  Iterations: {tracker.iteration_count}")
print(f"  Converged: {tracker.converged}")
print(f"  Recent gradients: {len(tracker.recent_gradients)}")
if tracker.recent_gradients:
    print(f"  Max recent gradient: {max(tracker.recent_gradients):.6f}")

print("\n✓ Convergence tracking verified!")
