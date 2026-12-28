import unittest
import capacity_replay as study
import mechanoron_v03 as m


class CapacityReplayTests(unittest.TestCase):
    def test_controller_agrees_with_forward_ledger_when_rating_is_correct(self):
        for day in (1, 20, 37, 60):
            for policy in ('stop', 'nominal', 'lower_capacity'):
                rating, floor, stop = study.PLANS[policy]
                p = m.CellAssumptions(parallel_strings_per_source=3,
                                      capacity_ah_per_cell=rating,reserve_soc=floor)
                ref = m.simulate('reference',p,failed_source='u5',failure_day=day,
                                 suspend_mobility_after_failure=stop)
                out = study.replay(study.requests(policy,day),day,rating)
                self.assertAlmostEqual(out.final_soc,ref['min_soc_active'],places=10)
                self.assertEqual(out.drives,ref['mobility_days'])
                self.assertEqual(out.full_days,ref['critical_days'])

    def test_commands_dont_depend_on_future_loss(self):
        for policy in study.PLANS:
            self.assertEqual(study.requests(policy,20)[:19],study.requests(policy,60)[:19])

    def test_optimistic_plan_misses_service(self):
        plan = study.requests('nominal',20)
        rating = study.replay(plan,20,20)
        hidden = study.replay(plan,20,16)
        self.assertEqual(rating.requested,hidden.requested)
        self.assertEqual(rating.full_days,60)
        self.assertEqual(hidden.first_missed_day,47)
        self.assertEqual(hidden.drives,42)

    def test_equal_initial_charge_control(self):
        self.assertAlmostEqual(16*(1-0.20),20*(1-0.36))
        for day in (1,20,40,60):
            self.assertEqual(study.requests('lower_capacity',day,0,0),
                             study.requests('matched_charge',day,0,0))

    def test_required_load_integral(self):
        wh = sum(w*t for w,t in study.REQUIRED)+m.HOUSEKEEPING_W*m.MOBILITY_H
        self.assertAlmostEqual(wh,9.5)
        self.assertAlmostEqual(wh+m.MOBILITY_EXTRA_W*m.MOBILITY_H,22)

    def test_invalid_replay(self):
        for plan, day, ah in [([True],1,16),([False]*60,0,20),([True]*60,20,0)]:
            with self.assertRaises(ValueError):
                study.replay(plan,day,ah)

    def test_precomputed_summaries(self):
        import csv
        from pathlib import Path
        with Path(study.__file__).with_suffix('.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows),1800)
        self.assertEqual(len({(r['policy'],r['loss_day'],r['actual_ah']) for r in rows}),1800)
        self.assertTrue(all(int(r['drives'])<=int(r['requested']) for r in rows))
        for row in rows:
            self.assertEqual(int(row['full_days'])==60, row['first_missed_day']=='')
