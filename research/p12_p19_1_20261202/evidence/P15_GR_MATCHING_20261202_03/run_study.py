import pathlib,sys,subprocess,hashlib,json,math
from matching_gr import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P14_QCD_RUNNING_20261202_01"
Q=D.parent/"P14_REGRESSION_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
p=load(P/"report.json");q=load(Q/"p6_report.json")
assert p["status"]==q["status"]=="TECHNICAL_PASS" and q["total_tests"]==439
assert p["SL_specific_matching"]=="UNDEFINED"
for d in (P,Q):assert (d/"runner.exitcode").read_text().strip()=="0"
for n,h in p["artifact_sha256"].items():assert sha(P/n)==h
for n,s in q["suites"].items():assert sha(Q/(n+".log"))==s["log_sha256"]
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,HBAR,EV,ALPHA_BB,MIN_MASS
test=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_matching_gr"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(test.stdout+test.stderr,encoding="utf-8")
print(test.stdout+test.stderr,flush=True)
assert test.returncode==0 and "Ran 18 tests" in test.stderr and "OK" in test.stderr
rows=[pair(r,M,G,C,HBAR,EV,ALPHA_BB,MIN_MASS) for r in (1e-22,1e-21,1e-20) for M in (30.,50.,100.)]
g=[{"E_TeV":E,**gravity(E,G,C,HBAR,EV)} for E in (13.,14.,30.,50.,100.)]
audit=[
 {"id":"GR_TREE","status":"DERIVED_REFERENCE","result":"Minimal 4D Einstein gravity gives universal stress-energy coupling to massless spin-2 metric perturbations. Exchange has a massless pole; not the P13 heavy-vector current-current contact term."},
 {"id":"FLAVOR","status":"NOT_DERIVED","result":"Tree-level minimal gravitational vertex for free mass eigenfields is flavor diagonal. SM flavor-changing effects and loops not excluded; no independent P13 flavor-changing spin-1 coupling derived."},
 {"id":"H0","status":"ASSUMPTION","result":"Hawking term zero by stipulation; not a derivation from GR plus QFT or a detailed-balance-consistent completion."},
 {"id":"HPLUS","status":"CONDITIONAL_THERMAL_REFERENCE","result":"If a real massive vector exists and propagates in the BH geometry, semiclassical emission is in principle possible. Actual Proca greybody factors, sector consistency, total mass/spin evolution and deposition remain unresolved."},
 {"id":"SL_MEDIATOR","status":"UNDEFINED","result":"No microscopic matching law relating BH mass, spin, charge or horizon to P13 mediator parameters; no collider prediction or SL exclusion."}]
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":18,
 "gravity_power_counting":g,"thermal_cases":rows,"thermal_cases_count":len(rows),
 "max_series_relative_error":max(x["independent_series_relative_error"] for x in rows),
 "matching_audit":audit,"prior_P14_report_sha256":sha(P/"report.json"),"prior_regression_sha256":sha(Q/"p6_report.json"),
 "theory_sha256":sha(R/"THEORIE.md"),"SL_specific_matching":"UNDEFINED","sigma_SL_project":"UNDEFINED","SL_exclusion":"UNDEFINED",
 "repo_unchanged":True,"scope":"Ideal flat-space isotropic thermal flux per polarization. Same hypothetical surface area for massive vector and massless reference. No BH greybody factors, no actual vector emission or energy deposition. Do not add ideal flux to the previous BB reference as physical power. All mediator masses are P13 fixture values; not detected particles. Gravity coupling is reference power counting, not a production cross section."}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2),flush=True)
