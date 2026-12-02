import unittest,math
from geo import *
class T(unittest.TestCase):
 def test_norm(self):self.assertAlmostEqual(quad(lambda r:4*math.pi*r*r*weight(r,10),0,10)[0],1)
 def test_inertia(self):self.assertAlmostEqual(quad(lambda r:-(8*math.pi/3)*r**4*weight(r,10),0,10)[0],inertia(1,10))
 def test_boundary(self):self.assertEqual(weight(10,10),0)
 def test_outside(self):self.assertEqual(delta_g(1,11,10,1),0)
 def test_fraction(self):
  for u in (0,.1,.5,.9,.99):
   self.assertAlmostEqual(remaining(u),1-105/8*(u**3/3-2*u**5/5+u**7/7))
 def test_monotonic(self):self.assertGreater(remaining(.2),remaining(.7))
 def test_guard(self):self.assertGreater(density_guard(1000,1,1),1)
 def test_scaling(self):self.assertAlmostEqual(weight(0,2)/weight(0,1),.125)
 def test_chord_sign(self):self.assertLess(chord_shift(1,10,5,lambda r:10,lambda r:2),0)
 def test_chord_linear(self):
  a=chord_shift(.001,10,5,lambda r:10,lambda r:2);b=chord_shift(.002,10,5,lambda r:10,lambda r:2)
  self.assertAlmostEqual(b/a,2,places=6)
 def test_central_guard(self):
  with self.assertRaises(ValueError):chord_shift(1,10,0,lambda r:10,lambda r:2)
 def test_pressure_linear(self):
  rho=lambda r:10;enc=lambda r:4*math.pi*10*r**3/3
  a=pressure_shift(.001,10,5,1,rho,enc);b=pressure_shift(.002,10,5,1,rho,enc)
  self.assertAlmostEqual(b/a,2,places=5)
if __name__=="__main__":unittest.main()
