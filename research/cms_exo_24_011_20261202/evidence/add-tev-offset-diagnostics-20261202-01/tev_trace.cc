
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
