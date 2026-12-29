"""Can a charge meter help decide when to defer a drive? Python 3.10+."""
from dataclasses import replace
from pathlib import Path

import drive_windows as w
from drive_windows import m, c

CAPACITIES = (14, 16, 18, 20)
POLICIES = ('stop', 'open', 'fixed14', 'estimate', 'bounded', 'history', 'paired', 'checked', 'exact')
CASES = ([(p, 0., 1) for p in POLICIES]
         + [(p, .02, start) for p in ('bounded', 'history', 'paired', 'checked') for start in (1, 30)])
REFERENCE = m.CellAssumptions(parallel_strings_per_source=3)
FACTOR = 1 - REFERENCE.daily_self_discharge
DRIVE = m.HOUSEKEEPING_W + w.MODES['spread'][0]
SERVICE = c.REQUIRED + ((m.HOUSEKEEPING_W, m.MOBILITY_H),)


def infer(day, charge_ah, displayed, width):
    """Return a point and lower estimate of Ah/cell from one surviving string."""
    if not 0 <= displayed <= 1 or not 0 <= width <= 1 or charge_ah < 0 or day < 1:
        raise ValueError('Invalid charge reading')

    def capacity(soc):
        drop = FACTOR**day - soc
        return 20.0 if drop <= 0 else min(20., max(14., charge_ah/drop))

    lower = max(0., displayed - width/2)
    return (displayed, capacity(displayed)), (lower, capacity(lower))


def update_floor(previous, day, meter, displayed):
    """Allow up to +2 percentage points of bias plus half a point of rounding."""
    _, (_, candidate) = infer(day, meter, displayed, .05)
    rating = max(previous, candidate)
    return max(0., FACTOR**day - meter/rating), rating


def paired_floor(previous, samples, day, meter, displayed):
    """A constant gauge offset cancels when two readings are subtracted."""
    _, rating = update_floor(previous, day, meter, displayed)
    # Each unrounded sample is F**day - meter/C + bias.
    # The difference of two rounding errors is at most one percentage point.
    current = FACTOR**day - displayed
    for old_meter, old in samples:
        upper_drop = current - old + .01
        if meter > old_meter and upper_drop > 0:
            rating = max(rating, min(20., (meter-old_meter)/upper_drop))
    return max(0., FACTOR**day - meter/rating), rating


def allows(soc, rating, remaining):
    """Test today's reduced drive, then mandatory service only, with one source."""
    p = replace(REFERENCE, capacity_ah_per_cell=rating)
    start = w.step(p, soc, 1, DRIVE, m.MOBILITY_H)
    if start.status != 'ok':
        return False
    state = start.soc
    for _ in range(remaining):
        state *= FACTOR
        for watts, duration in SERVICE:
            point = w.step(p, state, 1, watts, duration)
            if point.status != 'ok':
                return False
            state = point.soc
    return True


def replay(loss, actual, policy, *, bias=0.0, bias_start=1, trace=None):
    """The plant knows actual capacity. Only the exact comparison sees it directly."""
    if policy not in POLICIES or not 1 <= loss <= m.DAYS:
        raise ValueError('Invalid strategy or date')
    plant = replace(REFERENCE, capacity_ah_per_cell=actual)
    state, meter = 1., 0.
    history = paired = (1., 14.)
    samples = []
    ceiling = 20.
    conflict = None
    full = drives = pre = 0
    first_miss = None
    commands = c.requests('nominal', loss)

    def deliver(watts, duration):
        nonlocal state, meter
        point = m.electrical_point(plant, state, watts/(sources*plant.path_efficiency))
        if point is None:
            return False
        charge = duration * point['current_a']/plant.parallel_strings_per_source
        after = state - charge/actual
        if after < plant.reserve_soc - 1e-10:
            return False
        meter += charge
        state = after
        return True

    for day, demand in enumerate(commands, 1):
        sources = 2 if day < loss else 1
        meter *= FACTOR
        state *= FACTOR
        served = [deliver(watts, hours) for watts, hours in c.REQUIRED]
        reading = min(1., max(0., round(state + (bias if day >= bias_start else 0.), 2)))
        history = update_floor(history[1], day, meter, reading)
        if policy in ('paired', 'checked') and 0 < reading < 1:
            paired = paired_floor(paired[1], samples, day, meter, reading)
            samples.append((meter, FACTOR**day - reading))
        elif policy in ('paired', 'checked'):
            paired = update_floor(paired[1], day, meter, reading)
        # A nonnegative offset means that the actual SOC can be at most
        # half a percentage point above the rounded reading.
        _, upper = infer(day, meter, min(1., reading+.005), 0)[0]
        ceiling = min(ceiling, upper)
        if policy == 'checked' and paired[1] > ceiling + 1e-9 and conflict is None:
            conflict = day
        moved = False
        if demand and all(served):
            if day < loss:
                moved = deliver(m.HOUSEKEEPING_W + m.MOBILITY_EXTRA_W, m.MOBILITY_H)
                pre += moved
            else:
                point, bound = infer(day, meter, reading, .01)
                if policy in ('open', 'stop'):
                    approved = policy == 'open'
                else:
                    if policy == 'checked':
                        inputs = history if conflict is not None else paired
                    elif policy == 'paired':
                        inputs = paired
                    elif policy == 'history':
                        inputs = history
                    elif policy == 'bounded':
                        inputs = bound
                    elif policy == 'estimate':
                        inputs = point
                    elif policy == 'fixed14':
                        inputs = (bound[0], 14.)
                    else:
                        inputs = (state, actual)
                    approved = allows(*inputs, m.DAYS-day)
                if trace is not None:
                    trace.append(dict(day=day, displayed_soc=reading,
                                      discounted_ah=round(meter, 6),
                                      point_ah=round(point[1], 5), lower_ah=round(bound[1], 5),
                                      history_ah=round(history[1], 5),
                                      paired_ah=round(paired[1], 5) if policy in ('paired', 'checked') else None,
                                      upper_ah=round(ceiling, 5), fallback_day=conflict,
                                      approve=int(approved)))
                moved = approved and deliver(DRIVE, m.MOBILITY_H)
                drives += moved
        if not moved:
            served.append(deliver(m.HOUSEKEEPING_W, m.MOBILITY_H))
        if all(served):
            full += 1
        elif first_miss is None:
            first_miss = day
    return dict(capacity_ah=actual, bias=bias, bias_start=bias_start, policy=policy, loss_day=loss,
                pre_drives=pre, post_requests=sum(commands[loss-1:]), post_drives=drives,
                full_days=full, first_missed=first_miss, fallback_day=conflict, final_soc=round(state, 9))


def study():
    for actual in CAPACITIES:
        for day in range(1, m.DAYS+1):
            for policy, bias, start in CASES:
                yield replay(day, actual, policy, bias=bias, bias_start=start)


def summary(rows):
    for cap in CAPACITIES:
        for policy, bias, start in CASES:
            group = [r for r in rows if (r['capacity_ah'], r['policy'], r['bias'], r['bias_start'])
                     == (cap, policy, bias, start)]
            complete = [r for r in group if r['full_days'] == m.DAYS]
            yield dict(capacity_ah=cap, policy=policy, bias=bias, bias_start=start, dates=len(group),
                       fallback_dates=sum(r['fallback_day'] is not None for r in group),
                       complete=len(complete), drives_all=sum(r['post_drives'] for r in group),
                       drives_on_complete=sum(r['post_drives'] for r in complete))


if __name__ == '__main__':
    output = Path(__file__).parent
    trace = []
    replay(30, 16, 'checked', trace=trace)
    c.write(output/'service_trace.csv', trace)
    trace = []
    replay(30, 16, 'checked', bias=.02, bias_start=30, trace=trace)
    c.write(output/'service_shift.csv', trace)
    rows = list(study())
    c.write(output/'service_guard.csv', rows)
    c.write(output/'service_summary.csv', list(summary(rows)))
