"""P15 minimal GR matching audit and ideal massive-boson thermal flux.
No physical Proca greybody calculation; no SL-specific interaction inferred."""
import math
from scipy.integrate import quad
def positive(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0:raise ValueError("positive finite")
    return float(x)
def nonnegative(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0:raise ValueError("nonnegative finite")
    return float(x)
def gravity(E_tev,G,c,hbar,ev):
    E=positive(E_tev)*1e12*positive(ev)
    ep=math.sqrt(positive(hbar)*positive(c)**5/positive(G))
    return {"E_over_Planck":E/ep,"alpha_G":(E/ep)**2,
            "massless_spin2_exchange":True,"heavy_vector_from_minimal_GR_tree":False,
            "flavor_changing_vector_matching":None,"SL_cross_section_fb":None}
def thermals(radius,G,c,hbar,ev):
    r=positive(radius);G=positive(G);c=positive(c);hbar=positive(hbar);ev=positive(ev)
    m=r*c*c/(2*G)
    return m,hbar*c/(4*math.pi*r*ev*1e12)
def flux(y):
    """Ideal flat-space flux per polarization relative to massless same-T flux.
    Integral x*(x^2-y^2)/(exp(x)-1) dx from y to infinity, divided by pi^4/15.
    Stable exp(-x) form; this is NOT a BH greybody transmission factor.
    """
    y=nonnegative(y)
    if y>100:raise ValueError("declared thermal ratio domain")
    # Shift x=y+t and factor exp(-y) outside the quadrature.
    # This preserves relative accuracy in exponentially suppressed tails.
    def f(t):
        x=y+t
        if x==0:return 0.
        return x*t*(x+y)*math.exp(-t)/(-math.expm1(-x))
    v,e=quad(f,0,math.inf,epsabs=1e-14,epsrel=1e-12)
    return v*math.exp(-y)*15/math.pi**4
def flux_series(y,n=10000):
    y=nonnegative(y)
    if y>100 or n<1:raise ValueError("domain")
    return 15/math.pi**4*math.fsum(math.exp(-i*y)*(2*y*y/i**2+6*y/i**3+6/i**4) for i in range(1,n+1))
def pair(radius,Mx,G,c,hbar,ev,alpha,minmass):
    Mx=positive(Mx);alpha=positive(alpha)
    m,T=thermals(radius,G,c,hbar,ev)
    if m<positive(minmass):raise ValueError("mass guard")
    y=Mx/T
    ratio=flux(y);independent=flux_series(y)
    assert math.isclose(ratio,independent,rel_tol=1e-10,abs_tol=0.)
    occ=math.exp(-y)/(-math.expm1(-y))
    # Three ideal massive-vector polarizations versus two ideal photon polarizations.
    # This is an artificial common-area thermal surface model, not an actual emission rate.
    return {"rs_m":radius,"mass_kg":m,"kT_Hplus_TeV":T,"Mx_TeV":Mx,"threshold_over_kT":y,
            "Bose_occupation_at_threshold":occ,"ideal_flux_per_polarization_ratio":ratio,
            "ideal_vector_to_two_polarization_massless_flux_ratio":1.5*ratio,
            "independent_series_relative_error":abs(ratio/independent-1),
            "reduced_Compton_wavelength_m":hbar*c/(Mx*1e12*ev),
            "H0":{"Hawking_term_kg_s":0.,"thermal_spectrum":"DISABLED_BY_ASSUMPTION","other_emission":None},
            "Hplus":{"prior_BB_mass_loss_kg_s":-alpha/m**2,"physical_vector_emission_kg_s":None,
                     "total_emission_kg_s":None,"thermal_ratio_only":True},
            "SL_matching":None}
