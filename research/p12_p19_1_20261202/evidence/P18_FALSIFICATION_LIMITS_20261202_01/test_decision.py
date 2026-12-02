import unittest,math
from decision import *
class T(unittest.TestCase):
 def test_age(self):self.assertAlmostEqual(bounds(1,1,1,1,1,0)["minimum_present_mass_age_window_kg"],(3/7)**(1/3))
 def test_boundary(self):
  m=bounds(1,1,1,1,1,0)["minimum_present_mass_age_window_kg"];r=point(m,1,1,1,1,1,0,"H+",.001)
  self.assertEqual(r["age_window_status"],"WITHIN_REFERENCE")
  self.assertAlmostEqual(r["formal_backward_initial_mass_kg"]/m,2)
 def test_formation(self):
  b=bounds(1,1,1,1,1,0);self.assertAlmostEqual(b["formation_mass_at_joint_boundary_kg"],(24/7)**(1/3))
 def test_heat(self):self.assertEqual(point(1,1,1,1,.1,1,1,"H+",.001)["heat_status"],"EXCEEDS_ASSUMED_BUDGET")
 def test_h0(self):
  r=point(1,1,1,100,.1,100,1,"H0",.001);self.assertEqual(r["Hawking_W"],0);self.assertEqual(r["age_window_status"],"WITHIN_REFERENCE")
 def test_eta_zero(self):self.assertEqual(bounds(1,1,1,1,1,0)["minimum_present_mass_heat_kg"],0)
 def test_heat_scale(self):self.assertAlmostEqual(bounds(1,1,1,1,100,1)["minimum_present_mass_heat_kg"],10)
 def test_age_scale(self):self.assertAlmostEqual(bounds(1,1,1,1,8,0)["joint_minimum_present_mass_kg"]/bounds(1,1,1,1,1,0)["joint_minimum_present_mass_kg"],2)
 def test_heat_boundary(self):
  b=bounds(1,1,1,.01,1,1);self.assertEqual(b["dominant_condition"],"HEAT_BUDGET")
  self.assertEqual(point(b["joint_minimum_present_mass_kg"],1,1,1,.01,1,1,"H+",.001)["heat_status"],"NOT_EXCLUDED_BY_HEAT_SCREEN")
 def test_max_f(self):
  r=max_f(1,1,1,1,1,1);self.assertAlmostEqual(r["max_f_half_mass_age_window"],7/3);self.assertEqual(r["max_f_heat"],1)
 def test_max_f_zero(self):self.assertIsNone(max_f(1,1,1,1,1,0)["max_f_heat"])
 def test_outside_not_exclusion(self):
  r=point(1,1,1,100,1,1,1,"H+",.001);self.assertEqual(r["age_window_status"],"OUTSIDE_REFERENCE");self.assertIsNone(r["physical_Earth_exclusion"])
 def test_negative_density(self):self.assertEqual(compensation(100,1,1,1)["status"],"NEGATIVE_CENTER_DENSITY")
 def test_compensated_guard(self):self.assertEqual(compensation(1,10,1,1)["status"],"POSITIVE_DENSITY_SMALL_PERTURBATION_GUARD")
 def test_bad_eta(self):
  with self.assertRaises(ValueError):bounds(1,1,1,1,1,2)
 def test_bad_mass(self):
  with self.assertRaises(ValueError):point(.0001,1,1,1,1,1,1,"H+",.001)
 def test_cls_overlap(self):self.assertEqual(cls_gate(.027,.082),"INCONCLUSIVE_MC")
 def test_cls_below(self):self.assertEqual(cls_gate(.01,.04),"ROBUST_BELOW_THRESHOLD")
 def test_cls_above(self):self.assertEqual(cls_gate(.06,.08),"ROBUST_ABOVE_THRESHOLD")
 def test_cls_touch(self):self.assertEqual(cls_gate(.01,.05),"INCONCLUSIVE_MC")
if __name__=="__main__":unittest.main()
