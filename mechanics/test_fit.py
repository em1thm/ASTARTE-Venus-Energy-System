import unittest
import fit


class FitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cover,cls.beams=fit.parts()
        cls.faces=fit.planes(cls.cover)

    def test_nominal(self):
        self.assertEqual(len(self.faces),60)
        self.assertAlmostEqual(self.cover.Volume(),3034707.841,places=2)
        for b in self.beams:
            self.assertAlmostEqual(self.cover.distance(b),0,places=6)
            self.assertAlmostEqual(self.cover.intersect(b).Volume(),0,places=5)

    def test_matched_expansion(self):
        for b in self.beams:
            for d in ('local','common'):
                for t in (25,150,300,465):
                    self.assertAlmostEqual(fit.margin(self.faces,b,t,8.8,8.8,d),0,places=6)

    def test_common_center_closed_form(self):
        for b in self.beams:
            m=fit.margin(self.faces,b,465,8.8,17,'common')
            self.assertAlmostEqual(m,-210.161*440*8.2e-6,places=5)

    def test_symmetric_beams(self):
        rows=list(fit.study(self.cover,self.beams))
        self.assertEqual(len(rows),48)
        for a,b in zip(rows,rows[24:]):
            self.assertAlmostEqual(a[-1],b[-1],places=5)

    def test_reversed_material_order(self):
        b=self.beams[0]
        self.assertLess(fit.margin(self.faces,b,465,8.8,17,'local'),0)
        self.assertGreater(fit.margin(self.faces,b,465,17,8.8,'local'),0)
        with self.assertRaises(ValueError):
            fit.margin(self.faces,b,465,8.8,17,'invalid')

    def test_solid_intersections(self):
        for d,volume in [('local',183.4719),('common',324.8766)]:
            self.assertAlmostEqual(fit.boolean_crosscheck(self.cover,self.beams[0],d),volume,places=2)
