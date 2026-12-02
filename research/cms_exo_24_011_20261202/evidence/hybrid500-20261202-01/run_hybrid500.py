import ROOT,pathlib,subprocess,concurrent.futures,json,math,hashlib
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
w=pathlib.Path("/profiles/observed_8500/workspace.root")
assert w.is_file()
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def save(report):
 tmp=root/"hybrid_report.tmp"
 tmp.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
 tmp.replace(root/"hybrid_report.json")
def inspect_result(p):
 f=ROOT.TFile.Open(str(p),"READ")
 assert f and not f.IsZombie()
 d=f.GetDirectory("toys");assert d
 keys=[k for k in d.GetListOfKeys() if k.GetClassName()=="RooStats::HypoTestResult"]
 assert len(keys)==1,len(keys)
 o=keys[0].ReadObj()
 c=o.Clone()
 ROOT.SetOwnership(c,True)
 f.Close()
 return c
def stats(o):
 n=o.GetNullDistribution().GetSamplingDistribution()
 a=o.GetAltDistribution().GetSamplingDistribution()
 assert all(math.isfinite(float(x)) for x in n)
 assert all(math.isfinite(float(x)) for x in a)
 vals={"null_toys":int(n.size()),"alt_toys":int(a.size()),"cls":float(o.CLs()),"cls_error":float(o.CLsError()),"clb":float(o.CLb()),"clsb":float(o.CLsplusb()),"q_data":float(o.GetTestStatisticData()),"right_tail":bool(o.GetPValueIsRightTail())}
 assert all(math.isfinite(v) for v in vals.values())
 assert 0<=vals["clb"]<=1 and 0<=vals["clsb"]<=1 and vals["cls"]>=0 and vals["cls_error"]>=0
 return vals
pilotfiles=list(pathlib.Path("/pilot/cls8500").glob("higgsCombine*.HybridNew*.root"))
assert len(pilotfiles)==1
p0=inspect_result(pilotfiles[0])
pilot=stats(p0)
assert pilot["null_toys"]==pilot["alt_toys"]==20
# Check the merge machinery with a duplicate pilot for software validation only.
# No pilot samples enter the production result.
test=p0.Clone()
ROOT.SetOwnership(test,True)
test.Append(inspect_result(pilotfiles[0]))
assert stats(test)["null_toys"]==stats(test)["alt_toys"]==40
assert stats(p0)==pilot
print("MERGE_PREFLIGHT_PASS",flush=True)
seeds=[456790,456791,456792,456793,456794]
report={"method":"HybridNew","mass_GeV":8500,"scope":"independent bounded adapter diagnostic","workspace_sha256":sha(w),"pilot":pilot,"seeds":seeds,"requested_toys_per_batch_per_hypothesis":100,"batches":{},"status":"RUNNING"}
save(report)
def job(seed):
 d=root/str(seed);d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(w),"-m","8500","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--LHCmode","LHC-limits","--singlePoint","1","--clsAcc","0","-T","100","-i","1","--fullBToys","--saveHybridResult","--saveToys","-s",str(seed),"-n",f"_batch{seed}"]
 (d/"command.json").write_text(json.dumps(args,indent=2)+"\n")
 print("STARTED",seed,flush=True)
 with (d/"run.log").open("x") as f:rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT).returncode
 (d/"exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"batch {seed} exit {rc}")
 files=list(d.glob("higgsCombine*.HybridNew*.root"))
 assert len(files)==1,files
 return files[0]
objects={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(job,s):s for s in seeds}
 for fut in concurrent.futures.as_completed(fs):
  s=fs[fut]
  try:
   p=fut.result();o=inspect_result(p);r=stats(o)
   assert r["null_toys"]==r["alt_toys"]==100,r
   assert abs(r["q_data"]-pilot["q_data"])<1e-5 and r["right_tail"]==pilot["right_tail"],r
   r.update({"exitcode":0,"sha256":sha(p),"valid":True})
   objects[s]=o
  except Exception as e:r={"error":str(e),"valid":False}
  report["batches"][str(s)]=r
  save(report)
  print("BATCH",s,json.dumps(r),flush=True)
if len(objects)!=5:
 report["status"]="PARTIAL";save(report);raise SystemExit(2)
try:
 merged=objects[seeds[0]].Clone()
 ROOT.SetOwnership(merged,True)
 for s in seeds[1:]:merged.Append(objects[s])
 result=stats(merged)
 assert result["null_toys"]==result["alt_toys"]==500,result
 assert abs(result["q_data"]-pilot["q_data"])<1e-5 and result["right_tail"]==pilot["right_tail"],result
 f=ROOT.TFile.Open(str(root/"merged.root"),"CREATE")
 assert f and not f.IsZombie()
 d=f.mkdir("toys");d.cd();merged.Write("HypoTestResult_merged");f.Close()
 assert stats(inspect_result(root/"merged.root"))==result
 result["sha256"]=sha(root/"merged.root")
 report["merged"]=result;report["status"]="TECHNICAL_PASS"
 save(report);print("MERGED",json.dumps(result),flush=True)
except Exception as e:
 report["status"]="PARTIAL";report["merge_error"]=str(e);save(report);raise
