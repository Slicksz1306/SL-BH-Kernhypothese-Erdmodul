"""P20.5.3a: isolate one-loop EW matching vs frozen P20.5.2 baseline."""
import json, hashlib, math, cmath, time
from datetime import datetime, timezone
from pathlib import Path
import P20_5_2_full_v1 as base
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing.observables import get_M12_G12
import flavio

ROOT=Path(__file__).resolve().parent
BASE=ROOT/"P20_5_2_full_20261202T100232305236Z.json"
EXPECTED="e5c6c518f578a1907257e9920dfc82254112acff5928c628005c3e5ff2af2c82"
def main():
    assert base.sha(BASE)==EXPECTED
    prev=json.loads(BASE.read_text(encoding="utf-8"))
    assert prev["status"]=="TECHNICAL_PASS" and len(prev["rows"])==9
    assert base.sha(Path(base.__file__))==prev["script_sha256"]
    assert base.sha(ROOT/"requirements-lock.txt")==prev["lock_sha256"]
    assert base.sha(Path(flavio.__file__).parent/"functions.py")==prev["patch_sha256"]
    assert all(base.version(k)==v for k,v in prev["versions"].items())
    par=flavio.default_parameters.get_central_all()
    assert all(par[k]==v for k,v in prev["parameters"].items())
    smwc=WilsonCoefficients()
    sm={m:get_M12_G12(smwc,par,m) for m in base.MESONS}
    assert all(math.isclose(float(flavio.sm_prediction(o)),v,rel_tol=1e-12,abs_tol=1e-35) for o,v in prev["SM_observables"].items())
    print("BASELINE AND ENVIRONMENT PASS",flush=True)
    out=ROOT/("P20_5_3a_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    report={"status":"RUNNING","baseline":BASE.name,"baseline_sha256":EXPECTED,
            "script_sha256":base.sha(Path(__file__)),"versions":prev["versions"],
            "scope":"SM inputs unchanged; order 0 replay vs order 1; central values only",
            "rows":[],"SM_observables":prev["SM_observables"]}
    base.save(out,report)
    for old in prev["rows"]:
        mass,mode=old["mass_TeV"],old["mode"]
        c={k:complex(*v) for k,v in old["input_wc_GeV-2"].items()}
        t=time.perf_counter()
        row={"mass_TeV":mass,"mode":mode,"orders":{}}
        for order in (0,1):
            w=Wilson(c,scale=mass*1000,eft="SMEFT",basis="Warsaw")
            w.wc.validate()
            w.set_option("smeft_matching_order",order)
            fw=WilsonCoefficients.from_wilson(w,par)
            assert fw.get_option("smeft_matching_order")==order
            d={"mixing":{},"observables":{}}
            for m in base.MESONS:
                a,b=get_M12_G12(fw,par,m)
                a0,b0=sm[m]
                v={"M12":base.pair(a),"G12":base.pair(b),"M12_NP":base.pair(a-a0)}
                if m in ("B0","Bs"):
                    z=a/a0
                    v.update(C=base.finite(abs(z)),phi_deg_flavio=base.finite(math.degrees(cmath.phase(z))/2),NP_over_SM=base.finite(abs(z-1)))
                d["mixing"][m]=v
                if order==0:
                    for key in ("M12","G12","M12_NP"):
                        x,y=complex(*v[key]),complex(*old["mixing"][m][key])
                        assert abs(x-y)<=max(1e-32,abs(y)*1e-9),(mass,mode,m,key,x,y)
            for o in base.OBS:
                v=base.finite(flavio.np_prediction(o,fw))
                d["observables"][o]=v
                if order==0:
                    assert math.isclose(v,old["observables"][o],rel_tol=1e-9,abs_tol=1e-30),(mass,mode,o)
            row["orders"][str(order)]=d
        report["rows"].append(row)
        base.save(out,report)
        b0=row["orders"]["0"]["mixing"]["Bs"]
        b1=row["orders"]["1"]["mixing"]["Bs"]
        print("DONE",mass,mode,"Bs phi",b0["phi_deg_flavio"],b1["phi_deg_flavio"],"sec",time.perf_counter()-t,flush=True)
    assert len(report["rows"])==9 and base.sha(BASE)==EXPECTED
    report["status"]="TECHNICAL_PASS"
    base.save(out,report)
    print("P20.5.3a PASS",out,base.sha(out),flush=True)
if __name__=="__main__":
    main()
