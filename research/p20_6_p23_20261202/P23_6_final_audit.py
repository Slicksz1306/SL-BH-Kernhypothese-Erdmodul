"""P23.6: audit of conditional Earth/Sun models and reproducibility ledger."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P23_1_accretion as acc
import P23_2_equilibrium as eq
import P23_3_stability as stab
import P23_4_heat_transport as heat
import P23_5_solar_comparison as sun
ROOT=Path(__file__).resolve().parent
PARENT="P23_5_20261202T141212608536Z.json"
PH="c17697ff811a6c668ed193c46b8a4b5e3b31e0490c7a4d0cb5a9a96126507498"
MODULES=sun.MODULES+("P23_5_solar_comparison",)
def budget(m,L):return L*m*m/(gr.ALPHA*gr.C**2)
def growth_fraction(m,a,t):
    # H0 formal fixed reservoir; numerically stable relative increase
    x=a*m*t
    if not 0<=x<1:raise ValueError("outside solution before pole")
    return x/(1-x)
def neutral_comparison(rho,cs,spacing,L):
    x=sun.compare(gr.MZ,rho,cs,spacing,L)
    return dict(accretion_to_emission=x["accretion_to_loss"],spacing_gate=x["spacing_gate"],
      H0_formal_relative_growth_over_solar_age=growth_fraction(gr.MZ,x["bondi_A"],sun.AGE),
      Hplus_isolated_lifetime_s=gr.evap_time(gr.MZ),
      Hplus_steady_heat_fraction_budget_unclipped=budget(gr.MZ,L),
      Hplus_neutral_equilibrium_kg=x["formal_equilibrium_kg"],
      Hplus_equilibrium_mass_eigenvalue_per_s=x["eq_mass_eigenvalue_per_s"])
class Tests(unittest.TestCase):
    def test_budget_earth(self):self.assertTrue(math.isclose(budget(gr.MZ,heat.HEAT),heat.HEAT/heat.P))
    def test_budget_sun(self):self.assertGreater(budget(gr.MZ,sun.LS),1)
    def test_budget_scaling(self):self.assertAlmostEqual(budget(2*gr.MZ,heat.HEAT)/budget(gr.MZ,heat.HEAT),4)
    def test_growth(self):self.assertAlmostEqual(growth_fraction(2,.1,1),.25)
    def test_growth_zero(self):self.assertEqual(growth_fraction(2,0,1),0)
    def test_growth_pole(self):
        with self.assertRaises(ValueError):growth_fraction(2,1,1)
    def test_eq_instability(self):self.assertGreater(4*eq.A*eq.eq_mass(),0)
    def test_h0_no_neutral_eq(self):self.assertGreater(eq.net(gr.MZ,h=0),0)
    def test_lower_not_full_eq(self):
        r,m=stab.lower()
        v=stab.rhs((m,.6,.799),1,1e-12,1e-12)
        self.assertTrue(v[1]<0 and v[2]<0)
    def test_scale_earth(self):self.assertFalse(acc.scales(gr.MZ)["continuum_gate"])
    def test_scale_sun(self):self.assertFalse(neutral_comparison(sun.RHO,sun.CS,sun.plasma()["ion_spacing_m"],sun.LS)["spacing_gate"])
    def test_isolated_age(self):self.assertLess(gr.evap_time(gr.MZ)/sun.AGE,1e-14)
    def test_pulse_energy(self):self.assertTrue(math.isclose(heat.P*gr.evap_time(gr.MZ),heat.E/3))
    def test_thermal_gate(self):self.assertGreater(heat.steady_delta(1e6,300,heat.P),1e9)
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P23_5_solar_comparison.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==298 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    ledger={}
    for phase in ("P21","P22","P23"):
        reports={}
        for name in sorted(inputs):
            if name.startswith(phase+"_") and name.endswith(".json"):
                r=json.loads((ROOT/name).read_text(encoding="utf-8"))
                reports[name]={"new":r["regression"]["P21_new"] if "regression" in r and "P21_new" in r["regression"] else r["tests"].get("new",r["tests"].get("run")),"status":r["status"],"scientific_status":r["scientific_status"]}
        ledger[phase]={"reports":reports,"new":sum(r["new"] for r in reports.values())}
    if [ledger[k]["new"] for k in ("P21","P22","P23")]!=[93,132,73]:raise RuntimeError("ledger")
    earth=neutral_comparison(acc.RHO,acc.CS,acc.scales(gr.MZ)["spacing_m"],heat.HEAT)
    solar=neutral_comparison(sun.RHO,sun.CS,sun.plasma()["ion_spacing_m"],sun.LS)
    result={"status":"TECHNICAL_PASS_P21_P23_SCOPE","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "ledger":ledger,"Earth":earth,"Sun":solar,
      "scientific_gates":{"200TeV_rest_mass_classical_BH":"DOMAIN_FAIL","SM_only_U1X":"ANOMALY_FAIL","reference_bondi_both":"DOMAIN_FAIL","neutral_Hplus_long_lived_isolated":"INCOMPATIBLE_WITH_PLANETARY_AGE_IN_TOY_LAW","Earth_Hplus_steady_full_deposition":"HEAT_BUDGET_FAIL","Sun_Hplus_initial_power":"GLOBAL_LUMINOSITY_BUDGET_NOT_EXCEEDED_NOT_A_SURVIVAL_TEST","charged_lower_mass_only":"CONDITIONAL_ATTRACTOR_NOT_FULL_FIXED_POINT_WITH_LOSSES","H0":"UNDEFINED_MICROPHYSICAL_EMISSION_AND_ABSORPTION_MODEL_NOT_EVIDENCE","H0_Hplus_flavor":"STRUCTURALLY_NONIDENTIFIABLE","actual_central_BH":"NO_DETECTION"},
      "limitations":["Audit uses archived reports and unittest suites, not replay of all expensive prior calculations; 549 historical tests not rerun.",
       "No new experimental data or full physical transport closure. Bondi extrapolation fails at reference mass in both environments. Formal H0 growth is a mathematical diagnostic only.",
       "Hplus fixed neutral emission coefficient, no full greybody spectrum, charge or spin evolution, formation, backreaction or observational likelihood.",
       "Earth budget assumes steady full deposition; transients need transport. Solar luminosity comparison alone cannot establish compatibility. No evidence of actual BH in either core."],
      "tests":{"previous":old.testsRun,"new":new.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":847+new.testsRun},"runtime_s":time.perf_counter()-start}
    s.verify(inputs)
    out=ROOT/("P23_6_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("EARTH",json.dumps(earth));print("SUN",json.dumps(solar))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
