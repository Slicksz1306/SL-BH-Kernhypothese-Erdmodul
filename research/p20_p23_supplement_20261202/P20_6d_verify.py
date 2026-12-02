"""Independent evidence gate for P20.6d; no physics rerun."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=R/sys.argv[1];assert sha(p)==sys.argv[2];d=json.loads(p.read_text())
assert d["status"]=="TECHNICAL_PASS" and sha(R/"P20_6d_joint_cov.py")==d["script_sha256"]
assert all(sha(R/n)==h for n,h in d["inputs"].items())
a=json.loads((R/"P20_5_7h_20261202T120628321365Z.json").read_text())
assert all(sha(R/n)==h for n,h in a["inputs"].items())
x=np.array(d["shared_draws_core"]);z=np.array(d["shared_draws_expanded"])
assert x.shape==(1024,13,3) and z.shape==(64,13,6) and np.array_equal(x[:64],z[:,:,:3])
o=json.loads((R/"P20_5_7f_corrected_20261202T115852087433Z.json").read_text())
ox=np.array(o["shared_draws_core"]);oz=np.array(o["shared_draws_expanded"])[:64]
assert np.allclose(x[:,0],ox[:,0],rtol=1e-11,atol=1e-12) and np.allclose(z[:,0],oz[:,0],rtol=1e-11,atol=1e-12)
y=np.array(d["experiment"]);err=np.array(d["experiment_sigma"]);n=0;worst=0.;mineig=float("inf")
for j,key in enumerate(d["point_order"]):
    for label,s in d["models"][key]["scores"].items():
        core=label.startswith("core:");arr=(x if core else z)[:,j];dim=arr.shape[1];r=np.eye(dim);parts=label.split(":")
        r[1,2]=r[2,1]=float(parts[1])
        if not core:r[4,5]=r[5,4]=float(parts[2])
        cov=np.cov(arr,rowvar=False)+r*np.outer(err[:dim],err[:dim])
        assert np.allclose(cov,s["cov"],rtol=1e-12,atol=1e-15)
        mineig=min(mineig,float(np.linalg.eigvalsh(cov).min()))
        v=arr.mean(0)-y[:dim];q=float(v@np.linalg.solve(cov,v)+np.linalg.slogdet(cov)[1]);worst=max(worst,abs(q-s["score"]));n+=1
assert n==156 and worst<1e-10 and mineig>0
print("INTEGRITY_PASS",len(d["inputs"]),"scores",n,"max_error",worst,"min_eig",mineig,"rematches",len(d["checks"]))
print("SM_CORE",d["models"]["SM"]["core"])
print("SM_EXP",d["models"]["SM"]["expanded"])
for name in ("core","expanded"):
    vals=[s["delta_vs_SM"] for k,v in d["models"].items() if k!="SM" for l,s in v["scores"].items() if l.startswith(name+":")]
    print("RANGE",name,min(vals),max(vals),"max_bootstrap_sd",max(v["MC_bootstrap"][name]["sd"] for v in d["models"].values()))
for key in ("native","FLAG_2plus1","FLAG_2plus1plus1"):
    j=d["point_order"].index(key+":++");k=o["point_order"].index(key+":100")
    print("PAIRED_200_MINUS_100",key,(x[:,j]-ox[:,k]).mean(0).tolist(),(z[:,j]-oz[:,k]).mean(0).tolist())
print("MAX_REMATCH_ERROR",np.max([c["abs_error"] for c in d["checks"]],axis=0).tolist())
print("SM_MATCH",d["old_SM_max_abs_diff_core"],d["old_SM_max_abs_diff_expanded"])
print("MAX_SPLIT",max(v["split_half_max_corr_diff"] for v in d["models"].values()))
