import unittest
import load_benchmark as b


class BenchmarkTests(unittest.TestCase):
    def test_plateau_and_switch(self):
        base, pulse, ah, wh = b.protocol()
        self.assertAlmostEqual(base, 0.00055)
        self.assertAlmostEqual(pulse, 0.04125)
        self.assertAlmostEqual(ah, 0.01727)
        self.assertAlmostEqual(wh, 0.0227964)

    def test_fixed_resistance_scaling(self):
        ref = b.protocol()
        half = b.protocol(b.PLATEAU_V/2)
        self.assertAlmostEqual(half[2], ref[2]/2)
        self.assertAlmostEqual(half[3], ref[3]/4)
        with self.assertRaises(ValueError):
            b.protocol(0)

    def test_delivered_power(self):
        rows = list(b.comparison())
        self.assertEqual(len(rows), 24)
        for r in rows:
            power = r['terminal_v_per_cell'] * r['cell_a'] * 19 * 3 * r['sources']
            self.assertAlmostEqual(power * .85, r['load_w'])
            self.assertAlmostEqual(r['ratio_to_test_pulse'] * .04125, r['cell_a'])

    def test_duty_cycle_and_source_loss(self):
        for soc in (.25, .5, 1):
            rows = [r for r in b.comparison() if r['soc'] == soc]
            healthy = {r['phase']:r for r in rows if r['sources'] == 2}
            self.assertEqual(sum(r['duration_min'] for r in healthy.values()), 1440)
            for r in rows:
                if r['sources'] == 1:
                    other = healthy[r['phase']]
                    self.assertGreater(r['cell_a'], 2 * other['cell_a'])
                    self.assertLess(r['terminal_v_per_cell'], other['terminal_v_per_cell'])
