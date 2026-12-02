"""P20.6f: conditional perturbativity and restricted J=1 annihilation audit."""
import hashlib,json,math,time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from ckmutil import ckm
import P20_5_6b_phase_profile as b
ROOT=Path(__file__).resolve().parent
E="P20_6e_20261202T124802844324Z.json"
EH="1fe510ccc9375e1f69b00d5f3046b53754d8d473ef0c8437e2ead0ce1cf55382"
A="P20_5_7h_20261202T120628321365Z.json"
AH="05e669524174ae85b35aae9889d3e6835811f02afbb44f8c5940e7a1f49eb766"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(n,h):
    assert sha(ROOT/n)==h,n
    return json.loads((ROOT/n).read_text(encoding="utf-8"))
def main():
    start=time.perf_counter();e=load(E,EH);a=load(A,AH)
    inputs={**a["inputs"],**e["inputs"],E:EH,A:AH,"P20_6e_toy_grid.py":e["script_sha256"],"P20_5_7h_final_audit.py":a["script_sha256"]}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    assert e["status"]==a["status"]=="TECHNICAL_PASS"
    find=lambda prefix:next(n for n in inputs if n.startswith(prefix) and n.endswith(".json"))
    f=load(find("P20_6b_"),inputs[find("P20_6b_")]);d=load(find("P20_6d_"),inputs[find("P20_6d_")])
    eft=load(find("P20_5_2_full_"),inputs[find("P20_5_2_full_")]);ck=load(find("P20_5_3b_"),inputs[find("P20_5_3b_")])
    assert {k:list(v) for k,v in b.base.MAP.items()}==eft["mapping"]
    assert all(b.base.version(k)==v for k,v in eft["versions"].items())
    import flavio
    assert sha(Path(flavio.__file__).parent/"functions.py")==eft["patch_sha256"]
    assert sha(ROOT/"requirements-lock.txt")==eft["lock_sha256"]
    V=ckm.ckm_tree(*(ck["new_CKM"][k] for k in ("Vus","Vub","Vcb","gamma")))
    assert np.allclose(V@V.conj().T,np.eye(3),atol=1e-12)
    G=b.base.G
    assert all(abs(complex(G[k]).imag)<1e-15 for k in ("uR","dR","L2","muR"))
    # J=1 helicity projection M=C*s*(1 +/- cos(theta)); 1/(32*pi) integral.
    u,w=np.polynomial.legendre.leggauss(16)
    for h in (-1,1):
        assert abs(np.sum(w*(1+h*u)**2/2)/(32*math.pi)-1/(24*math.pi))<1e-15
    points=[]
    for key,v in a["points"].items():
        points.append((key,int(key.split(":")[1]),np.array(v["couplings"]),v["coefficients_GeV_minus2"],None))
    for name,row in f["results"].items():
        for label,v in row["branches"].items():
            q=v["refit"];assert v["success"]
            points.append((name+":200:"+label,200,np.array(q["couplings"]["g_bd"]+q["couplings"]["g_bs"]),None,q["metrics"]))
    assert len(points)==21 and set(k for k,*_ in points)==set(e["point_order"][1:])
    rows={}
    for key,m,x,arch,oldmet in points:
        gd,gs=complex(*x[:2]),complex(*x[2:])
        Q=np.array([[0,0,gd],[0,0,gs],[gd.conjugate(),gs.conjugate(),0]],complex)
        U=V@Q@V.conj().T
        eig=np.linalg.eigvalsh(Q);r=float(np.linalg.norm(Q,2))
        assert np.allclose(eig,[-r,0,r],atol=1e-12)
        assert np.allclose(np.linalg.eigvalsh(U),eig,atol=1e-12)
        assert np.allclose(np.linalg.norm(Q,"fro")**2,np.linalg.norm(U,"fro")**2,atol=1e-12)
        # Color-singlet annihilation basis in flavor eigenstates, both up/down doublet members.
        # Full s-channel-only rank-one matrix; elastic crossed diagrams NOT included.
        quarks=np.sqrt(3)*np.array([*eig,*eig,G["uR"].real,G["dR"].real],float)
        leptons=np.array([G["L2"].real,G["L2"].real,G["muR"].real],float)
        current=np.concatenate([quarks,leptons]);K=np.outer(current,current)/(24*math.pi)
        width=float(current@current/(24*math.pi))
        width2=float((3*(abs(G["uR"])**2+abs(G["dR"])**2+2*np.trace(Q@Q).real)+2*abs(G["L2"])**2+abs(G["muR"])**2)/(24*math.pi))
        assert abs(width-width2)<1e-14
        assert np.allclose(np.linalg.eigvalsh(K),[0.]*(len(current)-1)+[width],atol=1e-14)
        # Disjoint q-qbar -> lepton-antilepton block has no same-mediator crossed diagram.
        block=np.outer(leptons,quarks)/(24*math.pi)
        sigma=float(np.linalg.svd(block,compute_uv=False)[0]);assert abs(sigma-np.linalg.norm(quarks)*np.linalg.norm(leptons)/(24*math.pi))<1e-14
        gmax=max(r,*map(abs,(G["uR"],G["dR"],G["L2"],G["muR"])))
        proxy=gmax*gmax/(4*math.pi)
        q=(13.6/m)**2
        if oldmet is not None:
            assert abs(width-oldmet["massless_fermion_tree_width_over_mass"])<1e-12
            assert abs(proxy-oldmet["max_g2_over_4pi"])<1e-12
        if arch is not None:
            assert all(abs(v-complex(*arch[k]))<1e-25 for k,v in b.coeffs(x,m).items())
        currents=dict(G,Q13=gd,Q31=gd.conjugate(),Q23=gs,Q32=gs.conjugate())
        actual=b.coeffs(x,m)
        assert len(actual)==24 and all(abs(actual[k]+currents[u]*currents[v]/((1000*m)**2*(2 if u==v else 1)))<1e-24 for k,(u,v) in b.base.MAP.items())
        cohash=hashlib.sha256(json.dumps({k:[v.real,v.imag] for k,v in actual.items()},sort_keys=True).encode()).hexdigest()
        rows[key]={"mass_TeV":m,"abs_g_bd":abs(gd),"abs_g_bs":abs(gs),"GQ_eigenvalues":eig.tolist(),"GQ_norm":r,
        "max_g2_over_4pi":proxy,"fermionic_width_over_mass":width,"fermionic_width_TeV":width*m,
        "s_channel_contact_J1_norm_13p6":width*q,"disjoint_q_lepton_J1_block_norm_13p6":sigma*q,
        "s_channel_tree_propagator_J1_norm_13p6":width*q/(1-q),
        "relative_contact_propagator_deviation_to_contact":q/(1-q),
        "contact_formal_half_crossing_E_over_M":math.sqrt(.5/width),
        "g_bs_domain_linear_extrapolation_TeV":m/abs(gs),
        "H0_coefficient_hash":cohash,"Hplus_coefficient_hash":cohash}
        assert proxy<1 and max(abs(gd),abs(gs))<=1 and q<1
        print("POINT",key,"norm",r,"alpha",proxy,"width",width,"a1",width*q,"offblock",sigma*q,"domain",m/abs(gs),flush=True)
    # Recompute observed score vector for 14 runs, including the truncated old expanded samples.
    old=load(find("P20_5_7f_corrected_"),inputs[find("P20_5_7f_corrected_")])
    from P20_6e_toy_grid import prepare,setup
    order,mass,core,expanded=prepare(old,d)
    assert order==e["point_order"]
    y=np.asarray(d["experiment"]);err=np.asarray(d["experiment_sigma"]);maxerr=0.;n=0
    for run in e["runs"]:
        label=run["label"];draw=core if label.startswith("core:") else expanded
        *_,so,qo=setup(draw,label,y,err)
        for j,key in enumerate(order[1:],1):
            maxerr=max(maxerr,abs(so[0]-so[j]-run["models"][key]["T_observed"]));n+=1
        assert abs(run["observed_T_global"]-max(so[0]-so[1:]))<1e-10
    assert n==294 and maxerr<1e-10
    summary={"global_p_range":[min(v["global_p_SM"]["p"] for v in e["runs"]),max(v["global_p_SM"]["p"] for v in e["runs"])],
       "max_power":max(z["global_power"] for v in e["runs"] for z in v["models"].values()),
       "max_200_power":max(v["mass_groups"]["200"]["max_global_power"] for v in e["runs"]),
       "counts":e["counts"],"old_counts":load(find("P20_5_7g_"),inputs[find("P20_5_7g_")])["counts"]}
    result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),"points":rows,
    "scope":["21 fixed points, no new fitting; width is massless fermionic tree-level estimate for specified vector currents; no invisible or additional channels",
    "massless J=1 s-channel contact diagnostic in normalized color singlets, eigenbasis of hermitian current; rank-one annihilation term only; disjoint quark-lepton block has no same-mediator crossed diagram",
    "full scattering matrix including t/u channels, SM interactions, vector longitudinal modes and UV gauge/anomaly completion NOT computed; no full unitarity claim",
    "formal contact half-crossing beyond M is outside EFT validity, NOT a physical cutoff; g_bs=1 linear extrapolation is arbitrary fit domain only",
    "propagator comparison below pole is tree-level zero-width s-channel only; no collider cross-section limit",
    "H0/H+ share coefficient map by construction; not physical evidence"],
    "source":"https://doi.org/10.1007/JHEP09(2023)134","recomputed_observed_T":n,"max_T_error":maxerr,"statistics":summary,
    "blockers":a["blockers"]+["Full coupled-channel scattering and consistent UV completion not derived","200 TeV expanded covariance only 64 draws; unequal mass/sign grid"],
    "runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    out=ROOT/("P20_6f_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("AUDIT",len(inputs),"inputs",n,"observed T",maxerr,"stats",summary,flush=True)
    print("P20.6f PASS",out,sha(out),result["runtime_s"],flush=True)
if __name__=="__main__":main()
