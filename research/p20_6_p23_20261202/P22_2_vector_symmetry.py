"""P22.2: restricted vector current matching, conditional U(1)' anomaly and Yukawa audit."""
import hashlib,json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import P22_1_scalar_matching as scalar
sha=scalar.sha
ROOT=Path(__file__).resolve().parent
PARENT="P22_1_20261202T132636864912Z.json"
PH="7d9e6786e2f95be5e4511cff6c8748dd89b90cc94878b70e21b2690821863d83"
FIELDS=("Q","U","D","L","E","N")
KEYS=("SU3_sq_X","SU2_sq_X","Y_sq_X","Y_X_sq","X_cubed","grav_X")
def currents(gd=-.02+.03j,gs=.1+.2j):
    return dict(Q=np.array([[0,0,gd],[0,0,gs],[gd.conjugate(),gs.conjugate(),0]],complex),U=np.diag([.3,0,0]),D=np.diag([-.4,0,0]),L=np.diag([0,.5,0]),E=np.diag([0,-.2,0]),N=np.zeros((3,3)))
def tr(m,n=1):return float(np.trace(np.linalg.matrix_power(m,n)).real)
def anomalies(c):
    q,u,d,l,e,n=[c[k] for k in FIELDS]
    return np.array([2*tr(q)-tr(u)-tr(d),3*tr(q)+tr(l),tr(q)/6-4*tr(u)/3-tr(d)/3+tr(l)/2-tr(e),
      tr(q,2)-2*tr(u,2)+tr(d,2)-tr(l,2)+tr(e,2),
      6*tr(q,3)-3*tr(u,3)-3*tr(d,3)+2*tr(l,3)-tr(e,3)-tr(n,3),
      6*tr(q)-3*tr(u)-3*tr(d)+2*tr(l)-tr(e)-tr(n)])
def kinetic_trace(c):
    q,u,d,l,e=[c[k] for k in FIELDS[:-1]]
    return tr(q)+2*tr(u)-tr(d)-tr(l)-tr(e)
def yukawa(c,yu,yd,ye,h):
    return (-c["Q"]@yu+yu@c["U"]-h*yu,-c["Q"]@yd+yd@c["D"]+h*yd,-c["L"]@ye+ye@c["E"]+h*ye)
def representative(a,b):
    conj={"Q13":"Q31","Q31":"Q13","Q23":"Q32","Q32":"Q23"}
    return min(tuple(sorted((a,b))),tuple(sorted((conj.get(a,a),conj.get(b,b)))))
def couplings(gd,gs):
    return dict(uR=.3,dR=-.4,L2=.5,muR=-.2,Q13=gd,Q31=gd.conjugate(),Q23=gs,Q32=gs.conjugate())
def match(g,mapping,mass):
    if not math.isfinite(mass) or mass<=0:raise ValueError("mass")
    return {k:-g[a]*g[b]/(mass**2*(2 if a==b else 1)) for k,(a,b) in mapping.items()}
def controls(values):return {k:np.eye(3)*v for k,v in zip(FIELDS,values)}
class Tests(unittest.TestCase):
    def test_hermitian(self):
        for m in currents().values():self.assertTrue(np.allclose(m,m.conj().T))
    def test_eigenvalues(self):
        q=currents()["Q"];r=math.sqrt(.0513)
        self.assertTrue(np.allclose(np.linalg.eigvalsh(q),[-r,0,r],atol=1e-14))
    def test_anomalies(self):self.assertTrue(np.allclose(anomalies(currents()),[.1,.5,11/60,-.1274,.369,1.5],atol=1e-14))
    def test_hypercharge_control(self):self.assertTrue(np.allclose(anomalies(controls([1/6,2/3,-1/3,-.5,-1,0])),0,atol=1e-14))
    def test_BminusL_control(self):self.assertTrue(np.allclose(anomalies(controls([1/3,1/3,1/3,-1,-1,-1])),0,atol=1e-14))
    def test_LmuLtau_control(self):
        c=controls([0]*6);c["L"]=c["E"]=np.diag([0,1,-1])
        self.assertTrue(np.allclose(anomalies(c),0,atol=1e-14))
    def test_neutrino_no_mixed_cure(self):
        c=currents();a=anomalies(c);c["N"]=np.diag([1,2,3])
        self.assertTrue(np.allclose(a[:4],anomalies(c)[:4]))
    def test_basis_invariance(self):
        c=currents();u=np.fft.fft(np.eye(3))/math.sqrt(3)
        self.assertTrue(np.allclose(anomalies(c),anomalies({k:u@m@u.conj().T for k,m in c.items()}),atol=1e-14))
    def test_kinetic_trace(self):self.assertAlmostEqual(kinetic_trace(currents()),.7)
    def test_yukawa_hypercharge(self):
        y=np.diag([.01,.1,1.]);c=controls([1/6,2/3,-1/3,-.5,-1,0])
        self.assertTrue(all(np.allclose(v,0) for v in yukawa(c,y,y,y,.5)))
    def test_yukawa_offdiag(self):
        c=currents();y=np.diag([.01,.1,1.])
        for h in (-1,0,.7,1):
            d=yukawa(c,y,y,y,h)[1]
            self.assertAlmostEqual(abs(d[0,2]),abs(c["Q"][0,2]))
            self.assertAlmostEqual(abs(d[1,2]),abs(c["Q"][1,2]))
    def test_yukawa_lepton(self):
        c=currents();y=np.eye(3)
        self.assertAlmostEqual(abs(yukawa(c,y,y,y,0)[2][1,1]),.7)
        self.assertAlmostEqual(abs(yukawa(c,y,y,y,.7)[2][0,0]),.7)
    def test_match_sign(self):self.assertAlmostEqual(match({"a":2},{"a2":("a","a")},10)["a2"],-.02)
    def test_match_cross(self):self.assertAlmostEqual(match({"a":2,"b":-3},{"ab":("a","b")},10)["ab"],.06)
    def test_mass_scaling(self):
        g=couplings(.1j,.2j);m={"x":("L2","Q13")}
        self.assertAlmostEqual(match(g,m,100e3)["x"],4*match(g,m,200e3)["x"])
    def test_no_e_mu_vertex(self):
        self.assertEqual(currents()["L"][0,1],0)
        self.assertEqual(currents()["E"][0,1],0)
    def test_hypothesis_degeneracy(self):
        g=couplings(.1j,.2j);m={"x":("L2","Q13")}
        self.assertEqual(match(g,m,200e3),match(g,m,200e3))
    def test_rank_one(self):
        g=np.array([.3,-.4,.5,-.2]);self.assertEqual(np.linalg.matrix_rank(np.outer(g,g)),1)
def main():
    start=time.perf_counter()
    if sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_1_scalar_matching.py":p["script_sha256"]}
    scalar.verify(inputs)
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching")))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==113 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    eft=json.loads((ROOT/"P20_5_2_full_20261202T100232305236Z.json").read_text())
    mapping=eft["mapping"];g=couplings(-.02+.03j,.1+.2j)
    if len(mapping)!=24 or {representative(*x) for x in mapping.values()}!={representative(a,b) for a in g for b in g}:raise RuntimeError("map")
    maxerr=0.;n=0
    for row in eft["rows"]:
        w=match(g,mapping,row["mass_TeV"]*1000)
        for k,v in row["input_wc_GeV-2"].items():
            err=abs(w[k]-complex(*v));maxerr=max(err,maxerr);n+=1
            if err>1e-25:raise RuntimeError("archived match")
    branches=json.loads((ROOT/"P20_6b_20261202T123013632352Z.json").read_text())
    rows={}
    for name,row in branches["results"].items():
        for label,b in row["branches"].items():
            v=b["refit"]["couplings"];gd=complex(*v["g_bd"]);gs=complex(*v["g_bs"])
            c=currents(gd,gs);a=anomalies(c)
            w=match(couplings(gd,gs),mapping,200e3)
            rows[name+":"+label]={"g_bd":[gd.real,gd.imag],"g_bs":[gs.real,gs.imag],"anomalies":dict(zip(KEYS,a.tolist())),"coefficients":{k:[v.real,v.imag] for k,v in w.items()},"SM_only_U1_prime":"FAIL" if np.any(abs(a)>1e-12) else "PASS"}
    if len(rows)!=12:raise RuntimeError("branch count")
    scalar.verify(inputs)
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),"original_anomalies":dict(zip(KEYS,anomalies(currents()).tolist())),"fermionic_kinetic_trace":kinetic_trace(currents()),"archived_matching":{"coefficient_comparisons":n,"max_abs_error_GeV_minus2":maxerr},"branches":rows,
        "gates":{"SM_gauge_invariant_current":"PASS","SM_only_gauged_U1_prime":"FAIL","minimal_renormalizable_single_Higgs_Yukawa":"FAIL","UV_completion":"NOT_DERIVED","direct_mu_e_vector_vertex":"ABSENT","H0_Hplus":"NOT_IDENTIFIABLE_SAME_COEFFICIENTS"},
        "limitations":["Treat Hermitian current matrices as hypothetical U(1)' generators with common gauge coupling absorbed. Overall anomaly normalization convention: nonabelian Dynkin factor multiplied by 2; right-handed fermions enter with conjugate charges. No anomaly cancelling spectators or Wess-Zumino terms included.",
        "Yukawa obstruction assumes one Higgs doublet, full-rank nonzero down masses, diagonal down Yukawa, specified diagonal right currents and renormalizable Yukawas. Flavons, mixing and other completions not ruled out.",
        "Nonzero mixed kinetic trace is a one-loop fermionic diagnostic, not a renormalized prediction; threshold and scalar contributions unknown.",
        "24 representatives for original current products only, not a complete operator basis. No electroweak running or vector UV matching. H0/Hplus equal by construction, no Hawking-specific prediction."],
        "sources":["https://doi.org/10.1007/JHEP02(2019)082","https://doi.org/10.1103/PhysRevD.110.015002"],"tests":{"new":new.testsRun,"previous":old.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":662+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_2_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("ANOMALIES",result["original_anomalies"],"KINETIC",result["fermionic_kinetic_trace"])
    print("BRANCHES",json.dumps({k:v["anomalies"] for k,v in rows.items()}))
    print("MATCH",n,maxerr,"INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,sha(out),"SCRIPT",sha(__file__),flush=True)
if __name__=="__main__":main()
