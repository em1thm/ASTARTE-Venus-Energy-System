import unittest
import drive_windows as d


class WindowTests(unittest.TestCase):
    def test_reproduce_existing_full_drives(self):
        for date in (1, 20, 60):
            for cap in d.CAPACITIES:
                old = d.c.replay(d.c.requests('nominal', date), date, cap)
                new = d.replay(date, cap, 2, 'full')
                self.assertEqual(old.drives, new['pre_completed']+new['post_completed'])
                self.assertEqual(old.full_days, new['full_days'])
                self.assertAlmostEqual(old.final_soc, new['final_soc'])

    def test_equal_drive_energy_different_heat(self):
        short, spread = [d.replay(20, 16, 2, k) for k in ('short', 'spread')]
        self.assertEqual(short['post_drive_wh'], spread['post_drive_wh'])
        self.assertEqual(short['post_drive_wh'], 27*6.25)
        self.assertGreater(short['post_drive_slot_heat_wh'], spread['post_drive_slot_heat_wh'])
        self.assertEqual((short['full_days'], spread['full_days']), (59, 60))

    def test_current_cutoff_applies_even_to_short_drive(self):
        self.assertEqual(d.replay(20, 16, 1, 'short')['post_electrical'], 27)
        self.assertEqual(d.replay(20, 16, 1, 'spread')['post_electrical'], 0)

    def test_rejected_slot_rolls_back(self):
        p = d.m.CellAssumptions(parallel_strings_per_source=3)
        slot = d.slot(p, .205, 1, 75.25, 1/6, 32)
        self.assertEqual(slot, d.Slot(.205, 'reserve'))

    def test_whole_mission_balance(self):
        rows = list(d.study())
        self.assertEqual(len(rows), 1080)
        for r in rows:
            self.assertEqual(r['post_requested'], sum(r[k] for k in
                ('post_completed','post_electrical','post_reserve','post_blocked_by_service')))
            self.assertEqual(r['full_days'], r['service_by_day'].count('1'))
            self.assertEqual(r['full_days'] == 60, r['first_missed'] is None)
        for row in d.refinement():
            self.assertEqual(row['full_days'], {'full':46, 'short':59, 'spread':60}[row['mode']])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            d.replay(20, 16, 1, 'short', 0)
        with self.assertRaises(ValueError):
            d.replay(0, 16, 1, 'short')
