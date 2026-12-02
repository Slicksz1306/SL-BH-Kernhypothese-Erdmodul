"""P23.1: Earth core length-scale audit and conditional absorption benchmarks."""
import json, math, time, unittest
from pathlib import Path
from datetime import datetime, timezone
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
ROOT=Path(__file__).resolve().parent
PARENT="P22_6_20261202T135415616002Z.json"
PH="9a070ad6d461f52044ab3389a16c070d1ec6e6f310a3ff0708d4ac7c3ae97962"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics","P22_3_rge","P22_4_clfv","P22_5_curvature_state","P22_6_final_audit")
RHO=13100.; VP=11300.; VS=3700.; U=1.66053906660e-27; MFE=55.845*U
G,C,H=gr.G,gr.C,gr.HBAR
CS=math.sqrt(VP**2-4*VS**2/3)
def positive(*x):
    if not all(math.isfinite(v) and v>0 for v in x):raise ValueError("positive finite parameters required")
def scales(m,rho=RHO,cs=CS,particle=MFE):
    positive(m,rho,cs,particle)
    n=rho/particle; spacing=n**(-1/3); rb=G*m/cs**2
    return dict(rs_m=gr.rs(m),bondi_radius_m=rb,spacing_m=spacing,number_density_m3=n,
      bondi_over_spacing=rb/spacing,mean_atoms_in_bondi_sphere=4*math.pi*n*rb**3/3,
      continuum_gate=rb>100*spacing,spacing_mass_kg=spacing*cs**2/G)
def bondi(m,rho=RHO,cs=CS,lam=1.):
    positive(m,rho,cs,lam)
    return 4*math.pi*lam*rho*(G*m)**2/cs**3
def ballistic(m,v,rho=RHO):
    positive(m,v,rho)
    if v>=.01*C:raise ValueError("nonrelativistic benchmark")
    b=2*gr.rs(m)*C/v
    return dict(bcrit_m=b,sigma_m2=math.pi*b*b,rate_kg_s=rho*v*math.pi*b*b)
def scalar_abs(m,particle,v,rho=RHO):
    positive(m,particle,v,rho)
    if v>=C:raise ValueError("subluminal velocity required")
    beta=v/C; mu=G*m*particle/(H*C); freq=mu/math.sqrt(1-beta**2)
    if freq>.01:raise ValueError("outside illustrative low-frequency gate")
    x=2*math.pi*mu*(1+beta**2)/(beta*math.sqrt(1-beta**2))
    factor=x/(-math.expm1(-x))
    area=4*math.pi*gr.rs(m)**2
    sigma=area/beta*factor
    return dict(beta=beta,Momega=freq,critical_beta=2*math.pi*mu,coulomb_factor=factor,
      reduced_deBroglie_m=H*math.sqrt(1-beta**2)/(particle*v),sigma_m2=sigma,rate_kg_s=rho*v*sigma)
class Tests(unittest.TestCase):
    def test_bulk_sound(self):self.assertAlmostEqual(CS**2+4*VS**2/3,VP**2,places=6)
    def test_spacing(self):self.assertTrue(math.isclose(scales(gr.MZ)["spacing_m"]**3,MFE/RHO))
    def test_bondi_radius_scaling(self):self.assertAlmostEqual(scales(2*gr.MZ)["bondi_radius_m"]/scales(gr.MZ)["bondi_radius_m"],2)
    def test_bondi_scaling(self):self.assertAlmostEqual(bondi(2*gr.MZ)/bondi(gr.MZ),4)
    def test_bondi_sound(self):self.assertAlmostEqual(bondi(gr.MZ,cs=CS/2)/bondi(gr.MZ),8)
    def test_continuum_gate(self):self.assertFalse(scales(gr.MZ)["continuum_gate"])
    def test_spacing_mass(self):
        a=scales(gr.MZ);self.assertAlmostEqual(scales(a["spacing_mass_kg"])["bondi_over_spacing"],1)
    def test_ballistic_velocity(self):self.assertAlmostEqual(ballistic(gr.MZ,1000)["rate_kg_s"]/ballistic(gr.MZ,2000)["rate_kg_s"],2)
    def test_ballistic_mass(self):self.assertAlmostEqual(ballistic(2*gr.MZ,1000)["sigma_m2"]/ballistic(gr.MZ,1000)["sigma_m2"],4)
    def test_quantum_limit(self):
        a=scalar_abs(gr.MZ,1e-40,1e4)
        self.assertAlmostEqual(a["sigma_m2"]*a["beta"]/(4*math.pi*gr.rs(gr.MZ)**2),1,places=8)
    def test_quantum_low_v(self):
        a=scalar_abs(gr.MZ,MFE,100)
        self.assertTrue(math.isclose(a["coulomb_factor"],a["critical_beta"]/a["beta"],rel_tol=1e-10))
    def test_quantum_scale(self):self.assertGreater(scalar_abs(gr.MZ,MFE,1000)["reduced_deBroglie_m"],gr.rs(gr.MZ))
    def test_domains(self):
        with self.assertRaises(ValueError):bondi(-1)
        with self.assertRaises(ValueError):ballistic(gr.MZ,C)
        with self.assertRaises(ValueError):scalar_abs(gr.MZ,1,1e3)
    def test_hawking_rate(self):self.assertTrue(math.isclose(gr.ALPHA/gr.MZ**2*gr.evap_time(gr.MZ),gr.MZ/3))
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_6_final_audit.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==225 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    m=gr.MZ; loss=gr.ALPHA/m**2
    b=bondi(m); rows=[]
    for v in (1e3,1e4,1e5):
        a=ballistic(m,v)
        quantum={name:scalar_abs(m,part,v) for name,part in (("electron_mass_scalar",9.1093837139e-31),("nucleon_mass_scalar",U),("iron_mass_scalar",MFE))}
        rows.append(dict(v_m_s=v,ballistic=a,scalar_benchmarks=quantum))
    sc=scales(m);s.verify(inputs)
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "reference":{"mass_kg":m,"rho_kg_m3":RHO,"vp_m_s":VP,"vs_m_s":VS,"bulk_sound_m_s":CS,"iron_atom_mass_kg":MFE},
      "scales":sc,"bondi_extrapolation":{"lambda":1.,"rate_kg_s":b,"ratio_to_Hplus_loss":b/loss,"mass_over_rate_s":m/b,"physical_applicability":"FAIL_CONTINUUM"},
      "capture_benchmarks":rows,"H0_Hplus":{"H0_thermal_loss_kg_s":0.,"Hplus_initial_toy_loss_kg_s":loss,"actual_accretion":"NOT_DERIVED"},
      "limitations":["PREM isotropic central values; pure iron number density is illustrative, no composition fit. Bulk sound used rather than P-wave speed. Inner core is solid; even continuum gate passing would not establish Bondi applicability.",
      "Bondi radius GM/cs^2, lambda=1 benchmark, atom spacing gate arbitrary necessary diagnostic, not measured Knudsen number or mean free path. Bondi extrapolation is not an upper bound.",
      "Ballistic bcrit=4GM/(cv) leading nonrelativistic timelike Schwarzschild capture, not valid for long-wavelength composite matter. No EM or nuclear scattering.",
      "Scalar formula from Benone et al. addendum eqs 2-4, low-frequency neutral scalar absorption. Hypothetical free scalar gas at specified density and speed; mass labels do NOT model electrons, nucleons or iron atoms as actual scalar particles. No condensed matter response or particle distribution.",
      "Neutral nonrotating initial geometry only. H0 toggles thermal term but not absorption; Hplus previous toy coefficient, no full emission spectrum. No inferred actual Earth-core survival or existence."],
      "sources":{"PREM_secondary":"https://academic.oup.com/gji/article/222/2/1135/5834549","Bondi":"https://doi.org/10.1093/mnras/112.2.195","scalar_absorption":"https://doi.org/10.1103/PhysRevD.95.044035","micro_accretion":"https://doi.org/10.1103/PhysRevD.78.035009"},
      "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":774+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P23_1_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("SCALES",json.dumps(sc));print("BONDI",json.dumps(result["bondi_extrapolation"]),"LOSS",loss,"CS",CS)
    print("CAPTURE",json.dumps(rows));print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
