"""P23.5: conditional Earth/Sun comparison; not a stellar evolution or existence calculation."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P23_1_accretion as acc
import P23_4_heat_transport as heat
ROOT=Path(__file__).resolve().parent
PARENT="P23_4_20261202T140845022387Z.json"
PH="09970e590383418d3f2c75ea158373cb413c47ec1e9c9a58bf1430576122140f"
MODULES=heat.MODULES+("P23_4_heat_transport",)
M=gr.MZ; G=gr.G; C=gr.C; B=gr.ALPHA
KB=1.380649e-23; E=1.602176634e-19; EPS=8.8541878188e-12
RHO=154000.; CS=505000.; T=1.57e7; X=.34; Y=.66; U=acc.U
LS=3.828e26; LE=47e12; AGE=4.57e9*365.25*86400
MS=1.9884e30; ME=5.9722e24
def plasma(rho=RHO,t=T,x=X):
    if not all(math.isfinite(v) for v in (rho,t,x)) or rho<=0 or t<=0 or not 0<=x<=1:raise ValueError("plasma domain")
    np=rho*x/U; na=rho*(1-x)/(4*U); ne=np+2*na
    ni=np+na; debye=math.sqrt(EPS*KB*t/(E*E*(ne+np+4*na)))
    ai=(3/(4*math.pi*ni))**(1/3)
    return dict(n_H_m3=np,n_He_m3=na,n_e_m3=ne,ion_spacing_m=ni**(-1/3),debye_classical_m=debye,
      particles_per_Debye_sphere=4*math.pi*debye**3*(ni+ne)/3,ion_coupling_unit_charge=E*E/(4*math.pi*EPS*ai*KB*t))
def compare(m,rho,cs,spacing,lum):
    acc.positive(m,rho,cs,spacing,lum)
    a=4*math.pi*rho*G*G/cs**3; rb=G*m/cs**2
    loss=B/m**2; rate=a*m*m; power=loss*C*C
    eq=(B/a)**.25
    return dict(bondi_A=a,bondi_radius_m=rb,bondi_over_spacing=rb/spacing,spacing_gate=rb>100*spacing,
      formal_bondi_kg_s=rate,initial_Hplus_loss_kg_s=loss,accretion_to_loss=rate/loss,
      formal_equilibrium_kg=eq,eq_spacing_ratio=G*eq/(cs**2*spacing),eq_mass_eigenvalue_per_s=4*a*eq,
      H0_formal_growth_timescale_s=1/(a*m),Hplus_initial_power_W=power,power_to_luminosity=power/lum,
      formal_accretion_rest_power_W=rate*C*C,required_steady_deposition_fraction_max=min(1.,lum/power))
def survival_mass(age):
    acc.positive(age);return (3*B*age)**(1/3)
class Tests(unittest.TestCase):
    def test_charge_neutrality(self):
        p=plasma();self.assertAlmostEqual(p["n_e_m3"]/(p["n_H_m3"]+2*p["n_He_m3"]),1)
    def test_mass_density(self):
        p=plasma();self.assertTrue(math.isclose(U*(p["n_H_m3"]+4*p["n_He_m3"]),RHO))
    def test_ion_spacing(self):
        p=plasma();self.assertTrue(math.isclose(p["ion_spacing_m"]**3*(p["n_H_m3"]+p["n_He_m3"]),1))
    def test_debye_scaling(self):self.assertAlmostEqual(plasma(t=4*T)["debye_classical_m"]/plasma()["debye_classical_m"],2)
    def test_density_scaling(self):self.assertAlmostEqual(plasma(rho=8*RHO)["ion_spacing_m"]/plasma()["ion_spacing_m"],.5)
    def test_bondi_match(self):
        a=compare(M,acc.RHO,acc.CS,acc.scales(M)["spacing_m"],LE)
        self.assertTrue(math.isclose(a["formal_bondi_kg_s"],acc.bondi(M)))
    def test_environment_independent_toy_loss(self):
        a=compare(M,RHO,CS,plasma()["ion_spacing_m"],LS)
        b=compare(M,acc.RHO,acc.CS,acc.scales(M)["spacing_m"],LE)
        self.assertEqual(a["initial_Hplus_loss_kg_s"],b["initial_Hplus_loss_kg_s"])
    def test_solar_gate(self):self.assertFalse(compare(M,RHO,CS,plasma()["ion_spacing_m"],LS)["spacing_gate"])
    def test_equilibrium(self):
        p=compare(M,RHO,CS,plasma()["ion_spacing_m"],LS);m=p["formal_equilibrium_kg"]
        self.assertTrue(math.isclose(p["bondi_A"]*m*m,B/m**2))
        self.assertGreater(p["eq_mass_eigenvalue_per_s"],0)
    def test_survival(self):self.assertTrue(math.isclose(gr.evap_time(survival_mass(AGE)),AGE))
    def test_survival_scaling(self):self.assertAlmostEqual(survival_mass(8*AGE)/survival_mass(AGE),2)
    def test_energy_ratio(self):
        p=compare(M,RHO,CS,plasma()["ion_spacing_m"],LS)
        self.assertTrue(math.isclose(p["Hplus_initial_power_W"],M*C*C/(3*gr.evap_time(M))))
    def test_invalid(self):
        with self.assertRaises(ValueError):plasma(x=2)
        with self.assertRaises(ValueError):survival_mass(0)
    def test_formal_growth(self):
        p=compare(M,RHO,CS,plasma()["ion_spacing_m"],LS)
        self.assertTrue(math.isclose(p["formal_bondi_kg_s"]*p["H0_formal_growth_timescale_s"],M))
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P23_4_heat_transport.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==284 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    pl=plasma();earth=compare(M,acc.RHO,acc.CS,acc.scales(M)["spacing_m"],LE)
    sun=compare(M,RHO,CS,pl["ion_spacing_m"],LS)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "reference":{"mass_kg":M,"rs_m":gr.rs(M),"solar_age_s":AGE,"solar_rho_kg_m3":RHO,"solar_cs_m_s":CS,"solar_T_K":T,"solar_X_assumed":X,"solar_Y_assumed":Y,"solar_luminosity_W":LS,"Earth_heat_W":LE},
      "plasma":pl,"Earth":earth,"Sun":sun,"comparison":{"density_ratio":RHO/acc.RHO,"sound_speed_ratio":CS/acc.CS,"solar_to_earth_formal_bondi":sun["formal_bondi_kg_s"]/earth["formal_bondi_kg_s"],
      "reference_lifetime_s":gr.evap_time(M),"isolated_toy_mass_for_solar_age_kg":survival_mass(AGE),"isolated_toy_mass_for_solar_age_rs_m":gr.rs(survival_mass(AGE)),
      "M0_over_solar_mass":M/MS,"M0_over_earth_mass":M/ME,"complete_rest_energy_over_solar_luminosity_s":M*C*C/LS},
      "H0_Hplus":{"H0":"thermal emission omitted, absorption unknown; no lifetime inferred","Hplus":"same isolated neutral toy law, no balance shown for reference object in either environment"},
      "limitations":["Model S central rho, cs, T; H/He mass fractions illustrative, metals neglected. Classical Debye diagnostic not a full plasma equation of state; no screening or collisional absorption calculated.",
      "Both reference Bondi radii below particle spacing; formal rates not upper bounds. Continuum gate arbitrary necessary diagnostic, not measured Knudsen number. No stellar evolution or Earth solid transport.",
      "Neutral Schwarzschild emission coefficient fixed from P21.4; no greybody species, evaporation endpoint, accretion feedback or charge/spin. Age mass only isolated toy law, not observational PBH bound.",
      "Solar luminosity ratio not a direct exclusion, solar models and neutrino/helioseismic data needed. Solar luminosity and Earth heat are different budgets. No evidence of actual central BH.",
      "549 pre-P21 tests not rerun. Regression of unittest suites, not replay of all historical numerical main calculations."],
      "sources":{"Model_S_overview":"https://academic.oup.com/edited-volume/61879/chapter/547555633","IAU":"https://doi.org/10.3847/0004-6256/152/2/41","solar_age":"https://doi.org/10.1051/0004-6361/202140769","solar_BH_models":"https://arxiv.org/abs/2312.06782","adaptive_accretion":"https://doi.org/10.1007/s10509-024-04270-1"},
      "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":833+new.testsRun},"runtime_s":time.perf_counter()-start}
    s.verify(inputs)
    out=ROOT/("P23_5_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    for k in ("plasma","Earth","Sun","comparison"):print(k,json.dumps(report[k]))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
