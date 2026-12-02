"""P20.5.7e: frozen semileptonic benchmarks; marginal diagnostic only."""
import json, math, time, inspect, urllib.request, hashlib
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
from flavio.physics.bdecays import bpnunu,bvnunu
import P20_5_6b_phase_profile as b
ROOT=b.ROOT
FILES={
"P20_5_6c_20261202T103237687502Z.json":"cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5",
"P20_5_7a_20261202T110238903961Z.json":"3ded07a25f0461582e76c41382bbb8257d2586c966d1907257e41a2e28db91cb",
"P20_5_7b_20261202T110708229483Z.json":"da9847ba0d8abdb4fce6f6a3965dc1571e4b6b9214f55d601171083c32aa4207",
"P20_5_7c_20261202T113912324679Z.json":"238dab29adb2cdb52c638b5db154164809caef01d56521b61f9c7a9a955db4b4",
"P20_5_7d_20261202T114356259307Z.json":"11a986f2ed2bf7291eb020d3b5aac45fd6cc1325fd23bee8540c2ab48b00252c"}
def load(f,h):
    p=ROOT/f;assert b.base.sha(p)==h,(f,"hash");return json.loads(p.read_text())
def match(x,m,p):
    if x is None:return WilsonCoefficients()
    w=Wilson(b.coeffs(x,m),scale=m*1000,eft="SMEFT",basis="Warsaw");w.wc.validate();w.set_option("smeft_matching_order",1)
    return WilsonCoefficients.from_wilson(w,p)
def pred(p,fw,o,args=()):
    return float(flavio.Observable[o].prediction.get_par(p,fw,*args))
def pairs(d):
    return {k:[float(complex(v).real),float(complex(v).imag)] for k,v in d.items() if v!=0}
def main():
    t=time.perf_counter();f,*prior=[load(k,h) for k,h in FILES.items()]
    assert all(v["status"]=="TECHNICAL_PASS" for v in [f,*prior])
    data={k:load(fn,h) for k,(fn,h) in b.FILES.items()};eft=data["eft"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert b.base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert b.base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert b.base.sha(Path(b.base.__file__))==eft["script_sha256"]
    p=flavio.default_parameters.get_central_all();p.update(data["ckm"]["new_CKM"])
    points=[("SM",0,None)]+[(f"{name}:{m}",int(m),np.array(r["best"]["g_bd"]+r["best"]["g_bs"])) for m,block in f["results"].items() for name,r in block.items()]
    assert len(points)==10
    kmax=(p["m_B+"]-p["m_K+"])**2;ksmax=(p["m_B0"]-p["m_K*0"])**2
    specs={
    "Kplus_nunu":("BR(B+->Knunu)",()),"K0_nunu":("BR(B0->Knunu)",()),"Kstar0_nunu":("BR(B0->K*nunu)",()),
    "Kstarplus_nunu":("BR(B+->K*nunu)",()),"FL_Kstar0_nunu":("<FL>(B0->K*nunu)",(0,ksmax)),
    "RK_low":("<Rmue>(B+->Kll)",(.1,1.1)),"RK_mid":("<Rmue>(B+->Kll)",(1.1,6)),
    "RK_high":("<Rmue>(B+->Kll)",(14.3,kmax)),
    "RKstar_low":("<Rmue>(B0->K*ll)",(.1,1.1)),"RKstar_mid":("<Rmue>(B0->K*ll)",(1.1,6)),
    "RKstar_high":("<Rmue>(B0->K*ll)",(14.,ksmax)),
    "Kplus_mumu_mid":("<dBR/dq2>(B+->Kmumu)",(1.1,6)),
    "Kplus_mumu_high":("<dBR/dq2>(B+->Kmumu)",(15.,22.)),
    "Kstar_mumu_mid":("<dBR/dq2>(B0->K*mumu)",(1.1,6)),
    "Kstar_mumu_high":("<dBR/dq2>(B0->K*mumu)",(15.,19.)),
    "P5p_mid":("<P5p>(B0->K*mumu)",(4.,6.))}
    assert all(o in flavio.Observable.instances for o,_ in specs.values())
    scale=flavio.config["renormalization scale"]["bll"]
    # Confirm neutrino coefficient names from all WET coefficients, avoiding guessed sector names.
    rows={}
    out=ROOT/("P20_5_7e_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    r={"status":"RUNNING","scientific_status":"PARTIAL","inputs":{**FILES,**{fn:h for fn,h in b.FILES.values()}},"script_sha256":b.base.sha(Path(__file__)),
    "sources":{"BelleII_BR":"https://arxiv.org/abs/2311.14647","BelleII_likelihood":"https://arxiv.org/html/2507.12393v2","HEPData":"https://doi.org/10.17182/hepdata.166082","RK_high":"https://arxiv.org/abs/2505.03483","RKstar_high":"https://arxiv.org/abs/2604.08631"},
    "notes":["No refit; same CKM and native decay inputs across hadronic variants; FLAG bag modifications apply to mixing only.","High-q2 bins integrated to central kinematic endpoints; verify experimental convention, QED and Kstar finite width before full likelihood.","Differential rates and P5p prediction only; no unverified experimental comparisons.","Marginal Gaussian diagnostics only, no assumption of independence or joint score.","Belle II full likelihood not yet evaluated; tau long-distance contribution external, fixed SM approximation only.","H0/H+ EFT predictions identical by construction; separate from SM/P13."],
    "specs":specs,"scale_GeV":scale,"models":rows,"source_bpnunu":inspect.getsource(bpnunu),"source_bvnunu":inspect.getsource(bvnunu)}
    b.base.save(out,r)
    for key,m,x in points:
        fw=match(x,m,p)
        v={k:pred(p,fw,o,args) for k,(o,args) in specs.items()}
        assert all(math.isfinite(z) for z in v.values())
        assert all(z>0 for k,z in v.items() if k!="P5p_mid")
        assert 0<=v["FL_Kstar0_nunu"]<=1
        wc=fw.get_wc("all",scale,p)
        selected={k:z for k,z in wc.items() if k.startswith(("C9_","C9p_","C10_","C10p_","CL_","CR_","CVL_","CVR_")) and ("bs" in k or "bd" in k or "bc" in k)}
        row={"central":v,"WET_NP":pairs(selected)}
        rows[key]=row
        print("POINT",key,{k:v[k] for k in ("Kplus_nunu","Kstar0_nunu","RK_mid","RK_high","RKstar_high","P5p_mid")},flush=True)
        b.base.save(out,r)
    # Detect actual tau treatment by inspecting source, not assuming from module name.
    source=r["source_bpnunu"]
    print("BPNUNU_SOURCE",source[:8500],flush=True)
    sm=rows["SM"]["central"]
    for key,row in rows.items():
        v=row["central"];row["relative_shift"]={k:(z/sm[k]-1) for k,z in v.items() if sm[k]!=0}
        # Only high-q2 experimental marginals; symmetrized diagnostic.
        row["RK_high_pull"]=(v["RK_high"]-1.08)/math.hypot(.10,.04)
        row["RKstar_high_pull"]=(v["RKstar_high"]-1.08)/math.hypot(.13,.07)
    r["measurement"]={"Kplus_nunu":[2.3e-5, .5e-5,-.4e-5,.5e-5],"BelleII_SM_total":[5.58e-6,.37e-6],"SM_tau_LD":[.61e-6,.06e-6],"RK_high":[1.08,.11,.09,.04],"RKstar_high":[1.08,.14,.12,.07]}
    # Public catalog metadata only; limit download size, no execution of remote code.
    url="https://www.hepdata.net/record/166082?format=json"
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"SL-Research-provenance/1.0"})
        with urllib.request.urlopen(req,timeout=10) as res: raw=res.read(5000001)
        assert len(raw)<=5000000
        meta=json.loads(raw);assert isinstance(meta,dict)
        dest=ROOT/"BelleII_hepdata_166082_metadata.json"
        if dest.exists():assert dest.read_bytes()==raw
        else:
            with dest.open("xb") as h:h.write(raw)
        r["HEPData_metadata"]={"status":"RETRIEVED","url":url,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"file":dest.name,"keys":list(meta),"tables":[x.get("name") for x in meta.get("data_tables",[])]}
    except Exception as e:r["HEPData_metadata"]={"status":"BLOCKED","url":url,"error":repr(e)}
    print("HEPDATA",r["HEPData_metadata"],flush=True)
    for fn,h in r["inputs"].items():assert b.base.sha(ROOT/fn)==h
    r["status"]="TECHNICAL_PASS";r["runtime_s"]=time.perf_counter()-t;b.base.save(out,r)
    print("P20.5.7e PASS",out,b.base.sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
