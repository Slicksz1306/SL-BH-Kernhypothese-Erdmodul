import pathlib,json,math,hashlib
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
p4=json.loads(pathlib.Path("/p4/combined_report.json").read_text())
pilot=json.loads(pathlib.Path("/pilot/pilot_report.json").read_text())
cause=json.loads(pathlib.Path("/cause/cause_report.json").read_text())
reg=json.loads(pathlib.Path("/reg/regression_report.json").read_text())
assert p4["status"]=="TECHNICAL_PASS" and pilot["status"]=="PILOT_TECHNICAL_PASS" and cause["status"]=="TECHNICAL_PASS" and reg["status"]=="TECHNICAL_PASS"
assert pathlib.Path("/p4/runner.exitcode").read_text().strip()=="0"
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def cp(k,n,tail):
 def cdf(x,j):return math.fsum(math.comb(n,i)*x**i*(1-x)**(n-i) for i in range(j+1))
 def bisect(fn,target,increasing):
  a,b=0.,1.
  for _ in range(70):
   mid=(a+b)/2
   if (fn(mid)<target)==increasing:a=mid
   else:b=mid
  return (a+b)/2
 lo=0. if k==0 else bisect(lambda x:1-cdf(x,k-1),tail,True)
 hi=1. if k==n else bisect(lambda x:cdf(x,k),tail,False)
 return [lo,hi]
def bounds(ks,kb,n,tail):
 s=cp(ks,n,tail);b=cp(kb,n,tail)
 return {"CLsb_interval":s,"CLb_interval":b,"CLs_interval":[s[0]/b[1],s[1]/b[0] if b[0]>0 else None]}
def read(m,p,r,merged=False):
 assert sha(p)==r.get("root_sha256",r.get("sha256"))
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 if merged:h=f.Get("merged")
 else:
  d=f.GetDirectory("toys");assert d
  keys=[k for k in d.GetListOfKeys() if k.GetClassName()=="RooStats::HypoTestResult"]
  assert len(keys)==1
  h=keys[0].ReadObj()
 assert h and not h.GetPValueIsRightTail()
 q=float(h.GetTestStatisticData())
 ds={}
 for name,dist in [("null",h.GetNullDistribution()),("alt",h.GetAltDistribution())]:
  v=[float(x) for x in dist.GetSamplingDistribution()]
  weights=[float(x) for x in dist.GetSampleWeights()]
  assert all(math.isfinite(x) for x in v)
  assert len(weights) in (0,len(v)) and (not weights or (weights[0]>0 and all(abs(x-weights[0])<1e-12 for x in weights)))
  assert not any(x==q for x in v),"ties need separate handling"
  ds[name]={"n":len(v),"left":sum(x<q for x in v),"right":sum(x>q for x in v),"equal_weights":True}
 n=ds["null"]["n"];assert n==ds["alt"]["n"]==r["null_count"]==r["alt_count"]
 b=float(h.CLb());s=float(h.CLsplusb());cls=float(h.CLs());err=float(h.CLsError())
 assert all(abs(a-r[k])<1e-10 for a,k in [(b,"CLb"),(s,"CLsb"),(cls,"CLs"),(err,"CLsError")])
 # Infer hypothesis assignment from saved RooStats background-as-alt flag, verify counts.
 kb=round(b*n);ks=round(s*n)
 assert abs(kb/n-b)<1e-12 and abs(ks/n-s)<1e-12
 matches=[ba for ba in (False,True) if ds["alt" if ba else "null"]["left"]==kb and ds["null" if ba else "alt"]["left"]==ks]
 assert len(matches)==1,(ds,kb,ks,matches)
 ba=matches[0]
 for getter in ("GetBackgroundAsAlt","GetBackGroundAsAlt"):
  if hasattr(h,getter):assert bool(getattr(h,getter)())==ba
 result={"mass_GeV":m,"sample_source":"P4" if merged else "pilot","n_per_hypothesis":n,"tail_counts":{"signal":ks,"background":kb},"CLs":cls,"CLsError":err,"CLb":b,"CLsb":s,"q_data_raw":q,"background_as_alt":ba,"hypothesis_assignment":"unique direct tail-count match against RooStats CLb and CLsb","distribution_counts":ds,"pointwise_MC_95_bonferroni":bounds(ks,kb,n,.05/4),"simultaneous_three_points_MC_95_bonferroni":bounds(ks,kb,n,.05/12)}
 f.Close();return result
report={"status":"PARTIAL","scope":"P5 full planned 1000 P4 toys, observed TEV only; pilot excluded from primary 14 TeV point; no new toys or signal interpolation","alpha":.05,"inputs":{},"points":{},"scientific_status":"PARTIAL","per_toy_minimizer_gate":"NOT_VALIDATED"}
for name,p in [("p4",pathlib.Path("/p4/combined_report.json")),("pilot",pathlib.Path("/pilot/pilot_report.json")),("cause",pathlib.Path("/cause/cause_report.json")),("regression",pathlib.Path("/reg/regression_report.json"))]:report["inputs"][name]=sha(p)
try:
 for m in (13000,14000,15000):
  k=f"{m}_restored";pr=pilot["points"][k];rg=reg["points"][k]
  assert pr["workspace_sha256"]==rg["workspace_sha256"]==sha(pathlib.Path(f"/cause/{k}/workspace.root"))
  if m==14000:
   assert p4["workspace_sha256"]==rg["workspace_sha256"]
   assert p4["merged"]["null_count"]==p4["merged"]["alt_count"]==500
   r=p4["merged"];p=pathlib.Path("/p4/merged_1000.root");merged=True
  else:
   r=pr;files=list(pathlib.Path(f"/pilot/{k}").glob("higgsCombine*.HybridNew*.root"));assert len(files)==1;p=files[0];merged=False
  row=read(m,p,r,merged)
  assert abs(-2*(row["q_data_raw"]-.0001)-rg["corrected_tev"])<.002
  lo,hi=row["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"]
  row["classification"]="EXCLUDED_MC_ROBUST" if hi is not None and hi<.05 else "NOT_EXCLUDED_MC_ROBUST" if lo>.05 else "INCONCLUSIVE_MC"
  report["points"][k]=row
 masses=(13000,14000,15000)
 points=[report["points"][f"{m}_restored"] for m in masses]
 nominal=[[a,b] for a,b,x,y in zip(masses,masses[1:],points,points[1:]) if x["CLs"]<.05<=y["CLs"]]
 robust=[[a,b] for a,b,x,y in zip(masses,masses[1:],points,points[1:]) if x["classification"]=="EXCLUDED_MC_ROBUST" and y["classification"]=="NOT_EXCLUDED_MC_ROBUST"]
 report["nominal_crossing_brackets_GeV"]=nominal
 report["nominal_crossing_bracket_GeV"]=nominal[0] if len(nominal)==1 else None
 report["robust_crossing_brackets_GeV"]=robust
 report["robust_crossing_bracket_GeV"]=robust[0] if len(robust)==1 else None
 report["interpolation_policy"]="No point estimate reported: sparse masses, zero-tail pilot at 13 TeV, unvalidated signal interpolation."
 report["archive_ADD_card_names"]=sorted(p.name for p in pathlib.Path("/cards").glob("chi_datacard*ADD*.txt"))
 report["cms_metadata_from_cause_report"]=cause["paper"]
 report["asymptotic_restored_source"]=cause["points"]
 report["status"]="P5_FULL_PLANNED_SCOPE_COMPLETE"
except Exception as e:
 report["error"]=repr(e)
p=out/"p5_report.json";tmp=out/"p5_report.tmp";tmp.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");tmp.replace(p)
print(json.dumps({k:v for k,v in report.items() if k!="asymptotic_restored_source"},indent=2),flush=True)
raise SystemExit(0 if report["status"]=="P5_FULL_PLANNED_SCOPE_COMPLETE" else 2)
