"""P20.5.7g: conditional fixed-point toy calibration, not a discovery test."""
import hashlib, json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
ROOT=Path(__file__).resolve().parent
PARENT="P20_5_7f_corrected_20261202T115852087433Z.json"
HASH="e1b627757bf0f5814ab50b11fb6d0fc1b74db486e3666312ce2d0b191e954e57"
N=50000
SEED=205077
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,obj):
    tmp=p.with_suffix(".tmp");tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(p)
def tail(x,t,upper=True):
    n=int(np.count_nonzero(x>=t if upper else x<=t));p=(n+1)/(len(x)+1)
    return {"count":n,"p":p,"mc_se":math.sqrt(p*(1-p)/len(x))}
def stats(x):
    return {"mean":float(np.mean(x)),"sd":float(np.std(x,ddof=1)),"q05_q50_q95":np.quantile(x,[.05,.5,.95]).tolist()}
def kl(a,A,b,B):
    r=b-a;sgn,ldA=np.linalg.slogdet(A);sgn2,ldB=np.linalg.slogdet(B);assert sgn==sgn2==1
    v=.5*(np.trace(np.linalg.solve(B,A))+r@np.linalg.solve(B,r)-len(a)+ldB-ldA)
    assert v>=-1e-10
    return float(max(v,0))
def setup(d,label):
    core=label.startswith("core:");draw=np.asarray(d["shared_draws_core" if core else "shared_draws_expanded"])
    y=np.asarray(d["experiment"])[:draw.shape[2]]
    mu=draw.mean(axis=0)
    order=d["point_order"];assert order[0]=="SM" and len(order)==10
    cs=np.array([d["models"][k]["scores"][label]["cov"] for k in order])
    tc=np.array([np.cov(draw[:,j],rowvar=False) for j in range(10)])
    section="core" if core else "expanded"
    for j,key in enumerate(order):
        assert np.allclose(tc[j],d["models"][key][section]["cov"],rtol=1e-12,atol=1e-15)
    exp=cs[0]-tc[0];assert np.allclose(cs-tc,exp[None,:,:],atol=1e-12,rtol=1e-10)
    L=np.linalg.cholesky(cs);Le=np.linalg.cholesky(exp)
    inv=np.linalg.inv(L);ld=2*np.log(np.diagonal(L,axis1=1,axis2=2)).sum(1)
    def score(x):
        diff=x[:,None,:]-mu[None,:,:]
        z=np.einsum("mij,nmj->nmi",inv,diff,optimize=True)
        q=np.sum(z*z,axis=2)
        return q+ld[None,:],q
    so,qo=score(y[None,:]);so=so[0];qo=qo[0]
    assert np.allclose(so,[d["models"][k]["scores"][label]["score"] for k in order],rtol=0,atol=1e-10)
    obs=so[0]-so[1:]
    return draw,y,mu,cs,L,Le,score,obs,qo
def run(d,label,mode,rng):
    draw,y,mu,cs,L,Le,score,obs,qo=setup(d,label)
    m=len(y);order=d["point_order"];best=int(np.argmax(obs));tobs=float(obs[best])
    z=rng.standard_normal((N,m))
    def sample(j):
        if mode=="gaussian":return mu[j]+z@L[j].T
        # empirical predictive mixture; reuse finite nuisance vectors, independent exp noise
        ids=rng.integers(0,len(draw),size=N);return draw[ids,j]+z@Le.T
    s,q=score(sample(0));t=s[:,[0]]-s[:,1:];g=t.max(axis=1)
    threshold=float(np.quantile(g,.95));local_threshold=np.quantile(t,.95,axis=0)
    global_p=tail(g,tobs);null_best=np.bincount(np.argmax(t,axis=1),minlength=9)/N
    rows={};worst_z=0.
    for j,key in enumerate(order[1:],1):
        ss,qq=score(sample(j));alt=ss[:,0]-ss[:,j];ag=(ss[:,[0]]-ss[:,1:]).max(axis=1)
        nstat=stats(t[:,j-1]);astat=stats(alt)
        e0=-2*kl(mu[0],cs[0],mu[j],cs[j])
        e1=2*kl(mu[j],cs[j],mu[0],cs[0])
        if mode=="gaussian":
            for v,e in ((nstat,e0),(astat,e1)):
                se=v["sd"]/math.sqrt(N)
                err=abs(v["mean"]-e)/max(se,1e-14)
                worst_z=max(worst_z,err);assert err<7,(label,key,err)
        rows[key]={"T_observed":float(obs[j-1]),"null":nstat,"alternative":astat,
          "E_T_SM_exact_gaussian":e0,"E_T_NP_exact_gaussian":e1,
          "local_p_SM":tail(t[:,j-1],obs[j-1]),
          "local_p_NP_lower_tail":tail(alt,obs[j-1],False),
          "local_5pct_threshold":float(local_threshold[j-1]),
          "local_power":float(np.mean(alt>=local_threshold[j-1])),
          "global_power":float(np.mean(ag>=threshold)),
          "P_NP_beats_SM":float(np.mean(alt>0)),
          "P_true_point_best_including_SM":float(np.mean(np.argmin(ss,axis=1)==j)),
          "absolute_q_diagnostic_p_NP":tail(qq[:,j],qo[j]),
          "absolute_q_observed":float(qo[j])}
    return {"label":label,"mode":mode,"dimension":m,"N_per_generator":N,
      "observed_best":order[best+1],"observed_T_global":tobs,"global_p_SM":global_p,
      "global_threshold_5pct":threshold,"global_null":stats(g),
      "null_selection_frequencies_NP_only":dict(zip(order[1:],null_best.tolist())),
      "null_global_rejection_fraction":float(np.mean(g>=threshold)),
      "absolute_q_SM":float(qo[0]),"absolute_q_diagnostic_p_SM":tail(q[:,0],qo[0]),
      "max_KL_MC_standard_error_discrepancy":worst_z if mode=="gaussian" else None,
      "models":rows}
def main():
    start=time.perf_counter();p=ROOT/PARENT;assert sha(p)==HASH
    d=json.loads(p.read_text(encoding="utf-8"));assert d["status"]=="TECHNICAL_PASS"
    assert sha(ROOT/"P20_5_7f_belle_signal_correction.py")==d["script_sha256"]
    assert all(sha(ROOT/f)==h for f,h in d["inputs"].items())
    assert d["names"][3]=="BRK_nunu_x1e6_short_distance"
    a=np.asarray(d["shared_draws_core"]);b=np.asarray(d["shared_draws_expanded"])
    assert np.array_equal(a[:len(b)],b[:,:,:3])
    labels=list(d["models"]["SM"]["scores"]);assert len(labels)==12
    specs=[(s,"gaussian") for s in labels]+[("core:0.0","empirical"),("expanded:0.0:0.0","empirical")]
    rng=np.random.default_rng(SEED);runs=[]
    out=ROOT/("P20_5_7g_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","parent":PARENT,"parent_sha256":HASH,
      "inputs":{**d["inputs"],PARENT:HASH,"P20_5_7f_belle_signal_correction.py":d["script_sha256"]},
      "script_sha256":sha(__file__),"seed":SEED,"N_per_generator":N,
      "scope":["fixed nine-point conditional calibration; no refit; B-mixing training data not simulated; no full model discovery significance",
        "T_i = score_SM - score_i, T_global = max over nine NP points; no Wilks assumption; correlation scenarios separate, not selected in test",
        "Gaussian predictive toys use model-specific means and total covariance; KL trace and logdet terms checked against toy means",
        "empirical predictive mixture sensitivity draws from saved finite theory vectors plus Gaussian experimental noise; covariance estimates held fixed",
        "shared standard-normal draws across generators reduce comparison noise; samples within each generator independent conditional on inputs",
        "all p-values conditional on approximate experimental Gaussian likelihood, nuisance input choices and fixed model points; not official experimental p-values",
        "power uses empirical SM 95th-percentile threshold; not coverage for full continuous P13 parameter space",
        "Charm omitted; experimental correlations unresolved; high-q2 QED corrections incomplete; Belle II exact likelihood missing",
        "H0/H+ not tested by SM/P13 flavor comparison; equal flavor predictions by construction"],"runs":runs}
    for label,mode in specs:
        v=run(d,label,mode,rng);runs.append(v);save(out,r)
        print("RUN",mode,label,"best",v["observed_best"],"T",v["observed_T_global"],"global_p",v["global_p_SM"]["p"],"global_threshold",v["global_threshold_5pct"],"max_power",max(x["global_power"] for x in v["models"].values()),"KL_Z",v["max_KL_MC_standard_error_discrepancy"],flush=True)
    assert all(sha(ROOT/f)==h for f,h in r["inputs"].items())
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-start
    r["counts"]={"runs":len(runs),"generated_vectors":len(runs)*10*N,"model_scores":len(runs)*10*N*10,"fixed_point_comparisons":len(runs)*9}
    save(out,r);print("P20.5.7g PASS",out,sha(out),r["runtime_s"],r["counts"],flush=True)
if __name__=="__main__":main()
