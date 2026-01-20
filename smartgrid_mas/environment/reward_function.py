from __future__ import annotations
from dataclasses import dataclass
import os
from smartgrid_mas.audit.actions import AuditAction
from smartgrid_mas.agents.state import AgentState


@dataclass
class RewardWeights:
    """
    Weights for multi-objective reward function.
    
    Reward = -(lambda_attack * flag + lambda_audit * freq + lambda_stability * dev)
             + bonus_react * (1 if risk >= threshold and action==INC else 0)
    
    Tuned for paper priorities: Risk reduction > Cost efficiency
    - lambda_attack=5.0: HEAVILY penalize detected anomalies (detect early!)
    - lambda_audit=0.5: moderate cost for audits (accept higher cost for better detection)
    - lambda_stability=1.0: penalize high deviations (instability)
    - bonus_react=2.0: STRONG reward for reacting to high-risk states
    """
    # Defaults tuned to paper priorities; can be overridden via env
    lambda_attack: float = float(os.environ.get("SMARTGRID_RW_ATTACK", 5.0))
    lambda_audit: float = float(os.environ.get("SMARTGRID_RW_AUDIT", 0.5))
    lambda_stability: float = float(os.environ.get("SMARTGRID_RW_STABILITY", 1.0))
    bonus_react: float = float(os.environ.get("SMARTGRID_RW_BONUS", 2.0))


def compute_reward(
    st: AgentState,
    action: AuditAction,
    risk_threshold: float,
    weights: RewardWeights = None,
    cost_scale: float | None = None,
) -> float:
    """
    Compute scalar reward for RL update.
    
    Paper objective: minimize attack rate + operational cost + instability.
    
    Reward = -(attack_penalty + audit_penalty + stability_penalty) + reaction_bonus
    
    Args:
        st: Agent state (contains anomaly_flag, audit_frequency, deviation_score, risk_score)
        action: Action taken (DEC, HOLD, INC)
        risk_threshold: Risk level threshold for reaction bonus
        weights: RewardWeights object (uses defaults if None)
    
    Returns:
        Scalar reward (higher is better)
    """
    if weights is None:
        weights = RewardWeights()

    # Optional cost scaling from env (penalize audits when budget is tight)
    if cost_scale is None:
        try:
            cost_scale = float(os.environ.get("SMARTGRID_RW_COST_SCALE", 1.0))
        except Exception:
            cost_scale = 1.0
    
    r = 0.0
    
    # Penalize anomalies (attack exposure)
    r -= weights.lambda_attack * float(st.anomaly_flag)
    
    # Penalize audit cost (frequency is count, not cost)
    r -= weights.lambda_audit * cost_scale * float(st.audit_frequency)
    
    # Penalize instability (deviations from baseline)
    r -= weights.lambda_stability * float(st.deviation_score)
    
    # Bonus for reacting to high-risk states
    # (increase audits when risk is elevated)
    if st.risk_score >= risk_threshold and action == AuditAction.INC:
        r += weights.bonus_react
    
    return float(r)
