"""Synthetic software checks only. No bench observations are stored here."""
import csv
import unittest
import bench as b


def synthetic():
    examples = []
    for block,order,target in b.SCHEDULE:
        v,a = b.prediction(5.016,19/15,target)
        data = [5.016,19/15,v*a,v,a,5.016,.003,.0005]
        examples.append(dict(zip(b.FIELDS,[block,order,target,*data])))
    return examples


class BenchTests(unittest.TestCase):
    def test_blank_sheet_never_passes(self):
        with (b.ROOT/'measurements.csv').open() as f:
            rows = list(csv.DictReader(f))
        with self.assertRaises(ValueError):
            b.analyse(rows)

    def test_reference(self):
        for bias,u,result in b.analyse(synthetic()).values():
            self.assertAlmostEqual(bias,0)
            self.assertGreater(u,0)
            self.assertEqual(result,'within')

    def test_incomplete_duplicate_and_nan(self):
        rows = synthetic()
        with self.assertRaises(ValueError):
            b.analyse(rows[:-1])
        with self.assertRaises(ValueError):
            b.analyse(rows[1:]+rows[1:2])
        rows[0][b.FIELDS[4]] = 'nan'
        with self.assertRaises(ValueError):
            b.analyse(rows)

    def test_drift_rejected(self):
        rows = synthetic()
        rows[0]['recovery_V'] = .25
        with self.assertRaises(ValueError):
            b.analyse(rows)

    def test_residual_decisions(self):
        for delta,expected in [(0,'within'),(.03,'unresolved'),(.06,'outside')]:
            self.assertEqual(b.assess([delta]*5,[.002]*5,.03)[2],expected)

    def test_biased_holdout(self):
        rows = synthetic()
        for r in rows:
            r['terminal_V'] += .12
            r['current_A'] = r['load_W']/r['terminal_V']
        self.assertIn('outside',[x[2] for x in b.analyse(rows).values()])
