import pathlib, subprocess, concurrent.futures, json, math, hashlib, shutil, os, sys
import ROOT
ROOT.gROOT.SetBatch(True)
root=pathlib.Path("/out")
inputs=pathlib.Path("/inputs/datacards")
model=pathlib.Path("/model")
sys.path.insert(0,str(model))
from root_model_gate import parse_card,validate_card,compare_values,values
points=[("RS1",m,f"QBH_RS1_{m}","QBH_RS",f"chi_datacard13TeV11_QBH_RS1_{m}_run2.txt") for m in (6000,6500,7000)]+[("ADD",m,f"QCDADD{m}","ADD",f"chi_datacard13TeV3_ADD{m}_run2.txt") for m in (13000,14000,15000)]
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def save(report):
 t=root/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(root/"scan_report.json")
def ident(f,m):return f"{f}_{m}"
def exec_cmd(args,cwd,label,env=None):
 (cwd/(label+".command.json")).write_text(json.dumps(args,indent=2)+"\n")
 print("STARTED",cwd.parent.name,cwd.name,label,flush=True)
 with (cwd/(label+".log")).open("x") as log:
  rc=subprocess.run(args,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,env=env).returncode
 (cwd/(label+".exitcode")).write_text(str(rc)+"\n")
 if rc:raise RuntimeError(f"{cwd}/{label}: exit {rc}")
def check_input(p):
 fam,m,signal,folder,cardname=p
 d=root/ident(fam,m);d.mkdir(exist_ok=False)
 card=inputs/folder/cardname
 shape=inputs/folder/f"datacard_shapelimit13TeV_GENnp-CP5-run2-{signal}_chi.root"
 c=parse_card(card)
 errors=validate_card(c,signal)
 if c["process"]!=[signal,signal+"_ALT","QCD"]*8:errors.append("process order")
 if len(c["shapes"])!=32:errors.append("shape row count")
 if any(len(r)<6 or pathlib.PurePosixPath(r[3]).name!=shape.name or ";" in r[4] or ";" in r[5] for r in c["shapes"]):errors.append("unexpected shape file or cycle")
 assert not errors,errors
 f=ROOT.TFile.Open(str(shape),"READ");assert f and not f.IsZombie()
 ref={};keynames=set(k.GetName() for k in f.GetListOfKeys())
 for row in c["shapes"]:
  obj=f.Get(row[4]);assert obj and obj.InheritsFrom("TH1"),row
  assert all(math.isfinite(x) for x in values(obj)),row
 for name in sorted(keynames):
  if not(name.startswith(signal+"_ALT#") or name.startswith("QCD#") or name.startswith("data_obs#")):continue
  obj=f.Get(name);assert obj and obj.InheritsFrom("TH1"),name
  vals=values(obj);edges=[float(obj.GetXaxis().GetBinLowEdge(i)) for i in range(1,obj.GetNbinsX()+2)]
  assert all(math.isfinite(x) for x in vals+edges),name
  ref[name.replace(signal,"<MODEL>")]=(vals,edges)
 count=int(f.GetListOfKeys().GetEntries());f.Close()
 assert ref and any(n.startswith("<MODEL>_ALT#") for n in ref)
 # Only rewrite the exact original path token in each shapes directive.
 raw=card.read_bytes()
 lines=raw.splitlines(keepends=True)
 oldpaths={r[3].encode() for r in c["shapes"]};assert len(oldpaths)==1
 old=next(iter(oldpaths));new=shape.name.encode()
 n=0;out=[]
 for line in lines:
  if line.lstrip().startswith(b"shapes "):
   assert line.count(old)==1
   line=line.replace(old,new,1);n+=1
  out.append(line)
 assert n==32
 adapted=d/cardname;adapted.write_bytes(b"".join(out))
 shutil.copy2(shape,d/shape.name);assert sha(shape)==sha(d/shape.name)
 return {"card_sha256":sha(card),"adapted_sha256":sha(adapted),"shape_sha256":sha(shape),"active_key_names":len(keynames),"key_cycles":count,"reference_histograms":len(ref),"structural_pass":True},ref
report={"scope":"independent bounded adapter diagnostic; ADD convention and original CMS model equivalence pending","method":"AsymptoticLimits strictBounds picky and endpoint","adapter_sha256":sha(model/"qbh_two_hypothesis.py"),"gate_sha256":sha(model/"root_model_gate.py"),"points":{},"family_gates":{},"status":"PREFLIGHT"}
ready=[]
for fam in ("RS1","ADD"):
 refs={};valid=[]
 for p in (p for p in points if p[0]==fam):
  key=ident(fam,p[1])
  try:
   prov,ref=check_input(p);report["points"][key]=prov;refs[key]=ref;valid.append(p)
  except Exception as e:report["points"][key]={"error":str(e)}
 errors=[];n=0
 keys=list(refs)
 for i,a in enumerate(keys):
  for b in keys[i+1:]:
   if set(refs[a])!=set(refs[b]):errors.append(f"{a}/{b}: reference name mismatch");continue
   for k in refs[a]:
    v,e=refs[a][k];vv,ee=refs[b][k];n+=1
    if e!=ee or not compare_values(v,vv)["equal"]:errors.append(f"{a}/{b}:{k}")
 ok=len(valid)==3 and not errors and n>0
 report["family_gates"][fam]={"pass":ok,"comparisons":n,"error_count":len(errors),"errors":errors[:40]}
 if ok:ready.extend(valid)
 print("FAMILY_GATE",fam,json.dumps(report["family_gates"][fam]),flush=True)
 save(report)
def workspace(p):
 fam,m,sig,folder,card=p;d=root/ident(fam,m);w=d/"workspace.root"
 env=os.environ.copy();env["PYTHONPATH"]=str(model)+":"+env.get("PYTHONPATH","")
 exec_cmd(["text2workspace.py","-m",str(m),card,"-P","qbh_two_hypothesis:qcdPlusBSMAtOne","-o",str(w)],d,"workspace",env)
 return w
def gate(p,w):
 fam,m,sig,_,_=p
 f=ROOT.TFile.Open(str(w),"READ");assert f and not f.IsZombie()
 ws=f.Get("w");assert ws
 x=ws.var("x");assert x and x.getMin()==0 and x.getMax()==1
 names=sorted(a.GetName() for a in ws.allFunctions() if a.GetName().startswith("n_exp_bin") and sig in a.GetName())
 names=[n.replace("n_exp_","n_exp_final_",1) if ws.function(n.replace("n_exp_","n_exp_final_",1)) else n for n in names]
 assert len(names)==16,names
 vals={}
 for v in (0.,1.):
  x.setVal(v);vals[str(v)]={n:float(ws.function(n).getVal()) for n in names}
 for n in names:
  a,b=vals["0.0"][n],vals["1.0"][n]
  assert math.isfinite(a) and math.isfinite(b) and (abs(b)<1e-8 and a>0 if "_ALT" in n else abs(a)<1e-8 and b>0),(n,a,b)
 f.Close()
 return {"mapping_pass":True,"checked":16,"workspace_sha256":sha(w),"endpoint_yields":vals}
work={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(workspace,p):p for p in ready}
 for fut in concurrent.futures.as_completed(fs):
  p=fs[fut];key=ident(p[0],p[1])
  try:
   w=fut.result();report["points"][key].update(gate(p,w));work[key]=(p,w)
   print("MAPPING_PASS",key,flush=True)
  except Exception as e:report["points"][key]["error"]=str(e)
  save(report)
report["status"]="RUNNING";save(report)
def fit(key,p,w,mode):
 fam,m,sig,_,_=p
 d=root/key/mode;d.mkdir(exist_ok=False)
 args=["combine","-m",str(m),"-M","AsymptoticLimits","-d",str(w),"--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--strictBounds","--picky","-v","1","-n",f"_{mode}_{key}"]
 if mode=="endpoint":args+=["--singlePoint","1"]
 exec_cmd(args,d,"fit")
 files=list(d.glob("higgsCombine*.AsymptoticLimits*.root"));assert len(files)==1,files
 return files[0]
def parse(p,mode):
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 t=f.Get("limit");assert t
 rows=[{"quantile":float(r.quantileExpected),"limit":float(r.limit),"limitErr":float(r.limitErr)} for r in t];f.Close()
 assert len(rows)==6 and all(sum(abs(r["quantile"]-q)<1e-5 for r in rows)==1 for q in [-1,.025,.16,.5,.84,.975])
 assert all(math.isfinite(r["limit"]) and 0<=r["limit"]<=1+1e-8 and math.isfinite(r["limitErr"]) for r in rows)
 obs=next(r for r in rows if r["quantile"]==-1)
 return {"rows":rows,"observed":obs["limit"],"observed_boundary_censored":mode=="strict" and obs["limitErr"]==-1,"valid_output":True,"exitcode":0,"sha256":sha(p)}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 fs={pool.submit(fit,k,p,w,mode):(k,mode) for mode in ("endpoint","strict") for k,(p,w) in work.items()}
 for fut in concurrent.futures.as_completed(fs):
  k,mode=fs[fut]
  try:r=parse(fut.result(),mode)
  except Exception as e:r={"error":str(e),"valid_output":False}
  report["points"][k][mode]=r
  print("RESULT",k,mode,json.dumps(r),flush=True);save(report)
ok=len(work)==6 and all(v.get(k,{}).get("valid_output") is True for v in report["points"].values() for k in ("endpoint","strict"))
report["status"]="TECHNICAL_PASS" if ok else "PARTIAL";save(report)
raise SystemExit(0 if ok else 2)
