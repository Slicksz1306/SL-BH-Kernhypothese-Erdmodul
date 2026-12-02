import csv,hashlib,itertools,json,math,pathlib,subprocess,sys
from reference import *
D=pathlib.Path(__file__).resolve().parent
R=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex\bh-hpair-20261019")
PRE=D.parent/"P8_MERGER_REFERENCE_20261202_01"
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):(D/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf-8")
head=git("rev-parse","HEAD")
assert head=="1475605289013e25ef443f7d7540eee8af8590e4" and not git("status","--porcelain")
prior=json.loads((PRE/"report.json").read_bytes());assert prior["status"]=="TECHNICAL_PASS"
assert (PRE/"runner.exitcode").read_text().strip()=="0"
for name,digest in prior["artifact_sha256"].items():assert sha(PRE/name)==digest,name
for name in ("cms_exo_24_011_20261202","cms_exo_24_011_p4_750_20261202","cms_exo_24_011_p4_1000_20261202"):
 subprocess.run([sys.executable,"-B",str(R/"research"/name/"verify_bundle.py")],cwd=R,check=True)
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,MIN_MASS,ALPHA_BB,YEAR
from research.earth_accretion_20261019.earth_bounds import density,EARTH_AGE,HEAT_REFERENCE
k=Constants(G,C,MIN_MASS,ALPHA_BB,YEAR,density(0))
p=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_reference"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(p.stdout+p.stderr,encoding="utf-8")
if p.returncode:print(p.stdout+p.stderr);raise SystemExit(p.returncode)
assert "Ran 25 tests" in p.stderr and "OK" in p.stderr
m=prior["mass_for_1zm_kg"]
rg=G*(2*m)/C**2
captures=[]
for a,q,v in itertools.product((.1,1,1e3,m,1e9,1e12),(0.5,1),(1,10,100,1000,1e4,1e5,1e6)):
 if a*q<MIN_MASS:continue
 r=capture(a,a*q,v,k);captures.append({"m_large_kg":a,"q":q,"v_m_s":v,**r})
with (D/"capture_grid.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=captures[0]);w.writeheader();w.writerows(captures)
orbits=[inspiral(m,m,a,100*rg,k) for a in (1000*rg,1e-15,1e-12,1e-9,1e-6,1e-3)]
th=vacuum_half(m,k)
a_eq=rg*(100**4+th*256*C*.25/(5*rg))**.25
p8={"status":"CONDITIONAL_REFERENCE_COMPLETE","physical_status":"UNDEFINED",
    "prior_report_sha256":sha(PRE/"report.json"),"capture_cases":len(captures),
    "capture_guard_pass":sum(r["status"]=="REFERENCE_ONLY" for r in captures),
    "capture_examples_1zm":[{"v_m_s":v,**capture(m,m,v,k)} for v in (1,100,1e3,1e4,1e6)],
    "circular_examples_1zm":orbits,"Hplus_constant_f_BB_half_mass_time_s":th,
    "H0_vacuum_no_other_flux_mass_at_earth_age_kg":vacuum_mass(m,EARTH_AGE,k,variant="H0"),
    "Hplus_vacuum_mass_at_earth_age_kg":vacuum_mass(m,EARTH_AGE,k),
    "circular_initial_separation_equal_initial_Hplus_half_time_m":a_eq,
    "crossing_time_caveat":"Fixed-mass inspiral versus separate constant-f BB time is a timescale diagnostic, not coupled evolution.",
    "recoil_examples":[recoil_ledger(2*m,.048,b,k) for b in (0,1e-4,.001,.01,.05)],
    "population_merger_rate":"UNDEFINED","material_capture":"UNDEFINED","spin_evolution":"UNDEFINED",
    "repeated_mergers":"UNDEFINED: missing binary population, spin vectors, orbital angular momentum, remnant map and transport",
    "long_term_coupled_evolution":"UNDEFINED",
    "conditional_heat_budget_W":HEAT_REFERENCE}
# Last recoil beta .05 is barely compatible: .05*.952=.0476 <= .048.
write("p8_report.json",p8)
obs=json.loads((D/"lhcb_inputs.json").read_bytes())
rows={}
for key,row in obs["observables"].items():
 r=amplitude_ratio(row["central"],row["sm_central"],*row["errors_stat_lo_hi_sys_lo_hi"])
 rows[key]={**row,**r}
p9={"status":"PUBLISHED_SUMMARY_REFERENCE_COMPLETE","scientific_status":"PARTIAL",
    "source_sha256":sha(D/"lhcb_inputs.json"),"observables":rows,
    "ratio_of_central_branching_fractions":rows["Bd"]["central"]/rows["Bs"]["central"],
    "reported_ratio":obs["reported_ratio"],"ratio_not_independent_of_branching_fractions":True,
    "full_likelihood":"SOURCE_NOT_ACQUIRED","full_article":"SOURCE_NOT_ACQUIRED",
    "SL_Wilson_coefficient_matching":"UNDEFINED","SL_exclusion":"UNDEFINED",
    "statistical_scope":"One-at-a-time fixed SM normalization and same lifetime acceptance; no correlated fit, no official confidence limits. Complex phases and scalar operators not constrained by this toy map alone.",
    "significance_is_decay_evidence_not_BSM":True}
write("p9_report.json",p9)
matrix=[
 {"id":"F-CLASSICAL","model":"neutral isolated 4D Kerr classical branch","prediction":"Af >= A1+A2 under classical area theorem assumptions","observable":"GW inspiral/ringdown area posterior","reject_if":"incompatible with area law after waveform and systematic validation","status":"REFERENCE_TESTABLE","SL_specific":False},
 {"id":"F-ENERGY","model":"specified closed-system reference","prediction":"E_initial + E_external = E_final + E_escape; four-momentum conserved","observable":"ledger residual and all physical fluxes","reject_if":"nonzero residual beyond declared numerical tolerance or observed energy budget","status":"CONDITIONAL_TESTABLE","SL_specific":False},
 {"id":"F-EARTH-MASS","model":"central 4D SL with specified mass profile and compensation","prediction":"delta_g(r)=G*[M_BH+delta_M_matter(<r)]/r^2 in Newtonian limit","observable":"gravimetry, normal modes and moment of inertia with covariance","reject_if":"predeclared joint Earth-data test rejects all allowed parameter points","status":"BLOCKED_MODEL_AND_DATA","missing":"mass prior, compensation profile, EOS, full response and covariance"},
 {"id":"F-EARTH-HEAT","model":"specified core energy deposition history","prediction":"P_dep=eta_H*P_H+integral(eta_GW*E_GW*dGamma)+P_other, with transport and ordinary heat sources","observable":"heat flow and thermal history","reject_if":"predicted total heat violates independently established budgets within model uncertainty","status":"BLOCKED_MODEL_AND_DATA","missing":"deposition, capture, population, thermal transport and heat allocation"},
 {"id":"F-LIFETIME","model":"H0/H+ with specified mass, capture, merger, spin and flux law","prediction":"survival and trajectory until Earth age within model domain","observable":"Earth age and independent mass/heat constraints","reject_if":"no viable history within declared initial/boundary parameter domain","status":"BLOCKED_MODEL","missing":"coupled evolution and initial conditions; H0 physical derivation"},
 {"id":"F-CMS","model":"SL production/decay matched to collider theory","prediction":"s_i=L*integral(dsigma_SL/dPhi*BR*A_i*eff_i dPhi)","observable":"CMS binned likelihood with nuisance parameters","reject_if":"predeclared CLs <0.05, MC uncertainty controlled, valid model and likelihood","status":"BLOCKED_MATCHING","missing":"sigma_SL_project, final states, acceptance, theory uncertainty, exact CMS convention"},
 {"id":"F-LHCB","model":"SL effective interactions matched to b->q mu mu operators","prediction":"BR(Bd), BR(Bs), effective lifetime from common Wilson coefficients and hadronic inputs","observable":"correlated LHCb likelihood and SM theory covariance","reject_if":"predeclared likelihood-ratio test excludes parameter domain after nuisance profiling","status":"BLOCKED_MATCHING_AND_LIKELIHOOD","missing":"gauge-consistent UV/EFT matching, operator basis, running, phases, correlations, likelihood"},
 {"id":"F-INFORMATION","model":"proposed information exchange","prediction":None,"observable":None,"reject_if":None,"status":"UNDEFINED","missing":"operational definition, measurable channel, causality and dynamics"}
]
review={"status":"SPECIFICATION_AUDIT_COMPLETE","scientific_status":"PARTIAL","SL_hypothesis_falsifiable_as_full_model":False,
        "matrix":matrix,"rule":"Freeze model, parameter domains, nuisance priors, likelihood and test thresholds before inspecting new data. No post-hoc retuning as confirmation. Distinguish parameter exclusion from rejection of a specified hypothesis family.",
        "future_data_gate":"2030/2031 is a planning window, not a confirmed release date or proof. New data cannot fix missing model-to-observable mapping.",
        "P8_physical_closure":"OPEN","P9_physical_closure":"OPEN","sigma_SL_project":"UNDEFINED"}
write("falsification_matrix.json",review)
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,
        "tests":25,"P8":p8,"P9":p9,"falsification_matrix_rows":len(matrix),"full_SL_closure":"OPEN",
        "repo_unchanged":True,"artifact_sha256":{p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}}
write("report.json",result)
print(json.dumps(result,indent=2,allow_nan=False),flush=True)
