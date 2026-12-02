"""P20.5.3b: PDG 2026 tree-only CKM central-point sensitivity, one-loop EW."""
import json, math, cmath, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import flavio
import ckmutil.ckm as ckm
from flavio.physics import ckm as fckm
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing.observables import get_M12_G12
from wilson import Wilson
import P20_5_2_full_v1 as base

ROOT=Path(__file__).resolve().parent
A=ROOT/"P20_5_3a_20261202T100614334639Z.json"
B=ROOT/"P20_5_2_full_20261202T100232305236Z.json"
AH="bb44a89b47d42e2279f021b42b2b2a2e1d2eacf4dba30e8381e52c2b6c3c2d55"
BH="e5c6c518f578a1907257e9920dfc82254112acff5928c628005c3e5ff2af2c82"
WOLF=(.22528,.802,.166,.379)
HBAR=6.582119569e-13
EXP={"DeltaM_d":[.5068,.0019],"DeltaM_s":[17.766,.006]}
def predict(o,par,w):
    return base.finite(flavio.Observable[o].prediction.get_par(par,w))
def main():
    assert base.sha(A)==AH and base.sha(B)==BH
    a=json.loads(A.read_text()); b=json.loads(B.read_text())
    assert a["status"]==b["status"]=="TECHNICAL_PASS" and len(a["rows"])==len(b["rows"])==9
    assert all(base.version(k)==v for k,v in b["versions"].items())
    assert base.sha(Path(base.__file__))==b["script_sha256"]
    assert base.sha(ROOT/"requirements-lock.txt")==b["lock_sha256"]
    assert base.sha(Path(flavio.__file__).parent/"functions.py")==b["patch_sha256"]
    par=flavio.default_parameters.get_central_all()
    assert all(par[k]==v for k,v in b["parameters"].items())
    vals=ckm.wolfenstein_to_tree(*WOLF)
    new=dict(zip(("Vus","Vub","Vcb","gamma"),map(float,vals)))
    old={k:float(par[k]) for k in new}
    par.update(new)
    mat=ckm.ckm_wolfenstein(*WOLF)
    assert np.allclose(mat@mat.conj().T,np.eye(3),atol=1e-12,rtol=0)
    assert np.allclose(fckm.get_ckm(par),mat,atol=1e-10,rtol=0)
    smwc=WilsonCoefficients()
    sm={m:get_M12_G12(smwc,par,m) for m in base.MESONS}
    smobs={o:predict(o,par,smwc) for o in base.OBS}
    out=ROOT/("P20_5_3b_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","baseline_sha256":BH,"matching_report_sha256":AH,
       "script_sha256":base.sha(Path(__file__)),"versions":b["versions"],
       "scope":"CKM central parameters only; no correlated fit; all other SM and hadronic parameters unchanged",
       "sources":{"CKM":"https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-ckm-matrix.pdf (p.13, tree-only)",
       "HFLAV":"https://hflav-eos.web.cern.ch/hflav-eos/osc/PDG_2026/"},
       "wolfenstein":dict(zip(("lambda","A","rhobar","etabar"),WOLF)),
       "old_CKM":old,"new_CKM":new,"SM_observables":smobs,
       "HFLAV_ps-1":EXP,"rows":[]}
    base.save(out,r)
    print("CKM MATRIX ROUNDTRIP PASS",new,flush=True)
    print("SM",smobs,flush=True)
    for row in b["rows"]:
        mass,mode=row["mass_TeV"],row["mode"]
        c={k:complex(*v) for k,v in row["input_wc_GeV-2"].items()}
        w=Wilson(c,scale=mass*1000,eft="SMEFT",basis="Warsaw")
        w.wc.validate(); w.set_option("smeft_matching_order",1)
        fw=WilsonCoefficients.from_wilson(w,par)
        assert fw.get_option("smeft_matching_order")==1
        assert all(fw.get_option("parameters")[k]==v for k,v in new.items())
        d={"mass_TeV":mass,"mode":mode,"mixing":{},"observables":{}}
        for m in base.MESONS:
            x,y=get_M12_G12(fw,par,m); x0,y0=sm[m]
            v={"M12":base.pair(x),"G12":base.pair(y),"M12_NP":base.pair(x-x0)}
            if m in ("B0","Bs"):
                z=x/x0
                v.update(C=base.finite(abs(z)),phi_deg_flavio=base.finite(math.degrees(cmath.phase(z))/2),NP_over_SM=base.finite(abs(z-1)))
            d["mixing"][m]=v
        for o in base.OBS:
            d["observables"][o]=predict(o,par,fw)
        d["mass_comparison_ps-1"]={o:{"prediction":d["observables"][o]/HBAR,"relative_to_exp":d["observables"][o]/HBAR/v[0]-1} for o,v in EXP.items()}
        r["rows"].append(d); base.save(out,r)
        print("DONE",mass,mode,"Bd",d["mixing"]["B0"]["C"],d["mixing"]["B0"]["phi_deg_flavio"],"Bs",d["mixing"]["Bs"]["C"],d["mixing"]["Bs"]["phi_deg_flavio"],"dm",d["mass_comparison_ps-1"],flush=True)
    assert len(r["rows"])==9 and base.sha(A)==AH and base.sha(B)==BH
    r["status"]="TECHNICAL_PASS"; base.save(out,r)
    print("P20.5.3b PASS",out,base.sha(out),flush=True)
if __name__=="__main__":
    main()
