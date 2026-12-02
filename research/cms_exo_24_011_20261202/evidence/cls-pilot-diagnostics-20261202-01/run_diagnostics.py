import ROOT,pathlib,subprocess,concurrent.futures,json,math,hashlib
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
run=pathlib.Path("/run")
prof=pathlib.Path("/profiles")
full=pathlib.Path("/full")
stem="chi_datacard13TeV10_QBH_ADD6_10000_run2"
w10=run/(stem+".root")
w85=prof/"observed_8500/workspace.root"
source=run/("higgsCombine_"+stem+"_qcdnull.GenerateOnly.mH10000.12345.root")
report=json.loads((full/"full_report.json").read_text())
assert report["8500"]["status_gate_pass"] is True
bad=[i+1 for i,r in enumerate(report["10000"]["tree_fit_sb"]["rows"]) if r["fit_status"]!=0]
assert bad==[78,96],bad
for n in ("toy78","toy96","cls8500"):
 (root/n).mkdir(exist_ok=False)
f=ROOT.TFile.Open(str(source),"READ")
assert f and not f.IsZombie()
def values(row):
 return sorted((a.GetName(),float(a.getVal()) if a.InheritsFrom("RooAbsReal") else int(a.getIndex()) if a.InheritsFrom("RooAbsCategory") else str(a)) for a in row)
for i in bad:
 toy=f.Get(f"toys/toy_{i}")
 snap=f.Get(f"toys/toy_{i}_snapshot")
 assert toy and snap
 dest=root/f"toy{i}"/"toy.root"
 g=ROOT.TFile.Open(str(dest),"CREATE")
 d=g.mkdir("toys")
 assert d.WriteTObject(toy,"toy_1")>0 and d.WriteTObject(snap,"toy_1_snapshot")>0
 g.Close()
 h=ROOT.TFile.Open(str(dest),"READ")
 copy=h.Get("toys/toy_1")
 cs=h.Get("toys/toy_1_snapshot")
 assert copy and cs and copy.numEntries()==toy.numEntries() and copy.sumEntries()==toy.sumEntries()
 for j in range(toy.numEntries()):
  assert values(toy.get(j))==values(copy.get(j)) and toy.weight()==copy.weight()
 assert values(snap)==values(cs)
 h.Close()
 print("TOY_COPY_VERIFIED",i,toy.numEntries(),snap.getSize(),flush=True)
f.Close()
def execute(name,cmd):
 cwd=root/name
 (cwd/"command.json").write_text(json.dumps(cmd,indent=2)+"\n")
 with (cwd/"run.log").open("x") as log:
  p=subprocess.Popen(cmd,cwd=cwd,stdout=log,stderr=subprocess.STDOUT)
  print("STARTED",name,p.pid,flush=True)
  rc=p.wait()
 (cwd/"exitcode").write_text(str(rc)+"\n")
 print("EXIT",name,rc,flush=True)
 result={"exitcode":rc}
 if rc==0:
  files=list(cwd.glob("higgsCombine*.root"))
  if len(files)==1:
   rf=ROOT.TFile.Open(str(files[0]),"READ")
   if rf and not rf.IsZombie():
    t=rf.Get("limit")
    if t:
     fields=[k for k in ("x","deltaNLL","quantileExpected","limit","limitErr","iToy") if t.GetBranch(k)]
     rows=[{k:float(getattr(r,k)) for k in fields} for r in t]
     result["rows"]=rows
     if name.startswith("toy"):
      grid=[r for r in rows if r.get("quantileExpected",-1)>=0 and math.isfinite(r.get("deltaNLL",float("nan")))]
      result["complete_grid"]=len(grid)==11 and all(abs(v["x"]-i/10)<1e-5 for i,v in enumerate(sorted(grid,key=lambda r:r["x"])))
     else:
      result["valid_cls_output"]=len(rows)==1 and 0<=rows[0].get("limit",float("nan"))<=1
    rf.Close()
 (cwd/"result.json").write_text(json.dumps(result,indent=2)+"\n")
 return result
jobs={}
for i in bad:
 n=f"toy{i}"
 jobs[n]=["combine","-M","MultiDimFit","-d",str(w10),"-m","10000","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--algo","grid","--points","11","--alignEdges","1","--saveNLL","--cminDefaultMinimizerStrategy","1","-t","1","--toysFile",str(root/n/"toy.root"),"--toysFrequentist","-s","123456","-n","_"+n]
jobs["cls8500"]=["combine","-M","HybridNew","-d",str(w85),"-m","8500","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--LHCmode","LHC-limits","--singlePoint","1","--clsAcc","0","-T","20","-i","1","--fullBToys","--saveHybridResult","--saveToys","-s","456789","-n","_cls8500_pilot"]
results={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(execute,n,cmd):n for n,cmd in jobs.items()}
 for fut in concurrent.futures.as_completed(fs):
  n=fs[fut]
  try:results[n]=fut.result()
  except Exception as e:results[n]={"error":str(e)}
  (root/"summary.json").write_text(json.dumps(results,indent=2)+"\n")
print("DIAGNOSTICS_COMPLETE",flush=True)
