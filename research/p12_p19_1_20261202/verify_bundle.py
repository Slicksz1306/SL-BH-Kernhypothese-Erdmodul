"""Verify the archive and rerun 162 portable reference tests (not full local 521)."""
import csv,hashlib,json,math,pathlib,re,subprocess,sys
D=pathlib.Path(__file__).resolve().parent
E=D/"evidence"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def require(x,msg):
 if not x:raise RuntimeError(msg)
m=load(D/"manifest.json")
actual={p.relative_to(D).as_posix() for p in D.rglob("*") if p.is_file() and p!=D/"manifest.json" and "__pycache__" not in p.parts}
require(actual==set(m["files"]),"file set")
for n,v in m["files"].items():
 p=D/n
 require(not p.is_symlink() and p.resolve().is_relative_to(D) and sha(p)==v["sha256"] and p.stat().st_size==v["bytes"],n)
def orig(d,n):return m["files"]["evidence/"+d+"/"+n]["source_sha256"]
for name,h in m["prior_manifests"].items():require(sha(D.parent/name/"manifest.json")==h,name)
for name,n in m["study_counts"].items():
 r=load(E/name/"report.json")
 require(r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==n,name)
 require((E/name/"runner.exitcode").read_text().strip()=="0",name)
 for f,h in r["artifact_sha256"].items():require(orig(name,f)==h,name+"/"+f)
for name,n in m["regression_counts"].items():
 r=load(E/name/"p6_report.json")
 require(r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["head"]==m["base_commit"],name)
 require(r["total_tests"]==n==sum(s["count"] for s in r["suites"].values()),name)
 require(all(s["status"]=="PASS" and s["exitcode"]==0 for s in r["suites"].values()),name)
 require(all(g["status"]=="PASS" for g in r["gates"].values()),name)
 require((E/name/"runner.exitcode").read_text().strip()=="0",name)
 for f,s in r["suites"].items():require(orig(name,f+".log")==s["log_sha256"],name+"/"+f)
a="P19_CRITICAL_AUDIT_20261202_01";c="P19_1_CORRECTION_20261202_01"
audit=load(E/a/"audit_report.json");fix=load(E/c/"report.json")
require(audit["status"]=="AUDIT_COMPLETE_FINDINGS_OPEN" and len(audit["findings"])==8,"audit")
for name,h in audit["prior_reports"].items():require(orig(name,"report.json")==h,name)
require(fix["audit_sha256"]==orig(a,"audit_report.json") and fix["prior_report_sha256"]==orig("P16_LONG_TERM_BALANCE_20261202_01","report.json"),"correction links")
for f,h in fix["artifact_sha256"].items():require(orig(c,f)==h,c+"/"+f)
require(fix["status"]=="TECHNICAL_PASS" and fix["corrected_tests"]==32 and fix["additional_tests"]==11 and fix["prior_P16_pairs_revalidated"]==24 and fix["prior_P16_outcomes_unchanged"],"correction status")
require(fix["max_relative_event_time_change"]<1e-7 and fix["max_relative_ledger_residual"]<1e-8,"correction tolerances")
require(fix["counterexample"]["status"]=="DOUBLE_MASS_STOP" and math.isclose(fix["counterexample"]["elapsed_s"],fix["independent_quadrature_time"],rel_tol=1e-10),"counterexample")
w=audit["waveform"]
raw=D.parent/"p8_p10_gw150914_20261202/evidence/P8_GW_WAVEFORM_20261202_01/gwosc_nr_waveform.txt"
require(sha(raw)==w["source_sha256"] and sha(E/c/"corrected_waveform.csv")==sha(E/a/"corrected_waveform.csv")==w["corrected_sha256"],"wave bytes")
samples=[tuple(map(float,l.split())) for l in raw.read_text().splitlines() if l.strip() and not l.startswith("#")]
with (E/c/"corrected_waveform.csv").open(newline="") as stream:rows=list(csv.DictReader(stream))
require(len(samples)==len(rows)==3440==fix["waveform_samples_verified"],"wave count")
mass=load(D.parent/"p8_p10_gw150914_20261202/evidence/P8_GW_SCALING_20261202_01/report.json")["source"]["scaled"]["total_mass_kg"]
factor=mass/(74.6*1.988409870698051e30)
require(math.isclose(factor,w["corrected_time_scale"],rel_tol=1e-14),"mass scale")
peak=max(abs(h) for t,h in samples)
for (t,h),row in zip(samples,rows):
 require(float(row["original_time_detector_s"])==t and math.isclose(float(row["relative_time_s"]),(t-samples[0][0])*factor,rel_tol=1e-14,abs_tol=1e-45) and float(row["normalized_projected_NR_strain"])==h/peak,"wave sample")
require(m["scientific_status"]=="PARTIAL" and m["sigma_SL_project"]=="UNDEFINED" and fix["SL_exclusion"]=="UNDEFINED","scope")
print(f"PASS: {len(actual)} files; 521 archived local tests; 3440 corrected waveform samples.",flush=True)
total=0
for name,modules,n in m["portable_suites"]:
 p=subprocess.run([sys.executable,"-B","-m","unittest","-v",*modules],cwd=E/name,capture_output=True,text=True)
 print(p.stdout+p.stderr,flush=True)
 require(p.returncode==0 and re.search(rf"Ran {n} tests? in",p.stderr) and not re.search(r"skipped=|expected failures=|unexpected successes=",p.stderr),name)
 total+=n
require(total==162,"portable count")
print("PASS: 162 fresh portable P12-P19.1 unit tests; scientific PARTIAL.",flush=True)
