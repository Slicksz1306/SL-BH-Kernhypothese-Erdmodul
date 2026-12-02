"""P23.4: conditional thermal budgets, finite deposition and conduction benchmarks."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
from scipy.special import erf
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P23_1_accretion as acc
import P23_3_stability as stab
ROOT=Path(__file__).resolve().parent
PARENT="P23_3_20261202T140521131637Z.json"
PH="0e36f04eda9b37155b63120cef72207814acc1216d437f826341963184d92b9d"
MODULES=stab.MODULES+("P23_3_stability",)
RHO=acc.RHO; CP=650.; CV=RHO*CP; RIC=1.221e6; RE=6.371e6; HEAT=47e12
YEAR=365.25*86400
M=gr.MZ; P=gr.ALPHA*gr.C**2/M**2; E=M*gr.C**2
def pos(*v):
    if not all(math.isfinite(x) and x>0 for x in v):raise ValueError("positive finite")
def diffusivity(k):pos(k);return k/CV
def diff_time(r,k):pos(r);return r*r/diffusivity(k)
def steady_delta(r,k,p,rbound=RIC):
    pos(r,k,rbound)
    if r>rbound or not math.isfinite(p) or p<0:raise ValueError("domain")
    return p/(4*math.pi*k)*(1/r-1/rbound)
def uniform_delta(r,e):
    pos(r)
    if not math.isfinite(e) or e<0:raise ValueError("energy")
    return e/(CV*4*math.pi*r**3/3)
def gaussian_delta(r,t,k,e):
    pos(t,k)
    if not all(math.isfinite(x) and x>=0 for x in (r,e)):raise ValueError("domain")
    u=4*diffusivity(k)*t
    return e/(CV*(math.pi*u)**1.5)*math.exp(-r*r/u)
def contained_fraction(r,t,k):
    pos(r,t,k);x=r/math.sqrt(4*diffusivity(k)*t)
    return erf(x)-2*x/math.sqrt(math.pi)*math.exp(-x*x)
def deposition_radius(e,dt):
    pos(e,dt);return (3*e/(4*math.pi*CV*dt))**(1/3)
def avg_flux(p,r):pos(r);return p/(4*math.pi*r*r)
class Tests(unittest.TestCase):
    def test_diffusion(self):self.assertTrue(math.isclose(diffusivity(100),100/(13100*650)))
    def test_scaling_r(self):self.assertAlmostEqual(diff_time(2,100)/diff_time(1,100),4)
    def test_scaling_k(self):self.assertAlmostEqual(diff_time(1,100)/diff_time(1,300),3)
    def test_boundary(self):self.assertEqual(steady_delta(RIC,100,P),0)
    def test_zero_heat(self):self.assertEqual(steady_delta(1,100,0),0)
    def test_steady_flux(self):
        r=1e3;dr=.001;k=200
        grad=(steady_delta(r+dr,k,P)-steady_delta(r-dr,k,P))/(2*dr)
        self.assertTrue(math.isclose(-4*math.pi*r*r*k*grad,P,rel_tol=1e-8))
    def test_uniform_energy(self):self.assertTrue(math.isclose(uniform_delta(100,E)*CV*4*math.pi*100**3/3,E))
    def test_radius_inverse(self):self.assertTrue(math.isclose(uniform_delta(deposition_radius(E,100),E),100))
    def test_gaussian_integral(self):
        from scipy.integrate import quad
        k=100;t=100.;u=math.sqrt(4*diffusivity(k)*t)
        a=quad(lambda x:4*math.pi*x*x*u**3*CV*gaussian_delta(x*u,t,k,E)/E,0,10)[0]
        self.assertAlmostEqual(a,1,places=12)
    def test_fraction(self):self.assertGreater(contained_fraction(10,100,100),.999)
    def test_fraction_monotonic(self):self.assertGreater(contained_fraction(.1,10,100),contained_fraction(.1,100,100))
    def test_gaussian_peak(self):self.assertAlmostEqual(gaussian_delta(0,100,100,E)/gaussian_delta(0,400,100,E),8)
    def test_flux(self):self.assertAlmostEqual(avg_flux(P,1)/avg_flux(P,2),4)
    def test_invalid(self):
        with self.assertRaises(ValueError):steady_delta(2*RIC,100,P)
        with self.assertRaises(ValueError):gaussian_delta(0,0,100,E)
    def test_energy_identity(self):self.assertTrue(math.isclose(P*gr.evap_time(M),E/3))
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P23_3_stability.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==269 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    rows=[]
    for k in (100,200,300):
        rows.append(dict(k_W_m_K=k,diffusivity_m2_s=diffusivity(k),diffusion_s={str(r):diff_time(r,k) for r in (1,100,1000,RIC)},
          steady_full_power_delta_K={str(r):steady_delta(r,k,P) for r in (1e3,1e5,1e6)},
          steady_1TW_delta_K={str(r):steady_delta(r,k,1e12) for r in (1e3,1e5,1e6)}))
    pulse=[]
    for fraction in (1.,1e-3,1e-6):
        pulse.append(dict(deposition_fraction=fraction,energy_J=E*fraction,uniform_delta_K={str(r):uniform_delta(r,E*fraction) for r in (1e3,1e4,1e5,RIC)},
          radius_for_100K_m=deposition_radius(E*fraction,100),radius_for_1000K_m=deposition_radius(E*fraction,1000)))
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "reference":{"rho":RHO,"cp":CP,"inner_core_radius_m":RIC,"Earth_radius_m":RE,"heat_W":HEAT,"initial_toy_power_W":P,"mass_energy_J":E},
      "conduction":rows,"pulse":pulse,"steady_budget":{"max_deposition_duty_product":HEAT/P,"full_power_CMB_not_computed":True,"surface_average_W_m2":avg_flux(HEAT,RE),
       "hypothetical_full_steady_surface_W_m2":avg_flux(P,RE)},
      "geoneutrino_reference":{"KamLAND_2022_fission_reactor_limit_TW_90CL":1.26,"Borexino_2020_central_fission_limit_TW_95CL":2.4,"applicable_to_generic_BH":"NO_SPECTRUM_AND_DETECTOR_RESPONSE_REQUIRED"},
      "H0_Hplus":{"H0_thermal_source":"ZERO_BY_ASSUMPTION_OTHER_CHANNELS_UNKNOWN","Hplus":"NEUTRAL_TOY_INITIAL_POWER_AND_TOTAL_REST_ENERGY_BENCHMARK"},
      "limitations":["Homogeneous isotropic constant k,rho,cp; fixed perturbation temperature at inner-core boundary. No mantle transport, convection, melting, phase change, radiation shower, neutrino transport or feedback.",
       "Diffusion time r^2/D is scale, not arrival time. Point source steady solution valid only outside actual deposition zone and small perturbations; huge delta values diagnose failure, not predicted temperature.",
       "Pulse uniform sphere calorimetric equivalent, not actual deposition radius. Total rest energy only for complete evaporation with no accretion; not energy emitted in 24 s at constant initial power. Gaussian tested mathematically only.",
       "Heat budget conditional on steady state. Georeactor bounds specific to fission spectra, not transferable to generic Hawking radiation. No evidence of Earth-core BH."],
      "sources":{"inner_core":"https://doi.org/10.1038/s41598-024-59520-7","transport_review":"https://doi.org/10.1016/j.pepi.2025.107416","Earth_heat":"https://doi.org/10.5194/se-1-5-2010","KamLAND":"https://doi.org/10.1029/2022GL099566","Borexino":"https://doi.org/10.1103/PhysRevD.101.012009"},
      "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":818+new.testsRun},"runtime_s":time.perf_counter()-start}
    s.verify(inputs)
    out=ROOT/("P23_4_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("CONDUCTION",json.dumps(rows));print("PULSE",json.dumps(pulse));print("BUDGET",json.dumps(result["steady_budget"]))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
