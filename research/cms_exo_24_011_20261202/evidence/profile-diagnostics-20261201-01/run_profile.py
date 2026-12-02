import ROOT,pathlib,subprocess,concurrent.futures,shutil,json,os,math,hashlib
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
run=pathlib.Path("/run")
retry=pathlib.Path("/retry")
stem10="chi_datacard13TeV10_QBH_ADD6_10000_run2"
stem85="chi_datacard13TeV10_QBH_ADD6_8500_run2"
workspace10=run/(stem10+".root")
assert workspace10.is_file() and (retry/"toy89_only.root").is_file()
adapter=run/"qbh_two_hypothesis.py"
assert adapter.is_file(),str(adapter)
for n in ("observed_10000","toy89_10000","observed_8500"):
 (root/n).mkdir(exist_ok=False)
def execute(cmd,cwd,label,env=None):
 (cwd/(label+".command.json")).write_text(json.dumps(cmd,indent=2)+"\n")
 with (cwd/(label+".log")).open("x") as f:
  rc=subprocess.run(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env=env).returncode
 (cwd/(label+".exitcode")).write_text(str(rc)+"\n")
 print("EXIT",cwd.name,label,rc,flush=True)
 if rc: raise RuntimeError(f"{cwd.name}/{label} exit {rc}")
def scan(name,mass,w,extra):
 cwd=root/name
 cmd=["combine","-M","MultiDimFit","-d",str(w),"-m",str(mass),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--algo","grid","--points","11","--alignEdges","1","--saveNLL","--saveFitResult","--cminDefaultMinimizerStrategy","1","--cminFallbackAlgo","Minuit2,Simplex,1:0.1","-n","_"+name]+extra
 execute(cmd,cwd,"scan")
def lower():
 cwd=root/"observed_8500"
 card=run/"cards"/(stem85+".txt")
 shape=run/"cards"/"datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_ADD6_8500_chi.root"
 for f in (card,shape): shutil.copy2(f,cwd/f.name)
 env=os.environ.copy();env["PYTHONPATH"]=str(run)+":"+env.get("PYTHONPATH","")
 w=cwd/"workspace.root"
 execute(["text2workspace.py","-m","8500",card.name,"-P","qbh_two_hypothesis:qcdPlusBSMAtOne","-o",str(w)],cwd,"workspace",env)
 if not w.is_file(): raise RuntimeError("missing workspace")
 scan("observed_8500",8500,w,[])
 print("8500_OBSERVED_SCAN_COMPLETE",flush=True)
tasks=[("observed_10000",lambda:scan("observed_10000",10000,workspace10,[])),("toy89_10000",lambda:scan("toy89_10000",10000,workspace10,["-t","1","--toysFile",str(retry/"toy89_only.root"),"--toysFrequentist","-s","123456"])),("observed_8500",lower)]
status={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(fn):name for name,fn in tasks}
 for f in concurrent.futures.as_completed(fs):
  name=fs[f]
  try:f.result();status[name]="PROCESS_EXIT_0"
  except Exception as e:status[name]="FAIL: "+str(e)
  (root/"process_status.json").write_text(json.dumps(status,indent=2)+"\n")
  print("STATUS",name,status[name],flush=True)
report={}
for name,_ in tasks:
 files=list((root/name).glob("higgsCombine*.MultiDimFit*.root"))
 if len(files)!=1 or status.get(name)!="PROCESS_EXIT_0":continue
 f=ROOT.TFile.Open(str(files[0]),"READ")
 if not f or f.IsZombie():continue
 t=f.Get("limit")
 if t:
  keys=[b.GetName() for b in t.GetListOfBranches()]
  fields=[k for k in ("x","deltaNLL","quantileExpected","nll","nll0","fit_status","iToy") if k in keys]
  rows=[{k:float(getattr(r,k)) for k in fields} for r in t]
  grid=[r for r in rows if r.get("quantileExpected",-1)>=0 and math.isfinite(r.get("deltaNLL",float("nan")))]
  report[name]={"file":files[0].name,"branches":keys,"rows":rows,"grid_count":len(grid),"expected_grid_count":11,"complete_grid":len(grid)==11 and all(abs(v["x"]-i/10)<1e-5 for i,v in enumerate(sorted(grid,key=lambda r:r["x"])))}
 f.Close()
 fit=root/name/("multidimfit_"+name+".root")
 if fit.is_file() and name in report:
  f=ROOT.TFile.Open(str(fit),"READ")
  r=f.Get("fit_mdf")
  if r:report[name]["saved_fit"]={"status":int(r.status()),"covQual":int(r.covQual()),"edm":float(r.edm())}
  f.Close()
(root/"scan_report.json").write_text(json.dumps(report,indent=2)+"\n")
print("REPORT",json.dumps(report),flush=True)
