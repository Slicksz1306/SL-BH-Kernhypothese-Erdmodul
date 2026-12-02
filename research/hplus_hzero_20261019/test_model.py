import math
import unittest
from model import (Reference, scales, time_to_fraction, vacuum_exact, hzero_exact,
                   equilibrium, earth_prediction, dimensions, MP, G, C, HBAR, KB, A_BB)


class PhysicsReferenceTests(unittest.TestCase):
    def test_dimensions(self):
        self.assertEqual(dimensions(), {'P_H':(1,2,-3,0),'Mdot':(1,0,-1,0),
                         'T_H':(0,0,0,1),'r_s':(0,1,0,0),'alpha':(3,0,-1,0)})

    def test_blackbody_coefficient_independent_derivation(self):
        m=1e11
        t=scales(m)['temperature_K']
        sigma=math.pi**2*KB**4/(60*HBAR**3*C**2)
        power=sigma*4*math.pi*(2*G*m/C**2)**2*t**4
        self.assertAlmostEqual(power/(A_BB/m**2),1,places=14)

    def test_scale_laws(self):
        a,b=scales(1e11),scales(2e11)
        self.assertEqual(b['rs_m']/a['rs_m'],2)
        self.assertEqual(b['temperature_K']/a['temperature_K'],0.5)
        self.assertEqual(b['power_BB_W']/a['power_BB_W'],0.25)
        self.assertAlmostEqual(time_to_fraction(2e11,.5,1)/time_to_fraction(1e11,.5,1),8)

    def test_hzero_vacuum_exact_constant(self):
        rows=Reference(1e11,0,1).solve('H0')
        self.assertTrue(all(row[1:]==(1.0,0.0,0.0) for row in rows))

    def test_pair_only_hawking_switch(self):
        model=Reference(1e11,.25,2)
        a,b=model.rhs((1.3,0,0),'H+'),model.rhs((1.3,0,0),'H0')
        self.assertEqual(a[1],b[1]); self.assertEqual(b[2],0)
        self.assertAlmostEqual(b[0]-a[0],2/1.3**2)

    def test_rk4_convergence_against_vacuum_exact(self):
        model=Reference(1e11,0,1); exact=vacuum_exact(.2,1)
        errors=[abs(model.solve('H+',steps=n)[-1][1]-exact) for n in (20,40,80)]
        self.assertGreater(errors[0]/errors[1],12)
        self.assertGreater(errors[1]/errors[2],12)
        self.assertLess(errors[-1],1e-9)

    def test_hzero_supply_analytic_control(self):
        for beta in (.25,1,2):
            self.assertAlmostEqual(Reference(1e11,beta,1).solve('H0')[-1][1],
                                   hzero_exact(.2,beta),places=10)

    def test_conservative_energy_ledger(self):
        for beta in (0,.25,1,2):
            for hyp in ('H+','H0'):
                for _,x,ein,eh in Reference(1e11,beta,1).solve(hyp):
                    self.assertLess(abs(x+eh-ein-1),2e-14)

    def test_equilibrium_is_repelling(self):
        x,slope=equilibrium(1,1)
        self.assertEqual(x,1);self.assertGreater(slope,0)
        model=Reference(1e11,1,1)
        self.assertLess(model.solve('H+',end=.1,x0=.99)[-1][1],.99)
        self.assertGreater(model.solve('H+',end=.1,x0=1.01)[-1][1],1.01)

    def test_invalid_inputs_and_domain(self):
        for m in (0,-1,math.inf,math.nan,MP):
            with self.assertRaises(ValueError): scales(m)
        for beta in (-1,math.inf,math.nan):
            with self.assertRaises(ValueError): Reference(1e11,beta,1)
        for f in (0,-1,math.nan):
            with self.assertRaises(ValueError): Reference(1e11,0,f)
        with self.assertRaises(ValueError): Reference(1e11,0,1).solve('H?')
        with self.assertRaises(ValueError): Reference(1e11,0,1).solve('H+',steps=0)
        with self.assertRaises(ValueError): Reference(1e11,0,1).solve('H+',end=.34)
        for x0 in (.49, 2.01):
            with self.assertRaises(ValueError): Reference(1e11,0,1).solve('H0',x0=x0)
        with self.assertRaises(ValueError): time_to_fraction(1e11,0,1)

    def test_earth_missing_is_not_zero(self):
        result=earth_prediction()
        self.assertEqual(result['status'],'UNDEFINED')
        self.assertIsNone(result['capture_cross_section'])
        self.assertIsNone(result['mass_curve'])


if __name__=='__main__': unittest.main()
