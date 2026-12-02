import pathlib,sys,subprocess,hashlib,json,math,itertools
from decision import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
prior={}
for n in ("P16_LONG_TERM_BALANCE_20261202_01","P17_GEOPHYSICAL_REFERENCE_20261202_01"):
 p=D.parent/n;r=load(p/"report.json")
 assert r["status"]=="TECHNICAL_PASS" and (p/"runner.exitcode").read_text().strip()=="0"
 for k,h in r["artifact_sha256"].items():assert sha(p/k)==h,k
 prior[n]=sha(p/"report.json")
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,ALPHA_BB,MIN_MASS
from research.earth_accretion_20261019.earth_bounds import EARTH_AGE,HEAT_REFERENCE,density
t=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_decision"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(t.stdout+t.stderr,encoding="utf-8")
print(t.stdout+t.stderr,flush=True)
assert t.returncode==0 and "Ran 20 tests" in t.stderr and "OK" in t.stderr
m=C*C*1e-21/(2*G)
# Generous 49 TW screen is an explicitly chosen sensitivity case, not a 95% limit.
Q=49e12
envelopes=[{"f":f,"eta":eta,**bounds(ALPHA_BB,C,EARTH_AGE,Q,f,eta)} for f,eta in itertools.product((1.,10.,100.),(0.,1e-8,1e-6,1e-3,1.))]
rows=[]
for mass,f,eta in itertools.product((m,1e9,1e10,1e11,1e12),(1.,10.,100.),(0.,1e-8,1e-6,1e-3,1.)):
 rows.append({"mass_kg":mass,"f":f,"eta":eta,**{v:point(mass,ALPHA_BB,C,EARTH_AGE,Q,f,eta,v,MIN_MASS) for v in ("H0","H+")}})
geo=[{"R_m":r,**compensation(m,r,density(0),density(r))} for r in (1.,10.,100.,1000.,10000.)]
# Verify actual archived P5 MC intervals before applying the predeclared rule.
p5=R/"research/cms_exo_24_011_p4_1000_20261202/evidence/add-tev-p5-1000-20261202-01/p5_report.json"
cms=load(p5)
assert cms["robust_crossing_bracket_GeV"] is None
# Keep published result as prior; no reconstructed or guessed interval fields.
matrix=R/"research/p8_p10_gw150914_20261202/evidence/P8_P9_FALSIFICATION_20261202_01/falsification_matrix.json"
fmat=load(matrix)
assert len(fmat["matrix"])==8 and not fmat["SL_hypothesis_falsifiable_as_full_model"]
protocol={"status":"DRAFT_FOR_REVIEW_NOT_PREREGISTERED","future_data_not_used":True,
 "H0":"Hawking term zero by stipulation; must still test formation, supply, material response, independent signatures.",
 "Hplus":"Separate vacuum half-mass domain screen and conditional steady heat cap; outside window is not a physical exclusion.",
 "CMS":"Require derived signal model, validated likelihood, independent MC convergence and predeclared pointwise/simultaneous decision. Upper CLs MC envelope below .05 is necessary for robust nominal exclusion at that point; not a model-wide proof.",
 "LHCb":"Require derived complex coefficients, scale running, lifetime, correlations and likelihood; no physical SL limit.",
 "geophysics":"Reject negative density compensation as internal inconsistency; small-perturbation guard is not a measured bound. Need EOS and joint data.",
 "family_rejection":"Specify parameter domain and nuisance models before unblinding; reject all allowed points under validated statistical procedure. Do not equate missing signatures with H0 confirmation."}
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":20,"pair_count":len(rows),
 "reference_present_mass_kg":m,"heat_screen_W":Q,"earth_age_s":EARTH_AGE,
 "reference_f_bounds":max_f(m,ALPHA_BB,C,EARTH_AGE,Q,1.),
 "reference_Hplus_heat_eta_cap_f1":Q*m*m/(ALPHA_BB*C*C),
 "reference_point_f1_eta1":point(m,ALPHA_BB,C,EARTH_AGE,Q,1,1,"H+",MIN_MASS),
 "envelopes":envelopes,"pairs":rows,"compensation":geo,
 "Hplus_age_window_pass_count":sum(x["H+"]["age_window_status"]=="WITHIN_REFERENCE" for x in rows),
 "Hplus_heat_exceed_count":sum(x["H+"]["heat_status"]=="EXCEEDS_ASSUMED_BUDGET" for x in rows),
 "CMS":{"nominal_bracket_GeV":cms["nominal_crossing_bracket_GeV"],"robust_bracket_GeV":None,"status":"INCONCLUSIVE_MC","source_sha256":sha(p5)},
 "matrix_sha256":sha(matrix),"protocol":protocol,"prior_reports":prior,
 "sigma_SL_project":"UNDEFINED","SL_exclusion":"UNDEFINED","repo_unchanged":True,
 "scope":"Conditional analytic vacuum and steady heat screens only. Present mass distinct from formation mass. f and eta are synthetic sensitivity parameters, eta is fraction appearing as current steady surface heat. No accretion, radiation feedback or thermal storage; no statistical confidence assigned to 49 TW. Formal backward initial mass outside half window is diagnostic only. No novel detector fit. A passing screen is not experimental support."}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in ("pairs","protocol","artifact_sha256")},indent=2),flush=True)
