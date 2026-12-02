import pathlib,sys,subprocess,hashlib,json,math
from balance import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P15_GR_MATCHING_20261202_03";Q=D.parent/"P15_REGRESSION_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
p=load(P/"report.json");q=load(Q/"p6_report.json")
assert p["status"]==q["status"]=="TECHNICAL_PASS" and q["total_tests"]==457
for d in (P,Q):assert (d/"runner.exitcode").read_text().strip()=="0"
for n,h in p["artifact_sha256"].items():assert sha(P/n)==h
for n,s in q["suites"].items():assert sha(Q/(n+".log"))==s["log_sha256"]
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,ALPHA_BB,MIN_MASS
from research.earth_accretion_20261019.earth_bounds import EARTH_AGE,HEAT_REFERENCE,EARTH_MASS
m=C*C*1e-21/(2*G);assert m/2>=MIN_MASS
t=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_balance"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(t.stdout+t.stderr,encoding="utf-8")
print(t.stdout+t.stderr,flush=True)
assert t.returncode==0 and "Ran 21 tests" in t.stderr and "OK" in t.stderr
cases=[];max_res=0;max_dt=0
for f in (1.,10.,100.):
 b=bounds(m,ALPHA_BB,C,EARTH_AGE,HEAT_REFERENCE,f)
 loss=f*ALPHA_BB/m**2;a=b["balance_a_kg^-1_s^-1"]
 # exact-balance case using j only, avoids roundoff in a*m*m; is a mathematical fixture
 scenarios=[("vacuum",0.,0.,0.,1e22),
 ("weak_accretion",b["H0_a_max_for_10pct_growth_kg^-1_s^-1"],0.,0.,1e22),
 ("subcritical_accretion",.999999*a,0.,0.,1e22),
 ("supercritical_accretion",1.000001*a,0.,0.,1e22),
 ("net_feed_exact_balance",0.,loss,0.,1e22),
 ("net_feed_reservoir_limited",0.,loss,0.,1e20),
 ("mixed_feed_below",.25*a,.25*loss/.95,.05,1e22),
 ("mixed_feed_above",.75*a,.5*loss/.95,.05,1e22)]
 for name,aa,g,e,res in scenarios:
  s=Scenario(m,ALPHA_BB,C,EARTH_AGE,aa,g,e,res,f)
  pair={}
  for h in ("H0","H+"):
   r=solve(s,h);r2=solve(s,h,rtol=1e-12)
   assert r["status"]==r2["status"],(name,f,h,r,r2)
   err=abs(r["elapsed_s"]/r2["elapsed_s"]-1) if r2["elapsed_s"] else 0.
   max_dt=max(max_dt,err);assert err<1e-6,(name,f,h,err)
   max_res=max(max_res,abs(r2["relative_ledger_residual"]));assert abs(r2["relative_ledger_residual"])<1e-8
   assert r2["gross_reservoir_used_kg"]<=res*(1+1e-9)
   pair[h]=r2
  cases.append({"name":name,"f":f,"a":aa,"gross_input_kg_s":g,"eps":e,"reservoir_kg":res,**pair})
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":21,"case_pairs":len(cases),
 "cases":cases,"reference_mass_kg":m,"earth_age_s":EARTH_AGE,"earth_mass_kg":EARTH_MASS,"heat_reference_W":HEAT_REFERENCE,
 "bounds":[{"f":f,**bounds(m,ALPHA_BB,C,EARTH_AGE,HEAT_REFERENCE,f)} for f in (1.,10.,100.)],
 "max_relative_ledger_residual":max_res,"max_relative_event_time_discrepancy":max_dt,
 "prior_P15_report_sha256":sha(P/"report.json"),"prior_regression_sha256":sha(Q/"p6_report.json"),
 "physical_Earth_history":"UNDEFINED","physical_accretion":"UNDEFINED","physical_merger_rate":"UNDEFINED","SL_specific_matching":"UNDEFINED","sigma_SL_project":"UNDEFINED","repo_unchanged":True,
 "scope":"Neutral nonrotating 4D scalar rest-energy ledger, prescribed a M^2 and constant gross mass-energy supply, fixed fractions. Merger channel is a synthetic averaged energy delivery ledger, not a physical merger model, no angular momentum/recoil/charge; not inferred from PREM. Shared finite reservoir not a measured accessible Earth mass. Stop at half/double mass, reservoir exhaustion, Earth age or numerical window; no evaporation endpoint or post-stop extrapolation. H0 zero Hawking by assumption; H+ constant-f BB not full greybody. Deposited power comparison to total present surface heat assumes steady transfer and no storage; does not establish historical heating bounds. Exact balance is repelling, not stable; no feedback mechanism derived."}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2),flush=True)
for r in cases:
 if r["f"]==1:print(r["name"],[(h,r[h]["status"],r[h]["elapsed_s"],r[h]["mass_kg"]) for h in ("H0","H+")],flush=True)
