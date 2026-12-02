"""P20.5.7h: integrity audit and structural Hawking identifiability."""
import ast, hashlib, json, math, inspect, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
import P20_5_6b_phase_profile as b
ROOT=Path(__file__).resolve().parent
G="P20_5_7g_20261202T120211756393Z.json"
GH="de0c1acaff78297b9b2773ecc394c648594a03cdbff1a8e88dbcb71b82f78fa5"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(n):return json.loads((ROOT/n).read_text(encoding="utf-8"))
def main():
    start=time.perf_counter();assert sha(ROOT/G)==GH
    g=load(G);assert g["status"]=="TECHNICAL_PASS"
    files={**g["inputs"],G:GH}
    f=load(g["parent"])
    frozen=next(n for n in files if n.startswith("P20_5_6c_"))
    a=load(frozen);files[a["input"]]=a["input_sha256"]
    ck=load(b.FILES["ckm"][0]);files["P20_5_3a_20261202T100614334639Z.json"]=ck["matching_report_sha256"]
    pa=next(n for n in files if n.startswith("P20_5_7a_"));p7a=load(pa)
    hf=p7a["sources"]["HFLAV"];files[hf["local_file"]]=hf["sha256"]
    scripts={"P20_5_2_full_":"P20_5_2_full_v1.py","P20_5_3a_":"P20_5_3a_matching.py","P20_5_3b_":"P20_5_3b_ckm2026.py",
    "P20_5_4_":"P20_5_4_hadronic.py","P20_5_5_":"P20_5_5_joint.py","P20_5_6b_":"P20_5_6b_phase_profile.py","P20_5_6c_":"P20_5_6c_positive_branch.py",
    "P20_5_7a_":"P20_5_7a_provenance_v2.py","P20_5_7b_":"P20_5_7b_kaon.py","P20_5_7c_":"P20_5_7c_charm.py","P20_5_7d_":"P20_5_7d_rare_B.py",
    "P20_5_7e_":"P20_5_7e_semileptonic.py","P20_5_7f_corrected_":"P20_5_7f_belle_signal_correction.py","P20_5_7f_":"P20_5_7f_joint_cov.py","P20_5_7g_":"P20_5_7g_toy_calibration.py"}
    reports={}
    for n,h in list(files.items()):
        assert sha(ROOT/n)==h,n
        if n.endswith(".json") and n.startswith("P20_"):
            d=load(n);assert d["status"]=="TECHNICAL_PASS",n
            script=next(v for k,v in scripts.items() if n.startswith(k))
            assert sha(ROOT/script)==d["script_sha256"],script
            if script in files:assert files[script]==d["script_sha256"]
            files[script]=d["script_sha256"];reports[n]=d
    eft=reports[b.FILES["eft"][0]]
    files["requirements-lock.txt"]=eft["lock_sha256"]
    assert sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    assert hashlib.md5((ROOT/hf["local_file"]).read_bytes()).hexdigest()==hf["md5"]
    assert len(load(hf["local_file"])["groups"])==108
    assert all(sha(ROOT/n)==h for n,h in files.items())
    print("INTEGRITY",len(files),"local artifacts",len(reports),"reports",flush=True)
    # Inspect actual coefficient builder: neither a Hawking argument nor microscopic matching.
    src=inspect.getsource(b.coeffs);tree=ast.parse(src)
    args=[x.arg for x in tree.body[0].args.args];assert args==["x","mass"]
    assert "no SL-specific matching" in eft["assumptions"]
    assert "H0/H+ share identical EFT by construction" in eft["assumptions"]
    assert {k:list(v) for k,v in b.base.MAP.items()}==eft["mapping"]
    mapping=eft["mapping"];assert len(mapping)==24
    points={}
    for mass,block in a["results"].items():
        for name,row in block.items():
            key=f"{name}:{mass}";x=np.array(row["best"]["g_bd"]+row["best"]["g_bs"]);m=int(mass)
            gd=complex(*x[:2]);gs=complex(*x[2:])
            currents=dict(b.base.G,Q13=gd,Q31=gd.conjugate(),Q23=gs,Q32=gs.conjugate())
            # independent algebraic reconstruction from persisted operator mapping
            expected={k:-currents[u]*currents[v]/((1000*m)**2*(2 if u==v else 1)) for k,(u,v) in mapping.items()}
            actual=b.coeffs(x,m)
            assert actual.keys()==expected.keys()
            assert all(abs(actual[k]-v)<1e-25 for k,v in expected.items())
            assert np.array_equal(x,p7a["models"][key]["couplings"])
            assert row["chi2_exact"]<1e-8 and row["cos_d"]>0
            # Not two physical simulations: the common builder has no Hawking parameter.
            # Both labels reference the same coefficient map and predictive distribution.
            j=f["point_order"].index(key)
            c=np.asarray(f["shared_draws_core"])[:,j];e=np.asarray(f["shared_draws_expanded"])[:,j]
            # Canonical numerical representation of the shared predictive inputs
            h=hashlib.sha256(json.dumps({k:[v.real,v.imag] for k,v in actual.items()},sort_keys=True).encode()).hexdigest()
            points[key]={"couplings":x.tolist(),"fit_chi2":row["chi2_exact"],"coefficients_GeV_minus2":{k:[v.real,v.imag] for k,v in actual.items()},
            "H0_coefficient_hash":h,"Hplus_coefficient_hash":h,"shared_core_vectors_sha256":hashlib.sha256(c.tobytes()).hexdigest(),
            "shared_expanded_vectors_sha256":hashlib.sha256(e.tobytes()).hexdigest(),"KL_H0_Hplus":0.0,"likelihood_ratio_Hplus_H0":1.0,
            "status":"STRUCTURALLY_NON_IDENTIFIABLE"}
    assert len(points)==9
    # Recompute stored core/expanded Gaussian likelihoods from raw shared vectors.
    Y=np.asarray(f["experiment"]);core=np.asarray(f["shared_draws_core"]);expanded=np.asarray(f["shared_draws_expanded"])
    assert np.array_equal(core[:len(expanded)],expanded[:,:,:3])
    errors=[];n=0;min_eig=float("inf")
    for j,key in enumerate(f["point_order"]):
        for label,s in f["models"][key]["scores"].items():
            z=core[:,j] if label.startswith("core:") else expanded[:,j]
            C=np.array(s["cov"]);delta=z.mean(0)-Y[:z.shape[1]]
            min_eig=min(min_eig,float(np.linalg.eigvalsh(C).min()));assert min_eig>0
            q=float(delta@np.linalg.solve(C,delta)+np.linalg.slogdet(C)[1])
            errors.append(abs(q-s["score"]));n+=1
    assert n==120 and max(errors)<1e-10
    assert len(g["runs"])==14 and g["counts"]=={"runs":14,"generated_vectors":7000000,"model_scores":70000000,"fixed_point_comparisons":126}
    for r in g["runs"]:
        label=r["label"];expected={key:-f["models"][key]["scores"][label]["delta_vs_SM"] for key in points}
        assert all(abs(v["T_observed"]-expected[key])<1e-10 for key,v in r["models"].items())
        assert abs(r["observed_T_global"]-max(expected.values()))<1e-10
        assert abs(r["global_p_SM"]["p"]-(r["global_p_SM"]["count"]+1)/(r["N_per_generator"]+1))<1e-14
    pvals=[r["global_p_SM"]["p"] for r in g["runs"]]
    powers=[v["global_power"] for r in g["runs"] for v in r["models"].values()]
    print("AUDIT",len(points),"24 coefficients each",n,"scores",max(errors),"min eigen",min_eig,"p range",min(pvals),max(pvals),"max power",max(powers),flush=True)
    blockers=[
    {"id":"B01","status":"OPEN","detail":"No SL microphysics to mediator matching; H0/H+ not identifiable in flavor EFT. Distinct Hawking-dependent operators/rates needed."},
    {"id":"B02","status":"OPEN","detail":"Complete combined LHCb likelihood and experimental cross-channel covariance unavailable in local evidence."},
    {"id":"B03","status":"OPEN","detail":"Belle II HEPData 166082 retrieval HTTP 403 in P20.5.7e; official short-distance likelihood not executed."},
    {"id":"B04","status":"OPEN","detail":"Charm LD parameters calibrated toward experiment, phase convention and absorptive NP unresolved; excluded from joint likelihood."},
    {"id":"B05","status":"OPEN","detail":"Tree CKM joint covariance absent; sensitivity assumptions and fixed WET MC approximations remain."},
    {"id":"B06","status":"OPEN","detail":"High-q2 QED and experimental bin definitions; expanded covariance based on only 128 shared draws."},
    {"id":"B07","status":"OPEN","detail":"Fixed positive Bd cosine branch; discrete coupling-sign alternatives and full fit-selection calibration not performed."},
    {"id":"B08","status":"OPEN","detail":"Full repository regression, external scientific peer review and independent event-level analysis not performed."}]
    roadmap=[
    {"block":"P20.6","scope":"200 TeV benchmark; separate fixed-coupling extrapolation from g/M scaling and refit; perturbativity, EFT validity, matching and OOS comparisons; no universal mass limit."},
    {"block":"P21","scope":"Muon lifetime and Lorentz-invariance reference tests"},
    {"block":"P22","scope":"Separate hypothetical SL microstructure and emergent gravity; QCD exotic-hadron benchmarks only with quantitative predictions"},
    {"block":"P23","scope":"Entanglement, ER=EPR and no-signalling consistency; distinct theory branch"}]
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","hawking_status":"NOT_IDENTIFIABLE_IN_CURRENT_EFT",
    "script_sha256":sha(__file__),"inputs":files,"environment_patch_sha256":eft["patch_sha256"],"versions":eft["versions"],
    "scope":"local artifact and mathematical audit only; not full repo regression, not independent Hawking simulations, not external source revalidation",
    "H0":"without Hawking radiation","Hplus":"with Hawking radiation","SM_vs_P13_separate":True,"coefficient_builder":src,
    "proof":"If both hypotheses share C, nuisance distribution and observable mapping, predictive measures coincide; T=0 for every observation, KL=0; any level-alpha test has power alpha. Equality is a model assumption, not empirical evidence.",
    "points":points,"recomputed_scores":n,"max_score_error":max(errors),"min_total_cov_eigenvalue":min_eig,
    "toy_summary":{"runs":14,"p_range":[min(pvals),max(pvals)],"max_power":max(powers),"counts":g["counts"]},
    "blockers":blockers,"roadmap":roadmap,"historical_test_accounting":"521 + 19 = 540 arithmetic only; no new full repository regression; numerical checks and toy evaluations not independent software tests",
    "superseded":["P20.5.6a phase aliases","P20.5.7e tau addition not the Belle II signal definition","P20.5.7f uncorrected report"],
    "runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/n)==h for n,h in files.items())
    out=ROOT/("P20_5_7h_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    b.base.save(out,result)
    print("P20.5.7h PASS",out,sha(out),result["runtime_s"],flush=True)
if __name__=="__main__":main()
