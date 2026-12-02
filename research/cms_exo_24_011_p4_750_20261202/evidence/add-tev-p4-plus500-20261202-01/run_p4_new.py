import pathlib, subprocess, concurrent.futures, json, math, hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
prior=json.loads(pathlib.Path("/regression/regression_report.json").read_text())
pilot=json.loads(pathlib.Path("/pilot/pilot_report.json").read_text())
assert prior["status"]=="TECHNICAL_PASS" and pilot["status"]=="PILOT_TECHNICAL_PASS"
k="14000_restored"
w=pathlib.Path("/cause/14000_restored/workspace.root")
ref=prior["points"][k]["corrected_tev"]
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
assert sha(w)==prior["points"][k]["workspace_sha256"]==pilot["points"][k]["workspace_sha256"]
batches=[(456807, 84), (456808, 83), (456809, 83)]
assert sum(n for s,n in batches)==250
report={"status":"RUNNING","scope":"P4 reduced independent corrected TEV run at 14 TeV; 250+250 new toys; pilot excluded","workspace_sha256":sha(w),"reference_q":ref,"planned_null":250,"planned_alt":250,"batches":{},"scientific_status":"PARTIAL","per_toy_minimizer_gate":"NOT_VALIDATED"}
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"p4_report.json")
for s,n in batches:report["batches"][str(s)]={"planned_per_hypothesis":n}
save()
def run(pair):
 s,n=pair;d=out/f"seed_{s}";d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(w),"-m","14000","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--frequentist","--testStat","TEV","--rule","CLs","--singlePoint","1","--optimizeTestStatistics","1","--X-rtd","REMOVE_CONSTANT_ZERO_POINT=1","--clsAcc","0","-T",str(n),"-i","1","--fullBToys","--saveHybridResult","--saveToys","-s",str(s),"-v","1","-n",f"_p4_{s}"]
 (d/"command.json").write_text(json.dumps(args,indent=2))
 with (d/"fit.log").open("x") as f:rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT).returncode
 (d/"fit.exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{s}: exit {rc}")
 files=list(d.glob("higgsCombine*.HybridNew*.root"));assert len(files)==1,files
 return files[0]
def validate(h,n):
 ns=[float(v) for v in h.GetNullDistribution().GetSamplingDistribution()]
 ats=[float(v) for v in h.GetAltDistribution().GetSamplingDistribution()]
 assert len(ns)==len(ats)==n and all(math.isfinite(v) for v in ns+ats)
 r={"null_count":len(ns),"alt_count":len(ats),"q_data_raw":float(h.GetTestStatisticData()),"right_tail":bool(h.GetPValueIsRightTail()),"CLs":float(h.CLs()),"CLsError":float(h.CLsError()),"CLb":float(h.CLb()),"CLsb":float(h.CLsplusb())}
 assert all(math.isfinite(v) for v in r.values())
 r["q_data_residual"]=-2*(r["q_data_raw"]-0.0001)-ref
 assert abs(r["q_data_residual"])<0.002
 assert 0<r["CLb"]<=1 and 0<=r["CLsb"]<=1 and r["CLs"]>=0 and r["CLsError"]>=0
 r["zero_tail_warning"]=r["CLsb"]==0
 return r
def read(p,n):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[(float(r.limit),float(r.limitErr)) for r in t];assert len(rows)==1
 toys=f.GetDirectory("toys");assert toys
 keys=[k for k in toys.GetListOfKeys() if k.GetClassName()=="RooStats::HypoTestResult"]
 assert len(keys)==1
 h=keys[0].ReadObj()
 r=validate(h,n)
 assert abs(r["CLs"]-rows[0][0])<1e-8 and abs(r["CLsError"]-rows[0][1])<1e-8
 clone=h.Clone();assert clone
 ROOT.SetOwnership(clone,True)
 f.Close()
 r.update({"root_sha256":sha(p),"valid_output":True})
 return clone,r
objects={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(run,p):p for p in batches}
 for fut in concurrent.futures.as_completed(fs):
  s,n=fs[fut]
  try:
   h,r=read(fut.result(),n);objects[s]=h
  except Exception as e:r={"valid_output":False,"error":str(e)}
  report["batches"][str(s)].update(r);print("RESULT",s,json.dumps(r),flush=True);save()
if len(objects)==3:
 try:
  h=objects[batches[0][0]].Clone();ROOT.SetOwnership(h,True)
  for s,n in batches[1:]:
   other=objects[s]
   assert abs(other.GetTestStatisticData()-h.GetTestStatisticData())<1e-5
   assert bool(other.GetPValueIsRightTail())==bool(h.GetPValueIsRightTail())
   h.Append(other)
  r=validate(h,250)
  p=out/"merged.root";f=ROOT.TFile.Open(str(p),"RECREATE");assert f and not f.IsZombie()
  f.WriteObject(h,"merged");f.Close()
  f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
  rr=validate(f.Get("merged"),250);f.Close();assert rr==r
  r["root_sha256"]=sha(p);report["merged"]=r
  report["status"]="TECHNICAL_PASS"
 except Exception as e:report["merge_error"]=str(e);report["status"]="PARTIAL"
else:report["status"]="PARTIAL"
save()
raise SystemExit(0 if report["status"]=="TECHNICAL_PASS" else 2)
