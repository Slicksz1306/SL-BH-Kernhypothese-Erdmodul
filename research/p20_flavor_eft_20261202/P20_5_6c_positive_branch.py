"""P20.5.6c: conditional positive-cos(Bd) branch and held-out predictions."""
import json, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs
import P20_5_6b_phase_profile as b

ROOT=b.ROOT
BFILE=ROOT/"P20_5_6b_20261202T102822167188Z.json"
V2=ROOT/"P20_5_6a_v2_20261202T102333274601Z.json"
V2HASH="37d134ba297d6bd9f998bdad32e7bacf441f609666b6b894c7ef0db43cbcd6c9"
def xi(ag,dec):
    a,g=ag[:,0],ag[:,1];h=a-.5j*g
    q=-np.sqrt((a.conjugate()-.5j*g.conjugate())/h)
    dm=-2*(q*h).real;q=np.where(dm<0,-q,q)
    return dec*q
def to_polar(x):
    return np.array([np.linalg.norm(x[:2]),np.angle(complex(*x[:2])),np.linalg.norm(x[2:]),np.angle(complex(*x[2:]))])
def main():
    report_b=json.loads(BFILE.read_text());assert report_b["status"]=="TECHNICAL_PASS"
    bh=b.base.sha(BFILE)
    assert b.base.sha(V2)==V2HASH
    assert b.base.sha(Path(b.__file__))==report_b["script_sha256"]
    data={}
    for k,(f,h) in b.FILES.items():
        path=ROOT/f;assert b.base.sha(path)==h
        data[k]=json.loads(path.read_text())
    had,like,ck=(data[k] for k in ("had","like","ckm"))
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    cp=obs.conjugate_par(p)
    dec=np.array([-obs.amplitude_BJpsiK(p)/obs.amplitude_BJpsiK(cp),obs.amplitude_Bspsiphi(p)/obs.amplitude_Bspsiphi(cp)])
    y=np.array(like["experiment"]);lo=np.array([0.,-np.pi,0.,-np.pi]);hi=np.array([1.,np.pi,1.,np.pi])
    out=ROOT/("P20_5_6c_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","input":BFILE.name,"input_sha256":bh,"script_sha256":b.base.sha(Path(__file__)),
       "scope":"conditional positive Re(xi_d) branch (no independent cosine likelihood); penalty-assisted multistart with feasibility verification; fixed SM covariance; held-out observables are predictions, not included in objective or tested statistically",
       "results":{}}
    b.base.save(out,r)
    for mass,block in report_b["masses"].items():
        massi=int(mass);bc=np.array(block["response_coefficients"]);coef=bc[...,0]+1j*bc[...,1]
        r["results"][mass]={}
        for name,sc in block["scenarios"].items():
            f=np.ones(2) if name=="native" else (np.array(had["scenarios"][name]["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
            cov=np.array(like["models"]["SM"]["scenarios"][name]["scores"]["0"]["cov"]);W=np.linalg.inv(np.linalg.cholesky(cov))
            def amplitude(x):
                a=np.einsum("i,ijk->jk",b.features(x),coef);a[:,0]*=f;return a
            def rr(v):
                d=v-y;d[3]=np.angle(np.exp(1j*d[3]));return W@d
            def cosd(a):
                z=xi(a,dec)[0];return float(z.real/abs(z))
            def fun(z):
                a=amplitude(b.polar(z));return np.append(rr(b.predict(a,dec)),1000*max(0.,-cosd(a)))
            raw_best=np.array(sc["best"]["g_bd"]+sc["best"]["g_bs"])
            seeds=[to_polar(raw_best),to_polar(b.FIX)]
            seeds += [np.array([.025*massi/30,a,.13*massi/30,z]) for a in (-2.4,-.8,.8,2.4) for z in (-2.4,-.8,.8,2.4)]
            for prof in sc["profiles"].values():
                seeds.extend(to_polar(np.array(pt["couplings"])) for pt in prof["points"] if pt["chi2"]-sc["chi2_best_surrogate"]<=3.841459 and cosd(amplitude(np.array(pt["couplings"])))>0)
            fits=[least_squares(fun,np.clip(z,lo,hi),bounds=(lo,hi),max_nfev=140,ftol=1e-9,xtol=1e-9,gtol=1e-9) for z in seeds]
            good=[fit for fit in fits if fit.success and cosd(amplitude(b.polar(fit.x)))>0]
            assert good
            best=min(good,key=lambda fit:fit.fun@fit.fun);xb=b.polar(best.x);qbest=float(best.fun@best.fun)
            assert qbest<1e-5,(mass,name,qbest)
            pp=dict(p)
            for i,m in enumerate(b.NAMES):pp["bag_"+m+"_1"]*=f[i]
            w=Wilson(b.coeffs(xb,massi),scale=massi*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
            fw=WilsonCoefficients.from_wilson(w,pp)
            a=np.array([obs.get_M12_G12(fw,pp,m) for m in b.NAMES]);exact=b.predict(a,dec)
            delta=rr(exact)-rr(b.predict(amplitude(xb),dec))
            assert np.linalg.norm(delta)<.05 and cosd(a)>0
            held={o:float(flavio.Observable[o].prediction.get_par(pp,fw)) for o in ("eps_K","x_D","x12Im_D","BR(Bs->mumu)","BR(B0->mumu)")}
            assert all(math.isfinite(v) for v in held.values())
            profiles={}
            if name=="native":
                for target in (0,2):
                    free=[i for i in range(4) if i!=target];pts=[];prev=best.x.copy()
                    grid=sorted(set(np.linspace(0,1,41).tolist()+[float(best.x[target]),float(np.linalg.norm(b.FIX[:2] if target==0 else b.FIX[2:]))]))
                    for rad in grid:
                        def expand(u):
                            z=np.empty(4);z[target]=rad;z[free]=u;return z
                        seeds=[best.x,prev]
                        for ph in (-2.4,-.8,.8,2.4):
                            z=best.x.copy();z[target+1]=ph;seeds.append(z)
                        candidates=[least_squares(lambda u:fun(expand(u)),np.clip(z[free],lo[free],hi[free]),bounds=(lo[free],hi[free]),max_nfev=100,ftol=1e-8,xtol=1e-8,gtol=1e-8) for z in seeds]
                        eligible=[v for v in candidates if v.success and cosd(amplitude(b.polar(expand(v.x))))>=-1e-8]
                        v=min(eligible or candidates,key=lambda v:v.fun@v.fun);prev=expand(v.x)
                        xx=b.polar(prev);q=float(v.fun@v.fun);feasible=cosd(amplitude(xx))>0
                        pts.append({"radius":float(rad),"chi2_penalized":q,"feasible":bool(feasible),"success":bool(v.success),"couplings":xx.tolist()})
                    accepted=[i for i,v in enumerate(pts) if v["feasible"] and v["success"] and v["chi2_penalized"]-qbest<=3.841459]
                    assert accepted
                    edges=[]
                    for i in sorted({min(accepted),max(accepted),max(0,min(accepted)-1),min(len(pts)-1,max(accepted)+1)}):
                        v=pts[i];xx=np.array(v["couplings"]);aa=b.direct(xx,massi,pp)
                        yy=b.predict(aa,dec);err=float(np.linalg.norm(rr(yy)-rr(b.predict(amplitude(xx),dec))))
                        assert err<.05
                        edges.append({"radius":v["radius"],"chi2_exact":float(rr(yy)@rr(yy)),"cos_d_exact":cosd(aa),"whitened_error":err})
                    profiles["abs_g_bd" if target==0 else "abs_g_bs"]={"points":pts,"accepted_grid":[pts[i]["radius"] for i in accepted],"exact_edges":edges}
            result={"best":b.packed(xb),"chi2_exact":float(rr(exact)@rr(exact)),"cos_d":cosd(a),"phase_Bd_eff_deg":float(-np.angle(xi(a,dec)[0],deg=True)),
                    "pred_exact":exact.tolist(),"held_out":held,"profiles":profiles}
            r["results"][mass][name]=result;b.base.save(out,r)
            print("CONDITIONAL",mass,name,result["best"],"chi2",result["chi2_exact"],"cos_d",result["cos_d"],"profiles",[(k,min(v["accepted_grid"]),max(v["accepted_grid"])) for k,v in profiles.items()],"held",held,flush=True)
    assert b.base.sha(BFILE)==bh and b.base.sha(V2)==V2HASH
    r["status"]="TECHNICAL_PASS";b.base.save(out,r)
    print("P20.5.6c PASS",out,b.base.sha(out),flush=True)
if __name__=="__main__":main()
