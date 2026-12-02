import pathlib, subprocess, concurrent.futures, json, math, hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
prior=json.loads(pathlib.Path("/prior/stat_report.json").read_text())
points=[(m,"restored",pathlib.Path(f"/cause/{m}_restored/workspace.root")) for m in (13000,14000,15000)]+[(14000,"selected",pathlib.Path("/cause/14000_selected/workspace.root")),(14000,"baseline",pathlib.Path("/baseline/ADD_14000/workspace.root"))]
report={"status":"PREFLIGHT","scope":"corrected observed TEV statistic regression, no toy CLs or official reproduction","tolerance_absolute":0.05,"points":{}}
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"regression_report.json")
assert prior["status"]=="PARTIAL"
for m,v,w in points:
 k=f"{m}_{v}";r=prior["points"][k]
 assert sha(w)==r["workspace_sha256"]
 assert all(r[method]["valid_output"] for method in ("grid","TEV","LHC"))
 report["points"][k]={"workspace_sha256":sha(w),"reference_q":r["grid"]["q_fixed"],"original_tev":r["TEV"]["reported_statistic"],"original_lhc":r["LHC"]["reported_statistic"]}
report["status"]="RUNNING";save()
def run(p):
 m,v,w=p;k=f"{m}_{v}";d=out/k;d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(w),"-m",str(m),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--frequentist","--testStat","TEV","--rule","CLs","--singlePoint","1","--onlyTestStat","--optimizeTestStatistics","1","--X-rtd","REMOVE_CONSTANT_ZERO_POINT=1","-v","2","-n","_corrected"]
 (d/"command.json").write_text(json.dumps(args,indent=2))
 with (d/"run.log").open("x") as f:rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT).returncode
 (d/"exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{k}: exit {rc}")
 files=list(d.glob("higgsCombine*.root"));assert len(files)==1,files
 return files[0]
def read(p):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[float(r.limit) for r in t];assert len(rows)==1 and math.isfinite(rows[0]),rows
 f.Close()
 return {"corrected_tev":rows[0],"output_sha256":sha(p),"valid_output":True}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(run,p):p for p in points}
 for fut in concurrent.futures.as_completed(fs):
  m,v,w=fs[fut];k=f"{m}_{v}";r=report["points"][k]
  try:
   result=read(fut.result());result["residual"]=result["corrected_tev"]-r["reference_q"]
   result["consistent"]=abs(result["residual"])<report["tolerance_absolute"]
  except Exception as e:result={"valid_output":False,"consistent":False,"error":str(e)}
  r.update(result)
  print("RESULT",k,json.dumps(r),flush=True);save()
report["status"]="TECHNICAL_PASS" if all(r.get("consistent") is True for r in report["points"].values()) else "PARTIAL"
report["scientific_status"]="PARTIAL"
report["toy_cl_s"]="NOT_RUN"
report["per_fit_minimizer_gate"]="NOT_VALIDATED"
save()
raise SystemExit(0 if report["status"]=="TECHNICAL_PASS" else 2)
