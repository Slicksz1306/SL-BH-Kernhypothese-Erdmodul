import pathlib, subprocess, concurrent.futures, json, math, hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
prior=json.loads(pathlib.Path("/regression/regression_report.json").read_text())
assert prior["status"]=="TECHNICAL_PASS" and len(prior["points"])==5
assert all(r["consistent"] for r in prior["points"].values())
report={"status":"PREFLIGHT","scope":"corrected TEV HybridNew pilot; 20 toys per hypothesis per point; no precision exclusion claim","points":{},"scientific_status":"PARTIAL","per_toy_minimizer_gate":"NOT_VALIDATED"}
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"pilot_report.json")
points=[]
for m,seed in [(13000,456801),(14000,456802),(15000,456803)]:
 k=f"{m}_restored";w=pathlib.Path(f"/cause/{k}/workspace.root")
 r=prior["points"][k];assert sha(w)==r["workspace_sha256"]
 report["points"][k]={"workspace_sha256":sha(w),"reference_q":r["corrected_tev"],"seed":seed}
 points.append((k,m,seed,w))
report["status"]="RUNNING";save()
def run(p):
 k,m,seed,w=p;d=out/k;d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(w),"-m",str(m),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--frequentist","--testStat","TEV","--rule","CLs","--singlePoint","1","--optimizeTestStatistics","1","--X-rtd","REMOVE_CONSTANT_ZERO_POINT=1","--clsAcc","0","-T","20","-i","1","--fullBToys","--saveHybridResult","--saveToys","-s",str(seed),"-v","1","-n","_tev_pilot"]
 (d/"command.json").write_text(json.dumps(args,indent=2))
 with (d/"fit.log").open("x") as f:rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT).returncode
 (d/"fit.exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{k}: exit {rc}")
 files=list(d.glob("higgsCombine*.HybridNew*.root"));assert len(files)==1,files
 return files[0]
def read(p,ref):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[(float(r.limit),float(r.limitErr)) for r in t]
 assert len(rows)==1 and all(math.isfinite(v) for v in rows[0]),rows
 toys=f.GetDirectory("toys");assert toys
 keys=[k for k in toys.GetListOfKeys() if k.GetClassName()=="RooStats::HypoTestResult"]
 assert len(keys)==1,[k.GetName() for k in keys]
 h=keys[0].ReadObj()
 null=h.GetNullDistribution();alt=h.GetAltDistribution();assert null and alt
 ns=[float(v) for v in null.GetSamplingDistribution()];ats=[float(v) for v in alt.GetSamplingDistribution()]
 assert len(ns)==len(ats)==20 and all(math.isfinite(v) for v in ns+ats)
 result={"root_sha256":sha(p),"null_count":len(ns),"alt_count":len(ats),"null_statistics":ns,"alt_statistics":ats,"q_data_raw":float(h.GetTestStatisticData()),"right_tail":bool(h.GetPValueIsRightTail()),"CLs":float(h.CLs()),"CLsError":float(h.CLsError()),"CLb":float(h.CLb()),"CLsb":float(h.CLsplusb()),"tree_cls":rows[0][0],"tree_error":rows[0][1]}
 f.Close()
 assert all(math.isfinite(result[k]) for k in ("q_data_raw","CLs","CLsError","CLb","CLsb"))
 result["q_data_residual"]=(-2*(result["q_data_raw"]-0.0001))-ref
 result["q_data_consistent"]=abs(result["q_data_residual"])<0.002
 result["tree_consistent"]=abs(result["CLs"]-result["tree_cls"])<1e-8 and abs(result["CLsError"]-result["tree_error"])<1e-8
 result["valid_output"]=result["q_data_consistent"] and result["tree_consistent"] and 0<result["CLb"]<=1 and 0<=result["CLsb"]<=1 and result["CLs"]>=0 and result["CLsError"]>=0
 result["zero_tail_warning"]=result["CLsb"]==0
 return result
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(run,p):p for p in points}
 for fut in concurrent.futures.as_completed(fs):
  k,m,seed,w=fs[fut];r=report["points"][k]
  try:r.update(read(fut.result(),r["reference_q"]))
  except Exception as e:r.update({"valid_output":False,"error":str(e)})
  print("RESULT",k,json.dumps({a:b for a,b in r.items() if not a.endswith("_statistics")}),flush=True);save()
report["status"]="PILOT_TECHNICAL_PASS" if all(r.get("valid_output") is True for r in report["points"].values()) else "PARTIAL"
save()
raise SystemExit(0 if report["status"]=="PILOT_TECHNICAL_PASS" else 2)
