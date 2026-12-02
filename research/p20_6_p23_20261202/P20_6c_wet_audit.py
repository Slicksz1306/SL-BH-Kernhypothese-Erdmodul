"""P20.6c supplementary WET QED switch audit: no source modification."""
import inspect,json,time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from wilson.run.wet import rge
import P20_6c_factorial as c
ROOT=c.ROOT
PARENT="P20_6c_20261202T123520990607Z.json"
HASH="d2909432b636130444b62eb1e88c30f57a81fd8185edf8ec499b231357ad73a7"
def main():
    d=c.a.load(PARENT,HASH)
    assert d["status"]=="TECHNICAL_PASS"
    assert c.b.base.sha(Path(c.__file__))==d["script_sha256"]
    assert all(c.b.base.sha(ROOT/f)==h for f,h in d["inputs"].items())
    src=inspect.getsource(rge.run_sector);ue=inspect.getsource(rge.getUe)
    assert "Ue = getUe(classname, 1, f, **p_in)" in src
    assert "log(1 / eta_s)" in ue
    rows={}
    for name,v in d["results"].items():
        def arr(k):return np.array([v["factorial"][k]["observables"][n] for n in d["observables"]])
        pairs=[(f"{i}{j}00",f"{i}{j}01") for i in (0,1) for j in (0,1)]
        off=[float(np.max(np.abs(arr(a)-arr(b)))) for a,b in pairs]
        assert max(off)==0
        stages=["0000","1000","1100","1110","1111"]
        diffs=np.diff(np.stack([arr(k) for k in stages]),axis=0)
        assert np.allclose(diffs.sum(0),arr("1111")-arr("0000"),rtol=1e-10,atol=1e-15)
        rows[name]={"qed_only_max_abs_diffs":off,"ordered_stages":stages,"ordered_deltas":dict(zip(c.AXES,diffs.tolist())),"full_minus_no_qed":(arr("1111")-arr("1110")).tolist()}
        print(name,"QED_OFF_WITH_QCD_OFF",off,"Bs_ordered_x1e12",(diffs[:,7]*1e12).tolist(),"DeltaMs_ordered",diffs[:,1].tolist(),flush=True)
    out=ROOT/("P20_6c_wet_audit_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","parent":PARENT,"parent_sha256":HASH,"script_sha256":c.b.base.sha(Path(__file__)),"source_file_sha256":c.b.base.sha(Path(inspect.getfile(rge))),"run_sector_source":src,"getUe_source":ue,"observables":d["observables"],"results":rows,"interpretation":"For this installed implementation qcd_order=0 sends eta_s=1 to getUe, making the QED evolution matrix zero. QED-only switch is not an independent pure-QED evolution. Ordered QED increment with QCD enabled is meaningful as a package diagnostic; Shapley values allocate interactions and are not unique physical contributions. No source modifications."}
    c.b.base.save(out,r);print("WET_AUDIT_PASS",out,c.b.base.sha(out),flush=True)
if __name__=="__main__":main()
