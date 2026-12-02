import unittest,math
from transition import *
G=6.67430e-11;C=299792458.;A=3.962839e15;M1=746502.;M2=600089.
class T(unittest.TestCase):
 def test_equal_analytic(self):
    # integrand (1-.875x)^(7/3) for lambda=1
    self.assertAlmostEqual(quadrature(1,1,1), (1-.125**(10/3))/(.875*(10/3)),places=13)
 def test_zero(self):self.assertEqual(quadrature(0,M1,M2),0)
 def test_swap(self):self.assertEqual(quadrature(1,M1,M2),quadrature(1,M2,M1))
 def test_convergence(self):self.assertAlmostEqual(quadrature(1,M1,M2,64),quadrature(1,M1,M2,128),places=13)
 def test_boundary_bracket(self):
    b=boundary(M1,M2,G,C,A);a=b["a_crit_m"]
    self.assertEqual(independent_event(a*.999,M1,M2,G,C,A)["status"],"WEAK_FIELD_CUTOFF")
    self.assertEqual(independent_event(a*1.001,M1,M2,G,C,A)["status"],"HALF_MASS_STOP")
 def test_boundary_ambiguous(self):
    a=boundary(M1,M2,G,C,A)["a_crit_m"]
    self.assertEqual(independent_event(a,M1,M2,G,C,A)["status"],"NUMERIC_BOUNDARY_UNRESOLVED")
 def test_short(self):
    a=1e-15;K=256/5*G**3*M1*M2*(M1+M2)/C**5
    self.assertAlmostEqual(independent_event(a,M1,M2,G,C,A)["t_s"]/(a**4/K),1,places=6)
 def test_factor(self):
    a=boundary(M1,M2,G,C,A)["a_crit_m"]
    b=boundary(M1,M2,G,C,A,100)["a_crit_m"]
    self.assertAlmostEqual(a/b,100**.25,places=12)
 def test_mass_scaling(self):
    a=boundary(M1,M2,G,C,A)["a_crit_m"]
    b=boundary(2*M1,2*M2,G,C,A)["a_crit_m"]
    self.assertAlmostEqual(b/a,2**1.5,places=12)
 def test_alternate_closure(self):self.assertLess(boundary(M1,M2,G,C,A,lam=3)["a_crit_m"],boundary(M1,M2,G,C,A)["a_crit_m"])
 def test_monotonic(self):self.assertGreater(boundary(M1,M2,G,C,A)["monotonic_derivative_lower_m4"],0)
 def test_half(self):self.assertAlmostEqual(factors(1,M1,M2)[1],.5)
 def test_bad(self):
    with self.assertRaises(ValueError):boundary(M1,M2,G,C,A,0)
 def test_cut(self):
    with self.assertRaises(ValueError):independent_event(1e-22,M1,M2,G,C,A)
if __name__=="__main__":unittest.main()
