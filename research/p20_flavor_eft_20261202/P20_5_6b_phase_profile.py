"""P20.5.6b branch-resolved: fixed-covariance complex-coupling profile diagnostic, validated amplitude response."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from scipy.optimize import least_squares
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs
import P20_5_2_full_v1 as base

ROOT=Path(__file__).resolve().parent
FILES={"eft":("P20_5_2_full_20261202T100232305236Z.json","e5c6c518f578a1907257e9920dfc82254112acff5928c628005c3e5ff2af2c82"),
       "ckm":("P20_5_3b_20261202T100825174533Z.json","6f8bdbb2b10fb1eebcc1841350546818df321032a8c8cb2056e2639a45b3c5ab"),
       "had":("P20_5_4_20261202T101206960499Z.json","a2fbbdeca7072328de1d9db894552714951ce843c525278ca70fa48c916e1507"),
       "like":("P20_5_5_20261202T101524673297Z.json","0422a1ff94d66cb86b50638bd6ab8fa92450741d237644dd08756e151e868f3e")}
HBAR=6.582119569e-13
FIX=np.array([-.02,.03,.1,.2])
NAMES=("B0","Bs")
RNG=np.random.default_rng(20506)
def features(x):
    return np.array([1.,*x,*(x[i]*x[j] for i in range(4) for j in range(i,4))])
def coeffs(x,mass):
    gd,gs=complex(*x[:2]),complex(*x[2:])
    g=dict(base.G,Q13=gd,Q31=gd.conjugate(),Q23=gs,Q32=gs.conjugate())
    return {k:-g[a]*g[b]/((mass*1000)**2*(2 if a==b else 1)) for k,(a,b) in base.MAP.items()}
def direct(x,mass,p):
    w=Wilson(coeffs(x,mass),scale=mass*1000,eft="SMEFT",basis="Warsaw")
    w.wc.validate();w.set_option("smeft_matching_order",1)
    fw=WilsonCoefficients.from_wilson(w,p)
    return np.array([obs.get_M12_G12(fw,p,m) for m in NAMES],complex)
def predict(ag,decay):
    a,g=ag[:,0],ag[:,1]
    h=a-.5j*g
    if np.any(abs(h)<1e-40):raise ValueError("degenerate amplitude")
    q=-np.sqrt((a.conjugate()-.5j*g.conjugate())/h)
    dm=-2*(q*h).real
    q=np.where(dm<0,-q,q)
    xi=decay*q
    s=-2*xi.imag/(1+abs(xi)**2)
    return np.array([abs(dm[0])/HBAR,abs(dm[1])/HBAR,s[0],np.angle(-xi[1].conjugate())])
def disk_point(rng):
    rad=np.sqrt(rng.uniform(size=2)); ang=rng.uniform(-np.pi,np.pi,size=2)
    return polar(np.array([rad[0],ang[0],rad[1],ang[1]]))
def polar(z):
    d,a,s,b=z
    return np.array([d*np.cos(a),d*np.sin(a),s*np.cos(b),s*np.sin(b)])
def packed(x):
    return {"g_bd":[float(x[0]),float(x[1])],"g_bs":[float(x[2]),float(x[3])],
            "abs_g_bd":float(np.linalg.norm(x[:2])),"abs_g_bs":float(np.linalg.norm(x[2:]))}
def main():
    data={}
    for k,(f,h) in FILES.items():
        path=ROOT/f;assert base.sha(path)==h
        data[k]=json.loads(path.read_text());assert data[k]["status"]=="TECHNICAL_PASS"
    eft,ck,had,like=(data[k] for k in ("eft","ckm","had","like"))
    assert all(base.version(k)==v for k,v in eft["versions"].items())
    assert base.sha(Path(base.__file__))==eft["script_sha256"]
    assert base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    cp=obs.conjugate_par(p)
    decay=np.array([-obs.amplitude_BJpsiK(p)/obs.amplitude_BJpsiK(cp),obs.amplitude_Bspsiphi(p)/obs.amplitude_Bspsiphi(cp)])
    sm=WilsonCoefficients()
    smag=np.array([obs.get_M12_G12(sm,p,m) for m in NAMES])
    smpred=predict(smag,decay)
    assert np.allclose(smpred,like["models"]["SM"]["central"],rtol=1e-5,atol=2e-6)
    out=ROOT/("P20_5_6b_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    report={"status":"RUNNING","inputs":FILES,"script_sha256":base.sha(Path(__file__)),
       "scope":"conditional fixed SM covariance Gaussian objective; full P13 current product with complex g_bd,g_bs varied, other couplings fixed; native hadronic and CKM central, external Fhat scale sensitivity; full periodic Bs phase from complex xi, Bd sine ambiguity retained; no full CKM covariance, no official confidence limits; not SL matching",
       "domain":"abs(g_bd),abs(g_bs)<=1; full independent disks","seed":20506,
       "profile_threshold_diagnostic":3.841459,"profile_grid_step":.025,"masses":{},"response_validation":"paired-sign central stencil; absolute amplitude residual relative to SM <=0.002 across held-out disk points; exact whitened residual <=0.05 at fitted and sampled accepted-edge points","failed_v1":"quadratic one-sided stencil failed stricter relative-SM gate at 30 TeV: 4.97928958e-5"}
    base.save(out,report)
    for mass in (30,50,100):
        t=time.perf_counter()
        step=.25; eye=np.eye(4)*step
        center=direct(np.zeros(4),mass,p)
        plus=[direct(e,mass,p) for e in eye]; minus=[direct(-e,mass,p) for e in eye]
        terms=[center,*[(a-b)/(2*step) for a,b in zip(plus,minus)]]
        for i in range(4):
            for j in range(i,4):
                if i==j:terms.append((plus[i]+minus[i]-2*center)/(2*step**2))
                else:
                    e,f=eye[i],eye[j]
                    terms.append((direct(e+f,mass,p)+direct(-e-f,mass,p)-plus[i]-minus[i]-plus[j]-minus[j]+2*center)/(2*step**2))
        B=np.stack(terms); assert B.shape==(15,2,2)
        print("SYMMETRIC RESPONSE BUILT",mass,flush=True)
        def approx(x):return np.einsum("i,ijk->jk",features(x),B)
        err=[]
        for x in [FIX,*[disk_point(RNG) for _ in range(5)]]:
            act=direct(x,mass,p); est=approx(x)
            residual=np.abs(act-est)/np.abs(smag)
            err.append(float(np.max(residual)))
            assert np.max(residual)<.002,(mass,x,residual)
        yfix=predict(approx(FIX),decay)
        assert np.allclose(yfix,like["models"][str(mass)]["central"],rtol=1e-5,atol=2e-6),(yfix,like["models"][str(mass)]["central"])
        print("AMPLITUDE RESPONSE PASS",mass,"max_relative_SM_error",max(err),flush=True)
        scenarios={}
        for name,sc in had["scenarios"].items():
            # Fixed central response factors: external Fhat replaces VLL only;
            # exact direct check below includes all operators at shifted bag_1.
            factor=np.ones(2) if name=="native" else (np.array(sc["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
            cov=np.array(like["models"]["SM"]["scenarios"][name]["scores"]["0"]["cov"])
            L=np.linalg.cholesky(cov); W=np.linalg.inv(L)
            y=np.array(like["experiment"])
            def pred(x):
                ag=approx(x).copy();ag[:,0]*=factor
                return predict(ag,decay)
            def residual_prediction(v):
                d=v-y;d[3]=np.angle(np.exp(1j*d[3]));return W@d
            def resid(z):return residual_prediction(pred(polar(z)))
            lo=np.array([0.,-np.pi,0.,-np.pi]);hi=np.array([1.,np.pi,1.,np.pi])
            starts=[np.array([np.linalg.norm(FIX[:2]),np.angle(complex(*FIX[:2])),np.linalg.norm(FIX[2:]),np.angle(complex(*FIX[2:]))])]
            starts += [np.array([r,a,s,b]) for r,s in ((.05,.15),(.3,.3)) for a in (-2.4,-.8,.8,2.4) for b in (-2.4,-.8,.8,2.4)]
            sols=[least_squares(resid,z,bounds=(lo,hi),max_nfev=140,ftol=1e-9,xtol=1e-9,gtol=1e-9) for z in starts]
            best=min(sols,key=lambda r:np.dot(r.fun,r.fun));zbest=best.x; xb=polar(zbest); qbest=float(best.fun@best.fun)
            assert best.success
            pext=dict(p)
            for i,m in enumerate(NAMES):pext["bag_"+m+"_1"]*=factor[i]
            exact=predict(direct(xb,mass,pext),decay); est=pred(xb)
            # Other operator and absorptive contributions not scaled exactly in surrogate.
            delta=exact-est;delta[3]=np.angle(np.exp(1j*delta[3]))
            assert np.max(np.abs(W@delta))<.05,(name,mass,delta)
            qexact=float(np.sum(residual_prediction(exact)**2))
            fixq=float(np.sum(residual_prediction(pred(FIX))**2))
            smq=float(np.sum(residual_prediction(predict(np.column_stack((smag[:,0]*factor,smag[:,1])),decay))**2))
            profiles={}
            # Full 1D profiling for both magnitudes in native; Bs in external scenarios.
            for target in ([0,2] if name=="native" else [2]):
                free=[i for i in range(4) if i!=target]
                prev=zbest.copy();pts=[]
                grid=sorted(set(np.linspace(0,1,41).tolist()+[float(zbest[target]),float(np.linalg.norm(FIX[:2] if target==0 else FIX[2:]))]))
                for radius in grid:
                    def expand(u):
                        z=np.empty(4);z[target]=radius;z[free]=u;return z
                    def f(u):return resid(expand(u))
                    seeds=[zbest.copy(),prev.copy()]
                    for phase in (-2.4,-.8,.8,2.4):
                        z=zbest.copy();z[target+1]=phase;seeds.append(z)
                    fit=[least_squares(f,np.clip(z[free],lo[free],hi[free]),bounds=(lo[free],hi[free]),max_nfev=100,ftol=1e-8,xtol=1e-8,gtol=1e-8) for z in seeds]
                    r=min(fit,key=lambda a:a.fun@a.fun);prev=expand(r.x);q=float(r.fun@r.fun)
                    pts.append({"radius":float(radius),"chi2":q,"success":bool(r.success),"couplings":polar(prev).tolist()})
                assert min(v["chi2"] for v in pts)>=qbest-1e-5
                inside=[v["radius"] for v in pts if v["chi2"]-qbest<=3.841459]
                edges=[]
                accepted=[i for i,v in enumerate(pts) if v["chi2"]-qbest<=3.841459]
                for i in sorted({min(accepted),max(accepted),max(0,min(accepted)-1),min(len(pts)-1,max(accepted)+1)}):
                    v=pts[i]; x=np.array(v["couplings"]); direct_y=predict(direct(x,mass,pext),decay); est_y=pred(x)
                    dy=direct_y-est_y;dy[3]=np.angle(np.exp(1j*dy[3]))
                    werr=float(np.linalg.norm(W@dy)); assert werr<.05,(mass,name,target,i,werr)
                    edges.append({"radius":v["radius"],"chi2_exact":float(np.sum(residual_prediction(direct_y)**2)),"chi2_surrogate":v["chi2"],"whitened_error":werr})
                profiles["abs_g_bd" if target==0 else "abs_g_bs"]={"points":pts,"grid_accepted_min":min(inside),"grid_accepted_max":max(inside),"exact_edge_checks":edges}
            scenarios[name]={"best":packed(xb),"chi2_best_surrogate":qbest,"chi2_best_exact":qexact,"chi2_original":fixq,"chi2_SM":smq,"pred_exact":exact.tolist(),"pred_surrogate":est.tolist(),"whitened_validation_norm":float(np.linalg.norm(W@delta)),"profiles":profiles}
            print("FIT",mass,name,"best",packed(xb),"chi2",qexact,"original",fixq,"SM",smq,"profile",[(k,v["grid_accepted_min"],v["grid_accepted_max"]) for k,v in profiles.items()],flush=True)
            report["masses"][str(mass)]={"response_max_relative_SM_error":max(err),"response_coefficients":np.stack((B.real,B.imag),axis=-1).tolist(),"scenarios":scenarios}
            base.save(out,report)
        print("MASS DONE",mass,"sec",time.perf_counter()-t,flush=True)
    for k,(f,h) in FILES.items():assert base.sha(ROOT/f)==h
    report["status"]="TECHNICAL_PASS";base.save(out,report)
    print("P20.5.6b PASS",out,base.sha(out),flush=True)
if __name__=="__main__":
    main()