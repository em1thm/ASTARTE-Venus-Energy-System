"""Analyse an ambient, scaled source analogue at one fixed charge state."""
import csv
import math
import sys
from statistics import mean, stdev
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = ('block','order','sources','voc_V','series_ohm','load_W','terminal_V',
          'current_A','recovery_V','u_sys_V','u_sys_A')
SCHEDULE = [(b,i,n) for b in range(1,6) for i,n in enumerate(
    ((2,1) if b%2 else (1,2)),1)]


def prediction(voc, resistance, sources):
    # Voltage divided by five, current divided by ten. One source is emulated.
    load = 75.25/(.85*50*sources)
    voltage = (voc+math.sqrt(voc*voc-4*resistance*load))/2
    return voltage, load/voltage


def assess(errors, systematic, tolerance):
    bias = mean(errors)
    uncertainty = 2*math.hypot(stdev(errors)/math.sqrt(len(errors)), max(systematic))
    verdict = ('within' if abs(bias)+uncertainty<=tolerance else
               'outside' if abs(bias)-uncertainty>tolerance else 'unresolved')
    return bias, uncertainty, verdict


def analyse(rows):
    if len(rows)!=len(SCHEDULE):
        raise ValueError('Expected five blocks of two measurements')
    data = {}
    for row in rows:
        if set(row)!=set(FIELDS):
            raise ValueError('Unexpected columns')
        b,i,n,voc,r,p,v,a,end,uv,ua = values = [float(row[k]) for k in FIELDS]
        key = (b,i,n)
        if key not in SCHEDULE or key in data or not all(map(math.isfinite,values)):
            raise ValueError('Unexpected, duplicate or nonfinite observation')
        target = 75.25/(.85*50*n)
        if abs(voc-5.016)>.025 or abs(r-19/15)>.02 or abs(end-voc)>.010:
            raise ValueError('Source setup or recovery outside protocol')
        if min(v,a,uv,ua)<=0 or abs(p-target)>.01*target or abs(v*a-p)>.01*target:
            raise ValueError('Load, V/I consistency or uncertainty outside protocol')
        v0,a0 = prediction(voc,r,n)
        data[key] = (v-v0, a-a0, uv, ua)
    result = {}
    for n in (1,2):
        sample = [data[k] for k in SCHEDULE if k[2]==n]
        for j,unit,tol in ((0,'V',.040),(1,'A',.008)):
            result[f'{n}_active_{unit}'] = assess([x[j] for x in sample],
                                                   [x[j+2] for x in sample],tol)
    return result


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python validation/bench.py completed.csv')
    with Path(sys.argv[1]).open(newline='',encoding='utf-8-sig') as f:
        results = analyse(list(csv.DictReader(f)))
    for key,(bias,u,decision) in results.items():
        print(f'{key}: mean residual {bias:+.6f}, U {u:.6f}, {decision}')
