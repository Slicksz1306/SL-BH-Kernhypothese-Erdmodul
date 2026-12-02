import pathlib, subprocess, concurrent.futures, json, math, hashlib, shutil, os
import ROOT
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
run=pathlib.Path("/run")
prior=pathlib.Path("/previous")
# reuse exact previously reviewed workspace and endpoint validation helpers
old=(prior/"run_asymptotic.py").read_text()
prefix,sep,_=old.partition('report={"method"')
assert sep
exec(compile(prefix,"prior_helpers","exec"))
root=pathlib.Path("/out")
run=pathlib.Path("/run")
prior=pathlib.Path("/previous")
masses=(8000,8500,9000,9500)
report={"method":"AsymptoticLimits singlePoint and strictBounds","scope":"bounded independent adapter diagnostic","points":{}}
ready={}
for m in masses:
 try:
  if m==9500:
   mass,wpath,prov=workspace(m)
   gate(mass,wpath,prov)
  else:
   cwd=root/str(m);cwd.mkdir(exist_ok=False)
   wpath=prior/str(m)/"workspace.root"
   oldgate=json.loads((prior/str(m)/"mapping_gate.json").read_text())
   assert sha(wpath)==oldgate["workspace_sha256"]
   prov={"workspace_sha256":sha(wpath),"source":str(wpath)}
   gate(m,wpath,prov)
  ready[m]=wpath
  report["points"][str(m)]={"mapping_pass":True,"provenance":prov}
 except Exception as e:
  report["points"][str(m)]={"error":str(e)}
(root/"preflight.json").write_text(json.dumps(report,indent=2)+"\n")
def job(m,wpath,mode):
 cwd=root/str(m)
 args=["combine","-m",str(m),"-M","AsymptoticLimits","-d",str(wpath),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--strictBounds","--picky","-v","1","-n",f"_{mode}_{m}"]
 if mode=="endpoint":args+=["--singlePoint","1"]
 execute(args,cwd,mode)
 return m,mode
def parse(m,mode):
 files=list((root/str(m)).glob(f"higgsCombine_{mode}_{m}.AsymptoticLimits*.root"))
 assert len(files)==1,files
 f=ROOT.TFile.Open(str(files[0]),"READ")
 assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[{"quantile":float(r.quantileExpected),"limit":float(r.limit),"limitErr":float(r.limitErr)} for r in t]
 f.Close()
 obs=[r for r in rows if abs(r["quantile"]+1)<1e-5]
 assert len(obs)==1
 finite=all(math.isfinite(r["limit"]) and 0<=r["limit"]<=1+1e-8 for r in rows)
 if mode=="endpoint":
  valid=finite
 else:
  valid=finite and len(rows)==6 and all(sum(abs(r["quantile"]-q)<1e-5 for r in rows)==1 for q in [-1,.025,.16,.5,.84,.975])
 return {"rows":rows,"valid_output":valid,"output_sha256":sha(files[0]),"exitcode":0}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(job,m,w,mode):(m,mode) for mode in ("endpoint","strict") for m,w in ready.items()}
 for fut in concurrent.futures.as_completed(fs):
  m,mode=fs[fut]
  try:
   fut.result()
   r=parse(m,mode)
  except Exception as e:r={"error":str(e)}
  report["points"][str(m)][mode]=r
  print("RESULT",m,mode,json.dumps(r),flush=True)
  tmp=root/"boundary_report.tmp"
  tmp.write_text(json.dumps(report,indent=2)+"\n")
  tmp.replace(root/"boundary_report.json")
(root/"boundary_report.json").write_text(json.dumps(report,indent=2)+"\n")
ok=len(ready)==4 and all(v.get(k,{}).get("valid_output") is True for v in report["points"].values() for k in ("endpoint","strict"))
raise SystemExit(0 if ok else 2)
