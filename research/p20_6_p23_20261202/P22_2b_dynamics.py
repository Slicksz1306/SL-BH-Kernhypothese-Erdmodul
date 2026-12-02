"""P22.2b: reversible extraction and thermal toy, not physical KN greybody evolution."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import P22_2a_kerr_newman as kn
import P22_1_scalar_matching as scalar
import P21_4_gravity_clocks as gr
ROOT=Path(__file__).resolve().parent
PARENT="P22_2a_20261202T133632884528Z.json"
PH="b57533ef759a3c8dc26f6924ba3b90298d481f01ea5a80236825760761927e89"
M0=gr.MZ; T0=M0**3/gr.ALPHA
def mass(u,j,z):
    if not all(map(math.isfinite,(u,j,z))) or u<=0:raise ValueError("state")
    return math.hypot(u+z*z/(4*u),j/(2*u))
def state(u,j,z):
    m=mass(u,j,z)
    # Signed branch discriminant from the Christodoulou-Ruffini mass formula.
    # Negative sign is the inner-area branch; cannot evolve it as outer area.
    s=(16*u**4-z**4-4*j*j)/(16*u*u*m*m)
    chi=j/m**2;q=z/m
    den=4*u*u/(m*m)
    return m,chi,q,s,den
def initial(chi,q):
    if not all(map(math.isfinite,(chi,q))) or chi*chi+q*q>=1:raise ValueError("strictly subextremal initial state")
    u=math.sqrt((1+math.sqrt(1-chi*chi-q*q))**2+chi*chi)/2
    return np.array([u,chi,q,0.])
def rhs(t,y,h,rj,rq):
    u,j,z,_=y;m,chi,q,s,den=state(u,j,z)
    # Smooth algebraic continuation for solver trial stages only; terminal branch gate below.
    delta=max(0.,s);xp=1+delta
    dj=-rj*j;dz=-rq*z
    # F = (A/A_S)*(T/T_S)^4 = 64 delta^4/den^3
    thermal=h*64*delta**4/(den**3*m*m)
    du=-h*16*delta**3/(m*den**2*u)
    # Extraction at reversible threshold, not a spontaneous discharge rate.
    omega=chi/(m*den);phi=q*xp/den
    de=thermal-omega*dj-phi*dz
    return np.array([du,dj,dz,de])
def evolve(chi,q,h,rj,rq,end=.1,rtol=1e-10):
    if h not in (0,1) or not all(map(math.isfinite,(rj,rq,end))) or min(rj,rq)<0 or not 0<end<=.15:raise ValueError("scenario")
    y0=initial(chi,q)
    def branch(t,y):return state(*y[:3])[3]-1e-7
    branch.terminal=True;branch.direction=-1
    def lowmass(t,y):return mass(*y[:3])-.2
    lowmass.terminal=True;lowmass.direction=-1
    sol=solve_ivp(lambda t,y:rhs(t,y,h,rj,rq),(0,end),y0,rtol=rtol,atol=rtol*.01,dense_output=True,events=(branch,lowmass),max_step=.005)
    if not sol.success:raise RuntimeError(sol.message)
    rows=[]
    for t,y in zip(np.linspace(0,sol.t[-1],11),sol.sol(np.linspace(0,sol.t[-1],11)).T):
        u,j,z,e=y;m,x,q,s,den=state(u,j,z)
        if s<=0:raise RuntimeError("outer branch")
        rows.append(dict(t_dimensionless=float(t),t_s=float(t*T0),mass_fraction=m,chi=x,q=q,absolute_J_fraction_of_initial_scale=float(j),absolute_Q_fraction_of_initial_scale=float(z),area_fraction=float((u/y0[0])**2),emitted_energy_fraction=float(e),energy_residual=float(m+e-1),D=s*s,T_over_initial_Schwarzschild=4*s/(den*m)))
    return rows,sol.status
class Tests(unittest.TestCase):
    def test_mass_inverse(self):
        for x,q in ((0,0),(.6,.6),(.9,.1),(-.4,.5)):
            self.assertAlmostEqual(mass(*initial(x,q)[:3]),1,places=14)
    def test_branch(self):
        for x,q in ((0,0),(.6,.6),(.9,.1)):
            y=initial(x,q);m,a,b,s,den=state(*y[:3]);self.assertAlmostEqual(s*s,1-a*a-b*b,places=14)
    def test_irr_KN(self):
        for x,q in ((0,0),(.6,.6),(.8,0),(0,.9)):
            self.assertAlmostEqual(initial(x,q)[0]**2,kn.kn(M0,x,q)["area_m2"]/(4*math.pi*gr.rs(M0)**2),places=14)
    def test_H0_frozen(self):
        rows,_=evolve(.6,.6,0,0,0);self.assertEqual(rows[0]["mass_fraction"],rows[-1]["mass_fraction"])
    def test_schwarzschild(self):
        rows,_=evolve(0,0,1,0,0);self.assertAlmostEqual(rows[-1]["mass_fraction"],(1-.3)**(1/3),places=10)
    def test_reversible_area(self):
        rows,_=evolve(.6,.6,0,4,4);self.assertTrue(all(abs(r["area_fraction"]-1)<1e-14 for r in rows))
    def test_reversible_mass(self):
        rows,_=evolve(.6,.6,0,4,4);self.assertLess(rows[-1]["mass_fraction"],1)
    def test_thermal_area(self):
        rows,_=evolve(.6,.6,1,4,4);self.assertLess(rows[-1]["area_fraction"],1)
    def test_energy(self):
        for h in (0,1):
            rows,_=evolve(.6,.6,h,4,4);self.assertLess(max(abs(r["energy_residual"]) for r in rows),1e-9)
    def test_signs(self):
        a,_=evolve(.6,.6,1,4,4);b,_=evolve(-.6,-.6,1,4,4)
        self.assertAlmostEqual(a[-1]["mass_fraction"],b[-1]["mass_fraction"])
        self.assertAlmostEqual(a[-1]["chi"],-b[-1]["chi"])
    def test_fixed_absolute_charge(self):
        a,_=evolve(0,.6,1,0,0);self.assertGreater(a[-1]["q"],a[0]["q"])
    def test_fixed_absolute_spin(self):
        a,_=evolve(.6,0,1,0,0);self.assertGreater(a[-1]["chi"],a[0]["chi"])
    def test_relaxation(self):
        a,_=evolve(.6,.6,0,4,4);self.assertAlmostEqual(a[-1]["absolute_Q_fraction_of_initial_scale"],.6*math.exp(-.4),places=10)
    def test_convergence(self):
        a,_=evolve(.6,.6,1,4,4,rtol=1e-8);b,_=evolve(.6,.6,1,4,4,rtol=1e-12)
        self.assertLess(abs(a[-1]["mass_fraction"]-b[-1]["mass_fraction"]),1e-8)
    def test_invalid(self):
        with self.assertRaises(ValueError):evolve(.9,.9,1,0,0)
        with self.assertRaises(ValueError):evolve(0,0,2,0,0)
    def test_extremal_rejected(self):
        with self.assertRaises(ValueError):initial(.6,.8)
    def test_first_law_derivative(self):
        y=initial(.6,.6);dy=rhs(0,y,1,4,4);h=1e-6
        numeric=(mass(*(y[:3]+h*dy[:3]))-mass(*(y[:3]-h*dy[:3])))/(2*h)
        self.assertTrue(math.isclose(numeric,-dy[3],rel_tol=1e-8))
    def test_extraction_bounds(self):
        self.assertAlmostEqual(1-math.sqrt(.5),.2928932188134524)
        self.assertAlmostEqual(mass(.5,0,1),1)
def main():
    start=time.perf_counter()
    if scalar.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_2a_kerr_newman.py":p["script_sha256"]}
    scalar.verify(inputs)
    modules=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman")
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(modules))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==150 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    runs={}
    for name,x,q in (("neutral",0,0),("charged",0,.6),("rotating",.6,0),("mixed",.6,.6),("near_extremal",.6,.799)):
        for mode,rj,rq in (("fixed_JQ",0,0),("slow_relaxation",1,1),("fast_relaxation",4,4)):
            for h in (0,1):
                rows,status=evolve(x,q,h,rj,rq)
                if max(abs(r["energy_residual"]) for r in rows)>1e-8:raise RuntimeError("energy balance")
                runs[f"{name}:{mode}:H{h}"]={"rows":rows,"stop_status":status,"rJ_dimensionless":rj,"rQ_dimensionless":rq}
    scalar.verify(inputs)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":scalar.sha(__file__),
        "reference":{"M0_kg":M0,"time_unit_s":T0,"Schwarzschild_reference_lifetime_s":T0/3,"duration_s":T0*.1,"alpha_kg3_s":gr.ALPHA},
        "runs":runs,"max_energy_residual":max(abs(r["energy_residual"]) for v in runs.values() for r in v["rows"]),
        "scope":["Only horizon-matched mass, no sub-Planck evolution. Quasistationary outer branch, illustrative stop gates, no endpoint.",
        "H0 no thermal term; H1 thermal toy proportional to horizon area times T^4 normalized to the old Schwarzschild coefficient. Not full Hawking flux or temperature-dependent particle degrees of freedom.",
        "Absolute J and Q prescribed exponential relaxation; energy extracted at reversible first-law threshold. Rates chosen for sensitivity, NOT physical Schwinger or superradiance predictions. H0 with zero extraction is frozen by construction, no stability evidence.",
        "No stochastic charge quanta, greybody factors, accretion, environment, microscopic matching or quantum gravity. Extremal initial conditions excluded. P22.2 anomaly failure unchanged."],
        "sources":["https://doi.org/10.1140/epjc/s10052-019-7161-1","https://doi.org/10.1103/PhysRevD.94.024019"],
        "tests":{"previous":old.testsRun,"new":new.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":699+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_2b_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("REFERENCE",report["reference"],"RUNS",len(runs),"MAX_RESIDUAL",report["max_energy_residual"])
    for k,v in runs.items():
        r=v["rows"][-1];print(k,"M",r["mass_fraction"],"chi",r["chi"],"q",r["q"],"A",r["area_fraction"],"D",r["D"],"stop",v["stop_status"])
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,scalar.sha(out),"SCRIPT",scalar.sha(__file__),flush=True)
if __name__=="__main__":main()
