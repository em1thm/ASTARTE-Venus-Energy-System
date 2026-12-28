import unittest
import fit
import seats


class SeatChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(seats.study())

    def test_reference_and_matched_controls(self):
        self.assertEqual(len(self.rows),384)
        for r in self.rows:
            if r['temperature_C']==25 or r['shell_ppm']==r['beam_ppm']:
                self.assertAlmostEqual(r['axial_demand_mm'],0,places=6)
                self.assertEqual(r['accommodated'],1)

    def test_projected_closure(self):
        # Equal end corrections versus holding the left seat and shifting the beam.
        for r in self.rows:
            g,nx=r['normal_margin_mm'],r['nx']
            self.assertAlmostEqual(g+nx*seats.demand(g,nx,'both'),0,places=8)
            self.assertAlmostEqual(2*g+nx*seats.demand(g,nx,'one'),0,places=8)

    def test_common_center_analytical_limit(self):
        # Independent calculation from one CAD plane and two thermal coefficients.
        expected=210.161*440*8.2e-6/.75809517
        for r in self.rows:
            if (r['datum'],r['layout'],r['temperature_C'],r['beam_ppm'],r['shell_ppm'])==('common','both',465,17,8.8):
                self.assertAlmostEqual(r['axial_demand_mm'],expected,places=5)

    def test_motion_reversal_and_clipping(self):
        self.assertAlmostEqual(seats.residual(-.6,.75,'both',.5),-.225)
        self.assertAlmostEqual(seats.residual(.6,.75,'one',1),.45)
        self.assertAlmostEqual(seats.residual(-.6,.75,'both',.9),0)
        for r in self.rows:
            self.assertEqual(abs(r['residual_normal_mm'])<=1e-7,bool(r['accommodated']))

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            seats.demand(.4,0,'one')
        with self.assertRaises(ValueError):
            seats.residual(.4,.8,'both',-1)
