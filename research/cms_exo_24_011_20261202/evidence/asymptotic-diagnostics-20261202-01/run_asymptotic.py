import ROOT,pathlib,subprocess,concurrent.futures,shutil,json,os,math,hashlib
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
run=pathlib.Path("/run")
masses=(8000,8500,9000)
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def execute(cmd,cwd,label,env=None):
 (cwd/(label+".command.json")).write_text(json.dumps(cmd,indent=2)+"\n")
 with (cwd/(label+".log")).open("x") as f:
  rc=subprocess.run(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env=env).returncode
 (cwd/(label+".exitcode")).write_text(str(rc)+"\n")
 print("EXIT",cwd.name,label,rc,flush=True)
 if rc:raise RuntimeError(f"{cwd.name}/{label} exit {rc}")
def workspace(mass):
 cwd=root/str(mass)
 cwd.mkdir(exist_ok=False)
 stem=f"chi_datacard13TeV10_QBH_ADD6_{mass}_run2"
 card=run/"cards"/(stem+".txt")
 shape=run/"cards"/f"datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_ADD6_{mass}_chi.root"
 for f in (card,shape):shutil.copy2(f,cwd/f.name)
 wpath=cwd/"workspace.root"
 env=os.environ.copy();env["PYTHONPATH"]=str(run)+":"+env.get("PYTHONPATH","")
 execute(["text2workspace.py","-m",str(mass),card.name,"-P","qbh_two_hypothesis:qcdPlusBSMAtOne","-o",str(wpath)],cwd,"workspace",env)
 return mass,wpath,{"card_sha256":sha(card),"shape_sha256":sha(shape),"workspace_sha256":sha(wpath)}
def gate(mass,wpath,prov):
 f=ROOT.TFile.Open(str(wpath),"READ")
 assert f and not f.IsZombie()
 w=f.Get("w");assert w
 x=w.var("x");assert x and x.getMin()==0 and x.getMax()==1
 names=sorted(a.GetName() for a in w.allFunctions() if a.GetName().startswith("n_exp_bin") and f"QBH_ADD6_{mass}" in a.GetName())
 names=[n.replace("n_exp_","n_exp_final_",1) if w.function(n.replace("n_exp_","n_exp_final_",1)) else n for n in names]
 assert len(names)==16,(mass,names)
 vals={}
 for v in (0.,1.):
  x.setVal(v);vals[str(v)]={n:float(w.function(n).getVal()) for n in names}
 for n in names:
  a,b=vals["0.0"][n],vals["1.0"][n]
  assert math.isfinite(a) and math.isfinite(b) and (abs(b)<1e-8 and a>0 if "_ALT" in n else abs(a)<1e-8 and b>0),(mass,n,a,b)
 f.Close()
 prov.update({"checked":len(names),"endpoint_yields":vals})
 (root/str(mass)/"mapping_gate.json").write_text(json.dumps(prov,indent=2)+"\n")
 print("MAPPING_PASS",mass,16,flush=True)
def asymptotic(mass,wpath):
 cwd=root/str(mass)
 execute(["combine","-m",str(mass),"-M","AsymptoticLimits","-d",str(wpath),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","-n",f"_QBH_ADD6_{mass}"],cwd,"asymptotic")
 return mass
report={"method":"AsymptoticLimits","scope":"independent bounded adapter diagnostic, not official model equivalence","adapter_sha256":sha(run/"qbh_two_hypothesis.py"),"points":{}}
ready={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(workspace,m):m for m in masses}
 for fut in concurrent.futures.as_completed(fs):
  m=fs[fut]
  try:
   mass,wpath,prov=fut.result();gate(mass,wpath,prov);ready[mass]=wpath
   report["points"][str(m)]={"mapping_pass":True,"provenance":prov}
  except Exception as e:report["points"][str(m)]={"error":str(e)}
(root/"preflight.json").write_text(json.dumps(report,indent=2)+"\n")
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(asymptotic,m,w):m for m,w in ready.items()}
 for fut in concurrent.futures.as_completed(fs):
  m=fs[fut];entry=report["points"][str(m)]
  try:
   fut.result()
   files=list((root/str(m)).glob("higgsCombine*.AsymptoticLimits*.root"))
   assert len(files)==1,files
   f=ROOT.TFile.Open(str(files[0]),"READ")
   assert f and not f.IsZombie()
   t=f.Get("limit");assert t
   rows=[{"quantile":float(r.quantileExpected),"limit":float(r.limit)} for r in t]
   f.Close()
   expected=[-1,.025,.16,.5,.84,.975]
   complete=len(rows)==6 and all(sum(abs(r["quantile"]-q)<1e-5 for r in rows)==1 for q in expected) and all(math.isfinite(r["limit"]) and r["limit"]>0 for r in rows)
   saturated=any(r["limit"]>=1-1e-4 for r in rows)
   entry.update({"rows":rows,"complete_quantiles":complete,"boundary_or_above":saturated,"output_sha256":sha(files[0]),"exitcode":0})
   print("ASYMPTOTIC_RESULT",m,json.dumps({"rows":rows,"complete":complete,"boundary_or_above":saturated}),flush=True)
  except Exception as e:entry["error"]=str(e)
  (root/"asymptotic_report.json").write_text(json.dumps(report,indent=2)+"\n")
(root/"asymptotic_report.json").write_text(json.dumps(report,indent=2)+"\n")
if len(ready)!=3 or not all(v.get("complete_quantiles") is True for v in report["points"].values()):raise SystemExit(2)
print("ASYMPTOTIC_DIAGNOSTIC_COMPLETE",flush=True)
