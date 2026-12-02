"""P20.5.7b: frozen-point Kaon sensitivity and paired theory MC."""
import json, math, time, inspect
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from ckmutil import ckm
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs, amplitude as amp, common
import P20_5_6b_phase_profile as b
ROOT=b.ROOT
FROZEN="P20_5_6c_20261202T103237687502Z.json"
FROZEN_HASH="cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5"
PREV="P20_5_7a_20261202T110238903961Z.json"
PREV_HASH="3ded07a25f0461582e76c41382bbb8257d2586c966d1907257e41a2e28db91cb"
WOLF=np.array([.22528,.802,.166,.379])
ERR=np.array([.00069,.026,.0205,.0215])
N=8192
SEED=20507
Y=.002228; EY=.000011
SC={"tree":None,"exclusive":(.03977,.00046),"inclusive":(.04197,.00048)}
KEYS=("Vus","Vub","Vcb","gamma")
MES="K0"
SCALE=flavio.config["renormalization scale"]["K0 mixing"]
SECTOR=2*common.meson_quark[MES]
EFT=obs.eft[MES]
def load(f,h):
    p=ROOT/f;assert b.base.sha(p)==h,(f,"hash");return json.loads(p.read_text())
def set_ckm(p,wolf,vcb=None):
    p.update(zip(KEYS,map(float,ckm.wolfenstein_to_tree(*wolf))))
    if vcb is not None:p["Vcb"]=float(vcb)
    return p
def direct_wc(x,mass,p):
    if x is None:return WilsonCoefficients()
    w=Wilson(b.coeffs(x,mass),scale=mass*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
    return WilsonCoefficients.from_wilson(w,p)
def eps(p,fw):
    return float(obs.epsK(fw,p))
def summ(a):
    a=np.asarray(a);assert np.isfinite(a).all()
    return {"mean":float(a.mean()),"sd":float(a.std(ddof=1)),"q16_q50_q84":np.quantile(a,[.16,.5,.84]).tolist()}
def score(a):
    s=summ(a);v=s["sd"]**2+EY**2;r=s["mean"]-Y
    return dict(s,pull=float(r/math.sqrt(v)),minus2logL_without_constant=float(r*r/v+math.log(v)))
def main():
    t=time.perf_counter();frozen=load(FROZEN,FROZEN_HASH);prev=load(PREV,PREV_HASH)
    assert frozen["status"]==prev["status"]=="TECHNICAL_PASS"
    assert b.base.sha(ROOT/"P20_5_6c_positive_branch.py")==frozen["script_sha256"]
    assert b.base.sha(ROOT/"P20_5_7a_provenance_v2.py")==prev["script_sha256"]
    data={k:load(f,h) for k,(f,h) in b.FILES.items()};eft=data["eft"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert b.base.sha(Path(b.base.__file__))==eft["script_sha256"]
    points=[(f"{name}:{m}",int(m),np.array(r["best"]["g_bd"]+r["best"]["g_bs"])) for m,block in frozen["results"].items() for name,r in block.items()]
    assert len(points)==9
    base=flavio.default_parameters.get_central_all()
    p0=set_ckm(dict(base),WOLF)
    for k in KEYS:assert math.isclose(p0[k],data["ckm"]["new_CKM"][k],rel_tol=1e-10)
    rng=np.random.default_rng(SEED);np.random.seed(SEED)
    native=flavio.default_parameters.get_random_all(size=N)
    z=rng.standard_normal((N,4));zvcb=rng.standard_normal(N)
    wolfs=WOLF+z*ERR
    names=list(amp.matrixelements(p0,MES));assert len(names)==8
    out=ROOT/("P20_5_7b_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","input_hashes":{FROZEN:FROZEN_HASH,PREV:PREV_HASH,**{f:h for f,h in b.FILES.values()}},"script_sha256":b.base.sha(Path(__file__)),
       "scope":"frozen P13 couplings; CKM variants conditional Vcb replacement, not new CKM fits; native non-CKM parameter distributions including their internal correlations; tree Wolf marginals independent; external Vcb independent of other tree inputs; common draws paired across models; fixed central WET coefficients inside MC, direct rematching checks; no complete joint likelihood",
       "source":{"Vcb":"https://hflav.web.cern.ch/results","epsilonK":"https://pdg.lbl.gov/2025/reviews/rpp2024-rev-ckm-matrix.pdf","lattice_context":"https://arxiv.org/abs/2503.00351"},
       "seed":SEED,"N_per_scenario":N,"experiment":[Y,EY],"tree_Wolf":WOLF.tolist(),"tree_Wolf_sigma":ERR.tolist(),"scale_GeV":SCALE,"WET":EFT,"sector":SECTOR,"implementation":flavio.config["implementation"]["K mixing unitarity"],"scenarios":{}}
    b.base.save(out,r)
    for sc,vc in SC.items():
        p=set_ckm(dict(base),WOLF,None if vc is None else vc[0])
        central=eps(p,WilsonCoefficients())
        coef=[];exact=[]
        for key,m,x in points:
            fw=direct_wc(x,m,p)
            wc=fw.get_wc(SECTOR,SCALE,p,eft=EFT)
            co=np.array([-complex(wc.get(k+"_"+SECTOR,0)).imag for k in names])
            pred=eps(p,fw)
            factor=p["kappa_epsilon"]/p["DeltaM_K0"]/math.sqrt(2)
            calc=central+factor*np.dot(co,list(amp.matrixelements(p,MES).values()))
            assert math.isclose(calc,pred,rel_tol=1e-11,abs_tol=1e-14)
            if sc=="tree":assert math.isclose(pred,prev["models"][key]["observables"]["eps_K"],rel_tol=1e-8,abs_tol=1e-13)
            coef.append(co);exact.append(pred)
        coef=np.array(coef)
        sm=np.empty(N);mat=np.empty((N,len(names)));paras=[]
        checkidx=[0,17,101,1000]
        for i in range(N):
            pp={k:float(v[i]) for k,v in native.items()}
            set_ckm(pp,wolfs[i],None if vc is None else vc[0]+vc[1]*zvcb[i])
            sm[i]=eps(pp,WilsonCoefficients())
            factor=pp["kappa_epsilon"]/pp["DeltaM_K0"]/math.sqrt(2)
            mat[i]=factor*np.array(list(amp.matrixelements(pp,MES).values()))
            if i in checkidx:paras.append((i,pp))
        delta=mat@coef.T
        maxerr=0.;maxrel=0.;checks=[]
        for i,pp in paras:
            for j,(key,m,x) in enumerate(points):
                true=eps(pp,direct_wc(x,m,pp));est=sm[i]+delta[i,j]
                e=abs(true-est);maxerr=max(maxerr,e);maxrel=max(maxrel,e/abs(true-sm[i]) if abs(true-sm[i])>1e-12 else 0.)
                checks.append({"draw":i,"point":key,"exact":true,"approx":float(est),"abs_error":e})
        # Numerical criterion on total observable, not relative to tiny NP shift.
        assert maxerr< EY*.25,(sc,maxerr)
        ss=score(sm);rows={}
        for j,(key,m,x) in enumerate(points):
            v=score(sm+delta[:,j])
            rows[key]={"central":exact[j],"central_shift":exact[j]-central,"predictive":v,"paired_NP_shift":summ(delta[:,j]),"delta_minus2logL":v["minus2logL_without_constant"]-ss["minus2logL_without_constant"]}
        # SM-only paired decomposition: vary Vcb locally at fixed Vus,Vub,gamma.
        plus=dict(p,Vcb=p["Vcb"]*1.005);minus=dict(p,Vcb=p["Vcb"]*.995)
        exponent=math.log(eps(plus,WilsonCoefficients())/eps(minus,WilsonCoefficients()))/math.log(1.005/.995)
        r["scenarios"][sc]={"ckm_central":{k:p[k] for k in KEYS},"SM_central":central,"SM_predictive":ss,"local_log_Vcb_sensitivity":exponent,"models":rows,"checks":checks,"max_absolute_rematching_error":maxerr,"max_relative_NP_shift_error":maxrel}
        b.base.save(out,r)
        print("SCENARIO",sc,"SM",central,ss,"Vcb_exponent",exponent,"max_rematch_error",maxerr,flush=True)
        for key,v in rows.items():print("POINT",sc,key,v["central"],v["central_shift"],v["predictive"]["pull"],v["delta_minus2logL"],flush=True)
    for f,h in r["input_hashes"].items():assert b.base.sha(ROOT/f)==h
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-t;b.base.save(out,r)
    print("P20.5.7b PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
