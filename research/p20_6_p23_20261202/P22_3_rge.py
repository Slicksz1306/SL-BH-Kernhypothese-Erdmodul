"""P22.3: conditional SMEFT/WET running, isolated EW matching, scalar parity."""
import json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
from importlib.metadata import version
import numpy as np
from wilson import Wilson,wcxf
import flavio
import P22_1_scalar_matching as scalar
import P22_2_vector_symmetry as vector
ROOT=Path(__file__).resolve().parent
PARENT="P22_2b_20261202T134022303870Z.json"
PH="c273b983d527aeec3edbd16900514b5c37951d2ffaf3b914f20c88b37239adc8"
HIGH=200e3; EW=91.1876; LOW=4.8; CUT=1e-18
MODULES=("P21_1_muon_reference","P21_2_clock_hypothesis","P21_3_dispersion","P21_4_gravity_clocks","P21_5_decay_channels","P21_6_falsification_audit","P22_1_scalar_matching","P22_2_vector_symmetry","P22_2a_kerr_newman","P22_2b_dynamics")
def pack(d):return {k:[complex(v).real,complex(v).imag] for k,v in sorted(d.items())}
def finite(d):return all(math.isfinite(complex(v).real) and math.isfinite(complex(v).imag) for v in d.values())
def diff(a,b):
    keys=set(a)|set(b);return {k:b.get(k,0)-a.get(k,0) for k in keys}
def norms(a,b):
    d=diff(a,b);n=math.sqrt(sum(abs(v)**2 for v in a.values()))
    return dict(max_abs=max(map(abs,d.values()),default=0),relative_l2=math.sqrt(sum(abs(v)**2 for v in d.values()))/n if n else None)
def induced(a,b,cut=CUT):return sorted((k for k,v in b.items() if k not in a and abs(v)>cut),key=lambda k:(-abs(b[k]),k))
def parity(x_fields,e_fields):return (-1)**(x_fields+e_fields)
def make(c,scale=HIGH,accuracy="integrate",order=0,par=None):
    w=Wilson(c,scale=scale,eft="SMEFT",basis="Warsaw")
    w.set_option("smeft_accuracy",accuracy);w.set_option("smeft_matching_order",order)
    w.set_option("smeft_matchingscale",EW)
    if par is not None:w.set_option("parameters",par)
    return w
class Tests(unittest.TestCase):
    def test_scales(self):self.assertTrue(HIGH>EW>LOW)
    def test_log(self):self.assertTrue(math.isclose(math.log(HIGH/EW),7.693132,rel_tol=1e-5))
    def test_pack(self):self.assertEqual(pack({"x":1+2j}),{"x":[1.,2.]})
    def test_finite(self):self.assertFalse(finite({"x":float("inf")}))
    def test_diff_union(self):self.assertEqual(diff({"a":1},{"b":2}),{"a":-1,"b":2})
    def test_induced(self):self.assertEqual(induced({"a":1},{"a":2,"b":1e-17,"c":1e-20}),["b"])
    def test_identical(self):self.assertEqual(norms({"a":2},{"a":2})["relative_l2"],0)
    def test_norm(self):self.assertAlmostEqual(norms({"a":2},{"a":4})["relative_l2"],1)
    def test_yukawa_parity(self):self.assertEqual(parity(0,2),1)
    def test_scalar_vertex_parity(self):self.assertEqual(parity(1,1),1)
    def test_dipole_parity(self):self.assertEqual(parity(0,1),-1)
    def test_mu3e_parity(self):self.assertEqual(parity(0,3),-1)
    def test_scalar_mass_parity(self):self.assertEqual(parity(2,0),1)
    def test_odd_portal_breaks(self):self.assertEqual(parity(1,0),-1)
    def test_options(self):
        w=make({"ll_2222":1e-12},order=1)
        self.assertEqual(w.get_option("smeft_matching_order"),1)
        self.assertEqual(w.get_option("smeft_accuracy"),"integrate")
def main():
    start=time.perf_counter()
    if scalar.sha(ROOT/PARENT)!=PH:raise RuntimeError("parent hash")
    p=json.loads((ROOT/PARENT).read_text(encoding="utf-8"))
    inputs={**p["inputs"],PARENT:PH,"P22_2b_dynamics.py":p["script_sha256"]}
    scalar.verify(inputs)
    eft=json.loads((ROOT/"P20_5_2_full_20261202T100232305236Z.json").read_text())
    if not all(version(k)==v for k,v in eft["versions"].items()):raise RuntimeError("environment versions")
    if scalar.sha(Path(flavio.__file__).parent/"functions.py")!=eft["patch_sha256"]:raise RuntimeError("flavio patch")
    old=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(MODULES))
    new=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not(old.wasSuccessful() and new.wasSuccessful() and old.testsRun==168 and not old.skipped and not new.skipped):raise RuntimeError("tests")
    ck=json.loads((ROOT/"P20_5_3b_20261202T100825174533Z.json").read_text())
    par=ck["new_CKM"]
    ref=json.loads((ROOT/"P22_2_20261202T133019733542Z.json").read_text())
    cases={"P13_original":vector.match(vector.couplings(-.02+.03j,.1+.2j),eft["mapping"],HIGH),
      "P20_6b_native_pp":{k:complex(*v) for k,v in ref["branches"]["native:++"]["coefficients"].items()}}
    rows={}
    for name,c in cases.items():
        print("START",name,flush=True)
        w=make(c,par=par);ew=w.match_run(EW,"SMEFT","Warsaw");ew.validate()
        ll=make(c,accuracy="leadinglog",par=par).match_run(EW,"SMEFT","Warsaw");ll.validate()
        ed=ew.dict;ld=ll.dict
        if not finite(ed) or not finite(ld):raise RuntimeError("nonfinite SMEFT")
        added=induced(c,ed)
        print("SMEFT",name,"induced",len(added),"leadinglog_vs_integrate",norms(ed,ld),flush=True)
        wet={}
        for order in (0,1):
            # Identical evolved SMEFT boundary for both matching orders; default QCD/QED one-loop.
            w2=make(ed,scale=EW,order=order,par=par)
            out=w2.match_run(LOW,"WET","flavio");out.validate();v=out.dict
            if not finite(v):raise RuntimeError("nonfinite WET")
            wet[order]=v
            print("WET",name,order,len(v),"selected",[(k,v.get(k,0)) for k in ("C9_bsmumu","C10_bsmumu","C7_bs","Cgamma_mue","Cgamma_emu")],flush=True)
        selected=("C9_bsmumu","C10_bsmumu","C9_bsee","C10_bsee","C7_bs","C8_bs","Cgamma_mue","Cgamma_emu")
        known=set(wcxf.Basis["WET","flavio"].all_wcs)
        sel={k:{str(i):pack({k:wet[i].get(k,0)})[k] for i in (0,1)} for k in selected if k in known}
        dipoles=[k for k in ("eB_12","eB_21","eW_12","eW_21","eH_12","eH_21") if k in wcxf.Basis["SMEFT","Warsaw"].all_wcs]
        if any(abs(ed.get(k,0))>1e-25 for k in dipoles):raise RuntimeError("unexpected LFV SMEFT")
        for k in ("Cgamma_mue","Cgamma_emu"):
            if k in known and any(abs(v.get(k,0))>1e-20 for v in wet.values()):raise RuntimeError("unexpected LFV WET")
        rows[name]={"input":pack(c),"SMEFT_integrated":pack(ed),"SMEFT_leadinglog":pack(ld),"induced_above_cut":added,"top_induced":pack({k:ed[k] for k in added[:12]}),"SMEFT_change":norms(c,ed),"leadinglog_difference":norms(ed,ld),"WET":{"0":pack(wet[0]),"1":pack(wet[1])},"selected_WET":sel,"checked_LFV_SMEFT":dipoles}
    scalar.verify(inputs)
    report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":scalar.sha(__file__),"versions":eft["versions"],"scales_GeV":[HIGH,EW,LOW],"induced_cut_GeV_minus2":CUT,"CKM_parameters":par,"rows":rows,
      "scalar":{"status":"RGE_NOT_COMPUTED_LIGHT_FIELD_NOT_IN_SMEFT","conditional_perturbative_Z2":"X and electron-family leptons odd; other SM fields even. Diagonal Yukawas and LFV X vertex even; mu->e gamma and mu->3e odd. Assumes no X vev, odd scalar interactions, neutrino flavor mixing or additional symmetry breaking."},
      "limitations":["Two benchmark points only, not a new likelihood or all sign branches. No high-scale UV one-loop matching, no anomaly completion. EW matching from same evolved boundary; library parameter defaults except archived CKM values; no SM input refit.",
        "SMEFT counts are basis- and threshold-dependent, not a count of physical signals. Relative norms used within one basis only. WET flavio coefficients have operator-dependent normalizations.",
        "H0/H+ share Wilson coefficients by construction, no microscopic Hawking dependence. Scalar portal needs separate extended EFT, anomalous dimensions and renormalization prescription."],
      "sources":["https://wilson-eft.github.io/wilson/","https://doi.org/10.1140/epjc/s10052-018-6492-7","https://doi.org/10.1007/JHEP10(2019)197"],
      "tests":{"previous":old.testsRun,"new":new.testsRun,"failures":len(old.failures)+len(new.failures),"errors":len(old.errors)+len(new.errors),"skipped":len(old.skipped)+len(new.skipped),"cumulative_bookkeeping":717+new.testsRun},"runtime_s":time.perf_counter()-start}
    out=ROOT/("P22_3_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("INPUTS",len(inputs),"TESTS",old.testsRun,new.testsRun)
    print("SUMMARY",json.dumps({k:{x:r[x] for x in ("SMEFT_change","leadinglog_difference","selected_WET","top_induced","checked_LFV_SMEFT")} for k,r in rows.items()}))
    print("RESULT",out.name,scalar.sha(out),"SCRIPT",scalar.sha(__file__),flush=True)
if __name__=="__main__":main()
