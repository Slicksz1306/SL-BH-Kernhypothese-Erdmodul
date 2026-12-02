"""P20.6c: factorial sensitivity of SMEFT running, EW matching and WET running."""
import itertools, json, math, time, inspect
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs
import P20_6a_200TeV_v2 as a
b=a.b;ROOT=a.ROOT
PARENT="P20_6b_20261202T123013632352Z.json"
HASH="3598b2f45cb8571fef056f231f1d2460a2b8bf595cdab430fa7b82ed4842549a"
AXES=("SMEFT_run","EW_one_loop","WET_QCD","WET_QED")
NAMES=("DeltaM_d_ps","DeltaM_s_ps","S_psiK","phi_s_rad",*a.OBS)
def make(co,scale,eft,basis,p,loop=1,qcd=1,qed=1):
    w=Wilson(co,scale=scale,eft=eft,basis=basis);w.wc.validate()
    for k,v in (("smeft_matching_order",loop),("qcd_order",qcd),("qed_order",qed)):
        w.set_option(k,v)
    return WilsonCoefficients.from_wilson(w,p)
def pair(z):return [float(complex(z).real),float(complex(z).imag)]
def vec(fw,p,dec):
    ag=np.array([obs.get_M12_G12(fw,p,m) for m in b.NAMES])
    v=np.array([*b.predict(ag,dec),*[flavio.Observable[o].prediction.get_par(p,fw) for o in a.OBS]],float)
    assert np.isfinite(v).all()
    return v,ag
def pack(fw,p,dec):
    v,ag=vec(fw,p,dec)
    wc={}
    for s in ("bsmumu","bdmumu"):
        w=fw.get_wc(s,4.8,p)
        for k in ("C9_"+s,"C10_"+s):
            assert k in w;wc[k]=pair(w[k])
    return {"observables":dict(zip(NAMES,v.tolist())),"M12":[pair(z) for z in ag[:,0]],"selected_WET_4p8GeV":wc}
def contributions(vals):
    # Full factorial inclusion-exclusion and Shapley average across all 4! orders.
    d={k:np.array(v) for k,v in vals.items()}
    terms={}
    for bits in itertools.product((0,1),repeat=4):
        ids=[i for i,x in enumerate(bits) if x]
        z=np.zeros_like(d["0000"])
        for mask in itertools.product((0,1),repeat=len(ids)):
            sub=[0]*4
            for i,j in enumerate(ids):sub[j]=mask[i]
            z+=(-1)**(len(ids)-sum(mask))*d["".join(map(str,sub))]
        terms["".join(map(str,bits))]=z
    assert np.allclose(sum(terms.values()),d["1111"],rtol=1e-10,atol=1e-15)
    shap=np.zeros((4,len(d["0000"])))
    for bits,v in terms.items():
        k=bits.count("1")
        if k:
            for i,x in enumerate(bits):
                if x=="1":shap[i]+=v/k
    assert np.allclose(shap.sum(0),d["1111"]-d["0000"],rtol=1e-9,atol=1e-15)
    return {"baseline":d["0000"].tolist(),"full":d["1111"].tolist(),"shapley":dict(zip(AXES,shap.tolist())),"factorial_terms":{k:v.tolist() for k,v in terms.items()}}
def main():
    start=time.perf_counter();parent=a.load(PARENT,HASH)
    assert parent["status"]=="TECHNICAL_PASS"
    assert b.base.sha(ROOT/"P20_6b_sign_branches.py")==parent["script_sha256"]
    inputs={**parent["inputs"],PARENT:HASH,"P20_6b_sign_branches.py":parent["script_sha256"]}
    data={n:a.load(n,h) for n,h in inputs.items() if n.endswith(".json")}
    audit=data[a.AUDIT];assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    assert all(b.base.sha(ROOT/n)==h for n,h in inputs.items())
    eft,ck,had=[data[b.FILES[k][0]] for k in ("eft","ckm","had")]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    cp=obs.conjugate_par(p);dec=np.array([-obs.amplitude_BJpsiK(p)/obs.amplitude_BJpsiK(cp),obs.amplitude_Bspsiphi(p)/obs.amplitude_Bspsiphi(cp)])
    ew=91.1876;results={}
    out=ROOT/("P20_6c_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":b.base.sha(Path(__file__)),"axes":AXES,"observables":NAMES,"EW_scale_GeV":ew,
    "scope":["three ++ frozen P20.6b points at 200 TeV; no refit; 16 factorial controls each",
    "SMEFT off = identical dimensionful Warsaw input placed at EW scale; not physical removal of individual gauge/Yukawa terms; SM prediction and hadronic inputs unchanged",
    "EW loop order controls SMEFT->WET matching; QCD/QED options only WET NP running; thresholds and basis translations still active; not full observable radiative corrections",
    "factorial interactions and Shapley allocations are convention-dependent diagnostic decompositions, not unique physical contributions",
    "100 vs 200 TeV same input coefficient comparison isolates change of input scale within the package, not physical mass variation or decomposition of refit drift",
    "H0/H+ identical by construction; no new fit or joint likelihood"],"results":results}
    b.base.save(out,r)
    for name,row in parent["results"].items():
        old=row["branches"]["++"]["refit"];x=np.array(old["couplings"]["g_bd"]+old["couplings"]["g_bs"]);pp=dict(p)
        factors=np.ones(2) if name=="native" else (np.array(had["scenarios"][name]["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
        for i,m in enumerate(b.NAMES):pp["bag_"+m+"_1"]*=factors[i]
        co=b.coeffs(x,200);sm=pack(WilsonCoefficients(),pp,dec)
        rows={}
        for run,loop in itertools.product((0,1),repeat=2):
            high=make(co,200000 if run else ew,"SMEFT","Warsaw",pp,loop,1,1)
            mid=high.match_run(ew,"WET","JMS")
            for qcd,qed in itertools.product((0,1),repeat=2):
                wet=make(mid.dict,ew,"WET","JMS",pp,loop,qcd,qed)
                key=f"{run}{loop}{qcd}{qed}"
                rows[key]=pack(wet,pp,dec)
                print("POINT",name,key,rows[key]["observables"]["BR(Bs->mumu)"],rows[key]["selected_WET_4p8GeV"]["C10_bsmumu"],flush=True)
        full=pack(make(co,200000,"SMEFT","Warsaw",pp),pp,dec)
        def arr(o):return np.array([o["observables"][k] for k in NAMES])
        err=np.abs(arr(full)-arr(rows["1111"]))
        assert np.allclose(arr(full),arr(rows["1111"]),rtol=1e-8,atol=1e-12),(name,err)
        assert np.allclose(arr(full)[:4],old["mixing"],rtol=1e-8,atol=1e-10)
        assert np.allclose(arr(full)[4:],[old["held_out"][k] for k in a.OBS],rtol=1e-8,atol=1e-12)
        for k in full["selected_WET_4p8GeV"]:
            assert np.allclose(full["selected_WET_4p8GeV"][k],rows["1111"]["selected_WET_4p8GeV"][k],rtol=1e-8,atol=1e-12)
        same100=pack(make(co,100000,"SMEFT","Warsaw",pp),pp,dec)
        decmp=contributions({k:arr(v) for k,v in rows.items()})
        wcnames=list(full["selected_WET_4p8GeV"])
        wcdec=contributions({k:np.array([v["selected_WET_4p8GeV"][n] for n in wcnames]).ravel() for k,v in rows.items()})
        results[name]={"SM":sm,"factorial":rows,"decomposition":decmp,"WC_decomposition":wcdec,"WC_order":wcnames,"same_coefficients_at_100TeV":same100,"direct_full":full,"direct_staged_abs_error":err.tolist(),"scale_only_delta":(arr(full)-arr(same100)).tolist()}
        b.base.save(out,r)
        print("SCENARIO_DONE",name,"max_abs_error",float(err.max()),"shapley_Bs",[(k,v[NAMES.index("BR(Bs->mumu)")]) for k,v in decmp["shapley"].items()],flush=True)
    assert all(b.base.sha(ROOT/n)==h for n,h in inputs.items())
    assert all(b.base.sha(ROOT/n)==h for n,h in audit["inputs"].items())
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-start;b.base.save(out,r)
    print("P20.6c PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
