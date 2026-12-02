"""P20.5.4: correlated hadronic-only B mixing uncertainty at fixed CKM."""
import json, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import flavio
from flavio.physics.mesonmixing import amplitude as amp
from flavio.physics.mesonmixing.observables import get_M12_G12
from flavio.physics.eft import WilsonCoefficients
from wilson import Wilson
import P20_5_2_full_v1 as base

ROOT=Path(__file__).resolve().parent
P=ROOT/"P20_5_3b_20261202T100825174533Z.json"
Q=ROOT/"P20_5_2_full_20261202T100232305236Z.json"
PH="6f8bdbb2b10fb1eebcc1841350546818df321032a8c8cb2056e2639a45b3c5ab"
QH="e5c6c518f578a1907257e9920dfc82254112acff5928c628005c3e5ff2af2c82"
N=65536
SEED=20504
HBAR=6.582119569e-13
MES=("B0","Bs")
FN=["f_"+m for m in MES]
BN=["bag_"+m+"_"+str(i) for m in MES for i in range(1,6)]
EXP=np.array([.5068,17.766])
EXPERR=np.array([.0019,.006])
def constraint(names):
    for d,keys in flavio.default_parameters._constraints:
        if set(names)<=set(keys):
            idx=[keys.index(k) for k in names]
            return np.asarray(d.central_value)[idx],np.asarray(d.covariance)[np.ix_(idx,idx)]
    raise RuntimeError(names)
def draw(rng,mean,cov,n):
    assert np.allclose(cov,cov.T) and np.linalg.eigvalsh(cov).min()>0
    return rng.multivariate_normal(mean,cov,size=n,check_valid="raise")
def summary(x):
    assert np.isfinite(x).all()
    return dict(mean=float(np.mean(x)),std=float(np.std(x,ddof=1)),
      median=float(np.median(x)),q025=float(np.quantile(x,.025)),q16=float(np.quantile(x,.16)),
      q84=float(np.quantile(x,.84)),q975=float(np.quantile(x,.975)))
def masses(a,g):
    return 2*np.abs(np.sqrt((a-0.5j*g)*(a.conjugate()-0.5j*g.conjugate())).real)/HBAR
def main():
    assert base.sha(P)==PH and base.sha(Q)==QH
    old=json.loads(P.read_text()); initial=json.loads(Q.read_text())
    assert old["status"]==initial["status"]=="TECHNICAL_PASS"
    assert all(base.version(k)==v for k,v in initial["versions"].items())
    assert base.sha(Path(base.__file__))==initial["script_sha256"]
    assert base.sha(ROOT/"requirements-lock.txt")==initial["lock_sha256"]
    assert base.sha(Path(flavio.__file__).parent/"functions.py")==initial["patch_sha256"]
    par=flavio.default_parameters.get_central_all(); par.update(old["new_CKM"])
    fm,fc=constraint(FN); bm,bc=constraint(BN)
    assert np.allclose(fm,[par[k] for k in FN]) and np.allclose(bm,[par[k] for k in BN])
    rng=np.random.default_rng(SEED)
    f=draw(rng,fm,fc,N); b=draw(rng,bm,bc,N)
    assert np.min(f)>0 and np.min(b)>0
    rgi=np.array([amp.bag_msbar2rgi(amp.running.get_alpha(par,flavio.config["renormalization scale"][m+" mixing"])["alpha_s"],m) for m in MES])
    native_F=fm*np.sqrt(bm[[0,5]]*rgi)
    print("NATIVE Fhat",native_F,"RGI factors",rgi,flush=True)
    sm=WilsonCoefficients()
    models={"SM":sm}
    for row in initial["rows"]:
        if row["mode"]!="P13_FULL": continue
        mass=row["mass_TeV"]; w=Wilson({k:complex(*v) for k,v in row["input_wc_GeV-2"].items()},scale=mass*1000,eft="SMEFT",basis="Warsaw")
        w.wc.validate(); w.set_option("smeft_matching_order",1)
        models[str(mass)]=WilsonCoefficients.from_wilson(w,par)
    # M12 and G12 are affine in B_i at fixed f; verify response against full implementation.
    responses={}
    for label,w in models.items():
        responses[label]={}
        for j,m in enumerate(MES):
            keys=BN[5*j:5*j+5]; a0=np.asarray(get_M12_G12(w,par,m),complex)
            deriv=[]
            for k in keys:
                p=dict(par); p[k]+=1
                deriv.append(np.asarray(get_M12_G12(w,p,m),complex)-a0)
            d=np.asarray(deriv)
            for i in range(16):
                p=dict(par); p.update(zip(keys,b[i,5*j:5*j+5])); p[FN[j]]=f[i,j]
                pred=(a0+(b[i,5*j:5*j+5]-bm[5*j:5*j+5])@d)*(f[i,j]/fm[j])**2
                direct=np.asarray(get_M12_G12(w,p,m),complex)
                assert np.allclose(pred,direct,rtol=1e-10,atol=1e-27),(label,m,pred,direct)
            exact=old["SM_observables"]["DeltaM_d" if j==0 else "DeltaM_s"] if label=="SM" else next(row["observables"]["DeltaM_d" if j==0 else "DeltaM_s"] for row in old["rows"] if row["mode"]=="P13_FULL" and str(row["mass_TeV"])==label)
            assert math.isclose(float(masses(*a0)),exact/HBAR,rel_tol=1e-10)
            responses[label][m]=(a0,d)
        print("DIRECT CROSSCHECK PASS",label,flush=True)
    out=ROOT/("P20_5_4_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    report={"status":"RUNNING","baseline_sha256":PH,"input_wc_sha256":QH,"script_sha256":base.sha(Path(__file__)),
       "seed":SEED,"draws_per_scenario":N,"native_f_mean":fm.tolist(),"native_f_cov":fc.tolist(),
       "native_bag_mean":bm.tolist(),"native_bag_cov":bc.tolist(),"native_Fhat_GeV":native_F.tolist(),
       "rgi_factor":rgi.tolist(),"fixed_CKM":old["new_CKM"],"experimental_ps-1":EXP.tolist(),
       "source":"https://pdg.lbl.gov/2026/reviews/rpp2026-rev-lattice-qcd.pdf p21",
       "scope":"B mixing only, CKM fixed, hadronic uncertainty only; separate installed covariance blocks; external Fhat covariance inferred from ratio error via delta method; hybrid external Fhat independent of remaining native bag and f parameters; not a full lattice covariance or global fit",
       "scenarios":{}}
    def evaluate(name,ff,bb,meta):
        vals={}
        for label in models:
            aa=[]; gg=[]
            for j,m in enumerate(MES):
                a0,d=responses[label][m]
                ag=(a0+(bb[:,5*j:5*j+5]-bm[5*j:5*j+5])@d)*(ff[:,j,None]/fm[j])**2
                aa.append(ag[:,0]); gg.append(ag[:,1])
            vals[label]=(np.stack(aa,axis=1),np.stack(gg,axis=1))
        sm_a=vals["SM"][0]
        result={}
        for label,(a,g) in vals.items():
            dm=masses(a,g); z=a/sm_a
            result[label]={"dm_ps-1":{m:summary(dm[:,j]) for j,m in enumerate(MES)},
                "dm_cov":np.cov(dm,rowvar=False).tolist(),"dm_corr":float(np.corrcoef(dm,rowvar=False)[0,1]),
                "C":{m:summary(abs(z[:,j])) for j,m in enumerate(MES)},
                "phi_deg_flavio":{m:summary(np.angle(z[:,j],deg=True)/2) for j,m in enumerate(MES)},
                "NP_over_SM":{m:summary(abs(z[:,j]-1)) for j,m in enumerate(MES)}}
            print(name,label,"dm",[(round(float(np.mean(dm[:,j])),5),round(float(np.std(dm[:,j],ddof=1)),5)) for j in range(2)],"Bs_phi",summary(np.angle(z[:,1],deg=True)/2),flush=True)
        report["scenarios"][name]={"metadata":meta,"models":result}; base.save(out,report)
    evaluate("native",f,b,{"covariance":"installed flavio; separate f and bag blocks"})
    for name,mu,sig,xi,sxi in (("FLAG_2plus1",[.225,.274],[.009,.008],1.206,.017),("FLAG_2plus1plus1",[.211,.256],[.006,.006],1.216,.016)):
        mu=np.array(mu); sig=np.array(sig)
        rel=sig/mu; rho=(sum(rel**2)-(sxi/xi)**2)/(2*rel[0]*rel[1])
        assert -1<rho<1
        cov=np.outer(sig,sig)*np.array([[1,rho],[rho,1]])
        F=draw(rng,mu,cov,N)
        assert np.min(F)>0
        # The external pair replaces ONLY the RGI VLL matrix element.
        bb=b.copy(); bb[:,[0,5]]=F**2/(f**2*rgi)
        evaluate(name,f,bb,{"Fhat_GeV":mu.tolist(),"sigma_GeV":sig.tolist(),"xi_reported":xi,"xi_sigma":sxi,"rho_inferred":float(rho),"cov":cov.tolist(),"xi_ratio_of_means":float(mu[1]/mu[0])})
    assert base.sha(P)==PH and base.sha(Q)==QH
    report["status"]="TECHNICAL_PASS"
    report["direct_crosschecks"]=128
    base.save(out,report)
    print("P20.5.4 PASS",out,base.sha(out),flush=True)
if __name__=="__main__":
    main()
