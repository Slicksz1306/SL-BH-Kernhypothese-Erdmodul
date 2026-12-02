import unittest,math
from reference import *
K=Constants(6.67430e-11,299792458.,.021764343427178985,3.962839e15,31557600.,13088.48)
class RefTests(unittest.TestCase):
 def test_capture_symmetry(self):self.assertEqual(capture(1,2,100,K),capture(2,1,100,K))
 def test_capture_mass_scaling(self):
  a=capture(1,1,100,K);b=capture(2,2,100,K)
  self.assertAlmostEqual(b["r_p_max_m"]/a["r_p_max_m"],2)
  self.assertAlmostEqual(b["weak_field_capture_annulus_m2"]/a["weak_field_capture_annulus_m2"],4)
 def test_capture_velocity(self):
  a=capture(1,1,10,K);b=capture(1,1,100,K)
  self.assertGreater(a["weak_field_capture_annulus_m2"],b["weak_field_capture_annulus_m2"])
 def test_capture_guard(self):
  with self.assertRaises(ValueError):capture(1,1,.1*K.c,K)
 def test_small_mass(self):
  with self.assertRaises(ValueError):capture(.001,1,10,K)
 def test_capture_near_field(self):self.assertIsNone(capture(1,1,.01*K.c,K)["weak_field_capture_annulus_m2"])
 def test_capture_tidal_fail(self):self.assertEqual(capture(1e30,1e30,100,K)["status"],"LOCAL_TIDAL_GUARD_FAIL")
 def test_inspiral_cut(self):
  rg=K.G*2/K.c**2
  with self.assertRaises(ValueError):inspiral(1,1,1000*rg,6*rg,K)
 def test_inspiral_zero(self):
  a=100*K.G*2/K.c**2;self.assertEqual(inspiral(1,1,a,a,K)["duration_s"],0)
 def test_inspiral_scaling(self):
  a=100*K.G*2/K.c**2
  t=inspiral(1,1,10*a,a,K)["duration_s"];u=inspiral(2,2,20*a,2*a,K)["duration_s"]
  self.assertAlmostEqual(u/t,2)
 def test_inspiral_additive(self):
  a=100*K.G*2/K.c**2
  self.assertAlmostEqual((inspiral(1,1,10*a,2*a,K)["duration_s"]+inspiral(1,1,2*a,a,K)["duration_s"])/inspiral(1,1,10*a,a,K)["duration_s"],1)
 def test_vacuum_half(self):self.assertAlmostEqual(vacuum_mass(1,vacuum_half(1,K),K),.5)
 def test_vacuum_stop(self):self.assertIsNone(vacuum_mass(1,1.01*vacuum_half(1,K),K))
 def test_h0(self):self.assertEqual(vacuum_mass(1,1e30,K,variant="H0"),1)
 def test_recoil_zero(self):self.assertAlmostEqual(recoil_ledger(2,.05,0,K)["rest_mass_final_kg"],1.9)
 def test_recoil_energy(self):self.assertLess(abs(recoil_ledger(2,.05,.01,K)["energy_relative_residual"]),1e-15)
 def test_recoil_forbidden(self):
  with self.assertRaises(ValueError):recoil_ledger(2,.01,.1,K)
 def test_amplitude_SM(self):self.assertEqual(amplitude_ratio(1,1,.1,.1,0,0)["amplitude_abs_central"],1)
 def test_amplitude_sign_degeneracy(self):
  r=amplitude_ratio(1,1,0,0,0,0)
  self.assertEqual(r["real_delta_C10_over_SM_branches"],[[-2,-2],[0,0]])
 def test_amplitude_floor(self):self.assertEqual(amplitude_ratio(1,1,10,1,0,0)["illustrative_rate_envelope"][0],0)
 def test_no_SL_limit(self):self.assertIsNone(amplitude_ratio(1,1,.1,.1,0,0)["SL_coupling_limit"])
 def test_signal_yield(self):self.assertAlmostEqual(signal_yield(100,2,.5,.5,.5),25)
 def test_signal_bad_eff(self):
  with self.assertRaises(ValueError):signal_yield(1,1,1,1,1.1)
 def test_invalid_nonfinite(self):
  with self.assertRaises(ValueError):capture(1,1,float("nan"),K)
 def test_no_merger_time(self):
  a=100*K.G*2/K.c**2;self.assertIsNone(inspiral(1,1,2*a,a,K)["physical_merger_time_s"])
if __name__=="__main__":unittest.main()
