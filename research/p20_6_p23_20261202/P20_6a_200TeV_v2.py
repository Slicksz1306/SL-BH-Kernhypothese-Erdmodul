"""P20.6a: 200 TeV fixed, scaled and conditional refitted benchmark."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from scipy.optimize import least_squares
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs
import P20_5_6b_phase_profile as b
import P20_5_6c_positive_branch as c
ROOT=b.ROOT
FROZEN="P20_5_6c_20261202T103237687502Z.json"
AUDIT="P20_5_7h_20261202T120628321365Z.json"
INPUTS={FROZEN:"cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5",AUDIT:"05e669524174ae85b35aae9889d3e6835811f02afbb44f8c5940e7a1f49eb766",**{f:h for f,h in b.FILES.values()}}
OBS=("eps_K","x_D","x12Im_D","BR(Bs->mumu)","BR(B0->mumu)","BR(B+->Knunu)")
def load(f,h):
    p=ROOT/f;assert b.base.sha(p)==h,f
    return json.loads(p.read_text(encoding="utf-8"))
def fw(x,m,p):
    w=Wilson(b.coeffs(x,m),scale=m*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
    return WilsonCoefficients.from_wilson(w,p)
def metrics(x,m):
    gd,gs=complex(*x[:2]),complex(*x[2:])
    G=np.array([[0,0,gd],[0,0,gs],[gd.conjugate(),gs.conjugate(),0]],complex)
    gq=float(np.linalg.norm(G,ord=2))
    gmax=max(gq,abs(b.base.G["uR"]),abs(b.base.G["dR"]),abs(b.base.G["L2"]),abs(b.base.G["muR"]))
    width=(3*(abs(b.base.G["uR"])**2+abs(b.base.G["dR"])**2+2*np.trace(G@G).real)+2*abs(b.base.G["L2"])**2+abs(b.base.G["muR"])**2)/(24*math.pi)
    return {"GQ_spectral_norm":gq,"max_current_coupling":gmax,"max_g2_over_4pi":gmax*gmax/(4*math.pi),"massless_fermion_tree_width_over_mass":float(width),"EoverM_13p6TeV":13.6/m,"EoverM_squared":(13.6/m)**2,"reduced_Compton_zm":197.3269804/m}
def main():
    start=time.perf_counter();data={f:load(f,h) for f,h in INPUTS.items()}
    f=data[FROZEN];a=data[AUDIT];assert a["status"]==f["status"]=="TECHNICAL_PASS"
    assert all(b.base.sha(ROOT/n)==h for n,h in a["inputs"].items())
    assert b.base.sha(ROOT/"P20_5_7h_final_audit.py")==a["script_sha256"]
    eft,ck,had,like=[data[b.FILES[k][0]] for k in ("eft","ckm","had","like")]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    cp=obs.conjugate_par(p);dec=np.array([-obs.amplitude_BJpsiK(p)/obs.amplitude_BJpsiK(cp),obs.amplitude_Bspsiphi(p)/obs.amplitude_Bspsiphi(cp)])
    y=np.array(like["experiment"]);results={}
    out=ROOT/("P20_6a_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","inputs":INPUTS,"script_sha256":b.base.sha(Path(__file__)),"scope":["200 TeV synthetic P13 benchmark, not a physical mass limit or Schwarzschild radius","reference 100 TeV frozen positive Bd cosine branch; fixed couplings, scale only g_bd/g_bs by 2, local conditional exact refit; other currents fixed","four B mixing observables for four real parameters; no independent confirmation; no global minimum claim; same fixed SM covariance as P20.5.6c","perturbativity proxy and massless fermionic tree-level width only; no UV completion or full unitarity test","held-out central predictions only; no new joint likelihood; H0/H+ share identical EFT by construction"],"target":y.tolist(),"results":results}
    b.base.save(out,r)
    for name,row in f["results"]["100"].items():
        x=np.array(row["best"]["g_bd"]+row["best"]["g_bs"]);pp=dict(p)
        factors=np.ones(2) if name=="native" else (np.array(had["scenarios"][name]["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
        for i,m in enumerate(b.NAMES):pp["bag_"+m+"_1"]*=factors[i]
        W=np.linalg.inv(np.linalg.cholesky(np.array(like["models"]["SM"]["scenarios"][name]["scores"]["0"]["cov"])))
        def rr(v):
            d=v-y;d[3]=np.angle(np.exp(1j*d[3]));return W@d
        def ag(w):return np.array([obs.get_M12_G12(w,pp,m) for m in b.NAMES],complex)
        def cosd(a):
            z=c.xi(a,dec)[0];return float(z.real/abs(z))
        def evaluate(z,m):
            w=fw(z,m,pp);a=ag(w);pred=b.predict(a,dec)
            held={o:float(flavio.Observable[o].prediction.get_par(pp,w)) for o in OBS}
            for o,bin in (("RK_high",(14.3,(pp["m_B+"]-pp["m_K+"])**2)),("RKstar_high",(14.,(pp["m_B0"]-pp["m_K*0"])**2))):
                nm="<Rmue>(B+->Kll)" if o=="RK_high" else "<Rmue>(B0->K*ll)"
                held[o]=float(flavio.Observable[nm].prediction.get_par(pp,w,*bin))
            assert all(math.isfinite(v) for v in held.values())
            q=float(rr(pred)@rr(pred));return {"couplings":b.packed(z),"mixing":pred.tolist(),"chi2_fixed_cov":q,"cos_d":cosd(a),"held_out":held,"metrics":metrics(z,m),"SMEFT":{k:b.base.pair(v) for k,v in b.coeffs(z,m).items()}}
        old=evaluate(x,100);assert np.allclose(old["mixing"],row["pred_exact"],rtol=1e-8,atol=1e-10)
        fixed=evaluate(x,200);scaled=evaluate(2*x,200)
        # Exact local root search, no surrogate. Preserve phase branch with feasibility gate.
        z0=c.to_polar(2*x);assert max(z0[0],z0[2])<1
        calls=[0]
        def fun(z):
            calls[0]+=1;a=ag(fw(b.polar(z),200,pp));return np.append(rr(b.predict(a,dec)),1000*max(0.,-cosd(a)))
        fit=least_squares(fun,z0,bounds=([0,-np.pi,0,-np.pi],[1,np.pi,1,np.pi]),diff_step=1e-4,max_nfev=25,ftol=1e-10,xtol=1e-10,gtol=1e-10)
        xb=b.polar(fit.x);refit=evaluate(xb,200)
        assert fit.success and refit["cos_d"]>0 and refit["chi2_fixed_cov"]<1e-6,(name,fit.message,refit["chi2_fixed_cov"])
        # Exact high-scale scaling invariants (before RGE).
        for k,(u,v) in b.base.MAP.items():
            va=complex(*old["SMEFT"][k]);vf=complex(*fixed["SMEFT"][k]);vs=complex(*scaled["SMEFT"][k]);n=sum(t.startswith("Q") for t in (u,v))
            assert abs(vf-va/4)<1e-24 and abs(vs-va*2**(n-2))<1e-24,(name,k)
        results[name]={"reference100":old,"fixed200":fixed,"scaled200":scaled,"refit200":refit,"fit_calls":calls[0],"fit_success":bool(fit.success),"fit_message":fit.message}
        b.base.save(out,r)
        print("SCENARIO",name,flush=True)
        for tag,v in results[name].items():
            if isinstance(v,dict):print("POINT",tag,v["couplings"],"chi2",v["chi2_fixed_cov"],"width",v["metrics"]["massless_fermion_tree_width_over_mass"],"held",v["held_out"],flush=True)
        print("FIT_CALLS",calls[0],flush=True)
    assert all(b.base.sha(ROOT/n)==h for n,h in INPUTS.items())
    assert all(b.base.sha(ROOT/n)==h for n,h in a["inputs"].items())
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-start;b.base.save(out,r)
    print("P20.6a PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()