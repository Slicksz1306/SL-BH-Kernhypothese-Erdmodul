"""P22.6: audit of P22, conditional sensitivity and Earth heat budget; no empirical SL proof."""
import json, math, time, unittest
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import P22_1_scalar_matching as s
import P22_5_curvature_state as cur
import P21_4_gravity_clocks as gr
import P22_2_vector_symmetry as vec
ROOT=Path(__file__).resolve().parent
PARENT="P22_5_20261202T135047692501Z.json"
PH="4815d0b572c47d038840d2ad6db846971c8992185f06ac788f9072ccc32d732e"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics","P22_3_rge","P22_4_clfv","P22_5_curvature_state")
BLOCKS=("P22_1_","P22_2_","P22_2a_","P22_2b_","P22_3_","P22_4_","P22_5_")
HEAT=47e12
def power(m):
    if not math.isfinite(m) or m<=0:raise ValueError("mass")
    return gr.ALPHA*gr.C**2/m**2
def heat_fraction(m,heat=HEAT):
    if not math.isfinite(heat) or heat<=0:raise ValueError("heat")
    return heat/power(m)
def required_mass(heat=HEAT,fraction=1.):
    if not 0<fraction<=1 or not math.isfinite(heat) or heat<=0:raise ValueError("domain")
    return math.sqrt(fraction*gr.ALPHA*gr.C**2/heat)
def response_limit(feature,branch):
    if not math.isfinite(feature) or feature==0 or not 0<branch<1:raise ValueError("domain")
    return s.bound(0,branch,cur.SCALE)/abs(feature)
def local_rank(a):
    a=np.asarray(a,float); scale=np.linalg.norm(a,axis=0)
    nz=scale>0
    return int(np.linalg.matrix_rank(a[:,nz]/scale[nz])) if np.any(nz) else 0
class Tests(unittest.TestCase):
    def test_power_scaling(self):self.assertAlmostEqual(power(gr.MZ)/power(2*gr.MZ),4)
    def test_fraction_inverse(self):self.assertTrue(math.isclose(heat_fraction(gr.MZ)*power(gr.MZ),HEAT))
    def test_mass_inverse(self):self.assertTrue(math.isclose(power(required_mass()),HEAT))
    def test_fraction_scaling(self):self.assertAlmostEqual(required_mass(fraction=.01)/required_mass(),.1)
    def test_lifetime(self):self.assertTrue(math.isclose(gr.evap_time(gr.MZ)*power(gr.MZ),gr.MZ*gr.C**2/3))
    def test_heat_domain(self):
        for m in (-1,0,float("nan")):
            with self.assertRaises(ValueError):power(m)
        with self.assertRaises(ValueError):required_mass(fraction=0)
    def test_response_inverse(self):
        f=1e-24;c=response_limit(f,1e-5)
        self.assertTrue(math.isclose(cur.ratio(c*f),1e-5,rel_tol=1e-14))
    def test_response_scaling(self):self.assertAlmostEqual(response_limit(1e-10,1e-5)/response_limit(2e-10,1e-5),2)
    def test_response_domain(self):
        with self.assertRaises(ValueError):response_limit(0,1e-5)
    def test_fixed_geometry_rank(self):self.assertEqual(local_rank([[1,1e-50,0],[1,1e-50,0]]),1)
    def test_state_rank(self):self.assertEqual(local_rank([[1,1e-50,0],[1,1e-50,1e-24]]),2)
    def test_radius_rank(self):self.assertEqual(local_rank([[1,1e-50,0],[1,1e-50,1e-24],[1,1e-120,0]]),3)
    def test_interference_blind(self):
        a,b=1e-8,-2e-8
        self.assertEqual(cur.ratio(a+b),cur.ratio(a))
    def test_anomaly_obstruction(self):
        for gd,gs in ((0,0),(.1j,.5),(.7,.7j)):
            a=vec.anomalies(vec.currents(gd,gs));self.assertAlmostEqual(a[0],.1);self.assertAlmostEqual(a[1],.5)
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_5_curvature_state.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==211 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    blocks={}
    for prefix in BLOCKS:
        files=[n for n in inputs if n.startswith(prefix) and n.endswith(".json")]
        if len(files)!=1:raise RuntimeError("ambiguous report "+prefix)
        doc=json.loads((ROOT/files[0]).read_text(encoding="utf-8"))
        if doc["status"]!="TECHNICAL_PASS":raise RuntimeError("report status")
        t=doc["tests"]
        blocks[prefix]={"file":files[0],"new":t["new"],"status":doc["status"],"scientific_status":doc["scientific_status"]}
    if sum(x["new"] for x in blocks.values())!=118:raise RuntimeError("P22 ledger mismatch")
    v=json.loads((ROOT/blocks["P22_2_"]["file"]).read_text())
    if len(v["branches"])!=12 or any(x["SM_only_U1_prime"]!="FAIL" for x in v["branches"].values()):raise RuntimeError("anomaly gate")
    dyn=json.loads((ROOT/blocks["P22_2b_"]["file"]).read_text())
    if len(dyn["runs"])!=30 or dyn["max_energy_residual"]>1e-8:raise RuntimeError("dynamics audit")
    cl=json.loads((ROOT/blocks["P22_4_"]["file"]).read_text())
    b=float(cl["published"]["TWIST_endpoint_B90"]["1"])
    rows=[]
    for f in p["flux_rows"]:
        if not f["local_muon_gate"]:continue
        r=f["r_m"];k=cur.rn(gr.MZ,r,0)["K_over_scale4"];rho=f["rho_over_scale4"]
        rows.append({"r_m":r,"unit_curvature_ratio":cur.ratio(k),"unit_flux_ratio":cur.ratio(rho),
           "conditional_cK_for_TWIST_template":response_limit(k,b),"conditional_cRho_for_TWIST_template":response_limit(rho,b),
           "hypothetical_only":True})
    heat={"Earth_reference_W":HEAT,"Earth_reference_uncertainty_W":2e12,"initial_toy_power_W":power(gr.MZ),
       "ratio_power_to_heat":power(gr.MZ)/HEAT,"max_product_deposition_duty_cycle":heat_fraction(gr.MZ),
       "fraction_using_45_to_49_TW":[heat_fraction(gr.MZ,45e12),heat_fraction(gr.MZ,49e12)],
       "steady_full_thermalization_mass_lower_kg":required_mass(),"mass_energy_J":gr.MZ*gr.C**2,
       "simple_evaporation_time_s":gr.evap_time(gr.MZ)}
    s.verify(inputs)
    report={"status":"TECHNICAL_PASS_P21_P22_SCOPE","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
        "blocks":blocks,"conditional_sensitivity":rows,"Earth_heat_budget":heat,
        "gates":{"SM_only_U1_prime":"FAIL_12_OF_12","Hawking_identifiability":"NOT_IDENTIFIABLE","Earth_persistent_full_thermalization_benchmark":"INCOMPATIBLE_STEADY_STATE","micro_BH_at_200TeV":"CLASSICAL_DOMAIN_FAIL","UV_completion":"OPEN","general_Kerr_Newman_QFT":"OPEN"},
        "limitations":["Audit verifies archived input hashes and re-executes P21/P22 unittest suites; not a replay of every prior main calculation or the 549 pre-P21 checks.",
        "Earth heat comparison assumes steady energy balance, deposition fraction and duty cycle, using all observed surface heat as conservative budget. No inference for brief transient, thermal delay, escaping particles or unspecified environment. Mass bound only neutral toy power law with full steady thermalization.",
        "TWIST recast at hypothetical locations is a sensitivity comparison, not experimental exposure to a BH. Pure chirality A approximately +1, zero baseline and no cancellations. Huge coefficients not asserted viable.",
        "Column-scaled rank is structural and not a statistical sensitivity measure. Interference can hide even a nonzero Hawking-dependent coefficient.",
        "No physical evidence of an Earth-core BH; no microscopic matching or general exclusion of all SL models."],
        "sources":{"Earth_heat":"https://doi.org/10.5194/se-1-5-2010","TWIST":"https://doi.org/10.1103/PhysRevD.91.052020"},
        "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":760+new.testsRun,"pre_P21_549":"NOT_RERUN"},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_6_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("HEAT",json.dumps(heat));print("SENSITIVITY",json.dumps(rows));print("BLOCKS",json.dumps(blocks))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
