"""P20.5.7c: Charm provenance and conditional diagnostics, not a full likelihood."""
import json, hashlib, math, cmath, inspect, time
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import flavio
from flavio.physics.mesonmixing import observables as obs, common, amplitude as amp
ROOT=Path(__file__).resolve().parent
FILES={
"P20_5_7a_20261202T110238903961Z.json":"3ded07a25f0461582e76c41382bbb8257d2586c966d1907257e41a2e28db91cb",
"P20_5_7b_20261202T110708229483Z.json":"da9847ba0d8abdb4fce6f6a3965dc1571e4b6b9214f55d601171083c32aa4207",
"P20_5_6c_20261202T103237687502Z.json":"cd566a9330e5f5323ca54f4c13aad4a68e45c48295fb189a24df7976d9f025d5",
"HFLAV_charm_24532668_verified.json":"4f7bac295b929df8f92c3465f3b48b324139151474de3f6910db33976fd203a5"}
PDF="https://hflav-eos.web.cern.ch/hflav-eos/charm/CKM25/figures/CKM25_MINUIT.pdf"
HFLAV="https://zenodo.org/records/24532668"
CONV="https://hflav-eos.web.cern.ch/hflav-eos/charm/CKM25/results_mix_cpv.html"
OPEN="https://opendata.cern.ch/search?q=2026&f=collision_energy%3A13TeV&f=collision_energy%3A13.6TeV&f=collision_energy%3A13TeV%2C%2013.6TeV&f=experiment%3ALHCb&f=experiment%3AATLAS&f=type%3ADataset&l=list&order=asc&p=1&s=50&sort=bestmatch"
# MINUIT p.3, Fit 3b, parameters 1,2,6,7. x,y in percent, phi radians.
Y=np.array([.40535,.63560,.98315,-.026335])
S=np.array([.043147,.023594,.014509,.018119])
R=np.array([[1,-.025,-.037,.066],[-.025,1,.102,.153],[-.037,.102,1,.848],[.066,.153,.848,1]])
FCN=70.71058
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(n):
    p=ROOT/n;assert sha(p)==FILES[n],n
    return json.loads(p.read_text(encoding="utf-8"))
def calc(v,y,c):
    z=np.linalg.solve(np.linalg.cholesky(c),v-y)
    return float(z@z)
def main():
    t=time.perf_counter()
    a,b,f,h=[load(n) for n in FILES]
    assert all(v["status"]=="TECHNICAL_PASS" for v in (a,b,f))
    assert hashlib.md5((ROOT/list(FILES)[-1]).read_bytes()).hexdigest()=="c14af67c6f332ebd68263732cb81d378"
    groups=h["groups"];assert len(groups)==108
    fits=[]
    for g in groups[-3:]:
        rr=np.array(g["averages_correlation"]);assert rr.shape==(15,15)
        assert np.allclose(rr,np.eye(15))
        vv={v["name"]:v["average"]["value"] for v in g["averages"]}
        fits.append({"name":g["name"],"fit":g["fit"],"identity_matrix":True,"averages":vv})
    v=fits[0]["averages"]
    assert abs(fits[0]["fit"]["chi2"]-FCN)<.00051
    assert np.allclose([v["xmix"]["central"],v["ymix"]["central"],v["qoverp"]["central"],v["phi"]["central"]],[Y[0],Y[1],Y[2],math.degrees(Y[3])],atol=.0051,rtol=0)
    # The MINUIT output is a separately sourced CKM25 approximation, never claim JSON covariance.
    assert np.array_equal(R,R.T)
    C=R*np.outer(S,S);np.linalg.cholesky(C)
    Rcp=R[2:,2:];Ccp=C[2:,2:]
    assert np.linalg.eigvalsh(R).min()>0
    par=flavio.default_parameters.get_central_all()
    names=[k for k in par if "M12_D" in k or "Gamma12_D" in k]
    # Extract actual YAML comments and constraint descriptions, no inference of calibration independence.
    root=Path(flavio.__file__).parent/"data";snippets=[]
    for p in root.glob("*.yml"):
        lines=p.read_text(encoding="utf-8").splitlines()
        for i,line in enumerate(lines):
            if "M12_D a_ss:" in line:
                snippets.append({"file":p.name,"lines_1_based":[max(i-9,0)+1,i+10],"text":"\n".join(lines[max(i-9,0):i+10])})
    constraints={k:{"central":par[k],"distribution":str(flavio.default_parameters._parameters[k][1])} for k in names}
    rows={}
    for key,m in a["models"].items():
        o=m["observables"];A=complex(*m["charm"]["M12"]);G=complex(*m["charm"]["G12"])
        # exact mixing equations with sign chosen to reproduce positive x near CP conservation.
        z=cmath.sqrt((A-.5j*G)*(A.conjugate()-.5j*G.conjugate()))
        if z.real<0:z=-z
        width=2*abs(A)/o["x12_D"]
        x=2*z.real/width;y=-2*z.imag/width
        # choose positive y branch consistent with recorded positive x and aligned M,G.
        assert math.isclose(x,o["x_D"],rel_tol=1e-10)
        assert math.isclose(abs(G)/width,o["y12_D"],rel_tol=1e-10)
        q=common.q_over_p(A,G)
        assert math.isclose(abs(q),o["q/p_D"],rel_tol=1e-12)
        phase=cmath.phase(-q)
        assert math.isclose(phase,o["phi_D"],abs_tol=1e-10)
        assert math.isclose(cmath.phase(A/G),o["phi12_D"],abs_tol=1e-12)
        # q/p is rephasing-dependent; use same convention as stored prediction, conditional only.
        raw=np.array([x*100,y*100,abs(q),phase])
        # For this sign branch z has negative imaginary part, hence positive y.
        assert y>0
        # CP-only marginal covariance, not conditioned on mixing measurements.
        cp=raw[2:];cpzero=np.array([1.,0.])
        cpdiag=calc(cp,Y[2:],Ccp)
        # alternative arbitrary correlation assumptions as sensitivity, not new data.
        alternatives={}
        for rho in (-.5,0.,.5,.848):
            c=np.outer(S[2:],S[2:])*np.array([[1,rho],[rho,1]])
            alternatives[str(rho)]=calc(cp,Y[2:],c)
        rows[key]={"prediction_xy_percent_qp_phi_rad":raw.tolist(),"phi12_flavio_deg":math.degrees(o["phi12_D"]),
            "phi12_HFLAV_no_absorptive_CPV_marginal_pull":(math.degrees(o["phi12_D"])+.78)/1.615,
            "cp_only_conditional_score":cpdiag,"cp_zero_score":calc(cpzero,Y[2:],Ccp),
            "cp_rho_sensitivity":alternatives,"full_four_diagnostic_not_independent":calc(raw,Y,C),
            "marginal_pulls":((raw-Y)/S).tolist()}
        print("POINT",key,"x,y",raw[:2].tolist(),"qp",raw[2],"phi_deg",math.degrees(phase),"CPscore",cpdiag,"full_diag",rows[key]["full_four_diagnostic_not_independent"],flush=True)
    for k,row in rows.items():
        sm=rows[k.split(":")[0]+":SM"]
        row["cp_delta_vs_SM"]=row["cp_only_conditional_score"]-sm["cp_only_conditional_score"]
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":FILES,"script_sha256":sha(__file__),
       "sources":{"HFLAV":HFLAV,"MINUIT":PDF,"convention":CONV,"CERN_open_data":OPEN,"LHCb_ntupling":"https://opendata.cern/docs/lhcb-getting-started"},
       "notes":["JSON correlation fields are identities; not treated as physical covariance","CKM25 Fit 3b covariance separately transcribed from p.3, matching rounded values and FCN; Gaussian diagnostic only","x,y and x12,y12 not double counted; full four diagnostic not independent of long-distance calibration","CP phase is convention-dependent; direct comparison assumes compatible decay phase convention; no formal Charm likelihood","Gamma12 NP ignored; CP prediction conditional on native long-distance inputs; no refit","SM/P13 separate from Hawking H0/H+; identical EFT inputs for both by construction","CERN open data catalog reference only; no event files imported"],
       "fits":fits,"minuit":{"names":["x_percent","y_percent","qoverp","phi_rad"],"central":Y.tolist(),"sigma":S.tolist(),"corr":R.tolist(),"cov":C.tolist(),"corr_eigenvalues":np.linalg.eigvalsh(R).tolist(),"cp_cov":Ccp.tolist(),"chi2":FCN},
       "LD_constraints":constraints,"LD_yaml":snippets,"source_code":{"M12_u_SM":inspect.getsource(amp.M12_u_SM),"G12_u_SM":inspect.getsource(amp.G12_u_SM),"phi12":inspect.getsource(obs.phi12),"q_over_p":inspect.getsource(common.q_over_p)},"models":rows,"runtime_s":time.perf_counter()-t}
    for n,hsh in FILES.items():assert sha(ROOT/n)==hsh
    out=ROOT/("P20_5_7c_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("LD",constraints,snippets,flush=True)
    print("CORR_EIG",r["minuit"]["corr_eigenvalues"],"CP_ZERO",rows["native:SM"]["cp_zero_score"],flush=True)
    print("P20.5.7c PASS",out,sha(out),r["runtime_s"],flush=True)
if __name__=="__main__":main()
