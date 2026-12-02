"""P23.2: conditional mass-balance fixed points, stability and domain audit."""
import json, math, time, unittest
from pathlib import Path
from datetime import datetime, timezone
from scipy.optimize import brentq
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P23_1_accretion as acc
ROOT=Path(__file__).resolve().parent
PARENT="P23_1_20261202T135818482965Z.json"
PH="b3ff2c8d72e46daac42202736b3751d61746786fa5b4d9451c26d57f1b0f82f9"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics","P22_3_rge","P22_4_clfv","P22_5_curvature_state","P22_6_final_audit","P23_1_accretion")
M0=gr.MZ; A=acc.bondi(M0)/M0**2; B=gr.ALPHA; R=A*M0**4/B
def thermal_factor(chi,q):
    if not all(map(math.isfinite,(chi,q))) or chi*chi+q*q>1:raise ValueError("extremality")
    d=math.sqrt(max(0,1-chi*chi-q*q))
    return 64*d**4/((1+d)**2+chi*chi)**3
def eq_mass(f=1.,a=A,b=B):
    if not all(map(math.isfinite,(f,a,b))) or not 0<f or min(a,b)<=0:raise ValueError("positive rates")
    return (b*f/a)**.25
def net(m,f=1.,h=1):
    if not math.isfinite(m) or m<=0 or h not in (0,1) or not math.isfinite(f) or f<0:raise ValueError("domain")
    return A*m*m-h*B*f/(m*m)
def delta_for_R(r):
    # RN family at fixed M0; use delta instead of subtracting nearly equal squares.
    if not 0<r<1:raise ValueError("ratio")
    return brentq(lambda d:64*d**4/(1+d)**6-r,0.,1.,xtol=1e-18)
def fixed_abs_state(d,j,z):
    # j=J c/(G M0^2), z=Q/(sqrt(4 pi eps0 G) M0), 0<=delta<1
    if not 0<=d<1 or j==z==0:raise ValueError("domain")
    u=1-d*d
    m2=(z*z+math.hypot(z*z,2*math.sqrt(u)*j))/(2*u)
    m=math.sqrt(m2);chi=j/m2;q=z/m
    f=64*d**4/((1+d)**2+chi*chi)**3
    return m,chi,q,f
def residual(d,j,z):
    m,chi,q,f=fixed_abs_state(d,j,z)
    return R*m**4-f
def fixed_abs_roots(j,z):
    # Choose one fixed-charge/spin family; bracket near and far branches.
    low=brentq(lambda d:residual(d,j,z),0,0.1,xtol=1e-18)
    # Far branch solved in log(m) rather than delta near 1.
    def g(lm):
        m=math.exp(lm); return R*m**4-thermal_factor(j/m**2,z/m)
    high=brentq(g,math.log(2),math.log(1e8),xtol=1e-13)
    m,x,q,f=fixed_abs_state(low,j,z)
    # local sign on either side in monotonically increasing mass
    if not residual(low*.9,j,z)>0>residual(low*1.1,j,z):raise RuntimeError("low sign")
    if not g(high-.001)<0<g(high+.001):raise RuntimeError("high sign")
    far=math.exp(high)
    return dict(extremal_mass_kg=fixed_abs_state(0,j,z)[0]*M0,
       lower={"mass_kg":m*M0,"delta":low,"chi":x,"q":q,"thermal_factor":f,"stability":"ATTRACTING_MASS_ONLY","continuum_gate":acc.scales(m*M0)["continuum_gate"],"relative_mass_excess_over_extremal":(m/fixed_abs_state(0,j,z)[0]-1)},
       upper={"mass_kg":far*M0,"stability":"REPELLING_MASS_ONLY","continuum_gate":acc.scales(far*M0)["continuum_gate"]})
class Tests(unittest.TestCase):
    def test_reference(self):self.assertTrue(math.isclose(R,acc.bondi(M0)/(B/M0**2)))
    def test_neutral_factor(self):self.assertEqual(thermal_factor(0,0),1)
    def test_extremal_factor(self):self.assertEqual(thermal_factor(.6,.8),0)
    def test_factor_positive(self):self.assertGreater(thermal_factor(.6,.799),0)
    def test_factor_signs(self):self.assertEqual(thermal_factor(.6,.6),thermal_factor(-.6,-.6))
    def test_domain(self):
        with self.assertRaises(ValueError):thermal_factor(.9,.9)
        with self.assertRaises(ValueError):eq_mass(0)
    def test_eq(self):
        m=eq_mass();self.assertTrue(abs(net(m))<1e-12*A*m*m)
    def test_eq_scaling(self):self.assertAlmostEqual(eq_mass(.0625)/eq_mass(),.5)
    def test_unstable(self):
        m=eq_mass();self.assertLess(net(.99*m),0);self.assertGreater(net(1.01*m),0)
    def test_derivative(self):
        m=eq_mass();d=(net(m*(1+1e-5))-net(m*(1-1e-5)))/(2e-5*m)
        self.assertTrue(math.isclose(d,4*A*m,rel_tol=1e-9))
    def test_H0(self):self.assertGreater(net(M0,h=0),0)
    def test_RN_delta(self):
        d=delta_for_R(R);self.assertTrue(math.isclose(64*d**4/(1+d)**6,R,rel_tol=1e-12))
    def test_fixed_abs_invariant(self):
        m,x,q,f=fixed_abs_state(.2,.6,.799)
        self.assertTrue(math.isclose(x*x+q*q,.96,rel_tol=1e-14))
        self.assertAlmostEqual(x*m*m,.6);self.assertAlmostEqual(q*m,.799)
    def test_fixed_abs_extremal(self):
        m,x,q,f=fixed_abs_state(0,.6,.799);self.assertAlmostEqual(x*x+q*q,1);self.assertEqual(f,0)
    def test_fixed_abs_roots(self):
        r=fixed_abs_roots(.6,.799)
        self.assertLess(r["lower"]["mass_kg"],M0)
        self.assertGreater(r["upper"]["mass_kg"],M0)
        self.assertFalse(r["lower"]["continuum_gate"])
    def test_thermal_suppression(self):self.assertGreater(thermal_factor(.6,.799),R)
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P23_1_accretion.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==239 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    rows=[]
    for chi,q in ((0,0),(0,.6),(.6,0),(.6,.6),(.6,.799)):
        f=thermal_factor(chi,q);m=eq_mass(f)
        rows.append(dict(chi=chi,q=q,thermal_factor=f,loss_at_M0_kg_s=B*f/M0**2,accretion_to_loss_at_M0=R/f,
           formal_equilibrium_kg=m,formal_growth_e_fold_s=1/(4*A*m),scales=acc.scales(m)))
    d=delta_for_R(R);q=math.sqrt(1-d*d)
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
       "A_kg_minus1_s_minus1":A,"B_kg3_s_minus1":B,"M0_kg":M0,"balance_suppression_required":R,
       "H0":"NO_POSITIVE_FIXED_POINT_IF_A_POSITIVE","fixed_normalized_charges_rows":rows,
       "RN_required_at_M0":{"delta":d,"q":q,"1_minus_q":d*d/(1+q)},
       "fixed_absolute_JQ_family":fixed_abs_roots(.6,.799),
       "limitations":["Bondi law at M0 fails continuum gate; no actual Earth-core accretion derived. Fixed reservoir, no feedback, no solid mechanics. Passing atom-spacing gate is not proof of Bondi validity.",
       "Emission factor from P22.2b area*T^4 toy, no greybody or particle species. Fixed normalized charges impose external evolution not accounted for by mass-only law.",
       "Fixed absolute J,Q family assumes neutral mass inflow and thermal loss with zero angular momentum and charge flux. No Schwinger or superradiance, so attracting lower mass root is not a physically demonstrated stable KN object. It lies in failed continuum domain.",
       "H0 omits thermal term only; additional processes not modeled. No evidence of Earth-core BH. No 549 pre-P21 checks rerun."],
       "sources":["https://doi.org/10.1093/mnras/112.2.195","https://doi.org/10.1103/d19k-zfjf"],
       "tests":{"previous":old.testsRun,"new":new.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":788+new.testsRun},"runtime_s":time.perf_counter()-start}
    s.verify(inputs)
    out=ROOT/("P23_2_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("A B R",A,B,R);print("ROWS",json.dumps(rows));print("RN",result["RN_required_at_M0"]);print("ABS",json.dumps(result["fixed_absolute_JQ_family"]))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
