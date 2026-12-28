import unittest
from reserve_study import sweep
from fault_timing import sweep as baseline

class ReserveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(sweep())

    def test_reference_policy(self):
        ref=[(d,c,m,s) for d,p,c,m,s,_ in baseline() if p=='reserve_check']
        self.assertEqual(ref,[(r['loss_day'],r['critical'],r['drive'],r['soc'])
                              for r in self.rows if r['reserve']==0.20])

    def test_reserve_and_service(self):
        self.assertEqual(len({(r['reserve'],r['loss_day']) for r in self.rows}),180)
        for r in self.rows:
            self.assertEqual(r['critical'],60)
            self.assertGreaterEqual(r['soc'],r['reserve']-1e-6)
