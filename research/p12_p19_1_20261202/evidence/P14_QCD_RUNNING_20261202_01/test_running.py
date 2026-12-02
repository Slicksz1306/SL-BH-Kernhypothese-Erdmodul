import unittest,math
from running import *
class T(unittest.TestCase):
 def test_anchor(self):self.assertAlmostEqual(alpha(MZ),ASZ)
 def test_ir(self):self.assertGreater(alpha(MB),ASZ)
 def test_uv(self):self.assertLess(alpha(5e4),ASZ)
 def test_top_continuity(self):self.assertAlmostEqual(alpha(MT*(1+1e-12)),alpha(MT),places=12)
 def test_beta(self):self.assertAlmostEqual(beta0(5),23/3);self.assertEqual(beta0(6),7)
 def test_inverse(self):self.assertAlmostEqual(alpha_step(alpha_step(.118,91,173,5),173,91,5),.118)
 def test_identity(self):self.assertEqual(evolution(MT,MT),1)
 def test_composition(self):self.assertAlmostEqual(evolution(50000),evolution(50000,MT)*evolution(MT))
 def test_vll(self):self.assertAlmostEqual(evolution(MT),(alpha(MT)/alpha(MB))**(6/23))
 def test_ode(self):
    for M in (100,173,1000,30000,50000,100000):
     a,u=numerical(M);self.assertAlmostEqual(a,alpha(MB),places=11);self.assertAlmostEqual(u,evolution(M),places=11)
 def test_domain(self):
    with self.assertRaises(ValueError):evolution(1)
 def test_zero(self):self.assertEqual(mixing(50,0,5.3,.25,17)["M12_NP_abs_GeV"],0)
 def test_phase(self):self.assertAlmostEqual(mixing(50,.2j,5.3,.25,17)["M12_NP_abs_GeV"],mixing(50,.2,5.3,.25,17)["M12_NP_abs_GeV"])
 def test_square(self):self.assertAlmostEqual(mixing(50,.2,5.3,.25,17)["M12_NP_abs_GeV"]/mixing(50,.1,5.3,.25,17)["M12_NP_abs_GeV"],4)
 def test_cap(self):
    r=mixing(50,0,5.3,.25,17);s=mixing(50,r["necessary_abs_g_cap"],5.3,.25,17)
    self.assertAlmostEqual(s["M12_NP_abs_GeV"]/s["necessary_NP_cap_GeV"],1)
 def test_triangle(self):self.assertAlmostEqual(mixing(50,0,5.3,.25,17)["necessary_NP_cap_GeV"]/mixing(50,0,5.3,.25,17)["M12_observed_abs_GeV"],1/3)
 def test_no_limit(self):self.assertIsNone(mixing(50,.1,5.3,.25,17)["official_model_limit"])
 def test_invalid_h(self):
    with self.assertRaises(ValueError):mixing(50,.1,5.3,.25,17,1)
if __name__=="__main__":unittest.main()
