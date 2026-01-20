from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Tuple, List
import random

from smartgrid_mas.audit.actions import AuditAction
from smartgrid_mas.audit.state_encoder import StateEncoder

State = Tuple[int, int, int]


def apply_action_to_frequency(f: int, action: AuditAction, f_min: int, f_max: int) -> int:
    """
    Apply RL action to adjust audit frequency, respecting bounds.
    
    Args:
        f: Current audit frequency
        action: AuditAction (DEC, HOLD, or INC)
        f_min: Minimum audit frequency (from config)
        f_max: Maximum audit frequency (from config)
    
    Returns:
        New frequency clamped to [f_min, f_max]
    """
    if action == AuditAction.INC:
        f += 1
    elif action == AuditAction.DEC:
        f -= 1
    # HOLD: no change
    
    return max(f_min, min(f_max, int(f)))


@dataclass
class QLearningAuditScheduler:
    """
    Q-learning scheduler for audit frequency optimization.
    
    Implements standard Q-learning with:
    - ε-greedy action selection
    - Bellman update: Q(s,a) ← Q(s,a) + α[R + γ max_a' Q(s',a') - Q(s,a)]
    - State discretization via StateEncoder
    - Convergence tracking: detects when Q-values stabilize
    
    Paper parameters:
    - γ (gamma) = 0.9: discount factor for future rewards
    - α (alpha) = 0.1: learning rate
    - ε (epsilon) starts at 1.0, decays to ε_min
    """
    
    encoder: StateEncoder = field(default_factory=StateEncoder)
    gamma: float = 0.9
    alpha: float = 0.1
    epsilon: float = 1.0
    epsilon_min: float = 0.05
    epsilon_decay: float = 0.995

    # Q-table: state → [Q_DEC, Q_HOLD, Q_INC]
    Q: Dict[State, List[float]] = field(default_factory=dict)
    
    # Convergence tracking
    iteration_count: int = 0
    converged: bool = False
    # Convergence thresholds (paper-style rolling mean |ΔQ|)
    convergence_threshold: float = 1e-3  # single-change threshold (legacy)
    convergence_window: int = 200  # window for recent changes
    recent_q_changes: List[float] = field(default_factory=list)
    # Rolling mean |ΔQ| tracking across larger window K with M consecutive windows
    rolling_window_K: int = 1000
    rolling_mean_threshold: float = 1e-2
    required_stable_windows: int = 3
    last_rolling_mean: float = 0.0
    stable_window_hits: int = 0

    def _ensure_state(self, s: State) -> None:
        """Ensure state exists in Q-table with zero initialization."""
        if s not in self.Q:
            self.Q[s] = [0.0, 0.0, 0.0]

    def select_action(self, s: State) -> AuditAction:
        """
        Select action using ε-greedy policy.
        
        With probability ε, select random action (exploration).
        Otherwise, select action with highest Q-value (exploitation).
        
        Args:
            s: Discrete state tuple
        
        Returns:
            AuditAction (DEC, HOLD, or INC)
        """
        self._ensure_state(s)
        
        if random.random() < self.epsilon:
            # Exploration: random action
            return AuditAction(random.choice([0, 1, 2]))
        
        # Exploitation: best Q-value
        q_values = self.Q[s]
        best_action = max(range(3), key=lambda i: q_values[i])
        return AuditAction(best_action)

    def update(self, s: State, a: AuditAction, reward: float, s_next: State) -> None:
        """
        Update Q-value using Bellman equation and track convergence.
        
        Q(s,a) ← Q(s,a) + α[R + γ max_a' Q(s',a') - Q(s,a)]
        
        Args:
            s: Current state
            a: Action taken
            reward: Reward received
            s_next: Next state
        """
        self._ensure_state(s)
        self._ensure_state(s_next)
        
        q_sa = self.Q[s][int(a)]
        max_q_next = max(self.Q[s_next])
        target = reward + self.gamma * max_q_next
        td_error = target - q_sa
        
        # Update Q-value
        new_q = q_sa + self.alpha * td_error
        self.Q[s][int(a)] = new_q
        
        # Track convergence
        self.iteration_count += 1
        q_change = abs(new_q - q_sa)
        self.recent_q_changes.append(q_change)
        
        # Keep only recent changes (sliding window)
        if len(self.recent_q_changes) > self.convergence_window:
            self.recent_q_changes.pop(0)
        
        # Legacy convergence: max recent change below threshold
        if len(self.recent_q_changes) >= self.convergence_window:
            max_recent_change = max(self.recent_q_changes)
            if max_recent_change < self.convergence_threshold:
                self.converged = True

        # Paper-style rolling mean |ΔQ| over last K updates
        # Compute rolling mean when enough samples exist, and track consecutive stable windows
        if len(self.recent_q_changes) >= self.rolling_window_K:
            # Use the last K deltas to compute mean absolute change
            window_slice = self.recent_q_changes[-self.rolling_window_K:]
            self.last_rolling_mean = sum(window_slice) / float(self.rolling_window_K)
            if self.last_rolling_mean < self.rolling_mean_threshold:
                self.stable_window_hits += 1
            else:
                self.stable_window_hits = 0
            if self.stable_window_hits >= self.required_stable_windows:
                self.converged = True

    def decay_epsilon(self) -> None:
        """Decay exploration rate exponentially."""
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def warm_start_defaults(self) -> None:
        """
        Prefill Q-table with small heuristic values to reduce early oscillation
        and encourage reactions at high risk. Uses encoder bucket edges and
        seeds cluster labels 0..2.
        """
        # Low vs high buckets by edges
        low_risks = [0, 1]
        high_risks = [len(self.encoder.risk_edges) - 3, len(self.encoder.risk_edges) - 2]
        low_probs = [0, 1]
        high_probs = [len(self.encoder.prob_edges) - 3, len(self.encoder.prob_edges) - 2]
        clusters = [0, 1, 2]
        # Baseline small preference for HOLD
        base = [0.1, 0.2, 0.1]
        for c in clusters:
            for r in low_risks:
                for p in low_probs:
                    self.Q[(r, p, c)] = list(base)
            for r in high_risks:
                for p in high_probs:
                    # Prefer INC slightly at high risk/prob
                    self.Q[(r, p, c)] = [0.1, 0.1, 0.2]
