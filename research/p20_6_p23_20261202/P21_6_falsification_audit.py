"""P21.6: conditional falsification sensitivity, provenance and P21 regression."""
import hashlib, json, math, sys, time, unittest
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
import numpy as np
import P21_4_gravity_clocks as gravity
import P21_5_decay_channels as decay
ROOT=Path(__file__).resolve().parent
PARENT="P21_5_20261202T131541758508Z.json"
PH="e4fc22cd0bae38c3f4c0aa3cbd253dee37644dbb731f9279b4c49395f22b334a"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels")
Z=NormalDist().inv_cdf(.95)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(inputs):
    for name,h in inputs.items():
        p=(ROOT/name).resolve()
        if p.parent!=ROOT or sha(p)!=h: raise RuntimeError("integrity: "+name)
def tagged_upper(n,eff=1.,alpha=.05):
    if not isinstance(n,int) or n<=0 or not 0<eff<=1 or not 0<alpha<1: raise ValueError("domain")
    return min(1.,-math.expm1(math.log(alpha)/n)/eff)
def tagged_n(b,eff=1.,alpha=.05):
    if not 0<b<1 or not 0<eff<=1 or not 0<alpha<1: raise ValueError("domain")
    return math.log(alpha)/math.log1p(-b*eff)
def clock_n(eps,z=Z,sys_rel=0.,two_samples=False):
    # Local Fisher approximation for complete exponential lifetimes; equal sample sizes if two samples.
    if not math.isfinite(eps) or eps==0 or not math.isfinite(z) or z<=0 or not math.isfinite(sys_rel) or sys_rel<0: raise ValueError("domain")
    floor=abs(eps)/z
    if sys_rel>=floor: return None
    return (4. if two_samples else 1.)/(floor*floor-sys_rel*sys_rel)
def fixed_time_n(eps,z=Z):
    # Binomial survival at one baseline mean lifetime, known baseline probability.
    p=math.exp(-1); dp=p*math.expm1(-eps)
    return z*z*p*(1-p)/(dp*dp)
def rank(rows): return int(np.linalg.matrix_rank(np.asarray(rows,float)))
class Tests(unittest.TestCase):
    def test_tagged_inverse(self):
        for n in (1000,10**6,10**9): self.assertTrue(math.isclose(tagged_n(tagged_upper(n)),n,rel_tol=1e-14))
    def test_tagged_eff(self): self.assertAlmostEqual(tagged_upper(1000,.5),2*tagged_upper(1000))
    def test_tagged_small(self): self.assertTrue(math.isclose(tagged_n(1e-30),-math.log(.05)/1e-30,rel_tol=1e-15))
    def test_tagged_clip(self): self.assertEqual(tagged_upper(1,.01),1)
    def test_tagged_invalid(self):
        for n in (0,-1):
            with self.assertRaises(ValueError): tagged_upper(n)
        with self.assertRaises(ValueError): tagged_n(0)
    def test_clock_scaling(self): self.assertAlmostEqual(clock_n(1e-5)/clock_n(2e-5),4)
    def test_clock_two_samples(self): self.assertEqual(clock_n(.01,two_samples=True),4*clock_n(.01))
    def test_clock_floor(self): self.assertIsNone(clock_n(1e-6,sys_rel=1e-6))
    def test_clock_sys(self): self.assertTrue(math.isclose(clock_n(.001,sys_rel=.001/(2*Z))/clock_n(.001),4/3))
    def test_clock_invalid(self):
        for x in (0,float("nan"),float("inf")):
            with self.assertRaises(ValueError): clock_n(x)
    def test_fixed_time(self): self.assertTrue(math.isclose(fixed_time_n(1e-20)/clock_n(1e-20),math.e-1,rel_tol=1e-14))
    def test_rank(self):
        self.assertEqual(rank([[1,1,1]]),1)
        self.assertEqual(rank([[1,1,1],[1,0,0]]),2)
        self.assertEqual(rank([[1,1,1],[1,0,0],[0,0,1]]),3)
    def test_geometry_not_rate(self):
        for e in (1e-4,1e-10,1e-30):
            self.assertTrue(math.isclose(e/(1+e),e,rel_tol=1e-4))
    def test_zero_effect(self): self.assertEqual(gravity.vaidya(gravity.MZ,1.,gravity.TAU,0)["relative_proper_time_shift"],0)
def main():
    start=time.perf_counter()
    if sha(ROOT/PARENT)!=PH: raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P21_5_decay_channels.py":p["script_sha256"]}
    verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not (old.wasSuccessful() and new.wasSuccessful() and old.testsRun==79 and not old.skipped and not new.skipped):
        raise RuntimeError("regression")
    refs={}
    for k,v in p["independent_reference_diagnostics"].items():
        fresh=decay.interval(v["G_ind"],v["sd"])
        b=v["profile_delta_q_2p706_interval"][1]
        if not math.isclose(b,fresh["profile_delta_q_2p706_interval"][1],rel_tol=1e-12): raise RuntimeError("profile drift")
        refs[k]={"B_upper":b,"tagged_N_ideal":tagged_n(b),"tagged_N_eff_0p1":tagged_n(b,.1)}
    rows=[]
    for r in p["geometry_degeneracy"]:
        radius=r["r_m"]; e=r["relative_clock_change"]; st=gravity.clock(gravity.MZ,radius)
        fresh=gravity.vaidya(gravity.MZ,radius,st["muon_lifetime_coordinate_s"])
        if not math.isclose(e,fresh["relative_proper_time_shift"],rel_tol=1e-12) or st["local_clock_scale_gate"]!=r["local_clock_scale_gate"]:
            raise RuntimeError("geometry drift")
        rows.append({"r_m":radius,"r_over_rs":r["r_over_rs"],"gate":r["local_clock_scale_gate"],"epsilon":e,
            "N_clock_95_sensitivity_known_reference":clock_n(e),"N_clock_95_sensitivity_two_samples_total":clock_n(e,two_samples=True),
            "N_clock_5sigma_known_reference":clock_n(e,5),"N_fixed_time_95_sensitivity":fixed_time_n(e),"systematic_floor_95":e/Z,
            "hypothetical_tagged_N_not_physical":tagged_n(r["equivalent_extra_fraction_if_weak_fixed"])})
    verify(inputs)
    report={"status":"TECHNICAL_PASS_P21_SCOPE","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),
        "regression":{"P21_previous":old.testsRun,"P21_new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"pre_P21_549":"NOT_RERUN_NO_VERIFIED_GLOBAL_MANIFEST","cumulative_reported_plus_new":628+new.testsRun},
        "profile_diagnostics":refs,"geometry_sensitivity":rows,"rank":{"lifetime":1,"independent_weak":2,"clock_control":3},
        "limitations":["No microscopic Hawking-dependent decay amplitude or UV matching; no H0/Hplus empirical discrimination.",
        "Clock N is local asymptotic expected sensitivity, known exponential reference and complete independent lifetimes, not a power-calibrated exclusion; two-sample factor 4 assumes equal group sizes.",
        "Tagged N applies only to actual identifiable zero-background decay channel; geometry is not such a channel.",
        "Systematic floor assumes one independent Gaussian fractional nuisance. Scale gate necessary illustrative diagnostic, not validation of physical object.",
        "549 earlier checks not rerun. No current independent EW global fit; historical reference likelihood is conditional."],
        "sources":{"GF":"https://doi.org/10.1103/l12j-mdsl","EW_CKM":"https://doi.org/10.1103/PhysRevLett.127.071801","TWIST":"https://doi.org/10.1103/PhysRevD.91.052020"},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P21_6_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp")
    tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    tmp.replace(out)
    print("AUDIT",len(inputs),"inputs",old.testsRun,"previous",new.testsRun,"new")
    print("ROWS",json.dumps(rows));print("REFS",json.dumps(refs))
    print("RESULT",out.name,sha(out),"SCRIPT",sha(__file__),flush=True)
if __name__=="__main__": main()
