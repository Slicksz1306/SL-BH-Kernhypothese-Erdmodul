import unittest,math
from matching_gr import *
G=6.67430e-11;C=299792458.;H=6.62607015e-34/(2*math.pi);EV=1.602176634e-19
A=H*C**4/(15360*math.pi*G**2);MP=math.sqrt(H*C/G)
def p(r=1e-21,M=50):return pair(r,M,G,C,H,EV,A,1e6*MP)
class Test(unittest.TestCase):
 def test_mass(self):self.assertAlmostEqual(thermals(1e-21,G,C,H,EV)[0],673295.4607500545)
 def test_temperature(self):self.assertAlmostEqual(thermals(1e-21,G,C,H,EV)[1],15.70279324013728,places=7)
 def test_inverse_temp(self):self.assertAlmostEqual(thermals(1e-21,G,C,H,EV)[1]/thermals(2e-21,G,C,H,EV)[1],2)
 def test_massless(self):self.assertAlmostEqual(flux(0),1,places=12)
 def test_series(self):
    for y in (0,.1,1,3,10,50,100):self.assertTrue(math.isclose(flux(y),flux_series(y),rel_tol=1e-8,abs_tol=1e-12))
 def test_monotonic(self):
    x=[flux(i) for i in (0,1,2,3,10,50)]
    self.assertTrue(all(a>b for a,b in zip(x,x[1:])))
 def test_bounds(self):self.assertTrue(0<flux(1)<1)
 def test_negative(self):
    with self.assertRaises(ValueError):flux(-1)
 def test_nonfinite(self):
    with self.assertRaises(ValueError):flux(float("nan"))
 def test_domain(self):
    with self.assertRaises(ValueError):flux(101)
 def test_gravity_scaling(self):self.assertAlmostEqual(gravity(14,G,C,H,EV)["alpha_G"]/gravity(7,G,C,H,EV)["alpha_G"],4)
 def test_no_matching(self):self.assertIsNone(gravity(13,G,C,H,EV)["flavor_changing_vector_matching"])
 def test_H0(self):self.assertEqual(p()["H0"]["Hawking_term_kg_s"],0)
 def test_Hplus(self):self.assertLess(p()["Hplus"]["prior_BB_mass_loss_kg_s"],0)
 def test_no_emission(self):self.assertIsNone(p()["Hplus"]["physical_vector_emission_kg_s"])
 def test_polarization(self):self.assertAlmostEqual(p()["ideal_vector_to_two_polarization_massless_flux_ratio"],1.5*p()["ideal_flux_per_polarization_ratio"])
 def test_mass_guard(self):
    with self.assertRaises(ValueError):p(1e-32)
 def test_no_SL(self):self.assertIsNone(p()["SL_matching"])
if __name__=="__main__":unittest.main()
