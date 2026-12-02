"""P20.5.2: P13 tree-level current product, Wilson SMEFT/WET, flavio central predictions."""
import cmath
import hashlib
import json
import math
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import flavio
from wilson import Wilson, wcxf
from flavio.physics.mesonmixing.observables import get_M12_G12
from flavio.physics.eft import WilsonCoefficients

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/Slicksz1306/SL-BH-Kernhypothese-Erdmodul/blob/578238fa2ab89050a5bedf017382faf136865e4e/research/p12_p19_1_20261202/evidence/P13_EFFECTIVE_INTERACTION_20261202_01/report.json"
OBS = ("DeltaM_d","DeltaM_s","S_psiK","S_psiphi","eps_K","x_D","x12Im_D","BR(Bs->mumu)","BR(B0->mumu)")
MESONS = ("B0","Bs","K0","D0")
# Interpret P13 uR/dR as first-generation singlets, Q in down mass basis.
G = {"uR":.3,"dR":-.4,"Q23":.1+.2j,"Q32":.1-.2j,"Q13":-.02+.03j,"Q31":-.02-.03j,"L2":.5,"muR":-.2}
# One independent WCxf representative per Hermitian current-product orbit.
MAP = {
 "uu_1111":("uR","uR"),"dd_1111":("dR","dR"),"ud1_1111":("uR","dR"),
 "ll_2222":("L2","L2"),"ee_2222":("muR","muR"),"le_2222":("L2","muR"),
 "lu_2211":("L2","uR"),"ld_2211":("L2","dR"),"eu_2211":("muR","uR"),"ed_2211":("muR","dR"),
 "qq1_1313":("Q13","Q13"),"qq1_2323":("Q23","Q23"),
 "qq1_1323":("Q13","Q23"),"qq1_1332":("Q13","Q32"),
 "qq1_1331":("Q13","Q31"),"qq1_2332":("Q23","Q32"),
}
for q, ij in (("Q13","13"),("Q23","23")):
    MAP.update({"qu1_"+ij+"11":(q,"uR"),"qd1_"+ij+"11":(q,"dR"),
                "lq1_22"+ij:("L2",q),"qe_"+ij+"22":(q,"muR")})
SUB = {"qq1_1313","qq1_2323","lq1_2213","lq1_2223","qe_1322","qe_2322"}
CONJ = {"Q13":"Q31","Q31":"Q13","Q23":"Q32","Q32":"Q23"}
def orbit(a,b):
    return min(tuple(sorted((a,b))),tuple(sorted((CONJ.get(a,a),CONJ.get(b,b)))))
def coeff(a,b,mass_gev):
    return -G[a]*G[b]/(mass_gev**2*(2 if a==b else 1))
def pair(z):
    z=complex(z)
    assert math.isfinite(z.real) and math.isfinite(z.imag)
    return [z.real,z.imag]
def finite(v):
    v=float(v)
    assert math.isfinite(v)
    return v
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(out,report):
    tmp=out.with_suffix(".tmp")
    tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    tmp.replace(out)
def main():
    allpairs={orbit(a,b) for a in G for b in G}
    reps=[orbit(*ab) for ab in MAP.values()]
    assert len(reps)==len(set(reps))==24 and set(reps)==allpairs
    basis=wcxf.Basis["SMEFT","Warsaw"]
    assert set(MAP)<=set(basis.all_wcs)
    expected={"qq1_1313":1e-13+2.4e-13j,"qq1_2323":6e-12-8e-12j,
              "lq1_2213":4e-12-6e-12j,"lq1_2223":-2e-11-4e-11j,
              "qe_1322":-1.6e-12+2.4e-12j,"qe_2322":8e-12+1.6e-11j}
    for k,v in expected.items():
        assert abs(coeff(*MAP[k],50000)-v)<1e-25
    print("MAPPING PASS: 36 unordered products, 24 independent WCxf representatives",flush=True)
    par=flavio.default_parameters.get_central_all()
    smwc=WilsonCoefficients()
    sm_amp={m:get_M12_G12(smwc,par,m) for m in MESONS}
    sm={o:finite(flavio.sm_prediction(o)) for o in OBS}
    now=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out=ROOT/("P20_5_2_full_"+now+".json")
    report={"status":"RUNNING","source":SOURCE,"python":sys.version,
            "versions":{k:version(k) for k in ("wilson","flavio","particle","numpy","scipy")},
            "script_sha256":sha(Path(__file__)),
            "patch_sha256":sha(Path(flavio.__file__).parent/"functions.py"),
            "lock_sha256":sha(ROOT/"requirements-lock.txt"),
            "assumptions":["uR,dR first generation","Q in down mass basis","tree-level singlet mediator","default library SM inputs, not synchronized 2026 fit","no SL-specific matching","H0/H+ share identical EFT by construction","raw flavio phase, no UTfit classification"],
            "parameters":{k:finite(par[k]) for k in ("Vus","Vcb","Vub","gamma","alpha_s")},
            "mapping":MAP,"SM_observables":sm,"SM_amplitudes":{m:{"M12":pair(a),"G12":pair(b)} for m,(a,b) in sm_amp.items()},
            "rows":[]}
    save(out,report)
    print("OUTPUT",out,flush=True)
    for mass in (30,50,100):
        for mode in ("VLL","P13_SUBSET","P13_FULL"):
            t=time.perf_counter()
            c={k:coeff(*ab,mass*1000) for k,ab in MAP.items()
               if mode=="P13_FULL" or (mode=="P13_SUBSET" and k in SUB) or (mode=="VLL" and k in {"qq1_1313","qq1_2323"})}
            w=Wilson(c,scale=mass*1000,eft="SMEFT",basis="Warsaw")
            w.wc.validate()
            fwc=WilsonCoefficients.from_wilson(w,par)
            row={"mass_TeV":mass,"mode":mode,"input_wc_GeV-2":{k:pair(v) for k,v in c.items()},"mixing":{},"observables":{}}
            print("START",mass,mode,len(c),flush=True)
            for m in MESONS:
                a,b=get_M12_G12(fwc,par,m)
                a0,b0=sm_amp[m]
                d={"M12":pair(a),"G12":pair(b),"M12_NP":pair(a-a0)}
                if m in ("B0","Bs"):
                    z=a/a0
                    d.update(C=finite(abs(z)),phi_deg_flavio=finite(math.degrees(cmath.phase(z))/2),NP_over_SM=finite(abs(z-1)))
                row["mixing"][m]=d
                print(m,d,flush=True)
            for o in OBS:
                row["observables"][o]=finite(flavio.np_prediction(o,fwc))
            row["seconds"]=time.perf_counter()-t
            row["variants"]=["H0","H+"]
            report["rows"].append(row)
            save(out,report)
            print("DONE",mass,mode,"seconds",row["seconds"],flush=True)
    assert len(report["rows"])==9
    report["status"]="TECHNICAL_PASS"
    save(out,report)
    print("P20.5.2 FULL CALCULATION PASS",out,flush=True)
if __name__=="__main__":
    main()
