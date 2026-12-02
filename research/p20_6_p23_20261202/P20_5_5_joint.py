"""P20.5.5: approximate four-observable Gaussian joint predictive likelihood."""
import json, math, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from scipy.stats import chi2
import ckmutil.ckm as ckm
import flavio
from wilson import Wilson
from flavio.physics.eft import WilsonCoefficients
import P20_5_2_full_v1 as base

ROOT=Path(__file__).resolve().parent
FILES={"eft":("P20_5_2_full_20261202T100232305236Z.json","e5c6c518f578a1907257e9920dfc82254112acff5928c628005c3e5ff2af2c82"),
       "ckm":("P20_5_3b_20261202T100825174533Z.json","6f8bdbb2b10fb1eebcc1841350546818df321032a8c8cb2056e2639a45b3c5ab"),
       "had":("P20_5_4_20261202T101206960499Z.json","a2fbbdeca7072328de1d9db894552714951ce843c525278ca70fa48c916e1507")}
MU=np.array([.22528,.802,.166,.379])
SD=np.array([.00069,.026,.0205,.0215])
OBS=("DeltaM_d","DeltaM_s","S_psiK","S_psiphi")
HBAR=6.582119569e-13
Y=np.array([.5068,17.766,.710,.061*-1])
Y[3]=-.061
ERR=np.array([.0019,.006,.011,.014])
# Use phi_s=-asin(S_psiphi), principal branch, negligible direct CP approximation.
N=65536
SEED=20505
def vector(wolf, row, scale=None, native=None):
    p=flavio.default_parameters.get_central_all()
    p.update(zip(("Vus","Vub","Vcb","gamma"),map(float,ckm.wolfenstein_to_tree(*wolf))))
    if scale is not None:
        for i,m in enumerate(("B0","Bs")): p["bag_"+m+"_1"]*=float(scale[i])
    if row is None: w=WilsonCoefficients()
    else:
        w=Wilson({k:complex(*v) for k,v in row["input_wc_GeV-2"].items()},scale=row["mass_TeV"]*1000,eft="SMEFT",basis="Warsaw")
        w.wc.validate(); w.set_option("smeft_matching_order",1)
    fw=WilsonCoefficients.from_wilson(w,p)
    x=np.array([float(flavio.Observable[o].prediction.get_par(p,fw)) for o in OBS])
    x[:2]/=HBAR; x[3]=-np.arcsin(x[3])
    assert np.isfinite(x).all()
    return x
def main():
    data={}
    for k,(f,h) in FILES.items():
        p=ROOT/f; assert base.sha(p)==h
        data[k]=json.loads(p.read_text()); assert data[k]["status"]=="TECHNICAL_PASS"
    eft,ck,had=(data[k] for k in ("eft","ckm","had"))
    assert all(base.version(k)==v for k,v in eft["versions"].items())
    assert base.sha(Path(base.__file__))==eft["script_sha256"]
    assert base.sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    assert base.sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    rows={"SM":None,**{str(r["mass_TeV"]):r for r in eft["rows"] if r["mode"]=="P13_FULL"}}
    out=ROOT/("P20_5_5_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    report={"status":"RUNNING","inputs":FILES,"script_sha256":base.sha(Path(__file__)),
       "scope":"Approximate four B-observable Gaussian predictive likelihood; CKM finite-difference linear response, hadronic mass covariance from P20.5.4; no official CKM covariance, phase hadronic covariance neglected, other theory errors and penguin pollution omitted; experimental errors assumed independent; not a global fit or exclusion.",
       "sources":{"CKM":"https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf p13",
          "osc":"https://hflav-eos.web.cern.ch/hflav-eos/osc/PDG_2026/",
          "sin2beta":"https://hflav-eos.web.cern.ch/hflav-eos/triangle/latest/"},
       "observable_names":["DeltaM_d_ps-1","DeltaM_s_ps-1","S_psiK","phi_s_rad"],"experiment":Y.tolist(),"experiment_sigma":ERR.tolist(),
       "CKM_mean":MU.tolist(),"CKM_sigma_symmetrized":SD.tolist(),"models":{}}
    base.save(out,report)
    for label,row in rows.items():
        y0=vector(MU,row)
        ref=ck["SM_observables"] if row is None else next(r["observables"] for r in ck["rows"] if r["mode"]=="P13_FULL" and str(r["mass_TeV"])==label)
        expected=np.array([ref[o] for o in OBS]);expected[:2]/=HBAR;expected[3]=-np.arcsin(expected[3])
        assert np.allclose(y0,expected,rtol=1e-10,atol=1e-12)
        j=[]
        for i in range(4):
            d=np.zeros(4);d[i]=.25*SD[i]
            j.append((vector(MU+d,row)-vector(MU-d,row))/.5)
        J=np.array(j).T # derivatives per one marginal sigma
        rng=np.random.default_rng(SEED)
        checks=[]
        for z in rng.normal(size=(4,4)):
            actual=vector(MU+z*SD,row); approx=y0+J@z
            residual=actual-approx
            checks.append({"z":z.tolist(),"residual":residual.tolist()})
        print("CKM RESPONSE",label,"max residual",np.max(np.abs([x["residual"] for x in checks]),axis=0),flush=True)
        scenarios={}
        for name,sc in had["scenarios"].items():
            hm=sc["models"][label]; mean=y0.copy()
            mean[:2]=[hm["dm_ps-1"][m]["mean"] for m in ("B0","Bs")]
            fac=mean[:2]/y0[:2]
            jh=J.copy();jh[:2]*=fac[:,None]
            hc=np.zeros((4,4));hc[:2,:2]=hm["dm_cov"]
            if name!="native":
                factor=(np.array(sc["metadata"]["Fhat_GeV"])/np.array(had["native_Fhat_GeV"]))**2
                direct=vector(MU,row,scale=factor)
                central_approx=y0.copy();central_approx[:2]*=factor
                assert np.allclose(direct,central_approx,rtol=2e-4,atol=2e-6),(label,name,direct,central_approx)
            scores={}
            # Sensitivity only, not inferred physical CKM covariance.
            for rho in (-.5,0,.5):
                R=np.eye(4);R[2,3]=R[3,2]=rho
                assert np.linalg.eigvalsh(R).min()>0
                tc=jh@R@jh.T+hc
                cov=tc+np.diag(ERR**2)
                assert np.linalg.eigvalsh(cov).min()>0
                diff=Y-mean
                q=float(diff@np.linalg.solve(cov,diff))
                logdet=float(np.linalg.slogdet(cov)[1])
                scores[str(rho)]={"chi2":q,"p_chi2_4_diagnostic":float(chi2.sf(q,4)),
                      "minus2logL_without_constant":q+logdet,"cov":cov.tolist(),
                      "theory_sigma":np.sqrt(np.diag(tc)).tolist(),
                      "marginal_pulls":(diff/np.sqrt(np.diag(cov))).tolist()}
            scenarios[name]={"mean":mean.tolist(),"scores":scores}
            print("JOINT",label,name,[(k,round(v["chi2"],4),round(v["p_chi2_4_diagnostic"],6)) for k,v in scores.items()],flush=True)
        report["models"][label]={"central":y0.tolist(),"CKM_J_per_sigma":J.tolist(),"validation":checks,"scenarios":scenarios}
        base.save(out,report)
    for k,(f,h) in FILES.items():assert base.sha(ROOT/f)==h
    report["status"]="TECHNICAL_PASS";base.save(out,report)
    print("P20.5.5 PASS",out,base.sha(out),flush=True)
if __name__=="__main__":
    main()
