import unittest,math
from matching import *
def fixture(**kw):
    d=dict(base_fb=(10.,20.,30.),interference_fb=(-4.,0.,4.),quadratic_fb=(1.,2.,3.),
           response=((.8,.1,0.),(.1,.7,.2),(0.,.1,.6)),max_energy_tev=2.,cutoff_tev=10.)
    d.update(kw);return AmplitudeFixture(**d)
class P12(unittest.TestCase):
 def test_mass(self):
    r=gravity_scales(1e-21,13,6.67430e-11,299792458.,1.054571817e-34)
    self.assertAlmostEqual(r["target_mass_kg"],673295.4607500545)
 def test_kinematic(self):self.assertFalse(gravity_scales(1e-21,13,6.67430e-11,299792458.,1.054571817e-34)["direct_formation_kinematically_allowed"])
 def test_grav_alpha(self):
    r=gravity_scales(1e-21,13,6.67430e-11,299792458.,1.054571817e-34)
    self.assertAlmostEqual(r["alpha_G_4D_dimensionless"]/r["beam_over_planck_energy"]**2,1)
 def test_no_sigma(self):self.assertIsNone(gravity_scales(1e-21,13,6.67430e-11,299792458.,1.054571817e-34)["physical_production_cross_section_fb"])
 def test_yield(self):self.assertAlmostEqual(event_yield(138,1,.5,.5,.5),17.25)
 def test_eff_guard(self):
    with self.assertRaises(ValueError):event_yield(138,1,1,1,1.1)
 def test_negative_sigma(self):
    with self.assertRaises(ValueError):event_yield(138,-1,1,1,1)
 def test_zero_sigma(self):self.assertEqual(event_yield(138,0,1,1,1),0)
 def test_shape_invariance(self):np.testing.assert_allclose(shape([1,2,3]),shape([10,20,30]))
 def test_shape_guard(self):
    with self.assertRaises(ValueError):shape([0,0])
 def test_shape_negative(self):
    with self.assertRaises(ValueError):shape([-1,2])
 def test_sm(self):self.assertEqual(fixture().predict(0,138)["truth_fb"],[10,20,30])
 def test_interference_sign(self):self.assertNotEqual(fixture().predict(.5,138)["truth_fb"],fixture().predict(-.5,138)["truth_fb"])
 def test_response(self):self.assertAlmostEqual(sum(fixture().predict(0,1)["reco_expected_counts"]),51)
 def test_shape_sum(self):self.assertAlmostEqual(sum(fixture().predict(.5,138)["normalized_reco_bin_fractions"]),1)
 def test_no_limit(self):self.assertIsNone(fixture().predict(.5,138)["experimental_CLs"])
 def test_bad_interference(self):
    with self.assertRaises(ValueError):fixture(interference_fb=(100,0,0))
 def test_bad_response(self):
    with self.assertRaises(ValueError):fixture(response=((1,1,1),(1,1,1)))
 def test_eft_guard(self):
    with self.assertRaises(ValueError):fixture(max_energy_tev=10)
 def test_coupling_guard(self):
    with self.assertRaises(ValueError):fixture().predict(2,138)
 def test_c10_sm(self):self.assertEqual(c10_rate(0),1)
 def test_c10_flip(self):self.assertEqual(c10_rate(-2),1)
 def test_c10_branches(self):
    for x in c10_real_branches(.8):self.assertAlmostEqual(c10_rate(x),.8)
 def test_c10_complex(self):
    for a in (0,1,2,3,math.pi):self.assertAlmostEqual(c10_rate(*c10_circle(.8,a)),.8)
 def test_c10_negative(self):
    with self.assertRaises(ValueError):c10_real_branches(-1)
 def test_gate_empty(self):self.assertEqual(readiness("CMS_QBH",{})["status"],"BLOCKED_MATCHING")
 def test_gate_complete_not_physical(self):
    r=readiness("LHCB",{k:"evidence-id" for k in REQUIRED["LHCB"]})
    self.assertEqual(r["status"],"REVIEW_REQUIRED");self.assertIsNone(r["SL_exclusion"])
 def test_gate_unknown(self):
    with self.assertRaises(ValueError):readiness("LHCB",{"invented":"x"})
 def test_gate_numeric(self):
    with self.assertRaises(ValueError):readiness("LHCB",{"SL_flavor_operator":0})
 def test_nan(self):
    with self.assertRaises(ValueError):c10_rate(float("nan"))
if __name__=="__main__":unittest.main()
