import pathlib, subprocess, concurrent.futures, json, math, hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
report={"status":"RUNNING","scope":"fixed endpoint profile likelihood ratio versus LHC statistic; independent diagnostic","points":{}}
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"stat_report.json")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
points=[(m,"restored",pathlib.Path(f"/cause/{m}_restored/workspace.root")) for m in (13000,14000,15000)]+[(14000,"selected",pathlib.Path("/cause/14000_selected/workspace.root")),(14000,"baseline",pathlib.Path("/baseline/ADD_14000/workspace.root"))]
def run(p,mode):
 m,v,w=p;d=out/f"{m}_{v}"/mode;d.mkdir(parents=True,exist_ok=False)
 common=["-d",str(w),"-m",str(m),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","-n",f"_{mode}","-v","1"]
 if mode=="grid":args=["combine","-M","MultiDimFit",*common,"--algo","grid","--points","2","--alignEdges","1","--saveNLL"]
 else:args=["combine","-M","HybridNew",*common,"--frequentist","--testStat",mode,"--rule","CLs","--singlePoint","1","--onlyTestStat"]
 (d/"command.json").write_text(json.dumps(args,indent=2))
 with (d/"run.log").open("x") as f:rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT).returncode
 (d/"exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{d}: exit {rc}")
 files=list(d.glob("higgsCombine*.root"));assert len(files)==1,files
 return files[0]
def read(p,mode):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 if mode=="grid":
  rows=[{"x":float(r.x),"deltaNLL":float(r.deltaNLL),"quantile":float(r.quantileExpected)} for r in t]
  assert all(math.isfinite(r["x"]) and math.isfinite(r["deltaNLL"]) for r in rows)
  endpoints={}
  for v in (0.,1.):
   found=[r for r in rows if abs(r["x"]-v)<1e-8 and r["quantile"]>=0]
   assert len(found)==1,(v,rows)
   endpoints[str(v)]=found[0]["deltaNLL"]
  result={"rows":rows,"q_fixed":2*(endpoints["1.0"]-endpoints["0.0"]),"q_lhc":2*endpoints["1.0"]}
 else:
  rows=[float(r.limit) for r in t];assert len(rows)==1 and math.isfinite(rows[0]),rows
  result={"reported_statistic":rows[0]}
 f.Close();result.update({"sha256":sha(p),"valid_output":True});return result
for m,v,w in points:
 assert w.is_file()
 report["points"][f"{m}_{v}"]={"workspace_sha256":sha(w)}
save()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(run,p,mode):(p,mode) for p in points for mode in ("grid","TEV","LHC")}
 for fut in concurrent.futures.as_completed(fs):
  p,mode=fs[fut];m,v,w=p;k=f"{m}_{v}"
  try:r=read(fut.result(),mode)
  except Exception as e:r={"valid_output":False,"error":str(e)}
  report["points"][k][mode]=r
  print("RESULT",k,mode,json.dumps(r),flush=True);save()
for k,r in report["points"].items():
 if all(r.get(mode,{}).get("valid_output") for mode in ("grid","TEV","LHC")):
  q=r["grid"]["q_fixed"];ql=r["grid"]["q_lhc"];tev=r["TEV"]["reported_statistic"];lhc=r["LHC"]["reported_statistic"]
  r["comparison"]={"fixed_minus_lhc":q-ql,"tev_minus_fixed":tev-q,"lhc_minus_grid":lhc-ql,"consistent":abs(tev-q)<.05 and abs(lhc-ql)<.05}
report["status"]="TECHNICAL_PASS" if all(r.get("comparison",{}).get("consistent") for r in report["points"].values()) else "PARTIAL"
save()
raise SystemExit(0 if report["status"]=="TECHNICAL_PASS" else 2)
