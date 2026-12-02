import unittest,math
from balance import *
def case(**kw):
 d=dict(mass=1.,alpha=1.,c=1.,age=100.,a=0.,gross=0.,eps=.05,reservoir=1000.)
 d.update(kw);return Scenario(**d)
class Test(unittest.TestCase):
 def test_vacuum_h0(self):self.assertEqual(solve(case(),"H0")["mass_kg"],1)
 def test_vacuum_hp(self):
  r=solve(case(),"H+");self.assertEqual(r["status"],"HALF_MASS_STOP");self.assertAlmostEqual(r["elapsed_s"],7/24)
 def test_h0_accretion(self):
  r=solve(case(a=.1),"H0");self.assertEqual(r["status"],"DOUBLE_MASS_STOP");self.assertAlmostEqual(r["elapsed_s"],5)
 def test_h0_age(self):self.assertAlmostEqual(solve(case(a=.001,age=10),"H0")["mass_kg"],1/.99)
 def test_merger_only(self):
  r=solve(case(gross=.1,eps=.2),"H0");self.assertAlmostEqual(r["elapsed_s"],12.5);self.assertAlmostEqual(r["GW_loss_equiv_kg"],.25)
 def test_reservoir(self):
  r=solve(case(gross=.1,reservoir=.2),"H0");self.assertEqual(r["status"],"RESERVOIR_STOP");self.assertAlmostEqual(r["gross_reservoir_used_kg"],.2)
 def test_equilibrium(self):
  r=solve(case(a=1),"H+");self.assertEqual(r["status"],"AGE_REACHED_EXACT_BALANCE");self.assertEqual(r["mass_kg"],1)
 def test_equilibrium_exhaustion(self):self.assertEqual(solve(case(a=1,reservoir=1),"H+")["elapsed_s"],1)
 def test_perturb_down(self):self.assertEqual(solve(case(a=.999999),"H+")["status"],"HALF_MASS_STOP")
 def test_perturb_up(self):self.assertEqual(solve(case(a=1.000001),"H+")["status"],"DOUBLE_MASS_STOP")
 def test_eq_derivative(self):self.assertAlmostEqual(equilibrium(1,0,1)["derivative_s^-1"],4)
 def test_eq_j(self):self.assertAlmostEqual(equilibrium(0,1,1)["mass_kg"],1)
 def test_eq_mixed(self):
  m=equilibrium(2,3,4)["mass_kg"];self.assertAlmostEqual(2*m*m+3,4/m**2)
 def test_ledger(self):
  for h in ("H0","H+"):
   r=solve(case(a=.7,gross=.3),"H+" if h=="H+" else "H0")
   self.assertLess(abs(r["relative_ledger_residual"]),1e-9)
 def test_heat(self):self.assertAlmostEqual(thermal(case(gross=2,eps=.5,etaH=.5,etaGW=.1),1,"H+")["conditional_deposition_W"],.6)
 def test_heat_h0(self):self.assertEqual(thermal(case(),1,"H0")["Hawking_W"],0)
 def test_empty(self):self.assertEqual(solve(case(a=1,reservoir=0),"H+")["elapsed_s"],0)
 def test_bad_variant(self):
  with self.assertRaises(ValueError):solve(case(),"X")
 def test_bad_fraction(self):
  with self.assertRaises(ValueError):case(eps=2)
 def test_bounds(self):self.assertAlmostEqual(bounds(1,1,1,1,1)["vacuum_half_time_s"],7/24)
 def test_convergence(self):
  a=solve(case(a=.9,gross=.01),"H+",rtol=1e-9);b=solve(case(a=.9,gross=.01),"H+",rtol=1e-12)
  self.assertAlmostEqual(a["elapsed_s"],b["elapsed_s"],places=7)
if __name__=="__main__":unittest.main()
