import pandas as pd
from collections import Counter

# Read events
events_dyn = pd.read_csv('logs/N100/events_dynamic.csv')

print('=== DYNAMIC AUDIT RESULTS ===')
print(f'Total events: {len(events_dyn)}')
print()
print('Event types:')
for event_type, count in Counter(events_dyn['event_type']).most_common():
    print(f'  {event_type}: {count}')
print()

# Show sample audit findings
audits = events_dyn[events_dyn['event_type'] == 'audit_executed'].head(20)
print('=== SAMPLE AUDIT RESULTS (First 20) ===')
if len(audits) > 0:
    for idx, row in audits.iterrows():
        print(f"t={row['t']:3} | agent={row['agent_id']:2} | result={row.get('audit_result', 'N/A')}")
else:
    print('No audits found!')

# Check how many audits found anomalies
anomaly_audits = events_dyn[(events_dyn['event_type'] == 'audit_executed') & 
                             (events_dyn.get('audit_result', '') == 'anomaly_found')]
print()
total_audits = len(events_dyn[events_dyn['event_type'] == 'audit_executed'])
print(f'Audits detecting anomalies: {len(anomaly_audits)} / {total_audits}')

# Show attack events
attacks = events_dyn[events_dyn['event_type'].isin(['fdi_injected', 'dos_injected', 'chain_injected', 'fault_injected'])]
print()
print(f'Attack events injected: {len(attacks)}')
if len(attacks) > 0:
    print(f'Attack types: {Counter(attacks["event_type"])}')
