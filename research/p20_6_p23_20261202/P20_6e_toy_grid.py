"""P20.6e: conditional joint 21-point mass/sign calibration, not discovery significance."""
import json, time, math
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import P20_5_7g_toy_calibration as g
ROOT=g.ROOT
OLD=g.PARENT; OH=g.HASH
NEW="P20_6d_20261202T124449970595Z.json"
NH="908664b82f215e519f1c2f042ba280797f15076f6f11e33754da2bcc798759d6"
PREV="P20_5_7g_20261202T120211756393Z.json"
PH="de0c1acaff78297b9b2773ecc394c648594a03cdbff1a8e88dbcb71b82f78fa5"
N=50000; SEED=20605
def load(n,h):
    assert g.sha(ROOT/n)==h,n
    v=json.loads((ROOT/n).read_text(encoding="utf-8"));assert v["status"]=="TECHNICAL_PASS",n
    return v
def prepare(o,d):
    assert o["names"]==d["names"] and o["experiment"]==d["experiment"] and o["experiment_sigma"]==d["experiment_sigma"]
    assert o["seed"]==d["seed"] and o["N_core"]==d["N_core"]==1024
    ns=d["N_expanded"];assert ns==64 and o["N_expanded"]>=ns
    oc=np.array(o["shared_draws_core"]);dc=np.array(d["shared_draws_core"])
    oe=np.array(o["shared_draws_expanded"])[:ns];de=np.array(d["shared_draws_expanded"])
    assert np.array_equal(oc[:,0],dc[:,0]) and np.allclose(oe[:,0],de[:,0],atol=1e-12,rtol=1e-11)
    assert np.array_equal(oc[:ns],oe[:,:,:3]) and np.array_equal(dc[:ns],de[:,:,:3])
    order=o["point_order"]+[k.split(":")[0]+":200:"+k.split(":")[1] for k in d["point_order"][1:]]
    assert len(set(order))==len(order)==22 and order[0]=="SM"
    mass=np.array([0]+[int(k.split(":")[1]) for k in order[1:]])
    assert [int(np.sum(mass==m)) for m in (30,50,100,200)]==[3,3,3,12]
    return order,mass,np.concatenate([oc,dc[:,1:]],axis=1),np.concatenate([oe,de[:,1:]],axis=1)
def setup(draw,label,y,err):
    dim=draw.shape[-1];r=np.eye(dim);p=label.split(":")
    r[1,2]=r[2,1]=float(p[1])
    if dim==6:r[4,5]=r[5,4]=float(p[2])
    exp=r*np.outer(err[:dim],err[:dim]);Le=np.linalg.cholesky(exp)
    mu=draw.mean(0);tc=np.array([np.cov(draw[:,j],rowvar=False) for j in range(draw.shape[1])])
    cs=tc+exp[None,:,:];L=np.linalg.cholesky(cs);iv=np.linalg.inv(L);ld=2*np.log(np.diagonal(L,axis1=1,axis2=2)).sum(1)
    def score(x):
        diff=x[:,None,:]-mu[None,:,:]
        z=np.einsum("mij,nmj->nmi",iv,diff,optimize=True)
        q=np.sum(z*z,axis=2);return q+ld[None,:],q
    so,qo=score(y[:dim][None,:]);so=so[0];qo=qo[0]
    return mu,cs,L,Le,score,so,qo
def run(draw,order,mass,label,mode,rng,y,err,o,d):
    mu,cs,L,Le,score,so,qo=setup(draw,label,y,err)
    M=len(order);dim=draw.shape[-1];obs=so[0]-so[1:]
    # Reproduce all 200 TeV scores; old expanded scores intentionally use 64 not 128 draws.
    for j,key in enumerate(order):
        if j==0 or mass[j]==200:
            k=key.replace(":200:",":");v=d["models"][k]["scores"][label]["score"]
            assert abs(so[j]-v)<1e-10,(key,label,so[j],v)
        elif dim==3:
            assert abs(so[j]-o["models"][key]["scores"][label]["score"])<1e-10
    masses=(30,50,100,200);groups={str(m):np.flatnonzero(mass[1:]==m) for m in masses}
    z=rng.standard_normal((N,dim));ids=rng.integers(0,len(draw),size=N)
    def sample(j,z,ids):
        return mu[j]+z@L[j].T if mode=="gaussian" else draw[ids,j]+z@Le.T
    s,q=score(sample(0,z,ids));t=s[:,[0]]-s[:,1:];glob=t.max(1);threshold=float(np.quantile(glob,.95));lt=np.quantile(t,.95,axis=0)
    # Independent SM validation set, so nominal 5% is not just quantile construction.
    vs,_=score(sample(0,rng.standard_normal((N,dim)),rng.integers(0,len(draw),size=N)))
    vg=(vs[:,[0]]-vs[:,1:]).max(1);fpr=float(np.mean(vg>=threshold));assert abs(fpr-.05)<.01
    bymass={}
    for m,ix in groups.items():
        v=t[:,ix].max(1);ob=float(obs[ix].max())
        bymass[m]={"best_point":order[1+ix[np.argmax(obs[ix])]],"T_observed":ob,"p_within_mass":g.tail(v,ob),"p_global_adjusted":g.tail(glob,ob),"threshold_within_mass":float(np.quantile(v,.95))}
    confusion={};rows={};worst=0.
    confusion["SM"]=(np.bincount(np.argmin(s,axis=1),minlength=M)/N).tolist()
    for j,key in enumerate(order[1:],1):
        ss,qq=score(sample(j,z,ids));ts=ss[:,[0]]-ss[:,1:];alt=ts[:,j-1];ag=ts.max(1)
        nstat=g.stats(t[:,j-1]);astat=g.stats(alt)
        e0=-2*g.kl(mu[0],cs[0],mu[j],cs[j]);e1=2*g.kl(mu[j],cs[j],mu[0],cs[0])
        if mode=="gaussian":
            for v,e in ((nstat,e0),(astat,e1)):
                zz=abs(v["mean"]-e)/max(v["sd"]/math.sqrt(N),1e-14)
                worst=max(worst,zz);assert zz<7,(label,key,zz)
        best=np.argmin(ss,axis=1);bestnp=np.argmin(ss[:,1:],axis=1)+1
        confusion[key]=(np.bincount(best,minlength=M)/N).tolist()
        rows[key]={"T_observed":float(obs[j-1]),"local_p_SM":g.tail(t[:,j-1],obs[j-1]),"local_p_NP_lower_tail":g.tail(alt,obs[j-1],False),
        "global_power":float(np.mean(ag>=threshold)),"local_power":float(np.mean(alt>=lt[j-1])),
        "P_true_point_best_including_SM":float(np.mean(best==j)),"P_true_mass_best_including_SM":float(np.mean(mass[best]==mass[j])),
        "P_true_mass_best_NP_only":float(np.mean(mass[bestnp]==mass[j])),"P_SM_best":float(np.mean(best==0)),
        "absolute_q_p_NP":g.tail(qq[:,j],qo[j]),"absolute_q":float(qo[j]),
        "null":nstat,"alternative":astat,"E_T_SM_exact_gaussian":e0,"E_T_NP_exact_gaussian":e1}
    for m,ix in groups.items():
        bymass[m]["max_global_power"]=max(rows[order[i+1]]["global_power"] for i in ix)
    best=int(np.argmax(obs));ob=float(obs[best])
    return {"label":label,"mode":mode,"dimension":dim,"N_per_generator":N,"observed_best":order[best+1],
    "observed_T_global":ob,"global_p_SM":g.tail(glob,ob),"global_threshold_5pct":threshold,"global_null":g.stats(glob),
    "independent_SM_false_positive_rate":fpr,"absolute_q_SM":float(qo[0]),"absolute_q_p_SM":g.tail(q[:,0],qo[0]),
    "mass_groups":bymass,"classification_frequencies_including_SM":confusion,"models":rows,
    "max_KL_MC_standard_error_discrepancy":worst if mode=="gaussian" else None}
def main():
    start=time.perf_counter();o=load(OLD,OH);d=load(NEW,NH);prev=load(PREV,PH)
    inputs={**o["inputs"],**d["inputs"],**prev["inputs"],OLD:OH,NEW:NH,PREV:PH,
    "P20_6d_joint_cov.py":d["script_sha256"],"P20_5_7g_toy_calibration.py":prev["script_sha256"],
    "P20_5_7f_belle_signal_correction.py":o["script_sha256"]}
    assert all(g.sha(ROOT/k)==h for k,h in inputs.items())
    audit=load("P20_5_7h_20261202T120628321365Z.json","05e669524174ae85b35aae9889d3e6835811f02afbb44f8c5940e7a1f49eb766")
    assert all(g.sha(ROOT/k)==h for k,h in audit["inputs"].items())
    order,mass,core,expanded=prepare(o,d);assert core.shape==(1024,22,3) and expanded.shape==(64,22,6)
    y=np.array(d["experiment"]);err=np.array(d["experiment_sigma"]);labels=list(d["models"]["SM"]["scores"]);assert len(labels)==12
    specs=[(s,"gaussian") for s in labels]+[("core:0.0","empirical"),("expanded:0.0:0.0","empirical")]
    rng=np.random.default_rng(SEED);runs=[];out=ROOT/("P20_6e_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":g.sha(__file__),"seed":SEED,"N_per_generator":N,
    "point_order":order,"mass_TeV":mass.tolist(),"names":d["names"],"N_core":1024,"N_expanded":64,
    "scope":["21 frozen P13 points: 3 per 30/50/100 TeV, 12 at 200 TeV; one SM; no refit or training-data simulation; unequal grid not continuous mass inference",
    "same paired predictive draws; previous expanded 128 truncated to first 64 for all masses; recompute covariance and scores; no extra tau LD term",
    "T=max of score_SM-score_NP; global calibration over all 21 points, mass-specific diagnostics secondary; unknown correlation scenarios not selected in test",
    "50k per generating model plus independent 50k SM threshold validation per run; Gaussian and empirical predictive toys; scores Gaussian for both",
    "shared z and empirical nuisance indices across generators; independent within each generator conditional on finite nuisance set",
    "classification frequencies are conditional on fixed point grid and tie/order; not posterior mass probabilities; no equal model prior assumed",
    "no Charm, B mixing training data or derived ratios; incomplete experimental likelihoods, CKM covariance, QED, 64-draw expanded covariance; no official significance",
    "H0/H+ structurally nonidentifiable in Flavor EFT"],"runs":runs}
    g.save(out,r)
    for label,mode in specs:
        v=run(core if label.startswith("core:") else expanded,order,mass,label,mode,rng,y,err,o,d);runs.append(v);g.save(out,r)
        print("RUN",mode,label,"best",v["observed_best"],"T",v["observed_T_global"],"p",v["global_p_SM"]["p"],"FPR",v["independent_SM_false_positive_rate"],"max_power",max(x["global_power"] for x in v["models"].values()),"KL_Z",v["max_KL_MC_standard_error_discrepancy"],flush=True)
    assert all(g.sha(ROOT/k)==h for k,h in inputs.items())
    assert all(g.sha(ROOT/k)==h for k,h in audit["inputs"].items())
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-start
    r["counts"]={"runs":len(runs),"generated_vectors":len(runs)*len(order)*N,"independent_SM_validation_vectors":len(runs)*N,"model_scores":len(runs)*(len(order)+1)*N*len(order),"fixed_point_comparisons":len(runs)*(len(order)-1)}
    g.save(out,r);print("P20.6e PASS",out,g.sha(out),r["runtime_s"],r["counts"],flush=True)
if __name__=="__main__":main()
