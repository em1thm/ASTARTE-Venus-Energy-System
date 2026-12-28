"""Compare two drive policies for a permanent loss of u5 before each day's loads."""
import csv
from pathlib import Path
from mechanoron_v03 import CellAssumptions, simulate, DAYS

def sweep():
    params = CellAssumptions(parallel_strings_per_source=3)
    for day in range(1, DAYS + 1):
        for stop in (True, False):
            policy = 'stop' if stop else 'reserve_check'
            r = simulate(policy, params, failed_source='u5', failure_day=day,
                         suspend_mobility_after_failure=stop)
            rows = r['rows']
            assert len(rows) == DAYS
            assert r['critical_days'] == sum(x['critical_ok'] for x in rows)
            assert r['mobility_days'] == sum(x['mobility_ok'] for x in rows)
            if stop:
                assert all(not x['mobility_ok'] for x in rows[day-1:])
            yield [day, policy, r['critical_days'], r['mobility_days'],
                   round(r['min_soc_active'], 6), r['cell_ohmic_heat_wh']]

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['loss_day', 'policy', 'critical_days', 'drive_days',
                    'final_active_soc_fraction', 'ohmic_heat_wh'])
        w.writerows(sweep())
