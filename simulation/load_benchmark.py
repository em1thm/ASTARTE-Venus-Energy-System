"""Check scale against a published five-cell resistive duty cycle.

The plateau-based estimates are calculations, not raw observations or cell ratings.
"""
import csv
from pathlib import Path
import mechanoron_v03 as m

# Scherzberg & Miller 2023, NTRS 20230009302, Abstract and Experimental.
TEST_CELLS = 5
PLATEAU_V = 1.32
BASE_OHM = 12000
PULSE_OHM = 160
PULSE_H = 2/60
PERIOD_H = 8


def protocol(voltage=PLATEAU_V):
    if voltage <= 0:
        raise ValueError('positive terminal voltage required')
    # The relay switches from base to pulse. Do not add them in parallel.
    base_a = TEST_CELLS*voltage/BASE_OHM
    pulse_a = TEST_CELLS*voltage/PULSE_OHM
    pulse_hours = 24*PULSE_H/PERIOD_H
    daily_ah = (24-pulse_hours)*base_a + pulse_hours*pulse_a
    return base_a, pulse_a, daily_ah, voltage*daily_ah


def comparison():
    _,pulse_a,_,_ = protocol()
    p=m.CellAssumptions(parallel_strings_per_source=3)
    phases = [('standby',0,m.IDLE_H),('science',m.SCIENCE_EXTRA_W,m.SCIENCE_H),
              ('radio',m.COMMS_EXTRA_W,m.COMMS_H),('drive',m.MOBILITY_EXTRA_W,m.MOBILITY_H)]
    for active in (2,1):
        for soc in (1.0,0.5,0.25):
            for phase,extra,hours in phases:
                load=m.HOUSEKEEPING_W+extra
                point=m.electrical_point(p,soc,load/(active*p.path_efficiency))
                if point is None:
                    raise ValueError(f'Infeasible electrical point: {active}, {soc}, {phase}')
                cell_a=point['current_a']/p.parallel_strings_per_source
                yield dict(sources=active,soc=soc,phase=phase,load_w=load,
                           duration_min=hours*60,cell_a=cell_a,
                           terminal_v_per_cell=point['terminal_v']/p.series_cells,
                           ratio_to_test_pulse=cell_a/pulse_a)


if __name__=='__main__':
    rows=list(comparison())
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
    print('5-cell protocol at constant plateau: base A, pulse A, daily Ah, daily Wh per cell')
    print(protocol())
