"""P20.5.7d: frozen rare-B predictions, paired nuisance MC and correlation diagnostics."""
import json, math, inspect, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from ckmutil import ckm
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.bdecays import bll
from flavio.physics.mesonmixing import observables as mixing
import P20_5_6b_phase_profile as b
ROOT=b.ROOT
FILES={
"P20_5_6c_20261202T103237687502Z.json":"cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5",
"P20_5_7a_20261202T110238903961Z.json":"3ded07a25f0461582e76c41382bbb8257d2586c966d1907257e41a2e28db91cb",
"P20_5_7b_20261202T110708229483Z.json":"da9847ba0d8abdb4fce6f6a3965dc1571e4b6b9214f55d601171083c32aa4207",
"P20_5_7c_20261202T113912324679Z.json":"238dab29adb2cdb52c638b5db154164809caef01d56521b61f9c7a9a955db4b4"}
OBS=("BR(Bs->mumu)","BR(B0->mumu)","tau_mumu","ADeltaGamma(Bs->mumu)")
UNIT=np.array([1e9,1e10,6.582119569e-13,1.])
Y=np.array([3.25,1.14,1.60])
LO=np.hypot([.25,.39,.16],[.12,.05,.01])
HI=np.hypot([.26,.42,.16],[.13,.06,.01])
SD=(LO+HI)/2
WOLF=np.array([.22528,.802,.166,.379]);ERR=np.array([.00069,.026,.0205,.0215])
KEYS=("Vus","Vub","Vcb","gamma")
N=2048;SEED=205074
SCALE=flavio.config["renormalization scale"]["bll"]
SECTORS=("bsmumu","bdmumu")
RHOS=(-.5,-.25,-.03,0.,.25,.5)
def load(f,h):
    p=ROOT/f;assert b.base.sha(p)==h,(f,"hash");return json.loads(p.read_text())
def match(x,m,p):
    if x is None:return WilsonCoefficients()
    w=Wilson(b.coeffs(x,m),scale=m*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
    return WilsonCoefficients.from_wilson(w,p)
def direct(p,fw):
    return np.array([flavio.Observable[o].prediction.get_par(p,fw) for o in OBS])*UNIT
def cached(p,wcs,sm):
    ws,wd=[{k:v+npwc.get(k,0) for k,v in smwc.items()} for smwc,npwc in zip(sm,wcs)]
    ad=bll.ADeltaGamma(p,ws,"Bs","mu")
    return np.array([bll.br_timeint(p,ws,"Bs","mu","mu"),bll.br_inst(p,wd,"B0","mu","mu"),bll.tau_ll(ws,p,"Bs","mu"),ad])*UNIT
def smwc(p):
    z=WilsonCoefficients()
    return [bll.wctot_dict(z,s,SCALE,p) for s in SECTORS]
def stats(a):
    assert np.isfinite(a).all()
    return {"mean":a.mean(0).tolist(),"sd":a.std(0,ddof=1).tolist(),"cov":np.cov(a,rowvar=False).tolist(),"quantiles":np.quantile(a,[.16,.5,.84],axis=0).tolist()}
def score(mu,tc,rho):
    R=np.array([[1,rho],[rho,1.]])
    C=tc[:2,:2]+R*np.outer(SD[:2],SD[:2]);L=np.linalg.cholesky(C)
    z=np.linalg.solve(L,mu[:2]-Y[:2]);q=float(z@z);ld=float(2*np.log(np.diag(L)).sum())
    return {"q":q,"logdet":ld,"minus2logL":q+ld}
def main():
    t=time.perf_counter();f,a,ka,ch=[load(k,h) for k,h in FILES.items()]
    assert all(v["status"]=="TECHNICAL_PASS" for v in (f,a,ka,ch))
    data={k:load(fn,h) for k,(fn,h) in b.FILES.items()};eft=data["eft"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert b.base.sha(Path(b.base.__file__))==eft["script_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(data["ckm"]["new_CKM"])
    points=[("SM",0,None)]+[(f"{name}:{m}",int(m),np.array(r["best"]["g_bd"]+r["best"]["g_bs"])) for m,block in f["results"].items() for name,r in block.items()]
    assert len(points)==10
    coeffs=[];central=[];phase=[];checks=[]
    for key,m,x in points:
        fw=match(x,m,p);wcs=[fw.get_wc(s,SCALE,p) for s in SECTORS]
        v=direct(p,fw);approx=cached(p,wcs,smwc(p))
        assert np.allclose(v,approx,rtol=1e-10,atol=1e-12),(key,v,approx)
        prior=a["models"]["native:SM" if key=="SM" else key]["observables"]
        assert np.allclose(v,np.array([prior[o] for o in OBS])*UNIT,rtol=1e-8,atol=1e-12)
        coeffs.append(wcs);central.append(v)
        ws=bll.wctot_dict(fw,"bsmumu",SCALE,p);P,S=bll.amplitudes(p,ws,"Bs","mu","mu")
        M,_=mixing.get_M12_G12(fw,p,"Bs");M0,_=mixing.get_M12_G12(WilsonCoefficients(),p,"Bs")
        ph=float(np.angle(M/M0))
        # Flavio's ADG ignores explicit NP mixing phase; both signs retained as diagnostic.
        def ad(sign):return float((np.real((P**2-S**2)*np.exp(1j*sign*ph)))/(abs(P)**2+abs(S)**2))
        phase.append({"arg_M12_ratio_rad":ph,"ADG_flavio":float(v[3]),"ADG_phase_minus":ad(-1),"ADG_phase_plus":ad(1)})
        print("CENTRAL",key,v.tolist(),"ratio",v[1]/v[0]*.1,"mixphase",ph,flush=True)
    np.random.seed(SEED);rng=np.random.default_rng(SEED)
    native=flavio.default_parameters.get_random_all(size=N)
    wolf=WOLF+rng.standard_normal((N,4))*ERR
    draws=np.empty((N,len(points),4));pars=[]
    for i in range(N):
        pp={k:float(v[i]) for k,v in native.items()}
        pp.update(zip(KEYS,map(float,ckm.wolfenstein_to_tree(*wolf[i]))))
        sm=smwc(pp)
        for j,wc in enumerate(coeffs):draws[i,j]=cached(pp,wc,sm)
        if i in (0,101,1000):pars.append((i,pp))
    print("MC COMPLETE",N,len(points),flush=True)
    for i,pp in pars:
        for j,(key,m,x) in enumerate(points):
            exact=direct(pp,match(x,m,pp));est=draws[i,j];error=np.abs(exact-est)
            assert np.all(error[:3]<SD*.02),(key,i,error)
            checks.append({"point":key,"draw":i,"exact":exact.tolist(),"approx":est.tolist(),"abs_error":error.tolist()})
    rows={}
    for j,(key,m,x) in enumerate(points):
        d=draws[:,j];s=stats(d);mu=np.array(s["mean"]);tc=np.array(s["cov"])
        ratio=.1*d[:,1]/d[:,0]
        rows[key]={"central":central[j].tolist(),"predictive":s,"ratio_central":float(.1*central[j][1]/central[j][0]),"ratio_mean":float(ratio.mean()),"ratio_sd":float(ratio.std(ddof=1)),"lifetime_pull_exp_only":float((central[j][2]-Y[2])/SD[2]),"mixing_phase_sensitivity":phase[j],"scores":{str(r):score(mu,tc,r) for r in RHOS},"paired_shift":stats(d-draws[:,0])}
    for key,row in rows.items():
        for r,v in row["scores"].items():v["delta_minus2logL"]=v["minus2logL"]-rows["SM"]["scores"][r]["minus2logL"]
        print("POINT",key,"mean",row["predictive"]["mean"],"sd",row["predictive"]["sd"],"delta_rho0",row["scores"]["0.0"]["delta_minus2logL"],flush=True)
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":{**FILES,**{fn:h for fn,h in b.FILES.values()}},"script_sha256":b.base.sha(Path(__file__)),
       "source":"https://arxiv.org/html/2611.00230v2","measurement":{"central":Y.tolist(),"sigma_minus":LO.tolist(),"sigma_plus":HI.tolist(),"sigma_sym":SD.tolist(),"R":.035,"R_sigma_stat":[-.012,.014],"R_sigma_syst":[-.001,.002],"ADG":.91,"ADG_assumed_in_BR":1,"run3_only_rho":-.03,"combined_numeric_likelihood":"NOT_VERIFIED"},
       "notes":["Run 1+2+3 only, no overlapping earlier LHCb results","ratio and ADG are derived; lifetime diagnostic separate, no unknown BR-lifetime covariance assumed","rho scan arbitrary for combined likelihood, -0.03 published for Run 3 only","Gaussian symmetrized marginal errors; theory covariance from paired native nuisance draws and independent tree Wolf marginals","WET NP fixed during MC, validated by direct rematching; no fit","FLAG scenarios change only B mixing bags; rare-decay native inputs identical","Flavio ADG lacks explicit NP mixing phase; plus/minus sensitivity diagnostic only, not a phase-convention-matched prediction","H0/H+ EFT predictions identical by construction, separate from SM/P13"],
       "seed":SEED,"N":N,"obs":OBS,"units":UNIT.tolist(),"checks":checks,"models":rows,"runtime_s":time.perf_counter()-t}
    for fn,h in r["inputs"].items():assert b.base.sha(ROOT/fn)==h
    out=ROOT/("P20_5_7d_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    b.base.save(out,r);print("P20.5.7d PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
