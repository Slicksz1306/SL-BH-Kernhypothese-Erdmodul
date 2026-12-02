import pathlib, subprocess, concurrent.futures, json, math, hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
wpath=pathlib.Path("/cause/14000_restored/workspace.root")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
report={"status":"RUNNING","scope":"TEV implementation diagnostic, same observed workspace; no CLs calculation","workspace_sha256":sha(wpath),"previous_q_fixed":1.375925898551941,"previous_q_lhc":2.9023208618164062,"results":{}}
assert report["workspace_sha256"]=="6727389ee9fc987c54e5e0e50cecc21ddb922a0f726eccfeaf94f608af8f5abf"
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"tev_report.json")
def cli(mode,opt,extra):
 d=out/mode;d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(wpath),"-m","14000","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--frequentist","--testStat","TEV","--rule","CLs","--singlePoint","1","--onlyTestStat","--optimizeTestStatistics",str(opt),"-v","2","-n",f"_{mode}",*extra]
 (d/"command.json").write_text(json.dumps(args,indent=2))
 with (d/"run.log").open("x") as log:rc=subprocess.run(args,cwd=d,stdout=log,stderr=subprocess.STDOUT).returncode
 (d/"exitcode").write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{mode}: exit {rc}")
 files=list(d.glob("higgsCombine*.root"));assert len(files)==1,files
 return files[0]
def read(p):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[float(r.limit) for r in t];assert len(rows)==1 and math.isfinite(rows[0]),rows
 f.Close();return {"statistic":rows[0],"sha256":sha(p),"valid_output":True}
def direct():
 # Separate fresh workspace; single common NLL for both hypotheses.
 f=ROOT.TFile.Open(str(wpath),"READ");assert f and not f.IsZombie()
 w=f.Get("w");mc=w.obj("ModelConfig");data=w.data("data_obs");assert mc and data
 pdf=mc.GetPdf();nuis=mc.GetNuisanceParameters();glob=mc.GetGlobalObservables()
 x=w.var("x");assert x and x.getMin()==0 and x.getMax()==1
 pars=pdf.getParameters(data);initial=pars.snapshot()
 opts=[ROOT.RooFit.Constrain(nuis),ROOT.RooFit.Offset(False)]
 if glob and glob.getSize():opts.append(ROOT.RooFit.GlobalObservables(glob))
 if pdf.canBeExtended():opts.append(ROOT.RooFit.Extended(True))
 nll=pdf.createNLL(data,*opts);assert nll
 fits={}
 for start in (0.,1.):
  pars.assignValueOnly(initial)
  for endpoint in (start,1.-start):
   x.setVal(endpoint);x.setConstant(True)
   minim=ROOT.RooMinimizer(nll);minim.setPrintLevel(-1);minim.setStrategy(1);minim.setEps(0.001)
   initial_nll=float(nll.getVal())
   status=int(minim.minimize("Minuit2","Migrad"))
   fit=minim.save();assert fit
   row={"x":float(x.getVal()),"status":status,"fit_status":int(fit.status()),"covQual":int(fit.covQual()),"edm":float(fit.edm()),"nll":float(nll.getVal()),"initial_nll":initial_nll,"fit_min_nll":float(fit.minNll()),"float_parameters":int(fit.floatParsFinal().getSize())}
   assert all(math.isfinite(row[k]) for k in ("edm","nll","initial_nll","fit_min_nll"))
   fits[f"start{int(start)}_x{int(endpoint)}"]=row
   print("DIRECT",json.dumps(row),flush=True)
 q={str(int(s)):2*(fits[f"start{int(s)}_x1"]["nll"]-fits[f"start{int(s)}_x0"]["nll"]) for s in (0.,1.)}
 result={"pdf_class":pdf.ClassName(),"nuisances":int(nuis.getSize()),"global_observables":int(glob.getSize()) if glob else 0,"fits":fits,"q_fixed_by_order":q,"all_fit_status_zero":all(v["status"]==0 and v["fit_status"]==0 for v in fits.values()),"order_consistent":abs(q["0"]-q["1"])<.05,"grid_consistent":all(abs(v-report["previous_q_fixed"])<.05 for v in q.values())}
 f.Close();return result
save()
jobs=[("optimized",1,[]),("unoptimized",0,[]),("optimized_no_product",1,["--optimizeProductPdf","0"])]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(cli,*job):job[0] for job in jobs}
 try:
  report["results"]["direct"]=direct()
 except Exception as e:report["results"]["direct"]={"error":str(e)}
 save()
 for fut in concurrent.futures.as_completed(fs):
  mode=fs[fut]
  try:r=read(fut.result());r["delta_from_grid"]=r["statistic"]-report["previous_q_fixed"]
  except Exception as e:r={"error":str(e),"valid_output":False}
  report["results"][mode]=r;print("RESULT",mode,json.dumps(r),flush=True);save()
report["status"]="DIAGNOSTIC_COMPLETE" if all(report["results"].get(k,{}).get("valid_output") for k,_,_ in jobs) and "fits" in report["results"].get("direct",{}) else "PARTIAL"
report["scientific_status"]="PARTIAL"
save()
raise SystemExit(0 if report["status"]=="DIAGNOSTIC_COMPLETE" else 2)
