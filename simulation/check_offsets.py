"""Additional dates, capacities and gauge offsets outside the main sweep."""
from pathlib import Path

from service_guard import c, replay


def challenge():
    for cap in (15, 17, 19):
        for change in (12, 43, 55):
            for bias in (.01, .02):
                for loss in (1, 10, 20, 25, 30, 35, 40, 50, 60):
                    for policy in ('history', 'paired', 'checked'):
                        yield replay(loss, cap, policy, bias=bias, bias_start=change)


if __name__ == '__main__':
    rows = list(challenge())
    c.write(Path(__file__).with_name('offset_check.csv'), rows)
    for policy in ('history', 'paired', 'checked'):
        group = [r for r in rows if r['policy'] == policy]
        print(policy, len(group), sum(r['full_days']==60 for r in group),
              sum(r['fallback_day'] is not None for r in group),
              sum(r['post_drives'] for r in group))
