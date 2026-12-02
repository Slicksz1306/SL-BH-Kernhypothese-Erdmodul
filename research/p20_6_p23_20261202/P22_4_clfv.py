"""P22.4: published endpoint CLFV limits, conditional scalar recast, no combined fit."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import P22_1_scalar_matching as s
ROOT=Path(__file__).resolve().parent
PARENT="P22_3_20261202T134405535833Z.json"
PH="1728be36cf89ff87bd60962d03ca9a8dd29e081ab472a645e2202460daa84f23"
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics","P22_3_rge")
END={-1:58e-6,0:21e-6,1:10e-6}
AVG={-1:10e-6,0:9e-6,1:6e-6}
def unit_width(mx,scale,theta,phase):
    return s.width(mx,*s.match(math.cos(theta),math.sin(theta)*complex(math.cos(phase),math.sin(phase)),scale))
def norm_limit(mx,scale,b,theta,phase):
    if not 0<b<1:raise ValueError("branching")
    w=unit_width(mx,scale,theta,phase)
    if w<=0:raise ValueError("closed or null")
    return math.sqrt(b*s.TOTAL/w)
def asymmetry_minus(mx,gl,gr):
    # mu- spin convention: 1 + P alpha cos(theta), outgoing electron.
    # CP-conjugate mu+ has opposite alpha, so TWIST A = alpha.
    if not 0<=mx<s.MU-s.ME:raise ValueError("kinematics")
    a=(s.MU-s.ME-mx)*(s.MU-s.ME+mx);b=(s.MU+s.ME-mx)*(s.MU+s.ME+mx)
    spinavg=(abs(gl+gr)**2*b+abs(gl-gr)**2*a)/4
    if spinavg<=0:raise ValueError("zero amplitude")
    return (abs(gl)**2-abs(gr)**2)*math.sqrt(a*b)/(2*spinavg)
def dipole_limit(b):
    # Defined by B = m_mu^3/(16 pi Gamma_mu)*(|D_L|^2+|D_R|^2), me=0.
    if not 0<b<1:raise ValueError("branching")
    return math.sqrt(16*math.pi*s.TOTAL*b/s.MU**3)
def parity(n_x,n_e):return (-1)**(n_x+n_e)
class Tests(unittest.TestCase):
    def test_isotropic(self):
        for ph in (0,math.pi/2,math.pi):self.assertAlmostEqual(asymmetry_minus(0,1,complex(math.cos(ph),math.sin(ph))),0)
    def test_chiral(self):
        self.assertAlmostEqual(asymmetry_minus(0,1,0),(s.MU**2-s.ME**2)/(s.MU**2+s.ME**2))
        self.assertAlmostEqual(asymmetry_minus(0,0,1),-asymmetry_minus(0,1,0))
    def test_threshold(self):self.assertLess(abs(asymmetry_minus((s.MU-s.ME)*(1-1e-10),1,0)),.01)
    def test_asym_bounds(self):
        for mx in (0,.05,.1):
            for theta in np.linspace(0,math.pi/2,11):
                gl,gr=s.match(math.cos(theta),math.sin(theta)*1j,200e3)
                self.assertLessEqual(abs(asymmetry_minus(mx,gl,gr)),1+1e-14)
    def test_iso_bound(self):
        c=norm_limit(0,200e3,END[0],math.pi/4,0)
        self.assertTrue(math.isclose(c*c*unit_width(0,200e3,math.pi/4,0)/s.TOTAL,END[0]))
    def test_scale(self):self.assertAlmostEqual(norm_limit(0,200e3,END[0],math.pi/4,0)/norm_limit(0,100e3,END[0],math.pi/4,0),2)
    def test_phase(self):self.assertLess(norm_limit(0,200e3,END[0],math.pi/4,0),norm_limit(0,200e3,END[0],math.pi/4,math.pi))
    def test_endpoint_cl(self):self.assertEqual(END[-1]/END[1],5.8)
    def test_invalid(self):
        with self.assertRaises(ValueError):norm_limit(.2,200e3,END[0],0,0)
        with self.assertRaises(ValueError):asymmetry_minus(0,0,0)
    def test_dipole(self):
        d=dipole_limit(1.5e-13)
        self.assertTrue(math.isclose(s.MU**3*d*d/(16*math.pi*s.TOTAL),1.5e-13))
    def test_parity(self):
        self.assertEqual(parity(0,1),-1);self.assertEqual(parity(0,3),-1)
        self.assertEqual(parity(1,1),1);self.assertEqual(parity(0,2),1)
    def test_no_h_matching(self):self.assertEqual(s.hcoeff(.1,0,0),s.hcoeff(.1,0,1))
def main():
    start=time.perf_counter()
    if s.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_3_rge.py":p["script_sha256"]}
    s.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==183 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    rows=[]
    for scale in (30e3,100e3,200e3):
        for name,theta,ph,b,kind in (("equal_chirality_scalar",math.pi/4,0,END[0],"observed_TWIST_iso"),("equal_chirality_pseudoscalar",math.pi/4,math.pi,END[0],"observed_TWIST_iso"),("iso_Jodidio_scalar",math.pi/4,0,2.6e-6,"observed_Jodidio_iso_as_reported_by_TWIST"),("pure_Cem",0,0,END[-1],"maximal_asymmetry_approximation"),("pure_Cme",math.pi/2,0,END[1],"maximal_asymmetry_approximation")):
            c=norm_limit(0,scale,b,theta,ph);gl,gr=s.match(c*math.cos(theta),c*math.sin(theta)*complex(math.cos(ph),math.sin(ph)),scale)
            rows.append(dict(name=name,scale_GeV=scale,B90=b,kind=kind,C_norm_upper=c,g_norm_upper=math.hypot(abs(gl),abs(gr)),A_exact=asymmetry_minus(0,gl,gr)))
    avg=[]
    for mx in (.013,.025,.05,.075,.08):
        for a,b in AVG.items():
            theta={-1:0,0:math.pi/4,1:math.pi/2}[a]
            avg.append(dict(mass_GeV=mx,A_template=a,B_average=b,C_norm_benchmark=norm_limit(mx,200e3,b,theta,0),status="BENCHMARK_NOT_POINTWISE_LIMIT"))
    s.verify(inputs)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":s.sha(__file__),
      "published":{"MEG_II_2025_B90":1.5e-13,"SINDRUM_1988_B90":1e-12,"SINDRUM_II_Au_conversion90":7e-13,"TWIST_endpoint_B90":END,"TWIST_massive_average_B90":AVG,"Jodidio_iso_as_reported_by_TWIST":2.6e-6},
      "endpoint_recast":rows,"massive_benchmarks":avg,"dipole_norm_limit_GeV_minus1_me_zero":dipole_limit(1.5e-13),
      "limitations":["TWIST table II checked in PDF page 6; averages are not mass-specific observed bounds. Pure chiral endpoint recast uses A=+/-1 template approximation; finite me A differs slightly. No likelihood for arbitrary A, no combination.",
        "B=partial width/measured total. X assumed invisible in detector; tree-level scalar, no QED corrections or detector recast. Equal coefficient norm defined as sqrt(|Cem|^2+|Cme|^2).",
        "Dipole normalization defined explicitly by width; no mapping to scalar or vector coefficients. Conversion normalized to capture rate, not free muon branching ratio.",
        "Conditional perturbative parity forbids odd electron-family operators, but even flavor changes such as muonium-antimuonium conversion are not forbidden; no bound computed here.",
        "H0/H+ coefficients not separately predicted; no direct Hawking constraint. P22.2 UV issues remain. Mu3e and Mu2e targets not observed limits."],
      "sources":{"TWIST":"https://doi.org/10.1103/PhysRevD.91.052020","TWIST_pdf":"https://arxiv.org/pdf/1409.0638","MEGII":"https://doi.org/10.1140/epjc/s10052-025-14906-3","SINDRUM":"https://inspirehep.net/literature/251865","conversion_review":"https://doi.org/10.1103/xy9q-tfbz","Mu3e":"https://www.psi.ch/en/mu3e/news/beam-time-2026","Mu2e":"https://mu2e.fnal.gov/public/hep/results/index.shtml"},
      "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":732+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_4_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("ENDPOINT",json.dumps([r for r in rows if r["scale_GeV"]==200e3]))
    print("AVERAGE",json.dumps(avg));print("DIPOLE",report["dipole_norm_limit_GeV_minus1_me_zero"])
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,s.sha(out),"SCRIPT",s.sha(__file__),flush=True)
if __name__=="__main__":main()
