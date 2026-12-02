"""P20.5.7a: frozen-point provenance, exact reproduction, experimental-only rare-decay diagnostic."""
import json, hashlib, inspect, math, cmath, urllib.request, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.mesonmixing import observables as obs, amplitude as amp
import P20_5_6b_phase_profile as b
ROOT=b.ROOT
FROZEN="P20_5_6c_20261202T103237687502Z.json"
HASH="cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5"
HFLAV_MD5="c14af67c6f332ebd68263732cb81d378"
HFLAV_URL="https://zenodo.org/records/24532668/files/HFLAV.json?download=1"
OBS=("eps_K","x_D","x12Im_D","BR(Bs->mumu)","BR(B0->mumu)")
Y=np.array([3.25,1.14])
LOW=np.hypot([.25,.39],[.12,.05])
HIGH=np.hypot([.26,.42],[.13,.06])
def load(name,h):
    p=ROOT/name;assert b.base.sha(p)==h,(name,"hash mismatch")
    return json.loads(p.read_text())
def rare(v):
    r=np.array([v[OBS[3]]*1e9,v[OBS[4]]*1e10])-Y
    sig=np.where(r>=0,HIGH,LOW)
    return {"pulls":(r/sig).tolist(),"quadratic_diagnostic":float(np.sum((r/sig)**2))}
def main():
    frozen=load(FROZEN,HASH);assert frozen["status"]=="TECHNICAL_PASS"
    assert b.base.sha(ROOT/"P20_5_6c_positive_branch.py")==frozen["script_sha256"]
    assert b.base.sha(ROOT/frozen["input"])==frozen["input_sha256"]
    data={k:load(f,h) for k,(f,h) in b.FILES.items()}
    for k,v in data.items():assert v["status"]=="TECHNICAL_PASS"
    eft=data["eft"];ck=data["ckm"];had=data["had"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert b.base.sha(Path(b.base.__file__))==eft["script_sha256"]
    assert len(frozen["results"])==3 and all(len(x)==3 for x in frozen["results"].values())
    p=flavio.default_parameters.get_central_all();p.update(ck["new_CKM"])
    out=ROOT/("P20_5_7a_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","frozen":FROZEN,"frozen_sha256":HASH,"script_sha256":b.base.sha(Path(__file__)),
       "scope":"no refit; nine frozen P13 points; SM separate from Hawking H0/H+; same EFT predictions for H0/H+ by construction only",
       "sources":{"LHCb":{"url":"https://arxiv.org/html/2611.00230v2","revision":"2026-11-13","combined_runs":[1,2,3],"order":["Bs","B0"],"units":[1e-9,1e-10],"central":Y.tolist(),"sigma_lower":LOW.tolist(),"sigma_upper":HIGH.tolist(),"diagnostic":"split marginal errors, independent approximation only, not official likelihood; no theory covariance; ratio/lifetime excluded from score; A_DeltaGamma=+1 assumption of measurement"},
       "HFLAV":{"url":HFLAV_URL,"expected_md5":HFLAV_MD5,"status":"NOT_ATTEMPTED"}},
       "local_source":{"phi12":inspect.getsource(obs.phi12),"x12Im":inspect.getsource(obs.x12Im),"M12_u_SM":inspect.getsource(amp.M12_u_SM),"G12_u":inspect.getsource(amp.G12_u),"G12_u_SM":inspect.getsource(amp.G12_u_SM)},
       "charm_inputs":{k:v for k,v in p.items() if "M12_D" in k or "Gamma12_D" in k or "G12_D" in k},
       "charm_caution":"LD calibration provenance not yet verified; no Charm experimental likelihood; phi12 code uses M12/G12, docstring uses negative; q/p convention not yet mapped to HFLAV",
       "models":{}}
    b.base.save(out,r)
    print("PROVENANCE PASS: four inputs, frozen report, script, parent report, package versions, lock and patch",flush=True)
    for name in ("native","FLAG_2plus1","FLAG_2plus1plus1"):
        pp=dict(p)
        if name!="native":
            factors=(np.array(had["scenarios"][name]["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
            for i,m in enumerate(b.NAMES):pp["bag_"+m+"_1"]*=factors[i]
        for mass in (0,30,50,100):
            key=f"{name}:{mass or 'SM'}"
            if mass:
                saved=frozen["results"][str(mass)][name]
                x=np.array(saved["best"]["g_bd"]+saved["best"]["g_bs"])
                w=Wilson(b.coeffs(x,mass),scale=mass*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
                fw=WilsonCoefficients.from_wilson(w,pp)
            else:
                x=None;fw=WilsonCoefficients()
            extra=("x12_D","y12_D","phi12_D","phi_D","q/p_D","tau_mumu","ADeltaGamma(Bs->mumu)")
            vv={o:float(flavio.Observable[o].prediction.get_par(pp,fw)) for o in OBS+extra}
            assert all(math.isfinite(z) for z in vv.values())
            if mass:
                for o in OBS:assert math.isclose(vv[o],saved["held_out"][o],rel_tol=1e-8,abs_tol=1e-13),(key,o,vv[o],saved["held_out"][o])
            a,g=obs.get_M12_G12(fw,pp,"D0")
            ph=cmath.phase(a/g);phminus=cmath.phase(-a/g)
            assert math.isclose(vv["phi12_D"],ph,abs_tol=1e-12)
            assert math.isclose(vv["x12Im_D"],vv["x12_D"]*math.sin(ph),abs_tol=1e-12)
            q=rare(vv)
            r["models"][key]={"couplings":None if x is None else x.tolist(),"observables":vv,"rare_experiment_only":q,"charm":{"M12":b.base.pair(a),"G12":b.base.pair(g),"arg_M_over_G_rad":ph,"arg_minus_M_over_G_rad":phminus,"x12_sin_arg_minus":vv["x12_D"]*math.sin(phminus)}}
            print("POINT",key,"rare",q,"Dphase_deg",math.degrees(ph),"q/p",vv["q/p_D"],"A_DG",vv["ADeltaGamma(Bs->mumu)"],flush=True)
            b.base.save(out,r)
    assert b.base.sha(ROOT/FROZEN)==HASH
    try:
        req=urllib.request.Request(HFLAV_URL,headers={"User-Agent":"SL-Research-provenance/1.0"})
        with urllib.request.urlopen(req,timeout=12) as res:
            content=res.read(1000001)
        if len(content)>1000000:raise ValueError("unexpected file size")
        md5=hashlib.md5(content).hexdigest();assert md5==HFLAV_MD5,("MD5 mismatch",md5)
        doc=json.loads(content)
        dest=ROOT/"HFLAV_charm_24532668_verified.json"
        if dest.exists():assert dest.read_bytes()==content
        else:
            with dest.open("xb") as f:f.write(content)
        r["sources"]["HFLAV"].update(status="VERIFIED_BYTES",bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),md5=md5,local_file=dest.name,root_type=type(doc).__name__,root_keys=list(doc)[:30] if isinstance(doc,dict) else None)
    except Exception as e:
        r["sources"]["HFLAV"].update(status="BLOCKED",error=repr(e))
    print("HFLAV",r["sources"]["HFLAV"],flush=True)
    for key,v in r["models"].items():
        name,m=key.split(":")
        v["rare_experiment_only"]["delta_vs_same_hadronic_SM"]=v["rare_experiment_only"]["quadratic_diagnostic"]-r["models"][name+":SM"]["rare_experiment_only"]["quadratic_diagnostic"]
    r["status"]="TECHNICAL_PASS";b.base.save(out,r)
    print("P20.5.7a PASS",out,b.base.sha(out),flush=True)
if __name__=="__main__":main()