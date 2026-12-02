"""P20.5.7f: shared nuisance draws; cross-system theory covariance."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from ckmutil import ckm
import flavio
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.bdecays import bll
from flavio.physics.bdecays.wilsoncoefficients import CL_SM
from flavio.physics.mesonmixing import observables as mix, amplitude as amp
import P20_5_7d_rare_B as d
import P20_5_7b_kaon as k
import P20_5_6b_phase_profile as b
ROOT=b.ROOT
FILES={**d.FILES,"P20_5_7d_20261202T114356259307Z.json":"11a986f2ed2bf7291eb020d3b5aac45fd6cc1325fd23bee8540c2ab48b00252c","P20_5_7e_20261202T114756888833Z.json":"a3bf882e6ba3f52ecb5e820e2a307b0263b57164909952dfb787c1b076ffeea5"}
N=1024; NS=128; SEED=205076
NAMES=["epsK_x1e3","BRBs_x1e9","BRBd_x1e10","BRK_nunu_x1e6_with_tau","RK_high","RKstar_high"]
Y=np.array([2.228,3.25,1.14,23.,1.08,1.08])
ERR=np.array([.011,*d.SD[:2],math.hypot(5.,4.5),math.hypot(.10,.04),math.hypot(.13,.07)])
WOLF=d.WOLF; WERR=d.ERR
class FixedWC(WilsonCoefficients):
    """Only WET at 4.8 GeV; fresh dict per call, no accidental mutation."""
    zeros={}
    def __init__(self,coeff):
        super().__init__();self.coeff=coeff
    def get_wc(self,sector,scale,par,eft="WET",basis="flavio",nf_out=None):
        assert abs(scale-4.8)<1e-10 and eft=="WET" and basis=="flavio" and nf_out in (None,5),(sector,scale,eft,nf_out)
        key=(sector,eft,basis,nf_out)
        if key not in self.zeros:
            self.zeros[key]=super().get_wc(sector,scale,par,eft,basis,nf_out)
        return {key:self.coeff.get(key,0.) for key in self.zeros[key]}
def ratio_nu(p,co):
    cl=CL_SM(p,4.8);a=0.
    for i in ("e","mu","tau"):
        for j in ("e","mu","tau"):
            label="bsnu"+i+"nu"+j
            a+=abs((cl if i==j else 0)+co.get("CL_"+label,0)+co.get("CR_"+label,0))**2
    return a/(3*abs(cl)**2)
def sem(p,fw):
    a=(14.3,(p["m_B+"]-p["m_K+"])**2);c=(14.,(p["m_B0"]-p["m_K*0"])**2)
    return [float(flavio.Observable[o].prediction.get_par(p,fw,*args)) for o,args in (("<Rmue>(B+->Kll)",a),("<Rmue>(B0->K*ll)",c))]
def knu(p,fw):return float(flavio.Observable["BR(B+->Knunu)"].prediction.get_par(p,fw))*1e6
def score(mu,tc,idx,rho,rhoR=0.):
    ii=np.array(idx);R=np.eye(len(ii))
    if len(ii)>=3:R[1,2]=R[2,1]=rho
    if len(ii)==6:R[4,5]=R[5,4]=rhoR
    C=tc+R*np.outer(ERR[ii],ERR[ii]);L=np.linalg.cholesky(C);z=np.linalg.solve(L,mu-Y[ii]);ld=float(2*np.log(np.diag(L)).sum())
    return {"q":float(z@z),"logdet":ld,"score":float(z@z)+ld,"cov":C.tolist()}
def stats(x):
    assert np.isfinite(x).all()
    mu=x.mean(0);C=np.cov(x,rowvar=False)
    assert np.linalg.eigvalsh(C).min()>-1e-12
    R=np.corrcoef(x,rowvar=False);assert np.isfinite(R).all()
    return {"mean":mu.tolist(),"cov":C.tolist(),"corr":R.tolist(),"sd":np.sqrt(np.diag(C)).tolist(),"corr_eigenvalues":np.linalg.eigvalsh(R).tolist()}
def main():
    t=time.perf_counter();inputs={**FILES,**{fn:h for fn,h in b.FILES.values()}}
    data={fn:d.load(fn,h) for fn,h in inputs.items()}
    f=data[next(iter(FILES))];prev=data["P20_5_7e_20261202T114756888833Z.json"]
    assert f["status"]==prev["status"]=="TECHNICAL_PASS"
    upstream={name:data[fn] for name,(fn,h) in b.FILES.items()};eft=upstream["eft"]
    assert all(b.base.version(n)==v for n,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(upstream["ckm"]["new_CKM"])
    points=[("SM",0,None)]+[(f"{name}:{m}",int(m),np.array(r["best"]["g_bd"]+r["best"]["g_bs"])) for m,block in f["results"].items() for name,r in block.items()]
    assert len(points)==10
    cos=[];wcs=[];fixed=[];cent=[];checks=[]
    names=list(amp.matrixelements(p,"K0"));sm0=knu(p,WilsonCoefficients())
    for key,m,x in points:
        fw=d.match(x,m,p);kw=fw.get_wc(k.SECTOR,k.SCALE,p,eft=k.EFT)
        co=np.array([-complex(kw.get(n+"_"+k.SECTOR,0)).imag for n in names])
        cw=[fw.get_wc(s,d.SCALE,p) for s in d.SECTORS]
        allwc={name:z for name,z in fw.get_wc("all",4.8,p).items() if z!=0}
        fix=FixedWC(allwc);direct=np.array([k.eps(p,fw)*1e3,*d.direct(p,fw)[:2],knu(p,fw)+.61,*sem(p,fw)])
        fac=p["kappa_epsilon"]/p["DeltaM_K0"]/math.sqrt(2)
        approx=np.array([k.eps(p,WilsonCoefficients())*1e3+fac*np.dot(co,list(amp.matrixelements(p,"K0").values()))*1e3,*d.cached(p,cw,d.smwc(p))[:2],sm0*ratio_nu(p,allwc)+.61,*sem(p,fix)])
        assert np.allclose(direct,approx,rtol=3e-7,atol=1e-9),(key,direct,approx)
        old=prev["models"][key]["central"]
        assert np.allclose(direct[3:],[old["Kplus_nunu"]*1e6+.61,old["RK_high"],old["RKstar_high"]],rtol=1e-7)
        cos.append(co);wcs.append(cw);fixed.append(fix);cent.append(direct.tolist())
        print("CENTRAL",key,direct.tolist(),flush=True)
    np.random.seed(SEED);rng=np.random.default_rng(SEED)
    native=flavio.default_parameters.get_random_all(size=N)
    wolf=WOLF+rng.standard_normal((N,4))*WERR
    tau=.61+.06*rng.standard_normal(NS)
    core=np.empty((N,10,3));extra=np.empty((NS,10,3));ppchecks=[]
    for i in range(N):
        pp={n:float(v[i]) for n,v in native.items()};pp.update(zip(d.KEYS,map(float,ckm.wolfenstein_to_tree(*wolf[i]))))
        sm=k.eps(pp,WilsonCoefficients());fac=pp["kappa_epsilon"]/pp["DeltaM_K0"]/math.sqrt(2)
        me=fac*np.array(list(amp.matrixelements(pp,"K0").values()));smw=d.smwc(pp)
        if i<NS:smnu=knu(pp,WilsonCoefficients())
        for j in range(10):
            core[i,j]=[(sm+me@cos[j])*1e3,*d.cached(pp,wcs[j],smw)[:2]]
            if i<NS:extra[i,j]=[smnu*ratio_nu(pp,fixed[j].coeff)+tau[i],*sem(pp,fixed[j])]
        if i in (0,NS-1):ppchecks.append((i,pp))
        if i in (15,31,63,NS-1,N-1):print("MC",i+1,"core",min(i+1,NS),"expanded",flush=True)
    full=np.concatenate([core[:NS],extra],axis=2)
    for i,pp in ppchecks:
        for j,(key,m,x) in enumerate(points):
            fw=d.match(x,m,pp)
            ex=np.array([k.eps(pp,fw)*1e3,*d.direct(pp,fw)[:2],knu(pp,fw)+tau[i],*sem(pp,fw)])
            er=np.abs(ex-full[i,j]);assert np.all(er<ERR*.03),(key,i,er)
            checks.append({"point":key,"draw":i,"exact":ex.tolist(),"approx":full[i,j].tolist(),"abs_error":er.tolist()})
    rows={}
    for j,(key,m,x) in enumerate(points):
        s=stats(core[:,j]);u=stats(full[:,j]);a=stats(full[:NS//2,j]);v=stats(full[NS//2:,j])
        scores={}
        for rho in (-.5,0.,.5):
            scores["core:"+str(rho)]=score(np.array(s["mean"]),np.array(s["cov"]),range(3),rho)
            for rhoR in (-.5,0.,.5):
                scores["expanded:"+str(rho)+":"+str(rhoR)]=score(np.array(u["mean"]),np.array(u["cov"]),range(6),rho,rhoR)
        rows[key]={"central":cent[j],"core":s,"expanded":u,"split_half_max_corr_diff":float(np.max(np.abs(np.array(a["corr"])-np.array(v["corr"])))),"scores":scores}
    for key,row in rows.items():
        for label,s in row["scores"].items():s["delta_vs_SM"]=s["score"]-rows["SM"]["scores"][label]["score"]
        print("POINT",key,"core",row["scores"]["core:0.0"]["delta_vs_SM"],"expanded",row["scores"]["expanded:0.0:0.0"]["delta_vs_SM"],"split",row["split_half_max_corr_diff"],flush=True)
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":b.base.sha(Path(__file__)),
    "scope":["core 3 observables epsilonK, Bs/Bd rare BR; expanded 6 including K+nunu and high-q2 RK/RKstar","shared native nuisance draws and independent tree Wolf marginals; same draws for all models; no fit","fixed WET coefficients at central matching; exact direct checks at two shared draws and all central points","K+nunu exact pseudoscalar CL+CR flavor sum relative to SM, external independent tau term","expanded experimental errors symmetrized; unknown experimental correlations scanned, remaining correlations assumed zero; not official joint likelihood","Charm excluded for phase/LD provenance; derived ratios and lifetime excluded to avoid overlap; no B mixing input in score","semileptonic covariance limited MC precision and unresolved experimental bin/likelihood conventions; not final significance","SM/P13 distinct from H0/H+; identical EFT predictions by construction"],
    "names":NAMES,"experiment":Y.tolist(),"experiment_sigma":ERR.tolist(),"seed":SEED,"N_core":N,"N_expanded":NS,"models":rows,"checks":checks,"shared_draws_core":core.tolist(),"shared_draws_expanded":full.tolist(),"point_order":[q[0] for q in points],"runtime_s":time.perf_counter()-t}
    for fn,h in inputs.items():assert b.base.sha(ROOT/fn)==h
    out=ROOT/("P20_5_7f_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    b.base.save(out,r);print("P20.5.7f PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
