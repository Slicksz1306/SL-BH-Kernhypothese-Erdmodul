import csv,hashlib,json,math,pathlib,subprocess,sys
from transition import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P8_GW_SCALING_20261202_01"
W=D.parent/"P8_GW_WAVEFORM_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def write(n,o):(D/n).write_text(json.dumps(o,indent=2,allow_nan=False)+"\n",encoding="utf-8")
head=git("rev-parse","HEAD")
assert head=="1475605289013e25ef443f7d7540eee8af8590e4" and not git("status","--porcelain")
p=load(P/"report.json");w=load(W/"waveform_report.json")
assert p["status"]=="TECHNICAL_PASS" and w["status"]=="NR_TEMPLATE_SCALED"
for d in (P,W):assert (d/"runner.exitcode").read_text().strip()=="0"
for name,h in p["artifact_sha256"].items():assert sha(P/name)==h
assert sha(P/"report.json")==w["prior_report_sha256"]
assert sha(W/"gwosc_nr_waveform.txt")==w["source_sha256"]
assert sha(W/"scaled_waveform.csv")==w["scaled_sha256"]
sys.path[:0]=[str(P),str(R)]
from paired import orbit,Constants
from research.hplus_hzero_20261019.model import G,C,ALPHA_BB,MIN_MASS
k=Constants(G,C,ALPHA_BB,MIN_MASS)
m1=p["source"]["scaled"]["m1_kg"];m2=p["source"]["scaled"]["m2_kg"]
# Check every waveform sample against original template via independent formula.
original=[tuple(map(float,l.split())) for l in (W/"gwosc_nr_waveform.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
with (W/"scaled_waveform.csv").open(newline="") as f:scaled=list(csv.DictReader(f))
assert len(original)==len(scaled)==3440
z=p["source"]["redshift"];Msource=(p["source"]["m1_Msun"]+p["source"]["m2_Msun"])*1.988409870698051e30
factor=(m1+m2)/(Msource*(1+z));peak=max(abs(h) for t,h in original)
max_time_error=0.;max_shape_error=0.
for (t,h),row in zip(original,scaled):
 assert float(row["original_time_detector_s"])==t
 expected=(t-original[0][0])*factor
 max_time_error=max(max_time_error,abs(float(row["relative_time_s"])-expected))
 max_shape_error=max(max_shape_error,abs(float(row["normalized_projected_NR_strain"])-h/peak))
assert max_time_error<1e-39 and max_shape_error<1e-14
# Sensitivity scan and independent checks of earlier solver.
rows=[];cross=[];max_err=0.
for f in (1.,10.,100.):
 for lam in (1,3):
  b=boundary(m1,m2,G,C,ALPHA_BB,f,n=64,lam=lam)
  b2=boundary(m1,m2,G,C,ALPHA_BB,f,n=128,lam=lam)
  assert math.isclose(b["a_crit_m"],b2["a_crit_m"],rel_tol=1e-12)
  rows.append({"f":f,**b2,"sensitivity_only":lam!=1})
  if lam==1:
   for a in (b["a_crit_m"]*.999999,b["a_crit_m"]*1.000001,b["a_crit_m"]*.9,b["a_crit_m"]*1.1,1e-15):
    i=independent_event(a,m1,m2,G,C,ALPHA_BB,f,n=64)
    old=orbit(m1,m2,a,k,"H+",f=f,n=512)
    assert i["status"]==old["status"],(f,a,i,old)
    err=abs(i["t_s"]/old["t_s"]-1);max_err=max(max_err,err);assert err<1e-7
    cross.append({"f":f,"a0_m":a,"independent":i,"prior":old,"relative_time_error":err})
test=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_transition"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(test.stdout+test.stderr,encoding="utf-8")
assert test.returncode==0 and "Ran 14 tests" in test.stderr and "OK" in test.stderr,test.stderr
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":14,
   "waveform_samples_verified":len(original),"max_time_absolute_error_s":max_time_error,"max_normalized_shape_error":max_shape_error,
   "thresholds":rows,"independent_solver_crosschecks":len(cross),"max_relative_event_time_error":max_err,
   "crosschecks":cross,"prior_report_sha256":sha(P/"report.json"),"waveform_report_sha256":sha(W/"waveform_report.json"),
   "scope":"threshold between reaching weak-field cutoff and stopping at half mass, not merger versus evaporation; lambda=1 no-thrust adiabatic reference, lambda=3 artificial sensitivity of expansion coefficient, not asserted physical alternative; numerical guard not precision on nature",
   "physical_merger_in_earth":"UNDEFINED","H0_physical_closure":"OPEN","Hplus_strong_field":"OPEN","sigma_SL_project":"UNDEFINED","repo_unchanged":True}
r["artifact_sha256"]={x.name:sha(x) for x in sorted(D.iterdir()) if x.is_file() and x.name not in ("report.json","runner.exitcode")}
write("report.json",r)
print(json.dumps({a:b for a,b in r.items() if a!="crosschecks"},indent=2),flush=True)
