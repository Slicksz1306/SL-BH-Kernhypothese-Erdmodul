"""Correct Belle II signal definition, preserve parent and quantify MC error."""
import json, sys, time, hashlib
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import P20_5_7f_joint_cov as f
ROOT=f.ROOT
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    start=time.perf_counter()
    parent=ROOT/sys.argv[1];assert parent.parent==ROOT
    expected=sys.argv[2];assert sha(parent)==expected
    d=json.loads(parent.read_text(encoding="utf-8"))
    assert d["status"]=="TECHNICAL_PASS"
    assert sha(Path(f.__file__))==d["script_sha256"]
    assert all(sha(ROOT/p)==h for p,h in d["inputs"].items())
    core=np.asarray(d["shared_draws_core"]);full=np.asarray(d["shared_draws_expanded"])
    n,ns=d["N_core"],d["N_expanded"];order=d["point_order"];assert core.shape==(n,10,3) and full.shape==(ns,10,6)
    assert np.array_equal(core[:ns],full[:,:,:3])
    rng=np.random.default_rng(d["seed"]);rng.standard_normal((n,4))
    tau=.61+.06*rng.standard_normal(ns)
    full[:,:,3]-=tau[:,None]
    d["names"][3]="BRK_nunu_x1e6_short_distance"
    d["shared_draws_expanded"]=full.tolist()
    for c in d["checks"]:
        i=c["draw"];c["exact"][3]-=tau[i];c["approx"][3]-=tau[i]
        assert np.allclose(np.abs(np.array(c["exact"])-np.array(c["approx"])),c["abs_error"],atol=1e-14)
    for j,key in enumerate(order):
        row=d["models"][key];row["central"][3]-=.61
        row["expanded"]=f.stats(full[:,j]);s=row["expanded"]
        a=f.stats(full[:ns//2,j]);b=f.stats(full[ns//2:,j])
        row["split_half_max_corr_diff"]=float(np.max(np.abs(np.array(a["corr"])-np.array(b["corr"]))))
        for rho in (-.5,0.,.5):
            for rhoR in (-.5,0.,.5):
                row["scores"]["expanded:"+str(rho)+":"+str(rhoR)]=f.score(np.array(s["mean"]),np.array(s["cov"]),range(6),rho,rhoR)
    for row in d["models"].values():
        for label,s in row["scores"].items():s["delta_vs_SM"]=s["score"]-d["models"]["SM"]["scores"][label]["score"]
    # Paired bootstrap measures numerical MC sampling error, not significance.
    rng=np.random.default_rng(20507601);B=512
    for label,draw in (("core",core),("expanded",full)):
        N=len(draw);scores=np.empty((B,10))
        for i in range(B):
            sample=draw[rng.integers(0,N,size=N)]
            for j in range(10):
                a=sample[:,j];scores[i,j]=f.score(a.mean(0),np.cov(a,rowvar=False),range(a.shape[1]),0.,0.)["score"]
        scores-=scores[:,[0]]
        for j,key in enumerate(order):
            d["models"][key].setdefault("MC_bootstrap",{})[label]={"sd":float(scores[:,j].std(ddof=1)),"q025_q975":np.quantile(scores[:,j],[.025,.975]).tolist()}
    d["parent"]={"file":parent.name,"sha256":expected,"script_sha256":d["script_sha256"]}
    d["inputs"][parent.name]=expected
    d["inputs"][Path(f.__file__).name]=sha(f.__file__)
    d["script_sha256"]=sha(__file__)
    d["correction"]={"source":"https://arxiv.org/html/2507.12393v2","section":"II, short-distance signal; published measurement 2.3e-5","description":"remove tau LD draw from each model in every shared vector and each central prediction; no re-fit or re-matching; recompute covariance and expanded scores","parent_scope_superseded":True,"MC_bootstrap_replicates":B}
    d["scope"]=[s.replace("external independent tau term","short-distance signal only (tau contribution removed)").replace("expanded experimental errors symmetrized","expanded experimental errors symmetrized; high-q2 QED corrections not fully modeled") for s in d["scope"]]
    d["correction_runtime_s"]=time.perf_counter()-start
    assert all(sha(ROOT/p)==h for p,h in d["inputs"].items())
    out=ROOT/("P20_5_7f_corrected_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    f.b.base.save(out,d)
    print("SM_CORE",d["models"]["SM"]["core"],flush=True)
    print("SM_EXP",d["models"]["SM"]["expanded"],flush=True)
    for key in order:
        row=d["models"][key]
        vals=[s["delta_vs_SM"] for name,s in row["scores"].items() if name.startswith("expanded")]
        print("POINT",key,"core",row["scores"]["core:0.0"]["delta_vs_SM"],"expanded",row["scores"]["expanded:0.0:0.0"]["delta_vs_SM"],"range",min(vals),max(vals),"MC",row["MC_bootstrap"],"split",row["split_half_max_corr_diff"],flush=True)
    print("MAX_ERR",np.max([c["abs_error"] for c in d["checks"]],axis=0).tolist(),flush=True)
    print("P20.5.7f CORRECTED PASS",out,sha(out),d["correction_runtime_s"],flush=True)
if __name__=="__main__":main()
