"""P21.1: special-relativistic muon reference and conditional lifetime residuals."""
import json, hashlib, math, time, unittest, sys
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
ROOT=Path(__file__).resolve().parent
PARENT="P20_6f_20261202T125309871000Z.json"
PH="bd7901a9cbe22908a1f8cc2aa8ef95c845e819ee9f5704507906e225eef88e31"
TAU=2.1969811 # microseconds
TAU_SD=.0000022
GAMMA=29.33
C=299792458.0
Z95=1.959963984540054
MEAS={"positive":(64.419,.058),"negative":(64.368,.029)}
N=262144;SEED=2101
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gamma_from_beta(beta):
    if not math.isfinite(beta) or abs(beta)>=1:raise ValueError("invalid beta")
    return 1/math.sqrt((1-beta)*(1+beta))
def beta_from_gamma(gamma):
    if not math.isfinite(gamma) or gamma<1:raise ValueError("invalid gamma")
    return math.sqrt((1-1/gamma)*(1+1/gamma))
def survival(t,gamma,tau=TAU):
    if not math.isfinite(gamma) or gamma<1 or not math.isfinite(tau) or tau<=0:raise ValueError("invalid parameters")
    t=np.asarray(t,dtype=float)
    if not np.isfinite(t).all() or np.any(t<0):raise ValueError("invalid time")
    return np.exp(-t/(gamma*tau))
def diagnostic(y,sd,g=GAMMA):
    pred=g*TAU
    err=math.hypot(sd,g*TAU_SD)
    eps=y/pred-1
    eps_sd=math.hypot(sd/pred,y*TAU_SD/(g*TAU**2))
    return {"tau_lab_prediction_us":pred,"residual_us":y-pred,"combined_sd_us":err,"pull":(y-pred)/err,"fractional_residual":eps,"fractional_sd":eps_sd,"conditional_normal_95_interval":[eps-Z95*eps_sd,eps+Z95*eps_sd],"conditional_p_two_sided":math.erfc(abs(y-pred)/err/math.sqrt(2))}
def proper_time_linear_segments(times,betas):
    t=np.asarray(times,float);v=np.asarray(betas,float)
    if len(t)!=len(v)+1 or not np.isfinite(t).all() or not np.isfinite(v).all() or np.any(np.diff(t)<0) or np.any(np.abs(v)>=1):raise ValueError("invalid worldline")
    return float(np.sum(np.diff(t)*np.sqrt((1-v)*(1+v))))
def lorentz(dt,dx_over_c,b):
    g=gamma_from_beta(b);return g*(dt-b*dx_over_c),g*(dx_over_c-b*dt)
class ReferenceTests(unittest.TestCase):
    def test_rest(self):self.assertEqual(gamma_from_beta(0),1);self.assertEqual(beta_from_gamma(1),0)
    def test_gamma_roundtrip(self):
        for g in (1,1.1,2,10,29.33,100,1000):
            self.assertTrue(math.isclose(gamma_from_beta(beta_from_gamma(g)),g,rel_tol=1e-9))
    def test_domain(self):
        for v in (1,-1,2,float("nan"),float("inf")):
            with self.assertRaises(ValueError):gamma_from_beta(v)
        with self.assertRaises(ValueError):beta_from_gamma(.99)
        with self.assertRaises(ValueError):survival(-1,1)
    def test_half_life(self):
        for g in (1,2,GAMMA,100):self.assertAlmostEqual(float(survival(g*TAU*math.log(2),g)),.5,places=14)
    def test_mean_survival(self):self.assertAlmostEqual(float(survival(GAMMA*TAU,GAMMA)),math.exp(-1),places=14)
    def test_proper_time(self):
        b=beta_from_gamma(GAMMA);self.assertAlmostEqual(proper_time_linear_segments([0,5,10],[b,-b]),10/GAMMA,places=12)
    def test_varying_speed(self):self.assertAlmostEqual(proper_time_linear_segments([0,1,3],[0,.6]),2.6,places=12)
    def test_interval_invariance(self):
        dt,dx=10.,6.
        for beta in (-.99,-.5,0,.5,.99):
            a,b=lorentz(dt,dx,beta);self.assertAlmostEqual(a*a-b*b,64,places=10)
    def test_decay_width_degeneracy(self):
        # Lorentz-invariant extra proper decay rate is absorbed into measured total rate.
        for r in (0,1e-6,.01,.1):
            weak=(1-r)/TAU;extra=r/TAU
            self.assertAlmostEqual(1/(weak+extra),TAU,places=14)
            self.assertAlmostEqual(math.exp(-10*(weak+extra)/GAMMA),float(survival(10,GAMMA)),places=14)
    def test_residuals(self):
        for y,s in MEAS.values():
            d=diagnostic(y,s);self.assertAlmostEqual((1+d["fractional_residual"])*GAMMA*TAU,y,places=12)
    def test_zero_time(self):self.assertEqual(float(survival(0,GAMMA)),1)
    def test_invalid_worldline(self):
        with self.assertRaises(ValueError):proper_time_linear_segments([0,1,0],[0,.1])
        with self.assertRaises(ValueError):proper_time_linear_segments([0,1],[1])
def main():
    start=time.perf_counter();assert sha(ROOT/PARENT)==PH
    parent=json.loads((ROOT/PARENT).read_text(encoding="utf-8"));assert parent["status"]=="TECHNICAL_PASS"
    inputs={**parent["inputs"],PARENT:PH,"P20_6f_final_audit.py":parent["script_sha256"]}
    assert all(sha(ROOT/k)==h for k,h in inputs.items())
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(ReferenceTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful()
    beta=beta_from_gamma(GAMMA);lab=TAU*GAMMA
    rows={k:diagnostic(*v) for k,v in MEAS.items()}
    for k,(y,sd) in MEAS.items():
        rows[k]["rounding_sensitivity_only"]=[diagnostic(y,sd,g)["fractional_residual"] for g in (GAMMA+.005,GAMMA-.005)]
    # Simulate exponential decay in proper time; the same draws are boosted, not independent samples.
    rng=np.random.default_rng(SEED);rest=rng.exponential(TAU,N);moving=GAMMA*rest
    mean=float(moving.mean());se=lab/math.sqrt(N);z=(mean-lab)/se
    assert abs(z)<5 and np.allclose(moving/GAMMA,rest,rtol=1e-15,atol=1e-15)
    fractions=[]
    for mult in (.5,1,2,3,5):
        t=mult*lab;exp=math.exp(-mult);obs=float(np.mean(moving>t));s=math.sqrt(exp*(1-exp)/N)
        assert abs(obs-exp)<5*s
        fractions.append({"t_over_tau_lab":mult,"time_us":t,"analytic":exp,"simulated":obs,"binomial_sd":s})
    table=[]
    for g in (1,2,5,10,GAMMA,50,100):
        v=beta_from_gamma(g)
        table.append({"gamma":g,"beta":v,"mean_us":g*TAU,"half_us":g*TAU*math.log(2),"mean_path_km":v*C*g*TAU*1e-9})
    # Diagnostic epsilon model normalized at reference gamma, vanishes at rest.
    # No association with Hawking hypothesis without microscopic matching.
    eps=rows["positive"]["fractional_residual"];sd=rows["positive"]["fractional_sd"]
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),
       "sources":{"PDG":"https://pdgprod.lbl.gov/pdgprod/pdgLiveJson/Particle.action?home=&node=S004","Bailey_1977":"https://doi.org/10.1038/268301a0","Bailey_1979":"https://doi.org/10.1016/0550-3213(79)90292-X","MuLan":"https://doi.org/10.1103/PhysRevD.87.052003"},
       "reference":{"tau0_us":TAU,"tau0_sd_us":TAU_SD,"gamma":GAMMA,"beta":beta,"mean_lab_us":lab,"half_rest_us":TAU*math.log(2),"half_lab_us":lab*math.log(2),"mean_path_km":beta*C*lab*1e-9,"measurement_us":MEAS,"published_positive_95_fractional_accuracy":.002},
       "diagnostics":rows,"gamma_table":table,"toy":{"seed":SEED,"N":N,"mean_lab_us":mean,"mean_se_us":se,"mean_z":z,"survival":fractions},
       "phenomenological_only":{"formula":"tau_lab=gamma*tau0*[1+epsilon*(gamma^2-1)/(29.33^2-1)]","epsilon_at_reference_gamma":eps,"conditional_epsilon_sd":sd,"validity":"single-gamma diagnostic, no microscopic derivation or extrapolation justified"},
       "H0_Hplus":{"status":"NOT_IDENTIFIABLE","reason":"neither Hawking-dependent decay amplitude nor metric correction has been specified; both use SR reference; a Lorentz-invariant extra proper decay rate is degenerate with measured total lifetime unless independent partial-rate inputs are supplied"},
       "limitations":["abstract-level CERN numbers; exact gamma uncertainty and historical nuisance covariance not available; conditional fixed rounded gamma, Gaussian errors; rounding sensitivity is not a measured uncertainty",
       "positive muon is main time-dilation diagnostic; negative comparison assumes same free rest lifetime and fixed gamma; no CPT claim or combined significance",
       "1979 report overlaps 1977; PDG average includes MuLan so no double counting; weak G_F inferred from muon lifetime not an independent constraint",
       "toy vectors simulate SR, not CERN event data or independent physical evidence; no new microscopic SL calculation or Hawking bound"],
       "tests":{"run":result.testsRun,"failures":len(result.failures),"errors":len(result.errors),"skipped":len(result.skipped)},"runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/k)==h for k,h in inputs.items())
    out=ROOT/("P21_1_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("REFERENCE",json.dumps(r["reference"]),flush=True)
    print("DIAGNOSTICS",json.dumps(rows),flush=True)
    print("TOY",json.dumps(r["toy"]),flush=True)
    print("P21.1 PASS",out,sha(out),len(inputs),"inputs",result.testsRun,"tests",r["runtime_s"],flush=True)
if __name__=="__main__":main()
