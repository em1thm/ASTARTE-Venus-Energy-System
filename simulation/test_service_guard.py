import unittest

import service_guard as g


class ServiceTests(unittest.TestCase):
    def test_open_reproduces_the_existing_drive_ledger(self):
        for day in (1, 20, 30, 60):
            for cap in (14, 16, 20):
                old = g.w.replay(day, cap, 2, 'spread')
                new = g.replay(day, cap, 'open')
                self.assertEqual(new['post_drives'], old['post_completed'])
                for key in ('full_days','first_missed','final_soc'):
                    self.assertEqual(new[key], old[key])

    def test_noiseless_charge_balance(self):
        for day in (1, 30, 60):
            meter = 4.5
            soc = g.FACTOR**day - meter/16
            point, lower = g.infer(day, meter, soc, .01)
            self.assertAlmostEqual(point[1], 16)
            self.assertLess(lower[1], 16)

    def test_constant_offset_and_rounding_bounds(self):
        for actual in (14, 15.7, 19, 20):
            for bias in (0, .013, .02):
                previous = 14
                samples = []
                for day in range(1, 61):
                    meter = .15*day
                    state = g.FACTOR**day - meter/actual
                    reading = round(state+bias, 2)
                    if 0 < reading < 1:
                        low, rating = g.paired_floor(previous, samples, day, meter, reading)
                        self.assertLessEqual(low, state+1e-9)
                        self.assertLessEqual(rating, actual+1e-9)
                        self.assertGreaterEqual(rating, previous)
                        previous = rating
                        samples.append((meter, g.FACTOR**day - reading))

    def test_remaining_service_can_veto_a_feasible_drive(self):
        self.assertTrue(g.allows(.24, 16, 0))
        self.assertFalse(g.allows(.24, 16, 14))

    def test_change_in_gauge_reading_triggers_fallback(self):
        trace = []
        guarded = g.replay(30, 16, 'checked', bias=.02, bias_start=30, trace=trace)
        naive = g.replay(30, 16, 'paired', bias=.02, bias_start=30)
        self.assertEqual(guarded['fallback_day'], 30)
        self.assertGreater(trace[0]['paired_ah'], trace[0]['upper_ah'])
        self.assertTrue(all(r['fallback_day']==30 for r in trace))
        self.assertEqual(guarded['full_days'], 60)
        self.assertEqual(naive['first_missed'], 60)

    def test_day_57_decision(self):
        trace = []
        result = g.replay(30, 16, 'checked', trace=trace)
        self.assertEqual([r['day'] for r in trace if not r['approve']], [57])
        self.assertEqual((result['post_drives'], result['full_days']), (24,60))
        self.assertIsNone(result['fallback_day'])

    def test_bad_measurement_or_policy(self):
        with self.assertRaises(ValueError):
            g.infer(3, -1, .8, .01)
        with self.assertRaises(ValueError):
            g.replay(1, 16, 'other')
