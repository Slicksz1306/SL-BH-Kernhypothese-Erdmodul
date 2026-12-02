"""P12 conditional matching interfaces. No SL cross section or official recast."""
import math
import numpy as np
from dataclasses import dataclass

def finite(x,name):
    if isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x):
        raise ValueError(name)
    return float(x)

def positive(x,name):
    x=finite(x,name)
    if x<=0:raise ValueError(name)
    return x

def probability(x,name):
    x=finite(x,name)
    if not 0<=x<=1:raise ValueError(name)
    return x

def gravity_scales(radius_m,energy_tev,G,c,hbar):
    r=positive(radius_m,"radius");e=positive(energy_tev,"energy")
    G=positive(G,"G");c=positive(c,"c");hbar=positive(hbar,"hbar")
    J_per_TeV=1.602176634e-7
    m=r*c*c/(2*G);mc2=m*c*c
    E=e*J_per_TeV
    planck_E=math.sqrt(hbar*c**5/G)
    return {"target_mass_kg":m,"target_rest_energy_TeV":mc2/J_per_TeV,
            "beam_energy_TeV":e,"rest_energy_over_beam":mc2/E,
            "beam_mass_equivalent_kg":E/c**2,"beam_formal_4D_rs_m":2*G*E/c**4,
            "beam_over_planck_energy":E/planck_E,
            "alpha_G_4D_dimensionless":(E/planck_E)**2,
            "direct_formation_kinematically_allowed":mc2<=E,
            "physical_production_cross_section_fb":None}

def event_yield(lumi_fb_inv,sigma_fb,branching,acceptance,efficiency):
    L=positive(lumi_fb_inv,"luminosity")
    s=finite(sigma_fb,"sigma")
    if s<0:raise ValueError("sigma")
    return L*s*probability(branching,"branching")*probability(acceptance,"acceptance")*probability(efficiency,"efficiency")

def shape(y):
    a=np.asarray(y,dtype=float)
    if a.ndim!=1 or len(a)<2 or not np.isfinite(a).all() or np.any(a<0):
        raise ValueError("nonnegative finite one-dimensional yields required")
    s=float(a.sum())
    if not math.isfinite(s) or s<=0:raise ValueError("empty shape")
    return a/s

@dataclass(frozen=True)
class AmplitudeFixture:
    """One real dimensionless deformation g; coefficients in fb per truth bin.
    Exact squared-amplitude fixture, not a dimension-six truncated SMEFT prediction.
    Response P(reco bin | truth bin) includes selection efficiency once.
    Synthetic demonstration only; never passed to an experimental likelihood.
    """
    base_fb:tuple
    interference_fb:tuple
    quadratic_fb:tuple
    response:tuple
    max_energy_tev:float
    cutoff_tev:float
    def __post_init__(self):
        b,i,q=(np.asarray(a,dtype=float) for a in (self.base_fb,self.interference_fb,self.quadratic_fb))
        if b.ndim!=1 or len(b)<2 or i.shape!=b.shape or q.shape!=b.shape:
            raise ValueError("bin dimensions")
        if not all(np.isfinite(a).all() for a in (b,i,q)) or np.any(b<0) or np.any(q<0):
            raise ValueError("invalid coefficient")
        if np.any(np.abs(i)>2*np.sqrt(b*q)+1e-12):
            raise ValueError("interference violates amplitude Cauchy-Schwarz bound")
        r=np.asarray(self.response,dtype=float)
        if r.ndim!=2 or r.shape[1]!=len(b) or r.shape[0]<2 or not np.isfinite(r).all() or np.any(r<0) or np.any(r.sum(axis=0)>1+1e-12):
            raise ValueError("invalid probability response")
        if positive(self.max_energy_tev,"max energy")>=positive(self.cutoff_tev,"cutoff"):
            raise ValueError("outside declared toy EFT energy guard")
    def predict(self,g,L):
        g=finite(g,"g");L=positive(L,"luminosity")
        if abs(g)>1:raise ValueError("outside declared fixture coupling domain")
        b,i,q=(np.asarray(a,dtype=float) for a in (self.base_fb,self.interference_fb,self.quadratic_fb))
        truth=b+g*i+g*g*q
        if not np.isfinite(truth).all() or np.any(truth<-1e-12):
            raise ValueError("invalid total truth rate")
        truth=np.maximum(truth,0)
        reco=np.asarray(self.response)@truth*L
        return {"truth_fb":truth.tolist(),"reco_expected_counts":reco.tolist(),
                "normalized_reco_bin_fractions":shape(reco).tolist(),
                "experimental_CLs":None,"purpose":"TEST_FIXTURE"}

def c10_rate(real_delta,imag_delta=0.):
    """Fixed SM, pure real/complex C10-amplitude rescaling, equal lifetime convention."""
    x=finite(real_delta,"real delta");y=finite(imag_delta,"imag delta")
    return (1+x)**2+y*y

def c10_real_branches(rate):
    r=finite(rate,"rate")
    if r<0:raise ValueError("rate")
    s=math.sqrt(r)
    return [-1-s,-1+s]

def c10_circle(rate,angle):
    r=finite(rate,"rate");a=finite(angle,"angle")
    if r<0:raise ValueError("rate")
    return [-1+math.sqrt(r)*math.cos(a),math.sqrt(r)*math.sin(a)]

REQUIRED={
 "CMS_QBH":("SL_production_amplitude","gravity_scale_convention","parton_cross_section","PDF_convolution","decay_and_lifetime_model","selection_and_response","model_likelihood_validation"),
 "CMS_ADD":("SL_effective_operator","matching_coefficient_and_convention","interference_and_validity","PDF_convolution","selection_and_response","model_likelihood_validation"),
 "LHCB":("SL_flavor_operator","gauge_consistent_matching","scale_running","complex_Wilson_coefficients","lifetime_and_hadronic_inputs","correlated_likelihood"),
}
def readiness(channel,fields):
    if channel not in REQUIRED:raise ValueError("unknown channel")
    required=set(REQUIRED[channel])
    if not isinstance(fields,dict) or set(fields)-required:raise ValueError("unknown field")
    # Only evidence identifiers accepted, not numerical guesses. Presence is not validation.
    if any(v is not None and (not isinstance(v,str) or not v.strip()) for v in fields.values()):
        raise ValueError("evidence identifiers required")
    missing=[k for k in REQUIRED[channel] if not fields.get(k)]
    return {"channel":channel,"missing":missing,"status":"BLOCKED_MATCHING" if missing else "REVIEW_REQUIRED",
            "sigma_SL_project_fb":None,"SL_exclusion":None,
            "physical_validation":False}
