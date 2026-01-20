#!/usr/bin/env python
"""Quick test to verify global_risk_effective field works correctly."""
import sys
sys.path.insert(0, '.')

from smartgrid_mas.simulation.metrics import MetricsLogger
from smartgrid_mas.agents.base_agent import BaseAgent
from smartgrid_mas.agents.types import AgentType, AgentCriticality
from smartgrid_mas.audit.audit_ledger import AuditLedger
from smartgrid_mas.audit.audit_outcomes import AuditOutcome
import numpy as np

print("Testing global_risk_effective field...")

# Create test logger
logger = MetricsLogger()

# Create test agents
agents = [BaseAgent(
    agent_id=str(i),
    agent_type=AgentType.GENERATOR,
    criticality=AgentCriticality(1.0),
    bx=np.array([100.0, 50.0, 1.0]),
    by=np.array([1.0, 1.0, 0.0]),
    thx=np.array([10.0, 5.0, 0.1]),
    thy=np.array([0.1, 0.1, 0.01])
) for i in range(10)]

# Create test ledger with an audit
ledger = AuditLedger()
ledger.record_audit(0, "0", 10.0)  # Audit agent 0 at t=0

# Log metrics with outcomes
outcomes = {"0": AuditOutcome.CLEAN}  # Agent 0 audited and clean
logger.log_step(0, agents, 10.0, ledger, outcomes=outcomes)

# Check results
record = logger.records[0]
print(f"\n✓ Keys in record: {list(record.keys())}")
print(f"✓ Has global_risk_effective: {'global_risk_effective' in record}")
print(f"✓ global_risk value: {record.get('global_risk')}")
print(f"✓ global_risk_effective value: {record.get('global_risk_effective')}")

if record.get('global_risk_effective') is not None:
    print("\n✅ SUCCESS: global_risk_effective field is populated!")
    print(f"   Expected: Effective risk should be lower due to CLEAN audit outcome")
    print(f"   Original risk: {record['global_risk']}")
    print(f"   Effective risk: {record['global_risk_effective']}")
else:
    print("\n❌ FAILED: global_risk_effective is None")
    sys.exit(1)
