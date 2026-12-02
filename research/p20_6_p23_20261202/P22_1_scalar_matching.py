"""P22.1: conditional singlet scalar EFT matching; no microscopic SL derivation."""
import hashlib,json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
PARENT="P21_6_20261202T132253145905Z.json"
PH="4582118ae4e314bb0b1f4e6db3e2a686a069d55d41d39aea31831a97eba5ebc4"
MU=.1056583755; ME=.00051099895; V=246.22; HBAR=6.582119569e-25; TAU=2.1969811e-6
TOTAL=HBAR/TAU
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(inputs):
    for n,h in inputs.items():
        p=(ROOT/n).resolve()
        if p.parent!=ROOT or sha(p)!=h:raise RuntimeError("integrity: "+n)
def match(cem,cme,scale):
    if not math.isfinite(scale) or scale<=0:raise ValueError("scale")
    if not all(math.isfinite(z.real) and math.isfinite(z.imag) for z in (complex(cem),complex(cme))):raise ValueError("coefficient")
    f=V/(math.sqrt(2)*scale)
    return complex(cme).conjugate()*f,complex(cem)*f
def width(mx,gl,gr,me=ME):
    if not all(math.isfinite(v) for v in (mx,me)) or mx<0 or not 0<=me<MU:raise ValueError("mass")
    if not all(math.isfinite(z.real) and math.isfinite(z.imag) for z in (complex(gl),complex(gr))):raise ValueError("coupling")
    if mx>=MU-me:return 0.
    # factorized Kallen; positive norm decomposition avoids subtractive cancellation
    a=(MU-me-mx)*(MU-me+mx);b=(MU+me-mx)*(MU+me+mx)
    spinavg=(abs(gl+gr)**2*b+abs(gl-gr)**2*a)/4
    return math.sqrt(a*b)*spinavg/(16*math.pi*MU**3)
def energy(mx):
    if not 0<=mx<=MU-ME:raise ValueError("closed channel")
    return (MU*MU+ME*ME-mx*mx)/(2*MU)
def bound(mx,B,scale):
    if not 0<B<1:raise ValueError("branching")
    w=width(mx,*match(1.,0.,scale))
    if w==0:raise ValueError("closed channel")
    return math.sqrt(B*TOTAL/w)
def hcoeff(c0,delta,h):
    if h not in (0,1):raise ValueError("hypothesis")
    return c0+h*delta
class Tests(unittest.TestCase):
    def test_operator_dimension(self):self.assertEqual(1+1.5+1+1.5,5)
    def test_hypercharge(self):self.assertEqual(.5+.5-1,0)
    def test_match(self):self.assertEqual(match(1+2j,3+4j,200e3),(complex(3,-4)*V/(math.sqrt(2)*200e3),complex(1,2)*V/(math.sqrt(2)*200e3)))
    def test_massless(self):
        for l,r in [(1,0),(0,1),(1+2j,3-4j)]:
            self.assertTrue(math.isclose(width(0,l,r,0),MU*(abs(l)**2+abs(r)**2)/(32*math.pi),rel_tol=1e-14))
    def test_threshold(self):self.assertEqual(width(MU-ME,1,1),0)
    def test_closed(self):self.assertEqual(width(.2,1,1),0)
    def test_threshold_positive(self):self.assertGreater(width((MU-ME)*(1-1e-12),1,-1),0)
    def test_zero(self):self.assertEqual(width(.05,0,0),0)
    def test_chirality(self):self.assertEqual(width(.05,1,0),width(.05,0,1))
    def test_interference(self):self.assertGreater(width(.05,1,1),width(.05,1,-1))
    def test_trace(self):
        for mx in (0,.013,.05,.08,.105):
            l,r=1+2j,3-4j
            a=(MU-ME-mx)*(MU-ME+mx);b=(MU+ME-mx)*(MU+ME+mx)
            tr=(abs(l)**2+abs(r)**2)*(MU**2+ME**2-mx**2)/2+2*MU*ME*(l*r.conjugate()).real
            self.assertTrue(math.isclose(width(mx,l,r),math.sqrt(a*b)*tr/(16*math.pi*MU**3),rel_tol=1e-13))
    def test_quadratic(self):self.assertAlmostEqual(width(.05,2,0)/width(.05,1,0),4)
    def test_scale(self):self.assertAlmostEqual(width(.05,*match(1,0,100e3))/width(.05,*match(1,0,200e3)),4)
    def test_bound(self):
        for mx in (.013,.05,.08):
            c=bound(mx,1e-5,200e3)
            self.assertTrue(math.isclose(width(mx,*match(c,0,200e3))/TOTAL,1e-5,rel_tol=1e-14))
    def test_energy(self):self.assertAlmostEqual(energy(MU-ME),ME)
    def test_invalid(self):
        for x in (-1,float("nan")):
            with self.assertRaises(ValueError):width(x,1,0)
        with self.assertRaises(ValueError):match(1,0,0)
    def test_h0_hplus_same(self):self.assertEqual(hcoeff(.1,0,0),hcoeff(.1,0,1))
    def test_hplus_degeneracy(self):self.assertAlmostEqual(hcoeff(.1,.2,1),hcoeff(.2,.1,1))
    def test_rank(self):self.assertEqual(np.linalg.matrix_rank([[1,1]]),1)
    def test_phase(self):
        self.assertTrue(math.isclose(width(.05,1,1),width(.05,1j,1j),rel_tol=1e-14))
def main():
    start=time.perf_counter()
    if sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P21_6_falsification_audit.py":p["script_sha256"]}
    verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit")))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==93 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    rows=[]
    for mx in (0,.013,.025,.05,.075,.08,.1,.105):
        for scale in (30e3,100e3,200e3):
            gl,gr=match(1,0,scale)
            rows.append({"mass_X_GeV":mx,"scale_GeV":scale,"electron_total_energy_MeV":energy(mx)*1e3,"g_per_unit_C":abs(gr),"width_C1_over_measured_total":width(mx,gl,gr)/TOTAL,"C_single_chirality_for_B_1e-5":bound(mx,1e-5,scale),"C_single_chirality_EW_conditional":bound(mx,p["profile_diagnostics"]["EW_full_2021"]["B_upper"],scale),"C_single_chirality_CKM_conditional":bound(mx,p["profile_diagnostics"]["CKM_2021"]["B_upper"],scale)})
    verify(inputs)
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),"rows":rows,"total_width_GeV":TOTAL,
        "operator":"-X/Lambda (C_e_mu Lbar_e H mu_R + C_mu_e Lbar_mu H e_R) + h.c.",
        "H0_Hplus":{"parameterization":"C(h)=C0+h*dC; h in {0,1}","status":"NOT_IDENTIFIABLE_WITHOUT_MICROSCOPIC_MATCHING","observable":"only effective coefficients; common phase also unobservable in rate"},
        "limitations":["New scalar singlet is an explicit illustrative extension, not derived from SL, Hawking flux or P20 vector mediator. 200 TeV is a benchmark scale, not a scalar mass.",
        "Tree-level free muon, real X with negligible detector interaction assumed for missing-particle comparison. No RGE, loops, full operator basis, UV completion, scalar potential or lifetime calculation.",
        "B=partial width / measured total conditional on compatibility; C=1 ratio is a diagnostic not a physical branching fraction when above 1.",
        "B=1e-5 is illustrative TWIST-order benchmark, not a pointwise experimental limit or assigned CL. TWIST range 13-80 MeV, asymmetry dependent; no extrapolated experimental claim outside range.",
        "EW and CKM are separate historical conditional profiles. No direct Hawking constraint."],
        "sources":["https://doi.org/10.1103/PhysRevD.91.052020","https://doi.org/10.1140/epjc/s10052-026-15404-w"],
        "tests":{"new":new.testsRun,"previous_P21":old.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":642+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_1_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("TOTAL",TOTAL,"INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("200TeV",json.dumps([r for r in rows if r["scale_GeV"]==200e3]))
    print("RESULT",out.name,sha(out),"SCRIPT",sha(__file__))
if __name__=="__main__":main()
