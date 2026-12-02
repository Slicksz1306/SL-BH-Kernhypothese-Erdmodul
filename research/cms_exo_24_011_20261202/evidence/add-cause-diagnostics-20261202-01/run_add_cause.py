import pathlib, subprocess, concurrent.futures, json, math, hashlib, os, sys
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
base=pathlib.Path("/baseline")
model=pathlib.Path("/model")
report={"status":"PREFLIGHT","scope":"ADD channel selection and bin3 template sensitivity; not official reproduction","points":{},"paper":"arXiv:2603.25458v1 section 7 and table 5","kept_channels":[0,3,4,5,6,7],"variants":{"selected":"remove bin1/bin2, retain original bin3 QCD","restored":"same channels, restore original archived nominal bin3 if available and distinct"}}
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"cause_report.json")
def run_cmd(args,d,label,env=None):
 (d/(label+".command.json")).write_text(json.dumps(args,indent=2))
 with (d/(label+".log")).open("x") as f:
  rc=subprocess.run(args,cwd=d,stdout=f,stderr=subprocess.STDOUT,env=env).returncode
 (d/(label+".exitcode")).write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{label} exited {rc}; see {d}")
def hist(f,n):
 h=f.Get(n)
 if not h or not h.InheritsFrom("TH1"):raise ValueError("missing histogram "+n)
 vals=[float(h.GetBinContent(i)) for i in range(h.GetNbinsX()+2)]
 edges=[float(h.GetXaxis().GetBinLowEdge(i)) for i in range(1,h.GetNbinsX()+2)]
 assert all(math.isfinite(x) for x in vals+edges),n
 return vals,edges,float(h.Integral())
def prepare(m):
 sig=f"QCDADD{m}"
 d=base/f"ADD_{m}"
 card=d/f"chi_datacard13TeV3_ADD{m}_run2.txt"
 shape=d/f"datacard_shapelimit13TeV_GENnp-CP5-run2-{sig}_chi.root"
 rows=[l.split() for l in card.read_text().splitlines() if l.strip() and not l.lstrip().startswith("#")]
 keep=[0,3,4,5,6,7];keepcols=[3*i+j for i in keep for j in range(3)]
 nuisance=[r for r in rows if len(r)==26 and r[1] in ("shape","shapeN2","lnN")]
 assert len(nuisance)==149,(m,len(nuisance))
 rates=next(r for r in rows if r[0]=="rate");assert len(rates)==25
 r3=next(r for r in rows if r[:3]==["shapes",sig,"bin3"])
 assert r3[4].startswith(sig+"_ALT#chi4200_4800"),r3
 f=ROOT.TFile.Open(str(shape),"READ");assert f and not f.IsZombie()
 nominal=r3[4].replace(sig+"_ALT#",sig+"#",1)
 alt=r3[4]
 info={"source_card_sha256":sha(card),"source_root_sha256":sha(shape),"bin3_nominal":nominal,"bin3_alt":alt}
 restore=False
 try:
  av,ae,ai=hist(f,alt);nv,ne,ni=hist(f,nominal)
  assert ae==ne and ai>0 and ni>0
  info["bin3_hist"]={"nominal":nv,"alt":av,"nominal_integral":ni,"alt_integral":ai,"max_abs_shape_difference":max(abs(a/ai-b/ni) for a,b in zip(nv,av))}
  assert math.isclose(ai,float(rates[10]),rel_tol=1e-6,abs_tol=1e-6)
  assert math.isclose(ni,float(rates[10]),rel_tol=1e-6,abs_tol=1e-6),"nominal normalization mismatch"
  assert info["bin3_hist"]["max_abs_shape_difference"]>1e-10,"nominal shape equals ALT"
  for r in nuisance:
   if r[1] in ("shape","shapeN2") and r[11]!="-":
    for direction in ("Up","Down"):
     n=r3[5].replace(sig+"_ALT#",sig+"#",1).replace("$SYSTEMATIC",r[0]+direction)
     _,edges,integral=hist(f,n);assert edges==ne and integral>0,n
  restore=True
 except Exception as e:info["restore_blocker"]=str(e)
 finally:f.Close()
 info["restore_available"]=restore
 ready=[]
 for variant in ["selected"]+(["restored"] if restore else []):
  target=out/f"{m}_{variant}";target.mkdir(exist_ok=False)
  output=[]
  for r in rows:
   r=list(r)
   if r[0]=="imax":r[1]="6"
   elif r[0]=="kmax":r[1]="*"
   elif r[0]=="shapes":
    assert r[2].startswith("bin") and pathlib.PurePosixPath(r[3]).name==shape.name
    if int(r[2][3:]) not in keep:continue
    r[3]=str(shape)
    if variant=="restored" and r[:3]==["shapes",sig,"bin3"]:
     r[4]=nominal;r[5]=r[5].replace(sig+"_ALT#",sig+"#",1)
   elif r[0] in ("bin","observation","process","rate"):
    if len(r)==9:r=[r[0]]+[r[1+i] for i in keep]
    elif len(r)==25:r=[r[0]]+[r[1+i] for i in keepcols]
    else:raise ValueError(("bad row",r[:3],len(r)))
   elif len(r)==26 and r[1] in ("shape","shapeN2","lnN"):
    r=r[:2]+[r[2+i] for i in keepcols]
    if all(x=="-" for x in r[2:]):continue
   elif r[0]!="jmax" and not set(r[0])=={"-"}:raise ValueError(("unknown card row",r[:4]))
   output.append(" ".join(r))
  new=target/"card.txt";new.write_text("\n".join(output)+"\n")
  assert len([r for r in output if r.startswith("shapes ")])==24
  ready.append((m,variant,target))
  info[variant]={"card_sha256":sha(new)}
 return info,ready
ready=[]
for m in (13000,14000,15000):
 try:
  info,work=prepare(m);report["points"][str(m)]=info;ready+=work
  print("TEMPLATE_CHECK",m,json.dumps(info),flush=True)
 except Exception as e:report["points"][str(m)]={"error":str(e)};print("PREFLIGHT_ERROR",m,str(e),flush=True)
 save()
def calculate(item):
 m,variant,d=item
 w=d/"workspace.root";env=os.environ.copy();env["PYTHONPATH"]=str(model)+":"+env.get("PYTHONPATH","")
 run_cmd(["text2workspace.py","-m",str(m),"card.txt","-P","qbh_two_hypothesis:qcdPlusBSMAtOne","-o",str(w)],d,"workspace",env)
 return item,w
def check(item,w):
 m,variant,d=item;sig=f"QCDADD{m}"
 f=ROOT.TFile.Open(str(w),"READ");assert f and not f.IsZombie()
 ws=f.Get("w");x=ws.var("x");assert x and x.getMin()==0 and x.getMax()==1
 names=sorted(a.GetName() for a in ws.allFunctions() if a.GetName().startswith("n_exp_bin") and sig in a.GetName())
 names=[n.replace("n_exp_","n_exp_final_",1) if ws.function(n.replace("n_exp_","n_exp_final_",1)) else n for n in names]
 assert len(names)==12,names
 vals={}
 for v in (0.,1.):
  x.setVal(v);vals[str(v)]={n:float(ws.function(n).getVal()) for n in names}
 for n in names:
  a,b=vals["0.0"][n],vals["1.0"][n]
  assert math.isfinite(a) and math.isfinite(b) and (abs(b)<1e-8 and a>0 if "_ALT" in n else abs(a)<1e-8 and b>0),(n,a,b)
 f.Close();return {"mapping_pass":True,"mapping_count":len(names),"workspace_sha256":sha(w),"endpoint_yields":vals}
work=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(calculate,it):it for it in ready}
 for fut in concurrent.futures.as_completed(fs):
  it=fs[fut];m,v,d=it
  try:
   _,w=fut.result();report["points"][str(m)][v].update(check(it,w));work.append((it,w));print("MAPPING_PASS",m,v,flush=True)
  except Exception as e:report["points"][str(m)][v]["error"]=str(e)
  save()
report["status"]="RUNNING";save()
def fit(it,w):
 m,v,d=it
 args=["combine","-m",str(m),"-M","AsymptoticLimits","-d",str(w),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--strictBounds","--picky","--singlePoint","1","-v","1","-n",f"_{v}_{m}"]
 run_cmd(args,d,"fit")
 files=list(d.glob("higgsCombine*.AsymptoticLimits*.root"));assert len(files)==1
 return files[0]
def read(p):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[{"quantile":float(r.quantileExpected),"limit":float(r.limit),"limitErr":float(r.limitErr)} for r in t];f.Close()
 assert len(rows)==6 and all(sum(abs(r["quantile"]-q)<1e-5 for r in rows)==1 for q in [-1,.025,.16,.5,.84,.975])
 assert all(math.isfinite(r["limit"]) and r["limit"]>=0 and math.isfinite(r["limitErr"]) for r in rows)
 return {"rows":rows,"observed":next(r["limit"] for r in rows if r["quantile"]==-1),"expected_median":next(r["limit"] for r in rows if r["quantile"]==.5),"sha256":sha(p),"valid_output":True}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(fit,it,w):it for it,w in work}
 for fut in concurrent.futures.as_completed(fs):
  m,v,d=fs[fut]
  try:r=read(fut.result())
  except Exception as e:r={"error":str(e),"valid_output":False}
  report["points"][str(m)][v]["fit"]=r;print("RESULT",m,v,json.dumps(r),flush=True);save()
ok=len(ready)>=3 and len(work)==len(ready) and all(report["points"][str(m)][v].get("fit",{}).get("valid_output") is True for m,v,d in ready)
report["status"]="TECHNICAL_PASS" if ok else "PARTIAL"
report["scientific_status"]="PARTIAL";save()
raise SystemExit(0 if ok else 2)
