import ROOT,pathlib,subprocess,concurrent.futures,os,json,math,collections,hashlib
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
run=pathlib.Path("/run")
prof=pathlib.Path("/profiles")
workspaces={"10000":run/"chi_datacard13TeV10_QBH_ADD6_10000_run2.root","8500":prof/"observed_8500/workspace.root"}
source=run/"higgsCombine_chi_datacard13TeV10_QBH_ADD6_10000_run2_qcdnull.GenerateOnly.mH10000.12345.root"
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
mapping={}
for mass,fn in workspaces.items():
 f=ROOT.TFile.Open(str(fn),"READ");assert f and not f.IsZombie()
 w=f.Get("w");x=w.var("x");assert x and x.getMin()==0 and x.getMax()==1
 base_names=sorted(a.GetName() for a in w.allFunctions() if a.GetName().startswith("n_exp_bin") and "QBH_ADD6_" in a.GetName())
 names=[n.replace("n_exp_","n_exp_final_",1) if w.function(n.replace("n_exp_","n_exp_final_",1)) else n for n in base_names]
 vals={}
 for v in (0.,1.):
  x.setVal(v)
  vals[str(v)]={n:float(w.function(n).getVal()) for n in names}
 assert len(names)==16,(mass,names)
 for n in names:
  a,b=vals["0.0"][n],vals["1.0"][n]
  assert math.isfinite(a) and math.isfinite(b) and (abs(b)<1e-8 and a>0 if "_ALT" in n else abs(a)<1e-8 and b>0),(mass,n,a,b)
 mapping[mass]={"workspace_sha256":sha(fn),"endpoint_yields":vals,"checked":len(names)}
 f.Close()
(root/"mapping_gate.json").write_text(json.dumps(mapping,indent=2)+"\n")
print("ENDPOINT_YIELD_GATE_PASS",[(m,r["checked"]) for m,r in mapping.items()],flush=True)
f=ROOT.TFile.Open(str(source),"READ")
for i in range(1,101):assert f.Get(f"toys/toy_{i}") and f.Get(f"toys/toy_{i}_snapshot")
f.Close()
def execute(cmd,cwd,label):
 (cwd/(label+".command.json")).write_text(json.dumps(cmd,indent=2)+"\n")
 with (cwd/(label+".log")).open("x") as f:
  rc=subprocess.run(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT).returncode
 (cwd/(label+".exitcode")).write_text(str(rc)+"\n")
 print("EXIT",cwd.name,label,rc,flush=True)
 if rc:raise RuntimeError(f"{cwd.name}/{label} exit {rc}")
def pilot(mass):
 cwd=root/mass;cwd.mkdir(exist_ok=False)
 base=["combine","-d",str(workspaces[mass]),"-m",mass,"--redefineSignalPOIs","x","--setParameters","x=0"]
 if mass=="8500":
  execute(base+["-M","GenerateOnly","--freezeParameters","x","-t","100","-s","12345","--toysFrequentist","--saveToys","-n","_pilot"],cwd,"generate")
  toys=cwd/"higgsCombine_pilot.GenerateOnly.mH8500.12345.root"
 else:toys=source
 ff=ROOT.TFile.Open(str(toys),"READ")
 assert ff and not ff.IsZombie()
 for i in range(1,101):assert ff.Get(f"toys/toy_{i}") and ff.Get(f"toys/toy_{i}_snapshot")
 ff.Close()
 execute(base+["-M","FitDiagnostics","--toysFile",str(toys),"-t","100","-s","123456","--toysFrequentist","--rMin","0","--rMax","1","-n","_pilot"],cwd,"fit")
 return {"mass":mass,"source_sha256":sha(toys),"input_toy_count":100}
status={}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 fs={pool.submit(pilot,m):m for m in workspaces}
 for f in concurrent.futures.as_completed(fs):
  mass=fs[f]
  try:status[mass]=f.result()
  except Exception as e:status[mass]={"error":str(e)}
  (root/"process_status.json").write_text(json.dumps(status,indent=2)+"\n")
for mass,result in status.items():
 if "error" in result:continue
 fn=root/mass/"fitDiagnostics_pilot.root"
 f=ROOT.TFile.Open(str(fn),"READ");assert f and not f.IsZombie()
 for n in ("tree_fit_b","tree_fit_sb"):
  t=f.Get(n);assert t
  rows=[{k:float(getattr(r,k)) for k in ("fit_status","x","xLoErr","xHiErr","numbadnll")} for r in t]
  result[n]={"count":len(rows),"statuses":dict(collections.Counter(int(r["fit_status"]) for r in rows)),"finite_x":sum(math.isfinite(r["x"]) for r in rows),"invalid_nll_count":sum(r["numbadnll"]!=0 for r in rows),"covers_full_range":sum(r["x"]-r["xLoErr"]<=1e-4 and r["x"]+r["xHiErr"]>=1-1e-4 for r in rows),"rows":rows}
 for n in ("fit_b","fit_s"):
  r=f.Get(n)
  if r:result[n]={"status":int(r.status()),"covQual":int(r.covQual()),"edm":float(r.edm())}
 f.Close()
 result["status_gate_pass"]=all(result[n]["count"]==100 and result[n]["statuses"]=={0:100} and result[n]["finite_x"]==100 and result[n]["invalid_nll_count"]==0 for n in ("tree_fit_b","tree_fit_sb"))
(root/"full_report.json").write_text(json.dumps(status,indent=2)+"\n")
print("FULL_COMPLETE",json.dumps({m:{k:v for k,v in r.items() if not k.startswith("tree_")} for m,r in status.items()}),flush=True)



if set(status)!={"10000","8500"} or not all(r.get("status_gate_pass") is True for r in status.values()):
 raise SystemExit(2)
