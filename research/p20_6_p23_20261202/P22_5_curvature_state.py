"""P22.5: curvature portal and far-zone state-flux response benchmarks, no microscopic matching."""
import json, math, time, unittest
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import P22_1_scalar_matching as s
import P21_4_gravity_clocks as gr
import P22_2a_kerr_newman as kn
ROOT=Path(__file__).resolve().parent
PARENT="P22_4_20261202T134737312324Z.json"
PH="63fb290c8981f0014372e7db6661b2cdbeb6ef987caa99a39197812ee38938c5"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics","P22_3_rge","P22_4_clfv")
HC=gr.HBAR*gr.C/(1e9*gr.EV); SCALE=200e3; L=HC/SCALE
def rn(m,r,q):
    hor=kn.kn(m,0,q)
    if not math.isfinite(r) or r<=hor["rplus_m"]:raise ValueError("outside horizon required")
    g=gr.G*m/gr.C**2; x=g/r; y=q*q*x*x
    # R=0, K=(48x^2-96xy+56y^2)/r^4; positive completed square
    k=(48*(x-y)**2+8*y*y)/r**4
    i=4*y*y/r**4
    return dict(R_m_minus2=0.,K_m_minus4=k,I_m_minus4=i,K_over_scale4=k*L**4,I_over_scale4=i*L**4,
        curvature_length_m=k**(-.25),local_muon_gate=bool(min(r,k**(-.25))>100*gr.LMU),
        EFT_scale_gate=bool(min(r,k**(-.25))>100*L),r_over_rs=r/gr.rs(m))
def kerr_equator(m,r,chi):
    if r<=kn.kn(m,chi,0)["rplus_m"]:raise ValueError("outside horizon required")
    return 48*(gr.G*m/gr.C**2)**2/r**6
def flux(m,r,h):
    if h not in (0,1) or not math.isfinite(r) or r<1e3*gr.rs(m):raise ValueError("far zone only")
    if gr.rs(m)<=100*gr.LP:raise ValueError("sub Planck")
    power=h*gr.ALPHA*gr.C**2/m**2
    # Stationary spherical outward null flux at large r; rho in static observer frame.
    f=1-gr.rs(m)/r
    rho=power/(4*math.pi*r*r*gr.C*f)
    return dict(P_W=power,rho_J_m3=rho,rho_over_scale4=rho*HC**3/(1e9*gr.EV*SCALE**4))
def response(c0,ck,ci,crho,geo,rho):
    return c0+ck*geo["K_over_scale4"]+ci*geo["I_over_scale4"]+crho*rho
def ratio(c):
    return s.width(0,*s.match(c,0,SCALE))/s.TOTAL
class Tests(unittest.TestCase):
    def test_schwarzschild(self):
        r=10*gr.rs(gr.MZ);a=rn(gr.MZ,r,0)
        self.assertTrue(math.isclose(a["K_m_minus4"],12*gr.rs(gr.MZ)**2/r**6))
        self.assertEqual(a["I_m_minus4"],0)
    def test_R_zero(self):self.assertEqual(rn(gr.MZ,10*gr.rs(gr.MZ),.6)["R_m_minus2"],0)
    def test_Ricci_charge(self):
        r=10*gr.rs(gr.MZ)
        self.assertTrue(math.isclose(rn(gr.MZ,r,.4)["I_m_minus4"]/rn(gr.MZ,r,.2)["I_m_minus4"],16))
    def test_charge_sign(self):self.assertEqual(rn(gr.MZ,1,.6),rn(gr.MZ,1,-.6))
    def test_radial_scaling(self):
        a,b=[rn(gr.MZ,r,0)["K_m_minus4"] for r in (1,2)]
        self.assertAlmostEqual(a/b,64)
    def test_kerr_equator(self):self.assertTrue(math.isclose(kerr_equator(gr.MZ,1,.7),rn(gr.MZ,1,0)["K_m_minus4"]))
    def test_horizon(self):
        with self.assertRaises(ValueError):rn(gr.MZ,gr.rs(gr.MZ),0)
    def test_gev_conversion(self):self.assertTrue(math.isclose(L,gr.L,rel_tol=1e-14))
    def test_gates(self):
        self.assertFalse(rn(gr.MZ,10*gr.rs(gr.MZ),0)["local_muon_gate"])
        self.assertTrue(rn(gr.MZ,1,0)["local_muon_gate"])
    def test_flux_zero(self):self.assertEqual(flux(gr.MZ,1,0)["rho_over_scale4"],0)
    def test_flux_scaling(self):
        a,b=[flux(gr.MZ,r,1)["rho_J_m3"] for r in (1,2)]
        self.assertAlmostEqual(a/b,4)
    def test_flux_domain(self):
        with self.assertRaises(ValueError):flux(gr.MZ,10*gr.rs(gr.MZ),1)
        with self.assertRaises(ValueError):flux(gr.ME,1,1)
    def test_geometry_degeneracy(self):
        a=rn(gr.MZ,1,.6)
        self.assertEqual(response(0,1,1,0,a,0),response(0,1,1,0,a,1))
    def test_response_difference(self):
        a=rn(gr.MZ,1,0)
        self.assertEqual(response(0,0,0,2,a,1e-8),2e-8)
    def test_branching_scaling(self):self.assertTrue(math.isclose(ratio(2e-8)/ratio(1e-8),4))
    def test_rank(self):
        self.assertEqual(np.linalg.matrix_rank([[1,1,1],[1,1,1]]),1)
        self.assertEqual(np.linalg.matrix_rank([[1,1,0],[1,1,1]]),2)
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_4_clfv.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==195 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    rows=[]
    for q in (0,.6,.99):
        for r in (10*gr.rs(gr.MZ),1e3*gr.rs(gr.MZ),1e9*gr.rs(gr.MZ),1.):
            a=rn(gr.MZ,r,q)
            rows.append(dict(q=q,r_m=r,**a,unit_K_only_width_ratio=ratio(a["K_over_scale4"])))
    flows=[]
    for r in (1e3*gr.rs(gr.MZ),1e9*gr.rs(gr.MZ),1.):
        a=rn(gr.MZ,r,0);b=flux(gr.MZ,r,1)
        flows.append(dict(r_m=r,local_muon_gate=a["local_muon_gate"],**b,
            unit_flux_only_width_ratio=ratio(b["rho_over_scale4"])))
    s.verify(inputs)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
        "scale_GeV":SCALE,"reference_mass_kg":gr.MZ,"curvature_rows":rows,"flux_rows":flows,
        "operator_dimensions":{"base":5,"R":7,"K":9,"Ricci_squared":9},
        "H0_Hplus":{"fixed_geometry":"IDENTICAL_CURVATURE_PORTAL","flux":"PHENOMENOLOGICAL_OBSERVER_RESPONSE_ONLY","microscopic_matching":"NOT_DERIVED"},
        "limitations":["RN exterior curvature exact within classical electrovac, Kerr equator only for neutral rotation. General rotating charged invariant and full basis not computed.",
        "Scale gates illustrative necessary checks only. No local particle decay prediction when muon gate fails. No sub-Planck evaluation.",
        "Flux is old neutral Schwarzschild toy power, spherical far-zone null flux, not full renormalized stress tensor. H0 zero outgoing toy flux is NOT a specified regular quantum state.",
        "rho=Tmunu u^mu u^nu is observer dependent; response is worldline benchmark, not a local Lorentz-invariant vacuum Wilson coefficient or derived covariant field-theory operator. Unit coefficients arbitrary. No mapping between scalar field X and Hawking radiation.",
        "Width ratios use massless X and single chirality. Curvature/flux benchmarks separate, not combined; no experimental likelihood. P22.2 UV issues unchanged."],
        "sources":["https://doi.org/10.1103/PhysRevD.108.125004","https://arxiv.org/abs/1401.2026","https://doi.org/10.1140/epjc/s10052-025-14552-9"],
        "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":744+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_5_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("CURVATURE",json.dumps(rows));print("FLUX",json.dumps(flows))
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
