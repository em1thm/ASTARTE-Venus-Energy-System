"""One-factor sensitivity to reserve floor with a permanent loss of u5."""
from pathlib import Path
import csv
from mechanoron_v03 import CellAssumptions, simulate

def sweep():
    for reserve in (0.20,0.25,0.30):
        params = CellAssumptions(parallel_strings_per_source=3,reserve_soc=reserve)
        for day in range(1,61):
            r=simulate('reserve_check',params,failed_source='u5',failure_day=day,
                       suspend_mobility_after_failure=False)
            yield dict(reserve=reserve,loss_day=day,critical=r['critical_days'],
                       drive=r['mobility_days'],soc=round(r['min_soc_active'],6))

if __name__=='__main__':
    rows=list(sweep())
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    for level in sorted({r['reserve'] for r in rows}):
        part=[r for r in rows if r['reserve']==level]
        print(level,part[19],min(r['critical'] for r in part),
              min((r['loss_day'] for r in part if r['drive']==r['critical']==60),default=None))
