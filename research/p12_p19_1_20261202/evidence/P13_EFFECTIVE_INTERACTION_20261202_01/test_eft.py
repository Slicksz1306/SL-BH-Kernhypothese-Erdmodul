import unittest, math
from eft import *
def example(**kw):
    d=dict(mass_tev=50.,gu=.3,gd=-.4,gs=.1+.2j,gb_d=-.02+.03j,gl=.5,gr=-.2)
    d.update(kw);return VectorEFT(**d)
class P13(unittest.TestCase):
 def test_matrix_symmetric(self):np.testing.assert_allclose(example().ordered_matrix(),example().ordered_matrix().T)
 def test_hermiticity(self):
    a=example().ordered_matrix()
    np.testing.assert_allclose(a[np.ix_(CONJ,CONJ)],a.conj())
 def test_rank_one(self):self.assertEqual(np.linalg.matrix_rank(example().ordered_matrix()),1)
 def test_zero_rank(self):self.assertEqual(np.linalg.matrix_rank(example(gu=0,gd=0,gs=0,gb_d=0,gl=0,gr=0).ordered_matrix()),0)
 def test_sign(self):self.assertAlmostEqual(example().coeff("uR","dR").real,.12/2500)
 def test_diag_factor(self):self.assertAlmostEqual(example().coeff("L2","L2").real,-.25/5000)
 def test_mixing_complex(self):self.assertAlmostEqual(example().coeff("Q23","Q23"),-(.1+.2j)**2/5000)
 def test_conjugate(self):self.assertAlmostEqual(example().coeff("Q32","L2"),example().coeff("Q23","L2").conjugate())
 def test_rank_identity(self):
    e=example();self.assertAlmostEqual(e.coeff("Q23","L2")**2,4*e.coeff("Q23","Q23")*e.coeff("L2","L2"))
 def test_left_only(self):
    w=example(gr=0).wet("s",.246,1/128,-.04);self.assertAlmostEqual(w["delta_C9_EW_tree"],-w["delta_C10_EW_tree"])
 def test_right_only(self):
    w=example(gl=0).wet("s",.246,1/128,-.04);self.assertAlmostEqual(w["delta_C9_EW_tree"],w["delta_C10_EW_tree"])
 def test_vector(self):self.assertEqual(example(gl=.5,gr=.5).wet("s",.246,1/128,-.04)["delta_C10_EW_tree"],0)
 def test_axial(self):self.assertEqual(example(gl=.5,gr=-.5).wet("s",.246,1/128,-.04)["delta_C9_EW_tree"],0)
 def test_neutrino(self):
    w=example().wet("s",.246,1/128,-.04);self.assertEqual(w["kL_TeV^-2"],w["kNu_TeV^-2"])
 def test_flavors(self):self.assertNotEqual(example().wet("s",.246,1/128,-.04)["kL_TeV^-2"],example().wet("d",.246,1/128,-.008)["kL_TeV^-2"])
 def test_no_running(self):self.assertIsNone(example().wet("s",.246,1/128,-.04)["C9_C10_at_mb"])
 def test_invalid_ckm(self):
    with self.assertRaises(ValueError):example().wet("s",.246,1/128,0)
 def test_scale_degeneracy(self):
    e=example();d=example(mass_tev=100,gu=.6,gd=-.8,gs=.2+.4j,gb_d=-.04+.06j,gl=1,gr=-.4)
    np.testing.assert_allclose(e.ordered_matrix(),d.ordered_matrix(),rtol=1e-14)
 def test_decouple(self):
    np.testing.assert_allclose(example(mass_tev=100).ordered_matrix(),example().ordered_matrix()/4)
 def test_dijet_scaling(self):
    e=example();self.assertAlmostEqual(e.dijet(2)["contact_squared_fb"]/e.dijet(1)["contact_squared_fb"],4)
 def test_dijet_mediator_ratio(self):
    r=example().dijet(10);self.assertAlmostEqual(r["exact_over_contact_integrated"],1/1.04)
 def test_dijet_zero(self):self.assertEqual(example(gu=0).dijet(1)["contact_squared_fb"],0)
 def test_dijet_guard(self):
    with self.assertRaises(ValueError):example(mass_tev=30).dijet(13)
 def test_trace(self):
    for s in (1,9,25):
      for z in (-1,-.5,0,.7,1):
       self.assertAlmostEqual(trace_check(s,z,.01)/(.01**2*s*s),1,places=12)
 def test_no_sigma(self):self.assertIsNone(example().dijet(13)["physical_SL_sigma_fb"])
 def test_bad_mass(self):
    with self.assertRaises(ValueError):example(mass_tev=0)
 def test_bad_complex(self):
    with self.assertRaises(ValueError):example(gs=complex(float("nan"),0))
 def test_coupling_guard(self):
    with self.assertRaises(ValueError):example(gl=1.1)
 def test_H0(self):self.assertEqual(paired(1e6,3.96e15,"H0")["Hawking_mass_loss_kg_s"],0)
 def test_Hplus(self):self.assertAlmostEqual(paired(1e6,3.96e15,"H+")["Hawking_mass_loss_kg_s"],-3960.)
 def test_no_total_evolution(self):self.assertIsNone(paired(1e6,3.96e15,"H+")["total_mass_evolution"])
 def test_no_SL_match(self):self.assertIsNone(paired(1e6,3.96e15,"H0")["SL_match"])
if __name__=="__main__":unittest.main()
