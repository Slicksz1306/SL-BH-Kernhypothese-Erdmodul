"""P21.3: conditional MDR clock diagnostics, not SL matching."""
import math,json,hashlib,time,unittest
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import P21_2_clock_hypothesis as c
ROOT=Path(__file__).resolve().parent
PARENT="P21_2_20261202T130132434337Z.json"
PH="b8b10eb0cd08ec45f4a54c0451a341e5aa05a93eaac0fe3fc2bcb5e07566c430"
M=.1056583755; PLANCK=1.22089e19; LAMBDA=200000.; TAU=c.TAU
P=M*math.sqrt(c.G*c.G-1)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate(p,m,n):
    if not math.isfinite(p) or p<0 or not math.isfinite(m) or m<=0 or n not in (1,2):raise ValueError("domain")
def coefficient(p,m,n):
    """Fixed momentum first-order coefficient multiplying eta=xi/Lambda**n."""
    validate(p,m,n)
    return p**(n+2)/(2*m*m)*(n+m*m/(p*p+m*m))
def gamma_sr(p,m=M):
    return math.hypot(p,m)/m
def formal_clock_ratio(p,m,n,eta):
    # Algebraic extension of the Hamiltonian/Legendre clock ansatz.
    # This is not a validated all-order DSR theory.
    validate(p,m,n)
    t=eta*p**(n+2)/(m*m);den=1-n*t/2
    if not math.isfinite(t) or abs(t)>.01 or den<=0:raise ValueError("outside perturbative diagnostic")
    u=t*m*m/(m*m+p*p)
    # cancellation-safe relative shift of sqrt(1+u)/den
    return (u/(math.sqrt(1+u)+1)+n*t/2)/den
def bounds(p,m,n,lo,hi):
    k=coefficient(p,m,n)
    if k<=0:raise ValueError("no sensitivity")
    return [lo/k,hi/k]
def features(g,r):
    p=M*math.sqrt(g*g-1)
    return [(g*g-1)/(c.G*c.G-1),coefficient(p,M,1)/coefficient(P,M,1),
    coefficient(p,M,2)/coefficient(P,M,2),((g*g-1)/(c.G*c.G-1)*c.R/r)**2]
class Tests(unittest.TestCase):
    def test_reference_momentum(self):self.assertAlmostEqual(gamma_sr(P),c.G,places=12)
    def test_rest(self):
        for n in (1,2):
            self.assertEqual(coefficient(0,M,n),0);self.assertEqual(formal_clock_ratio(0,M,n,1),0)
    def test_zero_deformation(self):
        for n in (1,2):self.assertEqual(formal_clock_ratio(P,M,n,0),0)
    def test_leading_order(self):
        for n in (1,2):
            for p in (M,P,10.):
                k=coefficient(p,M,n)
                for eps in (-1e-7,1e-7):
                    self.assertTrue(math.isclose(formal_clock_ratio(p,M,n,eps/k),eps,rel_tol=1e-6))
    def test_energy_form_expansion(self):
        for n in (1,2):
            for p in (M,P,10):
                k=coefficient(p,M,n)
                # First Eq. (3): E/m*[1+n eta p^(n+2)/(2m²)].
                for eps in (-1e-5,1e-5):
                    eta=eps/k
                    exact=math.sqrt(1+eta*p**(n+2)/(p*p+M*M))*(1+n*eta*p**(n+2)/(2*M*M))-1
                    self.assertAlmostEqual(exact,eps,places=9)
    def test_sign(self):
        for n in (1,2):
            k=coefficient(P,M,n)
            self.assertGreater(formal_clock_ratio(P,M,n,1e-4/k),0)
            self.assertLess(formal_clock_ratio(P,M,n,-1e-4/k),0)
    def test_domain(self):
        for p,m,n in ((-1,M,1),(P,0,1),(P,M,3),(float("nan"),M,1)):
            with self.assertRaises(ValueError):coefficient(p,m,n)
    def test_validity_gate(self):
        with self.assertRaises(ValueError):formal_clock_ratio(P,M,1,1)
    def test_inversion(self):
        for n in (1,2):
            lo,hi=bounds(P,M,n,-.002,.0016);k=coefficient(P,M,n)
            self.assertAlmostEqual(lo*k,-.002);self.assertAlmostEqual(hi*k,.0016)
    def test_no_rest_bound(self):
        with self.assertRaises(ValueError):bounds(0,M,1,-.002,.002)
    def test_scale_conversion(self):
        for n in (1,2):self.assertAlmostEqual(coefficient(P,M,n)*(2*LAMBDA)**(-n)/(coefficient(P,M,n)*LAMBDA**(-n)),2**(-n))
    def test_asymptotic_power(self):
        for n in (1,2):self.assertTrue(math.isclose(coefficient(2000,M,n)/coefficient(1000,M,n),2**(n+2),rel_tol=1e-7))
    def test_feature_reference(self):self.assertTrue(np.allclose(features(c.G,c.R),1))
    def test_feature_rest(self):self.assertEqual(features(1,c.R),[0,0,0,0])
    def test_rank_single(self):self.assertEqual(np.linalg.matrix_rank([features(c.G,c.R),features(1,c.R)]),1)
    def test_rank_multi(self):
        self.assertEqual(np.linalg.matrix_rank([features(g,r) for g,r in ((12,7),(c.G,7),(50,7),(c.G,14))]),4)
def main():
    start=time.perf_counter();assert sha(ROOT/PARENT)==PH
    parent=json.loads((ROOT/PARENT).read_text());assert parent["status"]=="TECHNICAL_PASS"
    inputs={**parent["inputs"],PARENT:PH,"P21_2_clock_hypothesis.py":parent["script_sha256"]}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    t=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));assert t.wasSuccessful()
    lo,hi=parent["conditional_positive"]["normal_95"];rows={}
    for n in (1,2):
        k=coefficient(P,M,n);eta=bounds(P,M,n,lo,hi)
        xi=[v*LAMBDA**n for v in eta]
        scales={"positive_unit_GeV":(k/hi)**(1/n),"negative_unit_GeV":(k/abs(lo))**(1/n)}
        delta=k/LAMBDA**n
        paper_p=3.094;paper_m=.105658;paper_tau=2.197;paper_y=64.378;paper_sd=.026
        pred=gamma_sr(paper_p,paper_m)*paper_tau
        pp=[(paper_y+s*paper_sd)/pred-1 for s in (-1,1)]
        paper_xi=[v*PLANCK**n for v in bounds(paper_p,paper_m,n,*pp)]
        published=[-2.940e12,4.481e12] if n==1 else [-5.780e30,8.839e30]
        rows[str(n)]={"K_GeV_power_n":k,"eta_95":eta,"xi_at_200TeV_95":xi,"unit_xi_scale_lower_bounds":scales,
        "unit_xi_200TeV_fractional_shift":delta,"formal_clock_positive_shift":formal_clock_ratio(P,M,n,LAMBDA**(-n)) if P**(n+2)/M**2/LAMBDA**n<=.01 else None,
        "paper_input_reproduction":{"SR_prediction_us":pred,"quoted_one_sd_endpoints_residual":pp,"recomputed_Planck_xi_interval":paper_xi,"published_interval":published}}
        print("ORDER",n,json.dumps(rows[str(n)]),flush=True)
    grid=[]
    for p in (.1,1.,P,10.,30.,100.,1000.):
        row={"momentum_GeV":p,"gamma_SR":gamma_sr(p)}
        for n in (1,2):
            k=coefficient(p,M,n);delta=k/LAMBDA**n
            row[f"n{n}"]={"leading_shift":delta,"valid_small_correction":bool(abs(delta)<=.01),"validity_parameter":p**(n+2)/(M*M*LAMBDA**n)}
        grid.append(row)
    design=[(12,7),(c.G,7),(50,7),(c.G,14)]
    X=np.array([features(*q) for q in design])
    U,S,V=np.linalg.svd(X,full_matrices=False)
    # Equal hypothetical per-setting errors; not measurements.
    F=X.T@X/.001**2
    cov=np.linalg.inv(F)
    assert np.allclose(F@cov,np.eye(4),atol=1e-8)
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),
    "source":{"MDR":"https://arxiv.org/abs/2406.05150v3","PDG":"https://pdgprod.lbl.gov/pdgprod/pdgLiveJson/Particle.action?home=&node=S004","CERN":"https://doi.org/10.1038/268301a0"},
    "reference":{"mass_GeV":M,"momentum_inferred_SR_GeV":P,"gamma_SR":c.G,"conditional_positive_epsilon_95":[lo,hi],"lambda_benchmark_GeV":LAMBDA,"planck_GeV":PLANCK},
    "formula":"E^2=p^2+m^2+eta*p^(n+2); first Eq.(3) expanded at fixed p gives K=p^(n+2)/(2*m^2)*(n+m^2/(p^2+m^2)); delta_tau/tau=eta*K. eta=xi/Lambda^n.",
    "orders":rows,"grid":grid,"redei_shift_at_EFT_length":parent["redei"]["shift_if_redei_alpha_equals_EFT_length"],
    "design":{"settings":design,"features_order":["normalized Redei rest-subtracted","MDR1","MDR2","acceleration squared"],"X":X.tolist(),"rank":int(np.linalg.matrix_rank(X)),"singular_values":S.tolist(),"condition":float(S[0]/S[-1]),"hypothetical_equal_sigma":.001,"parameter_sd":np.sqrt(np.diag(cov)).tolist(),"historic_rank":1},
    "limitations":["MDR ansatz plus Finsler clock postulate, not dispersion alone. Use first expression of Eq.(3) and independently expand, no full interacting decay dynamics or magnetic momentum calibration.",
    "Reference momentum inferred from SR gamma, not independently measured here; no full apparatus likelihood. Conditional positive-muon bound inherited from P21.2; published combined benchmark reproduced separately, not independent evidence.",
    "200 TeV is merely a hypothetical suppression scale for MDR, no matching from P13 mediator. Unit xi bounds are conditional and not mass exclusions. Linearized predictions outside small correction gate flagged invalid.",
    "Paper text extraction of second expression Eq.(3) appears to contain extra overall n; page image unavailable. First expression and algebra used; reported paper interval preserved, no forced agreement.",
    "Design rank assumes independent idealized settings, equal errors, fixed rest lifetime and normalized phenomenological features; no experimental feasibility proof or Hawking-dependent prediction."],
    "H0_Hplus":"NOT_IDENTIFIABLE","tests":{"run":t.testsRun,"failures":len(t.failures),"errors":len(t.errors),"skipped":len(t.skipped)},"runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    out=ROOT/("P21_3_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("REFERENCE",r["reference"],flush=True);print("GRID",json.dumps(grid),flush=True);print("DESIGN",json.dumps(r["design"]),flush=True)
    print("P21.3 PASS",out,sha(out),len(inputs),"inputs",t.testsRun,"tests",r["runtime_s"],flush=True)
if __name__=="__main__":main()
