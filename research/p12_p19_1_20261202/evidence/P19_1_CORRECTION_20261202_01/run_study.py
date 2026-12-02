import pathlib,sys,json,math,subprocess,hashlib,csv
from balance import *
from test_near_balance import independent_positive_time
D=pathlib.Path(__file__).parent;B=D.parent;R=B/"bh-hpair-20261019";P=B/"P16_LONG_TERM_BALANCE_20261202_01";A=B/"P19_CRITICAL_AUDIT_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((P/"report.json").read_bytes());aud=json.loads((A/"audit_report.json").read_bytes())
t=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_balance","test_near_balance"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(t.stdout+t.stderr,encoding="utf-8");print(t.stdout+t.stderr,flush=True)
assert t.returncode==0 and "Ran 32 tests" in t.stderr
pairs=[];max_dt=0.;max_res=0.
for row in old["cases"]:
 s=Scenario(old["reference_mass_kg"],1.,299792458.,old["earth_age_s"],row["a"],row["gross_input_kg_s"],row["eps"],row["reservoir_kg"],row["f"])
 # import exact original project constants, not approximate inferred parameters
 sys.path.insert(0,str(R))
 from research.hplus_hzero_20261019.model import ALPHA_BB,C
 s=Scenario(old["reference_mass_kg"],ALPHA_BB,C,old["earth_age_s"],row["a"],row["gross_input_kg_s"],row["eps"],row["reservoir_kg"],row["f"])
 out={}
 for h in ("H0","H+"):
  x=solve(s,h,rtol=1e-12);p=row[h];assert x["status"]==p["status"],(row["name"],h,x,p)
  err=abs(x["elapsed_s"]/p["elapsed_s"]-1) if p["elapsed_s"] else 0.
  assert err<1e-7,(row["name"],h,err)
  assert math.isclose(x["mass_kg"],p["mass_kg"],rel_tol=1e-10)
  max_dt=max(max_dt,err);max_res=max(max_res,abs(x["relative_ledger_residual"]))
  out[h]={"status":x["status"],"elapsed_s":x["elapsed_s"],"mass_kg":x["mass_kg"],"relative_time_change":err}
 pairs.append({"name":row["name"],"f":row["f"],**out})
w=aud["waveform"];raw=[tuple(map(float,l.split())) for l in (B/"P8_GW_WAVEFORM_20261202_01/gwosc_nr_waveform.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
assert sha(B/"P8_GW_WAVEFORM_20261202_01/gwosc_nr_waveform.txt")==w["source_sha256"]
with (D/"corrected_waveform.csv").open(newline="") as f:rows=list(csv.DictReader(f))
assert len(rows)==len(raw)==3440
peak=max(abs(h) for t,h in raw);fac=w["corrected_time_scale"]
for r,(t,h) in zip(rows,raw):
 assert float(r["original_time_detector_s"])==t
 assert math.isclose(float(r["relative_time_s"]),(t-raw[0][0])*fac,rel_tol=1e-14,abs_tol=1e-45)
 assert float(r["normalized_projected_NR_strain"])==h/peak
assert sha(D/"corrected_waveform.csv")==w["corrected_sha256"]
counter=solve(Scenario(1.,1.,1.,100.,1.,1e-17,0.,1000.),"H+",rtol=1e-12)
assert counter["status"]=="DOUBLE_MASS_STOP"
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","corrected_tests":32,"additional_tests":11,"prior_P16_pairs_revalidated":24,"prior_P16_outcomes_unchanged":True,"max_relative_event_time_change":max_dt,"max_relative_ledger_residual":max_res,"waveform_samples_verified":3440,"counterexample":counter,"independent_quadrature_time":independent_positive_time(1e-17),"pairs":pairs,"prior_report_sha256":sha(P/"report.json"),"audit_sha256":sha(A/"audit_report.json"),"scope":"Original P16 solver superseded for near-balance calculations. Compensated sum of rounded rates; not arbitrary precision products. No physical Earth prediction or SL exclusion.","SL_exclusion":"UNDEFINED"}
report["artifact_sha256"]={p.name:sha(p) for p in D.iterdir() if p.is_file() and p.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="pairs"},indent=2),flush=True)
