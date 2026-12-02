"""P21.2: circular worldlines, clock hypothesis, conditional acceleration diagnostic."""
import math,json,hashlib,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import P21_1_muon_reference as p
ROOT=Path(__file__).resolve().parent
PARENT="P21_1_20261202T125731129091Z.json"
PH="9f337c9a060df0659ea42f42823b4f2f4c1180cbaa121deff5fa6ecb830f1e90"
C=p.C; G0=9.80665; G=29.327; DG=.004; R=7.; TAU=p.TAU; DT=p.TAU_SD
HBAR=6.62607015e-34/(2*math.pi); KB=1.380649e-23
Y=64.419; DY=.058
def orbit(g,r):
    if not math.isfinite(r) or r<=0:raise ValueError("radius")
    beta=p.beta_from_gamma(g);v=C*beta
    a=v*v/r;ap=C*C*(g*g-1)/r
    period=2*math.pi*r/v if v>0 else None
    return {"gamma":g,"radius_m":r,"beta":beta,"a_lab_m_s2":a,"a_proper_m_s2":ap,"a_proper_in_g":ap/G0,
    "period_lab_us":period*1e6 if period is not None else None,"period_proper_us":period*1e6/g if period is not None else None,
    "mean_lab_us":g*TAU,"mean_turns":g*TAU*1e-6/period if period is not None else 0.,
    "acceleration_length_m":C*C/ap if ap else None,"linear_Unruh_scale_K":HBAR*ap/(2*math.pi*C*KB)}
def four_vectors(g,r,t):
    v=C*p.beta_from_gamma(g);theta=v*t/r
    u=np.array([g*C,-g*v*math.sin(theta),g*v*math.cos(theta),0.])
    a=np.array([0.,-g*g*v*v/r*math.cos(theta),-g*g*v*v/r*math.sin(theta),0.])
    return u,a
def dot(x,y):return float(x[0]*y[0]-x[1:]@y[1:])
def residual(y,dy,g,dg):
    pred=g*TAU; eps=y/pred-1
    # Conditional independent errors, not a reconstruction of historical joint likelihood.
    sd=math.sqrt((dy/pred)**2+(y*dg/(g*g*TAU))**2+(y*DT/(g*TAU*TAU))**2)
    pred_sd=math.hypot(TAU*dg,g*DT)
    return {"prediction_us":pred,"prediction_sd_us":pred_sd,"epsilon":eps,"epsilon_sd":sd,
    "normal_95":[eps-p.Z95*sd,eps+p.Z95*sd],"pull":(y-pred)/math.hypot(dy,pred_sd)}
def redei_shift(g,length_m):return 2.5e28*g*g*length_m**2
def features(g,r):
    x=(g*g-1)/(G*G-1)
    return [x,(x*R/r)**2]
class Tests(unittest.TestCase):
    def test_rest(self):
        o=orbit(1,7);self.assertEqual(o["a_proper_m_s2"],0);self.assertIsNone(o["period_lab_us"])
    def test_radius_domain(self):
        for r in (0,-1,float("inf"),float("nan")):
            with self.assertRaises(ValueError):orbit(G,r)
    def test_gamma_domain(self):
        with self.assertRaises(ValueError):orbit(.99,7)
    def test_accel_relation(self):
        for g in (1,2,10,G,100):
            o=orbit(g,R);self.assertTrue(math.isclose(o["a_proper_m_s2"],g*g*o["a_lab_m_s2"],rel_tol=1e-13,abs_tol=1e-9))
    def test_four_velocity(self):
        for g in (1,2,G,100):
            u,a=four_vectors(g,R,1e-8);self.assertTrue(math.isclose(dot(u,u),C*C,rel_tol=1e-10))
    def test_orthogonality(self):
        for t in (0,1e-8,1e-7,1e-6):
            u,a=four_vectors(G,R,t);self.assertLess(abs(dot(u,a))/max(np.linalg.norm(u)*np.linalg.norm(a),1),1e-14)
    def test_four_acceleration(self):
        for t in (0,1e-8,1e-7):
            u,a=four_vectors(G,R,t);self.assertTrue(math.isclose(math.sqrt(-dot(a,a)),orbit(G,R)["a_proper_m_s2"],rel_tol=1e-14))
    def test_period(self):
        o=orbit(G,R);self.assertAlmostEqual(o["period_lab_us"]/o["period_proper_us"],G,places=12)
    def test_radius_scaling(self):
        self.assertAlmostEqual(orbit(G,R)["a_proper_m_s2"]/orbit(G,2*R)["a_proper_m_s2"],2)
    def test_clock_hypothesis(self):
        self.assertEqual(orbit(G,R)["mean_lab_us"],orbit(G,2*R)["mean_lab_us"])
    def test_proper_time(self):
        o=orbit(G,R);self.assertAlmostEqual(o["mean_turns"]*o["period_proper_us"],TAU,places=13)
    def test_residual_reconstruction(self):
        d=residual(Y,DY,G,DG);self.assertAlmostEqual(d["prediction_us"]*(1+d["epsilon"]),Y,places=12)
    def test_gamma_uncertainty(self):
        self.assertGreater(residual(Y,DY,G,DG)["epsilon_sd"],residual(Y,DY,G,0)["epsilon_sd"])
    def test_redei_units(self):
        self.assertAlmostEqual(redei_shift(G,9.6e-18),2.5e24*G*G*(9.6e-16)**2,places=14)
    def test_rank(self):
        self.assertEqual(np.linalg.matrix_rank([features(G,R)]),1)
        self.assertEqual(np.linalg.matrix_rank([features(G,R),features(G,2*R)]),2)
    def test_scale_conversion(self):
        self.assertTrue(math.isclose(redei_shift(G,1e-21),redei_shift(G,1e-20)/100,rel_tol=1e-14))
def main():
    start=time.perf_counter();assert p.sha(ROOT/PARENT)==PH
    parent=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    assert parent["status"]=="TECHNICAL_PASS"
    inputs={**parent["inputs"],PARENT:PH,"P21_1_muon_reference.py":parent["script_sha256"]}
    assert all(p.sha(ROOT/n)==h for n,h in inputs.items())
    t=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));assert t.wasSuccessful()
    ref=orbit(G,R);d=residual(Y,DY,G,DG)
    neg=residual(64.368,.029,G,DG)
    published={"definition":"(tau0-tau_lab/gamma)/tau0","central":.0002,"sd":.0009,"interval95":[-.0016,.002]}
    # Original Redei formula as quoted by Bailey; its alpha is not the mediator Compton scale.
    length=197.3269804/200*1e-21
    rd={"coefficient_m_minus2":2.5e28,"published_limit_m":9.6e-18,"published_limit_zm":9600.,
    "shift_at_published_limit":redei_shift(G,9.6e-18),"illustrative_input_m":length,
    "shift_if_redei_alpha_equals_EFT_length":redei_shift(G,length),"length_ratio":9.6e-18/length}
    scenarios=[]
    for g,r in ((G,R),(G,2*R),(G,R/2),(12.,R),(100.,R)):
        o=orbit(g,r);o["speed_acceleration_features"]=features(g,r);scenarios.append(o)
    X=np.array([features(G,R),features(1,R)]);X2=np.array([features(G,R),features(G,2*R)])
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":p.sha(Path(__file__)),
    "sources":{"CERN_preprint":"https://cds.cern.ch/record/929453/files/ep63_001.pdf?version=1","Nature":"https://doi.org/10.1038/268301a0","accelerated_decay":"https://doi.org/10.1103/PhysRevD.56.953"},
    "reference":ref,"gamma_sd":DG,"radius_nominal_m":R,"radius_uncertainty_m":.001,"published_test":published,
    "conditional_positive":d,"conditional_negative":neg,"previous_rounded_prediction_us":parent["reference"]["mean_lab_us"],
    "redei":rd,"prospective_design":{"features":"epsilon_v*(gamma^2-1)/(G^2-1)+epsilon_a*(a_proper/a_ref)^2","historical_rank":int(np.linalg.matrix_rank(X)),"two_radii_same_gamma_rank":int(np.linalg.matrix_rank(X2)),"scenarios":scenarios},
    "H0_Hplus":{"status":"NOT_IDENTIFIABLE","reason":"No independent Hawking-dependent decay or metric prediction. Both use the same worldline model."},
    "limitations":["CERN measured gamma 29.327(4); uncertainty corresponds to mean radius uncertainty. Radius is nominal, not sampled independently of gamma. Conditional modern residual assumes independent gamma, lifetime errors and modern rest reference; historical interval separately reported.",
    "Only positive muon used for clock bound. Negative residual not independent CPT evidence. Earlier P21.1 is superseded for precise gamma, not overwritten.",
    "Clock hypothesis concerns ideal proper time; dynamical decay changes possible. Uniform linear acceleration Unruh temperature scale only, not a thermal spectrum for circular motion.",
    "Redei length bound is model-specific. Numerical substitution of EFT length is illustrative, no matching of Redei parameter to P13 or SL.",
    "Two-feature rank uses one moving reference plus rest; additional radius scenarios are hypothetical, not measurements. No full likelihood or new experimental evidence."],
    "tests":{"run":t.testsRun,"failures":len(t.failures),"errors":len(t.errors),"skipped":len(t.skipped)},"runtime_s":time.perf_counter()-start}
    assert all(p.sha(ROOT/n)==h for n,h in inputs.items())
    out=ROOT/("P21_2_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("REFERENCE",json.dumps(ref),flush=True)
    print("RESIDUAL",json.dumps(d),"NEGATIVE",json.dumps(neg),flush=True)
    print("REDEI",json.dumps(rd),flush=True)
    print("RANK",result["prospective_design"]["historical_rank"],result["prospective_design"]["two_radii_same_gamma_rank"],flush=True)
    print("P21.2 PASS",out,p.sha(out),"inputs",len(inputs),"tests",t.testsRun,"runtime",result["runtime_s"],flush=True)
if __name__=="__main__":main()
