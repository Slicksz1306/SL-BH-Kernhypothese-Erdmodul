"""P21.5: conditional extra decay-rate identifiability; not a Hawking decay model."""
import json, math, hashlib, time, unittest
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parent
PARENT="P21_4_20261202T131017059097Z.json"
PH="90513300c7e04688bf0f1a73213eadb44e3bb510e7af8f0515fc0f864ba1bf3b"
TAU=2.1969811e-6
# All G values expressed in units 1e-5 GeV^-2; historical inputs kept separate.
GM=1.16637860; SM=.00000059
REF={"EW_full_2021":(1.16716,.00039),"CKM_2021":(1.16550,.00029)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def profile(b,g,s):
    if not math.isfinite(b) or b>=1:raise ValueError("branch fraction")
    # y_ind = sqrt(1-b)*g_mu_true, profile common true muon G.
    a=math.sqrt(1-b)
    return (g-a*GM)**2/(s*s+a*a*SM*SM)
def interval(g,s):
    bhat=1-(g/GM)**2
    sd=2*(g/GM)**2*math.hypot(s/g,SM/GM)
    constrained=max(0.,bhat)
    qmin=profile(constrained,g,s)
    upper=brentq(lambda b:profile(b,g,s)-qmin-2.705543454095404,constrained,.1,xtol=1e-15)
    lo=0. if profile(0,g,s)-qmin<=2.705543454095404 else brentq(lambda b:profile(b,g,s)-qmin-2.705543454095404,0,constrained,xtol=1e-15)
    return {"G_ind":g,"sd":s,"unconstrained_signed_fraction":bhat,"delta_method_sd":sd,"signed_normal95":[bhat-1.959963984540054*sd,bhat+1.959963984540054*sd],
    "physical_best":constrained,"q_at_physical_best":qmin,"q_at_zero":profile(0,g,s),"profile_delta_q_2p706_interval":[lo,upper],"upper_rate_s_minus1":upper/TAU,
    "G_difference_pull":(GM-g)/math.hypot(s,SM)}
def rates(b):
    if not 0<=b<=1:raise ValueError("fraction")
    return (1-b)/TAU,b/TAU
def survival(t,b,clock=1.):
    if t<0 or clock<=0:raise ValueError("domain")
    w,x=rates(b);return math.exp(-t*clock*(w+x))
def visible_bin(t0,t1,b,eff=1.):
    if not 0<=t0<=t1 or not 0<=eff<=1:raise ValueError("domain")
    rates(b);return eff*(1-b)*math.exp(-t0/TAU)*(-math.expm1(-(t1-t0)/TAU))
def rank(x):return int(np.linalg.matrix_rank(np.asarray(x,float)))
class Tests(unittest.TestCase):
    def test_rate_sum(self):
        for b in (0,1e-6,.01,.5,1):self.assertTrue(math.isclose(sum(rates(b)),1/TAU))
    def test_same_lifetime(self):
        for b in (0,.001,.1,.9):self.assertAlmostEqual(survival(TAU,b),math.exp(-1))
    def test_visible_fraction(self):
        for b in (0,.001,.5):self.assertAlmostEqual(visible_bin(0,100*TAU,b),1-b)
    def test_visible_shape(self):
        for b in (0,.01,.5):self.assertAlmostEqual(visible_bin(TAU,2*TAU,b)/(1-b),math.exp(-1)-math.exp(-2))
    def test_efficiency_degeneracy(self):self.assertAlmostEqual(visible_bin(0,TAU,.2,1),visible_bin(0,TAU,0,.8))
    def test_invalid_rate(self):
        for b in (-.1,1.1,float("nan")):
            with self.assertRaises(ValueError):rates(b)
    def test_profile_min(self):
        for g,s in REF.values():self.assertLess(profile(1-(g/GM)**2,g,s),1e-20)
    def test_profile_bound(self):
        for g,s in REF.values():
            v=interval(g,s);self.assertAlmostEqual(profile(v["profile_delta_q_2p706_interval"][1],g,s)-v["q_at_physical_best"],2.705543454095404,places=9)
    def test_physical_boundary(self):self.assertEqual(interval(*REF["EW_full_2021"])["physical_best"],0)
    def test_ckm_positive(self):self.assertGreater(interval(*REF["CKM_2021"])["physical_best"],0)
    def test_rate_rank(self):self.assertEqual(rank([[1,1]]),1)
    def test_independent_weak_rank(self):self.assertEqual(rank([[1,1],[1,0]]),2)
    def test_clock_rank(self):self.assertEqual(rank([[1,1,1],[1,0,0]]),2)
    def test_clock_control_rank(self):self.assertEqual(rank([[1,1,1],[1,0,0],[1,1,0]]),3)
    def test_survival_shift(self):
        self.assertAlmostEqual(survival(TAU,0,1.001),math.exp(-1.001))
    def test_zero_time(self):self.assertEqual(survival(0,.1),1)
def main():
    start=time.perf_counter();assert sha(ROOT/PARENT)==PH
    p=json.loads((ROOT/PARENT).read_text());assert p["status"]=="TECHNICAL_PASS"
    inputs={**p["inputs"],PARENT:PH,"P21_4_gravity_clocks.py":p["script_sha256"]}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    t=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));assert t.wasSuccessful()
    refs={k:interval(*v) for k,v in REF.items()}
    geom=[]
    for row in p["outgoing_Vaidya_clock_comparison"]:
        z=row["Hplus_reference"];eps=z["relative_proper_time_shift"]
        # At fixed retarded interval, H+ geometry has same survival as H0
        # with total proper rate multiplied by 1+eps. Not a real extra decay channel.
        beq=eps/(1+eps)
        geom.append({"r_m":row["r_m"],"r_over_rs":row["r_over_rs"],"local_clock_scale_gate":row["local_clock_scale_gate"],"relative_clock_change":eps,"equivalent_extra_fraction_if_weak_fixed":beq,"survival_difference":z["Hplus_minus_H0_survival"],"ratio_to_EW_profile_upper":beq/refs["EW_full_2021"]["profile_delta_q_2p706_interval"][1]})
    # Ideal tagged count with perfect detection and zero backgrounds, no real dataset.
    ideal=[{"N":n,"zero_count_exact_one_sided_95_upper":-math.expm1(math.log(.05)/n)} for n in (1000,1000000,1000000000)]
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),"reference":{"tau_s":TAU,"G_mu_2026":GM,"G_mu_sd":SM,"G_units":"1e-5 GeV^-2","total_rate_s_minus1":1/TAU},
    "independent_reference_diagnostics":refs,"geometry_degeneracy":geom,"ideal_tagged_counts":ideal,
    "identifiability":{"lifetime_only_rank":1,"with_independent_weak_rank":2,"with_unknown_clock_rank":2,"with_rest_and_clock_control_rank":3},
    "sources":{"GF_update":"https://doi.org/10.1103/l12j-mdsl","EW_CKM":"https://doi.org/10.1103/PhysRevLett.127.071801","charge_nonconservation_historical":"https://doi.org/10.1103/PhysRevD.76.055004","muonium_distinct_system":"https://doi.org/10.1103/PhysRevD.87.015016"},
    "H0_Hplus":{"direct_decay":"NOT_IDENTIFIABLE_NO_MICROSCOPIC_RATE","geometry":"CONDITIONAL_TOY_DIFFERENCE_FROM_P21_4"},
    "limitations":["2026 muon-derived G and 2021 EW/CKM summaries; not contemporaneous independent fit; no updated likelihood or covariances. Treat each separately with assumed independent Gaussian errors; CKM determination uses unitarity and muon normalization, not wholly independent raw dataset.",
    "Assume only additive noninterfering extra rate and identical radiative factor, no NP in reference extraction; profile uses Gaussian surrogate of published fit summaries, delta q=2.706 diagnostic not exact coverage, especially boundary or tension.",
    "Visible time spectrum normalized shape only constrains total rate; count normalization needs independent stop count and efficiency. Ideal counts are hypothetical. Charged free muon all-neutral final state forbidden by standard charge conservation; muonium neutral bound state is different.",
    "Geometry equivalent fraction is reparameterization of clock shift at fixed coordinate interval, not actual branching ratio or Hawking interaction. P21.4 scale gates retained; no direct rate prediction or P13 matching."],
    "tests":{"run":t.testsRun,"failures":len(t.failures),"errors":len(t.errors),"skipped":len(t.skipped)},"runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    out=ROOT/("P21_5_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("REFERENCE",r["reference"],flush=True);print("DIAGNOSTICS",json.dumps(refs),flush=True)
    print("GEOMETRY",json.dumps(geom),flush=True);print("IDEAL",ideal,flush=True)
    print("P21.5 PASS",out,sha(out),len(inputs),"inputs",t.testsRun,"tests",r["runtime_s"],flush=True)
if __name__=="__main__":main()
