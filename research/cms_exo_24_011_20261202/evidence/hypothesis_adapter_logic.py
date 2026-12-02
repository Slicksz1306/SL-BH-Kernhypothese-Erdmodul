"""Pure logic for mapping the two datacard signal processes to x endpoints."""


def scale_for_process(is_signal, is_alt, signal_norms):
    """Map nominal QCD+BSM to x and ALT/QCD to 1-x.

    HiggsJPC's base mapping assigns x to ALT and 1-x to nominal. The CMS QBH
    README and these cards define the opposite endpoint semantics.
    """
    if not is_signal:
        return 1
    if True not in signal_norms or False not in signal_norms:
        raise ValueError("base physics model did not define both endpoint scales")
    return signal_norms[not is_alt]
