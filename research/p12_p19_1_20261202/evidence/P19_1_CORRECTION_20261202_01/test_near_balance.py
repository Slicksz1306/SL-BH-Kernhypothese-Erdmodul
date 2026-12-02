import unittest,math
from decimal import Decimal,localcontext
from scipy.integrate import quad
from balance import *
def case(**kw):
 d=dict(mass=1.,alpha=1.,c=1.,age=100.,a=1.,gross=1e-17,eps=0.,reservoir=1000.)
 d.update(kw);return Scenario(**d)
def independent_positive_time(delta):
 # dz/dt = delta + z*(2+z)*(1+(1+z)^-2)
 # Integrate in log1p(z/delta) coordinates to resolve the small-drift region.
 def f(u):
  z=delta*math.expm1(u)
  return delta*math.exp(u)/(delta+z*(2+z)*(1+1/(1+z)**2))
 return quad(f,0,math.log1p(1/delta),epsabs=1e-11,epsrel=1e-11)[0]
class NearBalance(unittest.TestCase):
 def test_original_counterexample(self):
  r=solve(case(),"H+");self.assertEqual(r["status"],"DOUBLE_MASS_STOP");self.assertAlmostEqual(r["elapsed_s"],independent_positive_time(1e-17),places=7)
 def test_tiny_positive(self):
  for d in (1e-10,1e-17,1e-25,1e-50):
   r=solve(case(gross=d),"H+");self.assertEqual(r["status"],"DOUBLE_MASS_STOP");self.assertAlmostEqual(r["elapsed_s"],independent_positive_time(d),places=7)
 def test_exact_balance(self):
  self.assertEqual(solve(case(gross=0.),"H+")["status"],"AGE_REACHED_EXACT_BALANCE")
 def test_negative_drift(self):
  r=solve(case(a=math.nextafter(1.,0.),gross=0.),"H+");self.assertEqual(r["status"],"HALF_MASS_STOP")
 def test_positive_drift(self):
  r=solve(case(a=math.nextafter(1.,2.),gross=0.),"H+");self.assertEqual(r["status"],"DOUBLE_MASS_STOP")
 def test_compensated_sum(self):
  self.assertEqual(solve(case(),"H+")["initial_net_kg_s"],1e-17)
 def test_small_time(self):
  r=solve(case(age=.01),"H+");self.assertEqual(r["status"],"AGE_REACHED");self.assertGreater(r["initial_net_kg_s"],0.)
 def test_h0_not_changed(self):
  r=solve(case(),"H0");self.assertAlmostEqual(r["elapsed_s"],.5)
 def test_ledger(self):
  self.assertLess(abs(solve(case(),"H+")["relative_ledger_residual"]),1e-9)
 def test_reservoir(self):
  self.assertEqual(solve(case(reservoir=.1),"H+")["status"],"RESERVOIR_STOP")
 def test_convergence(self):
  self.assertAlmostEqual(solve(case(),"H+",rtol=1e-9)["elapsed_s"],solve(case(),"H+",rtol=1e-12)["elapsed_s"],places=7)
if __name__=="__main__":unittest.main()
