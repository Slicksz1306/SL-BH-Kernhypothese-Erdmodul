import pathlib,sys,json,subprocess,hashlib,math
from eft import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P12_PHYSICAL_MATCHING_20261202_01"
Q=D.parent/"P12_REGRESSION_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def write(n,r):(D/n).write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
p12=load(P/"report.json");r12=load(Q/"p6_report.json")
assert p12["status"]==r12["status"]=="TECHNICAL_PASS" and r12["total_tests"]==389
assert p12["sigma_SL_project"]=="UNDEFINED"
for d in (P,Q):assert (d/"runner.exitcode").read_text().strip()=="0"
for n,h in p12["artifact_sha256"].items():assert sha(P/n)==h,n
for n,h in p12["source_sha256"].items():assert sha(R/n)==h,n
for n,s in r12["suites"].items():assert sha(Q/(n+".log"))==s["log_sha256"],n
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import ALPHA_BB,MIN_MASS
test=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_eft"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(test.stdout+test.stderr,encoding="utf-8")
print(test.stdout+test.stderr,flush=True)
assert test.returncode==0 and "Ran 32 tests" in test.stderr and "OK" in test.stderr
# Only a named synthetic fixture. No calibration to LHCb, no inferred SL coupling.
e=VectorEFT(50.,.3,-.4,.1+.2j,-.02+.03j,.5,-.2)
K=e.ordered_matrix()
herm=float(np.max(np.abs(K[np.ix_(CONJ,CONJ)]-K.conj())))
rank=int(np.linalg.matrix_rank(K))
assert rank==1 and herm<1e-15
coeffs={a+"*"+b:pack(e.coeff(a,b)) for i,a in enumerate(LABELS) for b in LABELS[i:]}
flavors={}
for q,lam in (("s",-.04),("d",-.008)):
 w=e.wet(q,.246,1/128,lam)
 flavors[q]={k:pack(v) if isinstance(v,complex) or isinstance(v,np.complexfloating) else v for k,v in w.items()}
cases=[];max_trace=0;max_quad=0
x,w=np.polynomial.legendre.leggauss(64)
for M in (30.,50.,100.):
 v=VectorEFT(M,e.gu,e.gd,e.gs,e.gb_d,e.gl,e.gr)
 for E in (1.,3.,5.,10.,13.,14.):
  r=(E/M)**2
  if r>.1:
   cases.append({"M_X_TeV":M,"sqrt_s_hat_TeV":E,"status":"EFT_GUARD_FAIL","s_over_M2":r});continue
  out=v.dijet(E)
  numeric=float(np.dot(w,1/(1+r*(1-x)/2)**2)/2)
  err=abs(numeric-out["exact_over_contact_integrated"]);max_quad=max(max_quad,err);assert err<1e-13
  for z in (-1,-.75,-.25,0,.25,.75,1):
   k=v.coeff("uR","dR").real
   err=abs(trace_check(E*E,z,k)/(k*k*E**4)-1)
   max_trace=max(max_trace,err);assert err<1e-12
  cases.append({"M_X_TeV":M,"sqrt_s_hat_TeV":E,"status":"TEST_FIXTURE",**out})
m=p12["kinematic_4D_reference"][0]["target_mass_kg"];assert m>=MIN_MASS
pair=[paired(m,ALPHA_BB,h) for h in ("H0","H+")]
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,
 "tests":32,"fixture_purpose":"TEST_FIXTURE","current_basis":list(LABELS),"coefficient_count":len(coeffs),
 "ordered_matrix_rank":rank,"hermiticity_residual":herm,"unique_coefficients_TeV^-2":coeffs,
 "fixture_parameters":{"M_X_TeV":50,"g_u":.3,"g_d":-.4,"g_bs":[.1,.2],"g_bd":[-.02,.03],"g_L":.5,"g_R":-.2},
 "flavor_tree_EW_matching_fixture":flavors,"flavor_input_scope":"v=.246 TeV, alpha=1/128, lambda_s=-.04, lambda_d=-.008 are rounded illustrative constants, not a fit; matching at EW scale neglects running; no low-scale BR prediction.",
 "parton_cases":cases,"valid_parton_cases":sum(x["status"]=="TEST_FIXTURE" for x in cases),
 "trace_crosschecks":7*sum(x["status"]=="TEST_FIXTURE" for x in cases),
 "max_trace_relative_error":max_trace,"max_propagator_quadrature_error":max_quad,
 "paired_reference_BH_mass_kg":m,"H0_Hplus":pair,
 "predictions_if_candidate_true":["rank-one current coefficient identities at tree matching scale","left muon current also couples to muon neutrino","nonzero flavor-changing quark current produces correlated DeltaF=2 operators","light-quark currents generate dijet contact amplitudes; distinct uR dR pure squared color-singlet piece has zero tree QCD interference"],
 "missing":["UV gauge completion and anomaly cancellation","SL microphysics to mediator/coefficients matching","SMEFT/WET RG evolution and hadronic/lifetime inputs","full partonic channels and SM interference, PDFs, acceptance and likelihood","H+ new-sector emission and H0 fundamental consistency"],
 "prior_P12_report_sha256":sha(P/"report.json"),"prior_regression_sha256":sha(Q/"p6_report.json"),
 "SL_specific_matching":"UNDEFINED","sigma_SL_project":"UNDEFINED","SL_exclusion":"UNDEFINED",
 "repo_unchanged":True,"scope":"Hypothetical gauge-invariant local operators under SM symmetries; not a new fundamental theory, not a UV-complete vector model or numerical BH production. Wilson coefficients arbitrary fixture only. No official experimental fit."}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
write("report.json",report)
print(json.dumps({k:v for k,v in report.items() if k not in ("unique_coefficients_TeV^-2","artifact_sha256","parton_cases")},indent=2),flush=True)
