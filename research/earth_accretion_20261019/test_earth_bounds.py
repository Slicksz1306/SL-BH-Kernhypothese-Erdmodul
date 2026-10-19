"""Tests target units, sign, domain, discontinuities and false physical closure."""
import math
import unittest
import earth_bounds as e


class EarthBoundsTests(unittest.TestCase):
    def test_density_unit_conversion(self):
        self.assertAlmostEqual(e.density(0),13088.48,places=8)

    def test_icb_one_sided_values(self):
        self.assertEqual(e.density(1221500,'inner'),12763.60)
        self.assertEqual(e.density(1221500,'outer'),12166.34)

    def test_enclosed_mass_small_radius_and_continuity(self):
        m=e.enclosed_mass(1)
        self.assertIsNotNone(m)
        self.assertAlmostEqual(m/(4*math.pi*13088.48/3),1,places=8)
        a,b=e.enclosed_mass(1221500-1),e.enclosed_mass(1221500+1)
        self.assertLess((b-a)/a,1e-5)
        self.assertEqual(e.enclosed_mass(0),0)

    def test_growth_bound_solves_prescribed_growth(self):
        # M0=2, T=5, delta=1/4 => a=1/50; not an Earth capture rate.
        value=e.growth_limit(2,5,.25)
        self.assertIsNotNone(value)
        self.assertAlmostEqual(value,.02)

    def test_hzero_unchanged_and_hplus_decreases(self):
        pair=e.vacuum_pair(5e11,1e15)
        self.assertIsNotNone(pair)
        self.assertEqual(pair['H0_mass_kg'],5e11)
        self.assertLess(pair['Hplus_mass_kg'],5e11)
        self.assertGreater(pair['Hplus_mass_kg'],2.5e11)

    def test_vacuum_stops_without_declaring_destruction(self):
        pair=e.vacuum_pair(1e8,1e17)
        self.assertIsNotNone(pair)
        self.assertIsNone(pair['Hplus_mass_kg'])
        self.assertEqual(pair['Hplus_status'],'UNDEFINED_OUTSIDE_HALF_MASS_WINDOW')

    def test_small_loss_not_erased_by_cancellation(self):
        pair=e.vacuum_pair(1e15,1)
        self.assertIsNotNone(pair)
        self.assertGreater(pair['Hplus_loss_kg'],0)
        self.assertAlmostEqual(pair['Hplus_loss_kg']/3.962839079029602e-15,1,places=12)

    def test_deposition_not_total_emission(self):
        self.assertEqual(e.deposited_power(1e11,0),0)
        self.assertAlmostEqual(e.deposited_power(1e11,.1)/3.5616221447784956e9,1)

    def test_smooth_compensation_normalization(self):
        self.assertEqual(e.compensated_fraction(0,10),0)
        self.assertEqual(e.compensated_fraction(10,10),1)
        self.assertEqual(e.compensated_fraction(20,10),1)
        self.assertAlmostEqual(e.compensated_fraction(5,10),0.3974609375)

    def test_external_gravity_cancels(self):
        self.assertEqual(e.gravity_change(1e11,1e5,1e4),0)
        self.assertEqual(e.gravity_change(0,1e5,1e4),0)

    def test_inertia_redistribution_sign(self):
        value=e.inertia_change(9,3)
        self.assertIsNotNone(value)
        self.assertAlmostEqual(value,-18)

    def test_no_physical_pass_from_reference(self):
        result=e.physical_status()
        self.assertIsNotNone(result)
        self.assertEqual(result['H0'],'UNDEFINED')
        self.assertEqual(result['H+'],'UNDEFINED')
        self.assertIsNone(result['physical_accretion_kg_s'])

    def test_invalid_domains_rejected(self):
        cases=[(e.density,(-1,)),(e.density,(3480001,)),
               (e.density,(0,'guess')),(e.enclosed_mass,(math.nan,)),
               (e.growth_limit,(1,0,.1)),(e.growth_limit,(1,1,-1)),
               (e.vacuum_pair,(1e11,-1)),(e.vacuum_pair,(1e11,1,0)),
               (e.deposited_power,(1e11,1.1)),(e.deposited_power,(1e11,math.nan)),
               (e.compensated_fraction,(1,0)),(e.gravity_change,(1,0,10))]
        for fn,args in cases:
            with self.subTest(fn=fn.__name__,args=args), self.assertRaises(ValueError):fn(*args)


if __name__=='__main__':unittest.main()
