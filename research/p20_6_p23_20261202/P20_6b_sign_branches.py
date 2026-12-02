"""P20.6b: four local sign branches at 200 TeV; exact matching at every evaluation."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs
import P20_6a_200TeV_v2 as a
b,c,ROOT=a.b,a.c,a.ROOT
PARENT="P20_6a_20261202T122443053917Z.json"
HASH="47f1ca8766604ddd3338801d44a0ec4b3f6288ced701e84c873985173d5aa587"
def main():
    start=time.perf_counter();parent=a.load(PARENT,HASH)
    assert parent["status"]=="TECHNICAL_PASS"
    assert b.base.sha(Path(a.__file__))==parent["script_sha256"]
    data={n:a.load(n,h) for n,h in parent["inputs"].items()}
    audit=data[a.AUDIT]
    assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    assert b.base.sha(ROOT/"P20_5_7h_final_audit.py")==audit["script_sha256"]
    eft,ck,had,like=[data[b.FILES[k][0]] for k in ("eft","ckm","had","like")]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    cp=obs.conjugate_par(p);dec=np.array([-obs.amplitude_BJpsiK(p)/obs.amplitude_BJpsiK(cp),obs.amplitude_Bspsiphi(p)/obs.amplitude_Bspsiphi(cp)])
    y=np.array(like["experiment"]);results={}
    out=ROOT/("P20_6b_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","inputs":{**parent["inputs"],PARENT:HASH,Path(a.__file__).name:parent["script_sha256"]},"script_sha256":b.base.sha(Path(__file__)),
    "scope":["four discrete sign flips relative to each P20.6a refit, not a full phase scan or exhaustive solutions","fixed other currents, positive Bd cosine branch, both flavor radii <=1; fixed SM covariance, four real parameters for four training observables","exact SMEFT/WET one-loop matching at all residual evaluations; shared numerical Jacobian in sign-normalized coordinates, damped local Newton iteration, exact convergence gates","central held-out predictions only, no experimental joint likelihood, no independent fit evidence","H0/H+ structurally identical; not SL microscopic matching"],"target":y.tolist(),"results":results}
    b.base.save(out,r)
    for name,row in parent["results"].items():
        old=row["refit200"];x0=np.array(old["couplings"]["g_bd"]+old["couplings"]["g_bs"]);pp=dict(p)
        factors=np.ones(2) if name=="native" else (np.array(had["scenarios"][name]["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
        for i,m in enumerate(b.NAMES):pp["bag_"+m+"_1"]*=factors[i]
        W=np.linalg.inv(np.linalg.cholesky(np.array(like["models"]["SM"]["scenarios"][name]["scores"]["0"]["cov"])))
        calls=[0]
        def eval_mix(x):
            calls[0]+=1;fw=a.fw(x,200,pp);ag=np.array([obs.get_M12_G12(fw,pp,m) for m in b.NAMES]);v=b.predict(ag,dec)
            d=v-y;d[3]=np.angle(np.exp(1j*d[3]));z=c.xi(ag,dec)[0]
            return W@d,float(z.real/abs(z)),v,fw
        def feasible(x,cos):
            return cos>0 and max(np.linalg.norm(x[:2]),np.linalg.norm(x[2:]))<=1
        def held(fw):
            h={o:float(flavio.Observable[o].prediction.get_par(pp,fw)) for o in a.OBS}
            for k,n,lo,ma,mb in (("RK_high","<Rmue>(B+->Kll)",14.3,"m_B+","m_K+"),("RKstar_high","<Rmue>(B0->K*ll)",14.,"m_B0","m_K*0")):
                h[k]=float(flavio.Observable[n].prediction.get_par(pp,fw,lo,(pp[ma]-pp[mb])**2))
            assert all(math.isfinite(v) for v in h.values())
            return h
        def pack(x,e,withheld=True):
            z,cos,v,fw=e
            d={"couplings":b.packed(x),"chi2":float(z@z),"cos_d":cos,"mixing":v.tolist(),"metrics":a.metrics(x,200)}
            if withheld:
                d["held_out"]=held(fw)
                wc=fw.get_wc("all",4.8,pp)
                d["WET_NP"]={k:b.base.pair(v) for k,v in wc.items() if k.startswith(("C9_","C10_","CL_","CR_")) and ("bs" in k or "bd" in k) and v!=0}
            return d
        base=eval_mix(x0);assert np.allclose(base[2],old["mixing"],rtol=1e-8,atol=1e-10)
        h=1e-5;J=np.column_stack([(eval_mix(x0+h*e)[0]-base[0])/h for e in np.eye(4)])
        cond=float(np.linalg.cond(J));assert cond<1e6
        sm=held(WilsonCoefficients());rows={}
        for sd,ss in ((1,1),(-1,1),(1,-1),(-1,-1)):
            label=("+" if sd==1 else "-")+("+" if ss==1 else "-")
            sign=np.array([sd,sd,ss,ss]);x=sign*x0;initial=base if label=="++" else eval_mix(x)
            cc=b.coeffs(x,200);cc0=b.coeffs(x0,200);counts={"unchanged":0,"sign_reversed":0,"zero":0}
            for k,(u,v) in b.base.MAP.items():
                def s(t):return sd if t in ("Q13","Q31") else ss if t in ("Q23","Q32") else 1
                assert abs(cc[k]-s(u)*s(v)*cc0[k])<1e-24
                counts["zero" if cc0[k]==0 else "unchanged" if s(u)*s(v)==1 else "sign_reversed"]+=1
            initial_data=pack(x,initial)
            e=initial;trace=[float(e[0]@e[0])]
            for it in range(8):
                if trace[-1]<1e-12:break
                step=np.linalg.solve(J,e[0])
                accepted=False
                for damping in (1.,.5,.25,.125):
                    xx=x-damping*sign*step
                    if max(np.linalg.norm(xx[:2]),np.linalg.norm(xx[2:]))>1:continue
                    ee=eval_mix(xx);q=float(ee[0]@ee[0])
                    if feasible(xx,ee[1]) and q<trace[-1]:
                        x,e=xx,ee;trace.append(q);accepted=True;break
                if not accepted:break
            ok=feasible(x,e[1]) and trace[-1]<1e-8
            final=pack(x,e)
            rows[label]={"initial":initial_data,"refit":final,"sign_identity_counts":counts,"trace":trace,"success":bool(ok),"max_abs_coupling_change":float(np.max(np.abs(x-sign*x0)))}
            print("BRANCH",name,label,"q_initial",trace[0],"q_final",trace[-1],"ok",ok,"iterations",len(trace)-1,"held",final["held_out"],flush=True)
            results[name]={"SM":sm,"branches":rows,"jacobian_condition":cond,"matching_calls":calls[0]};b.base.save(out,r)
        assert all(v["success"] for v in rows.values()),name
        for label,v in rows.items():
            v["refit"]["shift_vs_SM"]={k:z-sm[k] for k,z in v["refit"]["held_out"].items()}
        print("SCENARIO DONE",name,"calls",calls[0],"cond",cond,flush=True)
    assert all(b.base.sha(ROOT/n)==h for n,h in r["inputs"].items())
    assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-start;b.base.save(out,r)
    print("P20.6b PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
