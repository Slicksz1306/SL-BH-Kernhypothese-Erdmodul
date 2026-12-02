"""P22.2a: stationary Einstein-Maxwell horizon audit; no microscopic SL matching."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import P22_1_scalar_matching as scalar
import P21_4_gravity_clocks as gr
ROOT=Path(__file__).resolve().parent
PARENT="P22_2_20261202T133019733542Z.json"
PH="7d957f7c406dfa1ec7f6cd68b3c4b28201dd8ffc86a949120afa71fb3fe2b423"
G=gr.G; C=gr.C; HB=gr.HBAR; EV=gr.EV; LP=gr.LP; MP=gr.MP
EPS0=8.8541878188e-12; KB=1.380649e-23; ME=.00051099895e9*EV/C**2
LE=HB/(ME*C); EC=ME**2*C**3/(EV*HB); QUNIT=math.sqrt(4*math.pi*EPS0*G)
def kn(m,chi,q):
    if not all(map(math.isfinite,(m,chi,q))) or m<=0:raise ValueError("domain")
    s=chi*chi+q*q
    if s>1:raise ValueError("superextremal")
    delta=math.sqrt(1-s); rg=G*m/C**2
    xp=1+delta; xm=s/xp; den=xp*xp+chi*chi
    rp=rg*xp; rm=rg*xm; a=rg*chi; charge=q*QUNIT*m
    k=C*C/rg*delta/den
    return dict(m_kg=m,chi=chi,q=q,Q_C=charge,J_kg_m2_s=chi*G*m*m/C,
      rplus_m=rp,rminus_m=rm,rplus_over_LP=rp/LP,area_m2=4*math.pi*rg**2*den,
      kappa_m_s2=k,T_formal_K=HB*k/(2*math.pi*C*KB),
      omega_rad_s=C/rg*chi/den,phi_V=charge/(4*math.pi*EPS0*rg)*xp/den,
      classical_scale_gate=rp>100*LP,inner_root_is_horizon=s>0,
      ergo_equator_m=rg*(1+math.sqrt(1-q*q)))
def rn_field(m,q):
    x=kn(m,0,q);r=x["rplus_m"];field=abs(x["Q_C"])/(4*math.pi*EPS0*r*r)
    return dict(E_over_Ecrit=field/EC,r_over_electron_compton=r/LE,
      local_constant_field_scale_gate=r>100*LE,
      ePhi_over_electron_rest=abs(x["phi_V"])*EV/(ME*C*C),
      schwinger_rate="NOT_COMPUTED")
def massrow(m):
    return dict(m_kg=m,m_over_Planck=m/MP,rs_m=gr.rs(m),charge_max_C=QUNIT*m,
        charge_max_e=QUNIT*m/EV,q_one_e=EV/(QUNIT*m),chi_half_hbar=HB*C/(2*G*m*m),
        Jmax_over_hbar=G*m*m/(C*HB),min_mass_one_e_kg=EV/QUNIT,
        min_mass_half_hbar_kg=math.sqrt(HB*C/(2*G)))
class Tests(unittest.TestCase):
    def test_schwarzschild(self):
        x=kn(gr.MZ,0,0);self.assertEqual(x["rplus_m"],gr.rs(gr.MZ));self.assertFalse(x["inner_root_is_horizon"])
    def test_RN(self):
        x=kn(gr.MZ,0,.6);self.assertTrue(math.isclose(x["rminus_m"]/x["rplus_m"],1/9))
    def test_Kerr(self):self.assertTrue(math.isclose(kn(gr.MZ,.8,0)["rplus_m"]/gr.rs(gr.MZ),.8))
    def test_extremal(self):
        for chi,q in ((1,0),(0,1),(.6,.8)):
            x=kn(gr.MZ,chi,q);self.assertEqual(x["T_formal_K"],0);self.assertEqual(x["rplus_m"],x["rminus_m"])
    def test_superextremal(self):
        with self.assertRaises(ValueError):kn(gr.MZ,.9,.9)
    def test_domain(self):
        for m in (-1,0,float("nan")):
            with self.assertRaises(ValueError):kn(m,0,0)
    def test_root_product(self):
        for chi,q in ((.3,.4),(.6,.7),(0,1e-14)):
            x=kn(gr.MZ,chi,q);rg=G*gr.MZ/C**2
            self.assertTrue(math.isclose(x["rplus_m"]*x["rminus_m"],rg**2*(chi*chi+q*q),rel_tol=1e-14))
    def test_root_sum(self):
        x=kn(gr.MZ,.4,.5);self.assertTrue(math.isclose(x["rplus_m"]+x["rminus_m"],gr.rs(gr.MZ)))
    def test_temperature(self):
        x=kn(gr.MZ,0,0);self.assertTrue(math.isclose(x["T_formal_K"],HB*C**3/(8*math.pi*G*gr.MZ*KB)))
    def test_area(self):
        x=kn(gr.MZ,0,0);self.assertTrue(math.isclose(x["area_m2"],4*math.pi*gr.rs(gr.MZ)**2))
    def test_signs(self):
        a,b=kn(gr.MZ,.4,.5),kn(gr.MZ,-.4,-.5)
        for k in ("rplus_m","area_m2","T_formal_K"):self.assertEqual(a[k],b[k])
        for k in ("phi_V","omega_rad_s"):self.assertEqual(a[k],-b[k])
    def test_ergosphere(self):
        x=kn(gr.MZ,0,.6);self.assertEqual(x["ergo_equator_m"],x["rplus_m"])
        x=kn(gr.MZ,.5,.6);self.assertGreater(x["ergo_equator_m"],x["rplus_m"])
    def test_mass_scaling(self):
        a,b=kn(gr.MZ,.4,.5),kn(2*gr.MZ,.4,.5)
        self.assertEqual(b["rplus_m"],2*a["rplus_m"]);self.assertEqual(b["T_formal_K"],a["T_formal_K"]/2)
    def test_schwinger_zero(self):self.assertEqual(rn_field(gr.MZ,0)["E_over_Ecrit"],0)
    def test_schwinger_gate(self):self.assertFalse(rn_field(gr.MZ,.1)["local_constant_field_scale_gate"])
    def test_planck_gate(self):
        self.assertFalse(kn(gr.ME,0,0)["classical_scale_gate"]);self.assertTrue(kn(gr.MZ,0,0)["classical_scale_gate"])
    def test_discrete_charge(self):
        self.assertGreater(massrow(gr.ME)["q_one_e"],1);self.assertLess(massrow(gr.MZ)["q_one_e"],1)
    def test_half_spin(self):
        self.assertGreater(massrow(gr.ME)["chi_half_hbar"],1);self.assertLess(massrow(gr.MZ)["chi_half_hbar"],1)
    def test_smarr(self):
        for chi,q in ((0,0),(.4,.5),(.6,.8)):
            x=kn(gr.MZ,chi,q)
            rhs=x["kappa_m_s2"]*C*C*x["area_m2"]/(4*math.pi*G)+2*x["omega_rad_s"]*x["J_kg_m2_s"]+x["phi_V"]*x["Q_C"]
            self.assertTrue(math.isclose(rhs,gr.MZ*C*C,rel_tol=1e-14))
def main():
    start=time.perf_counter()
    if scalar.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_2_vector_symmetry.py":p["script_sha256"]}
    scalar.verify(inputs)
    modules=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry")
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(modules))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==131 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    masses={"EFT_mass_200TeV":massrow(gr.ME),"horizon_matched_Schwarzschild_mass":massrow(gr.MZ)}
    rows={name:[kn(v["m_kg"],chi,q) for chi,q in ((0,0),(0,.5),(.5,0),(.6,.6),(.6,.8),(0,1),(1,0))] for name,v in masses.items()}
    fields={name:[dict(q=q,**rn_field(v["m_kg"],q)) for q in (0,.1,.5,.99,1) if name!="EFT_mass_200TeV"] for name,v in masses.items()}
    fields["horizon_matched_one_e"]=rn_field(gr.MZ,masses["horizon_matched_Schwarzschild_mass"]["q_one_e"])
    scalar.verify(inputs)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":scalar.sha(__file__),
      "masses":masses,"stationary_rows":rows,"RN_field_diagnostics":fields,"constants":{"electron_reduced_Compton_m":LE,"Schwinger_field_V_m":EC},
      "H0_Hplus":{"initial_geometry":"IDENTICAL_FIXED_M_J_Q","H0":"thermal flux omitted by hypothesis, not a full QFT state or absence of all discharge mechanisms","Hplus":"formal Hawking temperature, charged/spinning emission spectrum needs greybody factors and backreaction","evolution":"NOT_COMPUTED","microscopic_matching":"NOT_DERIVED"},
      "limitations":["Ordinary 4D GR and Maxwell only. Formal sub-Planck roots and temperatures are algebraic extrapolation, not physical predictions. Scale gate illustrative necessary condition only.",
        "Horizon-matched mass distinct from EFT energy mass, not evidence for a black hole inside Earth or a particle. No formation model.",
        "RN electric field only; no Kerr-Newman local field calculation. Constant-field Schwinger approximation fails illustrative scale gate; no discharge rate or lifetime asserted. H0 does not automatically remove Schwinger or superradiance.",
        "Inner horizon is an idealized stationary root, unstable under perturbations in standard mass-inflation analyses. Extremality is not proof of stability.",
        "Maxwell electric charge not U(1)X generator; P22.2 anomaly and Yukawa failures remain."],
      "sources":["https://doi.org/10.4249/scholarpedia.31791","https://doi.org/10.1007/JHEP03(2020)038","https://doi.org/10.1103/PhysRevD.41.1796","https://doi.org/10.1140/epjc/s10052-020-08706-0"],
      "tests":{"previous":old.testsRun,"new":new.testsRun,"errors":len(old.errors)+len(new.errors),"failures":len(old.failures)+len(new.failures),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":680+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_2a_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("MASSES",json.dumps(masses));print("ROWS",json.dumps(rows["horizon_matched_Schwarzschild_mass"]))
    print("FIELD",json.dumps(fields));print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("RESULT",out.name,scalar.sha(out),"SCRIPT",scalar.sha(__file__),flush=True)
if __name__=="__main__":main()
