"""P23.3: conditional coupled stability, no physical charge/spin transport closure."""
import json, math, time, unittest
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P22_2a_kerr_newman as kn
import P23_2_equilibrium as eq
ROOT=Path(__file__).resolve().parent
PARENT="P23_2_20261202T140150385507Z.json"
PH="01495e73c22f8f7cdcf372257873f23826de4c9ae3b98e6869629cc0f9c1280f"
MODULES=eq.MODULES+("P23_2_equilibrium",)
M0=eq.M0; R=eq.R; T0=M0**3/eq.B
def geometry(m,j,z):
    if not all(map(math.isfinite,(m,j,z))) or m<=0:raise ValueError("state")
    x=j/m**2;q=z/m;D=1-x*x-q*q
    if D<0:raise ValueError("superextremal")
    d=math.sqrt(D);den=(1+d)**2+x*x
    return x,q,d,den
def rhs(y,h,rj,rq):
    if h not in (0,1) or not all(math.isfinite(v) and v>=0 for v in (rj,rq)):raise ValueError("parameters")
    m,j,z=y;x,q,d,den=geometry(m,j,z)
    dj=-rj*j;dz=-rq*z
    omega=x/(m*den);phi=q*(1+d)/den
    dm=R*m*m-h*64*d**4/(den**3*m*m)+omega*dj+phi*dz
    return np.array([dm,dj,dz])
def mass_derivative(m,x,q,d):
    den=(1+d)**2+x*x; f=64*d**4/den**3
    if d<=0:raise ValueError("subextremal derivative")
    dp=(2*x*x+q*q)/(m*d)
    denp=2*(1+d)*dp-4*x*x/m
    fp=f*(4*dp/d-3*denp/den)
    return 2*R*m+2*f/m**3-fp/m**2
def neutral_jac(h,rj,rq):
    if h!=1:raise ValueError("no positive neutral H0 root")
    m=eq.eq_mass()/M0
    return np.diag([4*R*m,-rj,-rq])
def discriminant_rate(m,j,z,dm,dj,dz):
    return (4*j*j/m**5+2*z*z/m**3)*dm-2*j*dj/m**4-2*z*dz/m**2
def lower():
    r=eq.fixed_abs_roots(.6,.799)["lower"]
    return r,r["mass_kg"]/M0
class Tests(unittest.TestCase):
    def test_domain(self):
        with self.assertRaises(ValueError):rhs((1,1,1),1,0,0)
        with self.assertRaises(ValueError):rhs((1,0,0),1,-1,0)
    def test_neutral_root(self):
        m=eq.eq_mass()/M0
        self.assertLess(abs(rhs((m,0,0),1,1,1)[0]),1e-12*R*m*m)
    def test_neutral_eigenvalues(self):
        a=np.linalg.eigvalsh(neutral_jac(1,1,2))
        self.assertEqual(list(np.sign(a)),[-1,-1,1])
    def test_neutral_derivative(self):
        m=eq.eq_mass()/M0
        self.assertTrue(math.isclose(mass_derivative(m,0,0,1),4*R*m))
    def test_lower_attraction(self):
        r,m=lower()
        self.assertLess(mass_derivative(m,r["chi"],r["q"],r["delta"]),0)
    def test_lower_not_fixed(self):
        r,m=lower()
        v=rhs((m,.6,.799),1,1e-9,1e-9)
        self.assertLess(v[1],0);self.assertLess(v[2],0)
    def test_h0_charge_spin(self):
        self.assertEqual(rhs((1,.6,.6),0,1,1)[1:].tolist(),rhs((1,.6,.6),1,1,1)[1:].tolist())
    def test_h0_neutral(self):
        self.assertGreater(rhs((1,0,0),0,1,1)[0],0)
    def test_h0_no_root(self):
        with self.assertRaises(ValueError):neutral_jac(0,1,1)
    def test_dD(self):
        y=np.array([1.,.6,.6]);v=rhs(y,1,.1,.2);e=1e-6
        g=lambda t:geometry(*t)[2]**2
        n=(g(y+e*v)-g(y-e*v))/(2*e)
        self.assertTrue(math.isclose(n,discriminant_rate(*y,*v),rel_tol=1e-8))
    def test_boundary_inflow(self):
        m=1.;j=.6;z=.8
        self.assertGreater(discriminant_rate(m,j,z,R,0,0),0)
    def test_reversible_extraction_sign(self):
        v=rhs((1,.6,.6),0,1,1)
        self.assertLess(v[0],R)
    def test_sign_symmetry(self):
        a=rhs((1,.6,.6),1,.1,.2);b=rhs((1,-.6,-.6),1,.1,.2)
        self.assertAlmostEqual(a[0],b[0]);self.assertTrue(np.allclose(a[1:],-b[1:]))
    def test_derivative_check(self):
        m=1.;j=.6;z=.6;x,q,d,_=geometry(m,j,z);e=1e-6
        n=(rhs((m+e,j,z),1,0,0)[0]-rhs((m-e,j,z),1,0,0)[0])/(2*e)
        self.assertTrue(math.isclose(n,mass_derivative(m,x,q,d),rel_tol=1e-8))
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P23_2_equilibrium.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==255 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    r,m=lower()
    lam=mass_derivative(m,r["chi"],r["q"],r["delta"])/T0
    # Hold the state fixed and calculate instantaneous drift, not a time evolution.
    rows=[]
    for h in (0,1):
        for rate in (0.,1e-12,1e-9,1e-6,1.):
            dm,dj,dz=rhs((m,.6,.799),h,rate,rate)
            rows.append(dict(h=h,dimensionless_relaxation=rate,rate_per_s=rate/T0,
              mass_rate_kg_s=float(dm*M0/T0),relative_charge_rate_per_s=float(dz/.799/T0),
              relative_spin_rate_per_s=float(dj/.6/T0),D_rate_per_s=float(discriminant_rate(m,.6,.799,dm,dj,dz)/T0)))
    near=kn.kn(r["mass_kg"],r["chi"],r["q"])
    gap=r["mass_kg"]-p["fixed_absolute_JQ_family"]["extremal_mass_kg"]
    qmax=kn.QUNIT*M0
    charge_step_mass=abs(r["q"])/(1+r["chi"]**2)*kn.EV/kn.QUNIT
    neutral=neutral_jac(1,1,1).diagonal()/T0
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "time_scale_s":T0,"lower_mass_only":{"mass_kg":r["mass_kg"],"lambda_per_s":lam,"e_fold_s":-1/lam,"mass_gap_kg":gap,
        "Q_C":.799*qmax,"J_kg_m2_s":.6*gr.G*M0**2/gr.C,"formal_T_K":near["T_formal_K"],
        "one_elementary_charge_extremal_mass_shift_kg":charge_step_mass,"gap_over_shift":gap/charge_step_mass},
      "neutral_equilibrium":{"mass_kg":eq.eq_mass(),"sample_eigenvalues_per_s":neutral.tolist(),"status":"SADDLE_IF_BOTH_DAMPING_POSITIVE"},
      "instantaneous_sensitivity":rows,"full_fixed_points":{"H0":"NONE_FOR_POSITIVE_ACCRETION_AND_BOTH_DAMPING_POSITIVE","Hplus":"NEUTRAL_SADDLE_ONLY_FOR_BOTH_DAMPING_POSITIVE","charged_lower":"NOT_FIXED_IF_EITHER_NONZERO_LOSS_WITH_NONZERO_J_OR_Q"},
      "limitations":["Dimensionless m=M/M0, j=Jc/(G M0^2), z=Q/(sqrt(4 pi eps0 G) M0), time t/T0. Rates prescribed exponential, not derived Schwinger or superradiant rates.",
      "Extraction at reversible first-law threshold, not actual emission energetics. Instantaneous drift only, no integration or physical lifetime. Near lower root computed with stable delta coordinate from P23.2; direct subtraction has finite precision.",
      "Neutral Jacobian exact for toy at neutral root; lower eigenvalue only in constrained mass direction. Zero JQ damping leaves neutral directions, not asymptotic full stability. External replenishment/feedback absent.",
      "Charge step estimates geometric extremal mass change at fixed J, not a physical charge injection or discharge trajectory; energy conservation and environment need separate treatment.",
      "Bondi extrapolation fails near lower root. No actual Earth-core transport, no full QFT emission, no evidence of existence. 549 older tests not rerun."],
      "sources":["https://doi.org/10.1103/PhysRevD.41.1142","https://doi.org/10.1103/PhysRevD.14.3260","https://doi.org/10.1007/JHEP01(2026)109"],
      "tests":{"previous":old.testsRun,"new":new.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":804+new.testsRun},"runtime_s":time.perf_counter()-start}
    s.verify(inputs)
    out=ROOT/("P23_3_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("LOWER",json.dumps(result["lower_mass_only"]));print("NEUTRAL",json.dumps(result["neutral_equilibrium"]))
    print("DRIFT",json.dumps(rows));print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
