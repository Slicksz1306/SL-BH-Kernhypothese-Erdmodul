import unittest,math
from paired import *
K=Constants(6.67430e-11,299792458.,3.962839e15,.02176434)
M1=673295.;M2=541331.
class Test(unittest.TestCase):
 def test_half(self):self.assertAlmostEqual(mass_factor(M1,half_time(M1,K),K,1),.5)
 def test_zero_loss(self):self.assertEqual(mass_factor(M1,1e30,K,0),1)
 def test_small_loss(self):self.assertGreater(loss_fraction(M1,1e-20,K,1),0)
 def test_h0(self):
  r=orbit(M1,M2,1e-12,K,"H0");self.assertEqual(r["H_loss_J"],0);self.assertEqual(r["m1_kg"],M1)
 def test_tight_pair(self):
  a=1e-15;r=orbit(M1,M2,a,K,"H0");s=orbit(M1,M2,a,K,"H+")
  self.assertEqual(s["status"],"WEAK_FIELD_CUTOFF");self.assertAlmostEqual(s["t_s"]/r["t_s"],1,places=5)
 def test_wide_pair(self):
  r=orbit(M1,M2,1e-12,K,"H+");self.assertEqual(r["status"],"HALF_MASS_STOP");self.assertGreater(r["a_m"],1e-12)
 def test_symmetry(self):
  r=orbit(M1,M2,1e-13,K,"H+");s=orbit(M2,M1,1e-13,K,"H+")
  self.assertAlmostEqual(r["t_s"]/s["t_s"],1)
 def test_unequal_half(self):self.assertAlmostEqual(orbit(M1,M2,1e-12,K,"H+")["m2_kg"]/M2,.5)
 def test_equal_analytic(self):self.assertEqual(orbit(M1,M1,1e-12,K,"H+")["status"],"HALF_MASS_STOP")
 def test_convergence(self):
  r=orbit(M1,M2,7e-14,K,"H+",n=256);s=orbit(M1,M2,7e-14,K,"H+",n=512)
  self.assertEqual(r["status"],s["status"]);self.assertAlmostEqual(r["t_s"]/s["t_s"],1,places=7)
 def test_guard(self):self.assertEqual(orbit(M1,M2,1,K,"H+")["status"],"ADIABATIC_GUARD_FAIL")
 def test_initial_cutoff(self):
  with self.assertRaises(ValueError):orbit(M1,M2,1e-22,K,"H0")
 def test_planck_guard(self):
  with self.assertRaises(ValueError):orbit(1e-23,1e-23,1e-12,K,"H+")
 def test_bad_variant(self):
  with self.assertRaises(ValueError):orbit(M1,M2,1e-12,K,"bad")
 def test_critical(self):
  a=critical_a(M1,M2,K);M=M1+M2
  gw=64/5*K.G**3*M1*M2*M/(K.c**5*a**3)
  loss=a*K.alpha*(1/M1**2+1/M2**2)/M
  self.assertAlmostEqual(gw/loss,1)
 def test_scaling(self):
  t,s=scale_times([3,4,5],2,10,.1,K,2);self.assertAlmostEqual(t[2],2*s);self.assertAlmostEqual(s,1/11)
 def test_no_physical_merger(self):self.assertIsNone(orbit(M1,M2,1e-15,K,"H+")["physical_merger"])
if __name__=="__main__":unittest.main()
