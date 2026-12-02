"""QBH-specific tested adapter: x=0 QCD, x=1 QCD+BSM.

The base HiggsJPC model maps x to process names containing ALT. These official
cards define ALT as QCD, so that mapping is inverted here without changing the
physical x range [0, 1].
"""
from HiggsAnalysis.CombinedLimit.HiggsJPC import TwoHypotesisHiggs
from hypothesis_adapter_logic import scale_for_process


class QCDPlusBSMAtOne(TwoHypotesisHiggs):
    def getYieldScale(self, bin_name, process):
        is_signal = bool(self.DC.isSignal[process])
        is_alt = self.altSignal in process
        return scale_for_process(is_signal, is_alt, self.sigNorms)

    def doParametersOfInterest(self):
        super().doParametersOfInterest()
        x = self.modelBuilder.out.var("x")
        if not x:
            raise RuntimeError("two-hypothesis base model did not create POI x")
        x.setRange(0.0, 1.0)
        x.setVal(0.0)


qcdPlusBSMAtOne = QCDPlusBSMAtOne()
