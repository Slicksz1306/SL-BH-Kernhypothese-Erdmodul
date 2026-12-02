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
report={"status":"RUNNING","scope":"isolated TEV POI snapshot and constant NLL offset instrumentation; no CLs","workspace_sha256":sha(wpath),"reference_q":1.375925898551941,"results":{}}
assert report["workspace_sha256"]=="6727389ee9fc987c54e5e0e50cecc21ddb922a0f726eccfeaf94f608af8f5abf"
def save():
 t=out/"report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"offset_report.json")
save()
cpp=r'''
#include "interface/ProfiledLikelihoodRatioTestStatExt.h"
#include "interface/CascadeMinimizer.h"
#include "interface/CachingNLL.h"
#include <RooRealVar.h>
#include <RooFit.h>
#include <vector>
#include <memory>
#include <stdexcept>
std::vector<double> sl_tev_trace(RooAbsPdf &pdf, RooAbsData &data, const RooArgSet &obs, const RooArgSet &nuis, RooRealVar &x, int mode) {
    std::vector<double> ret;
    std::unique_ptr<RooArgSet> vars(pdf.getVariables());
    RooArgSet initial; vars->snapshot(initial);
    RooArgSet n0; nuis.snapshot(n0);
    RooArgSet s0,s1;
    auto create=[&](){return std::unique_ptr<RooAbsReal>(pdf.createNLL(data,RooFit::Constrain(nuis),RooFit::Offset(false)));};
    x.setVal(0);x.setConstant(true);
    auto shared=create();
    for(int ep=0;ep<=1;++ep){
        x.setVal(ep);x.setConstant(true);
        CascadeMinimizer min(*shared,CascadeMinimizer::Constrained,&x);
        min.setStrategy(1);
        bool ok=min.minimize(-1);
        ret.push_back(ok);ret.push_back(x.getVal());ret.push_back(shared->getVal());
        RooArgSet current(nuis);current.add(x);
        current.snapshot(ep==0?s0:s1);
    }
    shared.reset();
    x.setVal(1);x.setConstant(true);
    RooArgSet aliased(x),detached;
    detached.addClone(x);
    detached.setRealValue("x",mode==2?1.:0.);
    RooArgSet &nullPOI=mode==0?aliased:detached;
    ret.push_back(x.getVal());ret.push_back(nullPOI.getRealValue("x"));
    // Same assignments as ProfiledLikelihoodRatioTestStatOpt::Evaluate.
    *vars=n0;*vars=s0;
    ret.push_back(x.getVal());ret.push_back(nullPOI.getRealValue("x"));
    *vars=nullPOI;
    ret.push_back(x.getVal());ret.push_back(x.isConstant());
    auto nll0=create();
    auto *cached0=dynamic_cast<cacheutils::CachingSimNLL*>(nll0.get());
    if(!cached0)throw std::runtime_error("expected CachingSimNLL for null");
    double pre0=nll0->getVal();
    CascadeMinimizer m0(*nll0,CascadeMinimizer::Constrained);m0.setStrategy(0);
    bool ok0=m0.minimize(-1);
    double a=nll0->getVal();
    ret.push_back(pre0);ret.push_back(ok0);ret.push_back(x.getVal());ret.push_back(a);
    cached0->clearConstantZeroPoint();cached0->clearZeroPoint();
    double ac=nll0->getVal();ret.push_back(ac);
    *vars=n0;*vars=s1;
    ret.push_back(x.getVal());ret.push_back(x.isConstant());
    auto nll1=create();
    auto *cached1=dynamic_cast<cacheutils::CachingSimNLL*>(nll1.get());
    if(!cached1)throw std::runtime_error("expected CachingSimNLL for alt");
    double pre1=nll1->getVal();
    CascadeMinimizer m1(*nll1,CascadeMinimizer::Constrained);m1.setStrategy(0);
    bool ok1=m1.minimize(-1);
    double b=nll1->getVal();
    ret.push_back(pre1);ret.push_back(ok1);ret.push_back(x.getVal());ret.push_back(b);
    cached1->clearConstantZeroPoint();cached1->clearZeroPoint();
    double bc=nll1->getVal();ret.push_back(bc);
    ret.push_back(2*(b-a));ret.push_back(2*(bc-ac));
    *vars=initial;x.setVal(1);x.setConstant(true);
    // Compare with the real compiled class using the same snapshots and input.
    ProfiledLikelihoodRatioTestStatOpt actual(obs,pdf,pdf,&nuis,s0,s1);
    ret.push_back(-2*actual.Evaluate(data,nullPOI));
    *vars=initial;
    return ret;
}
'''
(out/"tev_trace.cc").write_text(cpp)
def cli(mode,extra):
 d=out/mode;d.mkdir(exist_ok=False)
 args=["combine","-M","HybridNew","-d",str(wpath),"-m","14000","--redefineSignalPOIs","x","--setParameters","x=0","--setParameterRanges","x=0,1","--rMin","0","--rMax","1","--frequentist","--testStat","TEV","--rule","CLs","--singlePoint","1","--onlyTestStat","--optimizeTestStatistics","1","-v","2","-n",f"_{mode}",*extra]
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
 f.Close();return {"statistic":rows[0],"sha256":sha(p),"valid_output":True,"delta_from_reference":rows[0]-report["reference_q"]}
keys=["prefit0_ok","prefit0_x","prefit0_nll","prefit1_ok","prefit1_x","prefit1_nll","x_before","input_poi_before","x_after_snapshot","input_poi_after_snapshot","x_after_override","null_x_constant","null_nll_initial","null_fit_ok","null_x_final","null_nll_offset","null_nll_cleared","alt_x_before","alt_x_constant","alt_nll_initial","alt_fit_ok","alt_x_final","alt_nll_offset","alt_nll_cleared","q_separate_offsets","q_cleared_offsets","q_original_class"]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 fs={pool.submit(cli,k,e):k for k,e in [("default",[]),("remove_constant_offset",["--X-rtd","REMOVE_CONSTANT_ZERO_POINT=1"])]}
 try:
  assert ROOT.gSystem.Load("libHiggsAnalysisCombinedLimit")>=0
  assert ROOT.gInterpreter.Declare(cpp),"Cling declaration failed"
  for i,name in enumerate(("aliased","detached_zero","detached_one")):
   try:
    f=ROOT.TFile.Open(str(wpath),"READ");assert f and not f.IsZombie()
    w=f.Get("w");mc=w.obj("ModelConfig");data=w.data("data_obs");x=w.var("x")
    r=[float(v) for v in ROOT.sl_tev_trace(mc.GetPdf(),data,mc.GetObservables(),mc.GetNuisanceParameters(),x,i)]
    assert len(r)==len(keys) and all(math.isfinite(v) for v in r)
    result=dict(zip(keys,r));result["valid_output"]=True
    report["results"][name]=result
    print("TRACE",name,json.dumps(result),flush=True)
    f.Close()
   except Exception as e:report["results"][name]={"error":str(e),"valid_output":False}
   save()
 except Exception as e:report["instrumentation_error"]=str(e);save()
 for fut in concurrent.futures.as_completed(fs):
  name=fs[fut]
  try:r=read(fut.result())
  except Exception as e:r={"error":str(e),"valid_output":False}
  report["results"][name]=r;print("CLI_RESULT",name,json.dumps(r),flush=True);save()
required=("default","remove_constant_offset","aliased","detached_zero","detached_one")
report["status"]="DIAGNOSTIC_COMPLETE" if all(report["results"].get(k,{}).get("valid_output") is True for k in required) else "PARTIAL"
report["scientific_status"]="PARTIAL";save()
raise SystemExit(0 if report["status"]=="DIAGNOSTIC_COMPLETE" else 2)
