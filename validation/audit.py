"""Independent checks on exported tables and a finer offset challenge."""
import csv
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'simulation'))
import service_guard as g


def read(path):
    with (ROOT/path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def require(ok, context):
    if not ok:
        raise ValueError(context)


def audit():
    # Independent terminal-power reconstruction with the published topology.
    points = read('simulation/load_benchmark.csv')
    require(len(points) == 24, 'missing load points')
    for row in points:
        current = float(row['cell_a'])
        voltage = float(row['terminal_v_per_cell'])
        load = 19*3*int(row['sources'])*current*voltage*.85
        require(abs(load-float(row['load_w'])) < 1e-6, row)
        require(abs(voltage + .1*current - 1.32 - .1*(float(row['soc'])-.5)) < 1e-7, row)
    ref = [r for r in read('simulation/mechanoron_v03_results.csv')
           if r['scenario']=='19S6P_cap2A']
    require(len(ref)==60 and sum(float(r['load_energy_wh']) for r in ref)==1320, 'load sum')
    require(abs(float(ref[-1]['soc_u0'])-.435)<.001, 'reference state')
    # Resolve both interfaces independently from the signed CAD margin.
    seats = read('mechanics/seats.csv')
    require(len(seats)==384, 'seat count')
    for r in seats:
        n = 2 if r['layout']=='both' else 1
        gap, stroke, nx = map(float,(r['normal_margin_mm'],r['axial_demand_mm'],r['nx']))
        limit = float(r['axial_limit_mm'])
        require(abs(n*stroke*nx+2*gap) < 1e-7, r)
        require((abs(stroke)<=limit+1e-7)==bool(int(r['accommodated'])), r)
        actual = max(-limit, min(limit, stroke))
        require(abs(n*(actual*nx-float(r['residual_normal_mm']))+2*gap)<1e-7,r)
    challenge = read('simulation/offset_check.csv')
    for policy, count, drives in [('history',162,3117),('paired',120,3342),('checked',162,3156)]:
        group = [r for r in challenge if r['policy']==policy]
        require(len(group)==162 and sum(int(r['full_days'])==60 for r in group)==count,policy)
        require(sum(int(r['post_drives']) for r in group)==drives,policy)
    rows = read('simulation/service_guard.csv')
    require(len(rows)==4080,'main sweep')
    for r in rows:
        require(int(r['post_drives'])<=int(r['post_requests']), r)
        require((int(r['full_days'])==60)==(r['first_missed']==''), r)
    print('24 operating points, baseline mission, 384 seats and prior service tables checked')


def fine_offsets():
    for capacity, shift in product((14,14.25,15,15.5,16), (.001,.002,.004,.005,.007,.009,.014,.02)):
        for policy in ('checked','history'):
            runs = [g.replay(loss, capacity, policy, bias=shift, bias_start=start)
                    for start,loss in product((10,23,36,48),(1,13,20,30,35,48,53))]
            failed = [r for r in runs if r['full_days'] < 60]
            yield dict(cell_ah=capacity, shift_pp=round(100*shift,2), policy=policy, cases=len(runs),
                       incomplete=len(failed), no_fallback_on_miss=sum(r['fallback_day'] is None
                       for r in failed) if policy=='checked' else '',
                       post_drives=sum(r['post_drives'] for r in runs),
                       failing_shift_and_loss_days=' '.join(
                           f"{r['bias_start']}/{r['loss_day']}" for r in failed))


if __name__=='__main__':
    audit()
    rows = list(fine_offsets())
    g.c.write(ROOT/'validation/offset_audit.csv', rows)
    for policy in ('checked', 'history'):
        group = [r for r in rows if r['policy']==policy]
        print(policy, sum(r['incomplete'] for r in group), 'incomplete of',
              sum(r['cases'] for r in group), 'post-loss drives',sum(r['post_drives'] for r in group))
