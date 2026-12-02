"""P20.6d: paired 200 TeV predictive covariance; same draws as P20.5.7f."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from ckmutil import ckm
import flavio
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import amplitude as amp
import P20_5_7f_joint_cov as f
import P20_6a_200TeV_v2 as a
b,d,k,ROOT=f.b,f.d,f.k,f.ROOT
PARENT="P20_6b_20261202T123013632352Z.json"
PH="3598b2f45cb8571fef056f231f1d2460a2b8bf595cdab430fa7b82ed4842549a"
RGE="P20_6c_20261202T123520990607Z.json"
RH="d2909432b636130444b62eb1e88c30f57a81fd8185edf8ec499b231357ad73a7"
WET="P20_6c_wet_audit_20261202T123721132384Z.json"
WH="07c3bd1f80a6498c3f37acc4f2adefd897bb9d8cc4a52b4ea5b1c89f54613f21"
OLD="P20_5_7f_corrected_20261202T115852087433Z.json"
OH="e1b627757bf0f5814ab50b11fb6d0fc1b74db486e3666312ce2d0b191e954e57"
N=1024;NS=64;SEED=205076
def main():
    start=time.perf_counter();parent=a.load(PARENT,PH);rge=a.load(RGE,RH);wet=a.load(WET,WH);old=a.load(OLD,OH)
    assert all(v["status"]=="TECHNICAL_PASS" for v in (parent,rge,wet,old))
    inputs={**parent["inputs"],**rge["inputs"],**old["inputs"],PARENT:PH,RGE:RH,WET:WH,OLD:OH,
    "P20_6b_sign_branches.py":parent["script_sha256"],"P20_6c_factorial.py":rge["script_sha256"],
    "P20_6c_wet_audit.py":wet["script_sha256"],"P20_5_7f_belle_signal_correction.py":old["script_sha256"]}
    assert all(b.base.sha(ROOT/n)==h for n,h in inputs.items())
    audit=a.load(a.AUDIT,inputs[a.AUDIT]);assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    assert b.base.sha(Path(f.__file__))==inputs[Path(f.__file__).name]
    eft,ck=[a.load(*b.FILES[n]) for n in ("eft","ckm")]
    assert all(b.base.version(n)==v for n,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert old["N_core"]==N and old["seed"]==SEED and old["N_expanded"]>=NS
    assert old["names"][3]=="BRK_nunu_x1e6_short_distance"
    assert np.array_equal(old["experiment"],f.Y) and np.array_equal(old["experiment_sigma"],f.ERR)
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    points=[("SM",0,None,None)]
    for name,row in parent["results"].items():
        for label,v in row["branches"].items():
            z=v["refit"];assert v["success"]
            points.append((name+":"+label,200,np.array(z["couplings"]["g_bd"]+z["couplings"]["g_bs"]),z["held_out"]))
    M=len(points);assert M==13
    names=list(amp.matrixelements(p,"K0"));sm0=f.knu(p,WilsonCoefficients())
    cos=[];wcs=[];fixed=[];cent=[];checks=[]
    def exact(pp,fw):return np.array([k.eps(pp,fw)*1e3,*d.direct(pp,fw)[:2],f.knu(pp,fw),*f.sem(pp,fw)])
    for key,m,x,held in points:
        fw=d.match(x,m,p);kw=fw.get_wc(k.SECTOR,k.SCALE,p,eft=k.EFT)
        co=np.array([-complex(kw.get(n+"_"+k.SECTOR,0)).imag for n in names])
        cw=[fw.get_wc(s,d.SCALE,p) for s in d.SECTORS]
        allwc={name:z for name,z in fw.get_wc("all",4.8,p).items() if z!=0}
        fix=f.FixedWC(allwc);direct=exact(p,fw)
        fac=p["kappa_epsilon"]/p["DeltaM_K0"]/math.sqrt(2)
        approx=np.array([k.eps(p,WilsonCoefficients())*1e3+fac*np.dot(co,list(amp.matrixelements(p,"K0").values()))*1e3,*d.cached(p,cw,d.smwc(p))[:2],sm0*f.ratio_nu(p,allwc),*f.sem(p,fix)])
        assert np.allclose(direct,approx,rtol=3e-7,atol=1e-9),(key,direct,approx)
        if held is not None:
            v=[held["eps_K"]*1e3,held["BR(Bs->mumu)"]*1e9,held["BR(B0->mumu)"]*1e10,held["BR(B+->Knunu)"]*1e6,held["RK_high"],held["RKstar_high"]]
            assert np.allclose(direct,v,rtol=1e-8,atol=1e-10),(key,direct,v)
        cos.append(co);wcs.append(cw);fixed.append(fix);cent.append(direct.tolist())
        print("CENTRAL",key,direct.tolist(),flush=True)
    np.random.seed(SEED);rng=np.random.default_rng(SEED)
    native=flavio.default_parameters.get_random_all(size=N)
    wolf=f.WOLF+rng.standard_normal((N,4))*f.WERR
    core=np.empty((N,M,3));extra=np.empty((NS,M,3));ppchecks=[]
    oldcore=np.array(old["shared_draws_core"]);oldfull=np.array(old["shared_draws_expanded"])
    for i in range(N):
        pp={n:float(v[i]) for n,v in native.items()};pp.update(zip(d.KEYS,map(float,ckm.wolfenstein_to_tree(*wolf[i]))))
        sm=k.eps(pp,WilsonCoefficients());fac=pp["kappa_epsilon"]/pp["DeltaM_K0"]/math.sqrt(2)
        me=fac*np.array(list(amp.matrixelements(pp,"K0").values()));smw=d.smwc(pp)
        if i<NS:smnu=f.knu(pp,WilsonCoefficients())
        for j in range(M):
            core[i,j]=[(sm+me@cos[j])*1e3,*d.cached(pp,wcs[j],smw)[:2]]
            if i<NS:extra[i,j]=[smnu*f.ratio_nu(pp,fixed[j].coeff),*f.sem(pp,fixed[j])]
        if i in (0,NS-1):ppchecks.append((i,pp))
        if i in (7,15,31,47,NS-1,255,511,N-1):print("MC",i+1,"core",min(i+1,NS),"expanded",flush=True)
    full=np.concatenate([core[:NS],extra],axis=2)
    assert np.allclose(core[:,0],oldcore[:,0],rtol=1e-11,atol=1e-12)
    assert np.allclose(full[:,0],oldfull[:NS,0],rtol=1e-11,atol=1e-12)
    for i,pp in ppchecks:
        for j,(key,m,x,held) in enumerate(points):
            ex=exact(pp,d.match(x,m,pp));er=np.abs(ex-full[i,j]);assert np.all(er<f.ERR*.03),(key,i,er)
            checks.append({"point":key,"draw":i,"exact":ex.tolist(),"approx":full[i,j].tolist(),"abs_error":er.tolist()})
    rows={}
    for j,(key,m,x,held) in enumerate(points):
        s=f.stats(core[:,j]);u=f.stats(full[:,j]);l=f.stats(full[:NS//2,j]);h=f.stats(full[NS//2:,j])
        scores={}
        for rho in (-.5,0.,.5):
            scores["core:"+str(rho)]=f.score(np.array(s["mean"]),np.array(s["cov"]),range(3),rho)
            for rhoR in (-.5,0.,.5):
                scores["expanded:"+str(rho)+":"+str(rhoR)]=f.score(np.array(u["mean"]),np.array(u["cov"]),range(6),rho,rhoR)
        def shift(z):return {"mean":z.mean(0).tolist(),"sd":z.std(0,ddof=1).tolist()}
        rows[key]={"central":cent[j],"core":s,"expanded":u,"split_half_max_corr_diff":float(np.max(np.abs(np.array(l["corr"])-np.array(h["corr"])))),
            "paired_shift_core":shift(core[:,j]-core[:,0]),"paired_shift_expanded":shift(full[:,j]-full[:,0]),"scores":scores}
    for key,row in rows.items():
        for label,s in row["scores"].items():s["delta_vs_SM"]=s["score"]-rows["SM"]["scores"][label]["score"]
    # Quantify numerical MC uncertainty using paired resampling, not a significance test.
    rng=np.random.default_rng(2060401);B=256
    for label,draw in (("core",core),("expanded",full)):
        vals=np.empty((B,M))
        for i in range(B):
            sample=draw[rng.integers(0,len(draw),size=len(draw))]
            for j in range(M):
                q=sample[:,j];vals[i,j]=f.score(q.mean(0),np.cov(q,rowvar=False),range(q.shape[1]),0.,0.)["score"]
        vals-=vals[:,[0]]
        for j,(key,*_) in enumerate(points):
            rows[key].setdefault("MC_bootstrap",{})[label]={"sd":float(vals[:,j].std(ddof=1)),"q025_q975":np.quantile(vals[:,j],[.025,.975]).tolist()}
    for key,row in rows.items():
        print("POINT",key,"core",row["scores"]["core:0.0"]["delta_vs_SM"],"expanded",row["scores"]["expanded:0.0:0.0"]["delta_vs_SM"],"MC",row["MC_bootstrap"],"split",row["split_half_max_corr_diff"],flush=True)
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":b.base.sha(Path(__file__)),
    "scope":["12 frozen 200 TeV sign points plus SM; no refit; same CKM and native nuisance draws as corrected P20.5.7f, SM vectors verified; expanded first 64 only",
    "core three observables; expanded six short-distance Belle II convention, no tau addition; no Charm, lifetime, derived ratios or B mixing training data",
    "fixed central WET with 26 direct rematching checks; shared paired nuisance propagation, independent Wolfenstein marginals; native long-distance and decay inputs",
    "Gaussian experimental correlation sensitivity, incomplete QED, experimental bins, likelihoods; 64 expanded draws only, bootstrap estimates numerical error",
    "H0/H+ structurally nonidentifiable, not SM/P13"],
    "names":old["names"],"experiment":f.Y.tolist(),"experiment_sigma":f.ERR.tolist(),"seed":SEED,"N_core":N,"N_expanded":NS,"models":rows,"checks":checks,"shared_draws_core":core.tolist(),"shared_draws_expanded":full.tolist(),"point_order":[q[0] for q in points],
    "old_SM_max_abs_diff_core":float(np.max(np.abs(core[:,0]-oldcore[:,0]))),"old_SM_max_abs_diff_expanded":float(np.max(np.abs(full[:,0]-oldfull[:NS,0]))),"bootstrap_replicates":B,"runtime_s":time.perf_counter()-start}
    for n,h in inputs.items():assert b.base.sha(ROOT/n)==h
    assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    out=ROOT/("P20_6d_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    b.base.save(out,r);print("P20.6d PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
