import unittest, math
from merger_bounds import *
K=Constants(6.67430e-11,299792458.,1.054571817e-34,2.176434e-8,1.616255e-35,0.02176434,47e12)
class MergerTests(unittest.TestCase):
 def test_equal_nonspin_bound(self):self.assertAlmostEqual(max_loss(1,0,0,0),1-1/math.sqrt(2))
 def test_spin_factor_limits(self):self.assertEqual((factor(0),factor(1),factor(-1)),(1,.5,.5))
 def test_spin_symmetry(self):self.assertEqual(factor(.6),factor(-.6))
 def test_area_equal_no_loss(self):self.assertEqual(area_ratio(1,0,0,0,0),2)
 def test_reference(self):self.assertGreater(area_ratio(1,0,0,.686,.048),1)
 def test_boundary(self):
  for q in (.01,.1,.5,1):
   for f in (0,.5,.9):
    e=max_loss(q,0,0,f)
    if e>=0:self.assertAlmostEqual(area_ratio(q,0,0,f,e),1)
 def test_negative_bound(self):self.assertLess(max_loss(.01,0,0,1),0)
 def test_invalid_inputs(self):
  for x in (0,-1,float("nan"),float("inf"),True,1.01):
   with self.assertRaises(ValueError):fractions(x)
  for x in (1.01,-1.01,float("nan"),True):
   with self.assertRaises(ValueError):factor(x)
  for x in (-.1,1,float("inf"),True):
   with self.assertRaises(ValueError):area_ratio(1,0,0,0,x)
 def test_area_violation(self):
  with self.assertRaises(ValueError):scales(1,1,0,0,0,.5,K)
 def test_planck_guard(self):
  with self.assertRaises(ValueError):scales(energy_mass_tev(14,K),1,0,0,0,.048,K)
 def test_small_secondary_guard(self):
  with self.assertRaises(ValueError):scales(1,.001,0,0,0,.048,K)
 def test_energy_closure(self):
  for m in (1,1e6,1e12,1e30):
   self.assertLess(abs(scales(m,1,0,0,.686,.048,K)["mass_energy_relative_residual"]),1e-15)
 def test_scale_invariance(self):
  self.assertEqual(scales(1,1,0,0,.686,.048,K)["area_ratio"],scales(1e30,1,0,0,.686,.048,K)["area_ratio"])
 def test_radius_inverse(self):
  m=radius_mass(1e-21,K);self.assertAlmostEqual(2*K.G*m/K.c**2/1e-21,1)
 def test_heat_bound(self):
  self.assertIsNone(heat_rate_bound(1e20,0,47e12))
  self.assertAlmostEqual(heat_rate_bound(1e20,.1,47e12),4.7e-6)
 def test_no_physical_rates(self):
  r=scales(1,1,0,0,.686,.048,K)
  self.assertIsNone(r["physical_merger_rate_s"]);self.assertIsNone(r["physical_heat_deposition_W"])
 def test_no_radiation(self):
  r=scales(1,1,0,0,0,0,K);self.assertEqual(r["mf_kg"],1);self.assertEqual(r["radiated_energy_J"],0)
if __name__=="__main__":unittest.main()
