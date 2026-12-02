"""P8: conditional classical 4D Kerr merger bounds, not a capture model."""
import math
from dataclasses import dataclass

def finite(x, name):
    if isinstance(x, bool) or not isinstance(x, (int,float)) or not math.isfinite(x):
        raise ValueError(name)
    return float(x)

def positive(x,name):
    x=finite(x,name)
    if x<=0:raise ValueError(name)
    return x

def spin(x):
    x=finite(x,"spin")
    if abs(x)>1:raise ValueError("outside Kerr bound")
    return x

def factor(chi):
    x=abs(spin(chi))
    return (1+math.sqrt((1-x)*(1+x)))/2

def fractions(q):
    q=positive(q,"q")
    if q>1:raise ValueError("q=m_small/m_large must be <=1")
    return 1/(1+q),q/(1+q)

def area_ratio(q, chi1, chi2, chif, epsilon):
    a,b=fractions(q)
    e=finite(epsilon,"radiation fraction")
    if not 0<=e<1:raise ValueError("epsilon")
    return (1-e)**2*factor(chif)/(a*a*factor(chi1)+b*b*factor(chi2))

def max_loss(q,chi1,chi2,chif):
    """Necessary area-law bound; negative means no nonnegative loss allowed."""
    a,b=fractions(q)
    return 1-math.sqrt((a*a*factor(chi1)+b*b*factor(chi2))/factor(chif))

@dataclass(frozen=True)
class Constants:
    G:float
    c:float
    hbar:float
    mp:float
    lp:float
    min_mass:float
    heat_reference:float

def scales(total_mass,q,chi1,chi2,chif,epsilon,k):
    total_mass=positive(total_mass,"mass")
    a,b=fractions(q)
    ratio=area_ratio(q,chi1,chi2,chif,epsilon)
    mf=total_mass*(1-epsilon)
    if min(total_mass*a,total_mass*b,mf)<k.min_mass:
        raise ValueError("UNDEFINED: below project classical reference mass guard")
    if ratio<1-1e-12:raise ValueError("violates classical area bound")
    er=epsilon*total_mass*k.c**2
    return {"m1_kg":total_mass*a,"m2_kg":total_mass*b,"mf_kg":mf,
            "radiated_energy_J":er,"area_ratio":ratio,
            "epsilon_bound":max_loss(q,chi1,chi2,chif),
            "mass_energy_relative_residual":(mf+er/k.c**2-total_mass)/total_mass,
            "J_final_kg_m2_s":chif*k.G*mf**2/k.c,
            "r_s_equivalent_final_m":2*k.G*mf/k.c**2,
            "kerr_outer_coordinate_radius_m":k.G*mf/k.c**2*(1+math.sqrt((1-abs(chif))*(1+abs(chif)))),
            "physical_merger_rate_s":None,"physical_heat_deposition_W":None}

def radius_mass(rs,k):
    return positive(rs,"Schwarzschild radius")*k.c**2/(2*k.G)

def energy_mass_tev(tev,k):
    return positive(tev,"TeV")*1e12*1.602176634e-19/k.c**2

def heat_rate_bound(energy,eta,budget):
    """If independent identical events deposit eta*E, and budget is allotted."""
    energy=positive(energy,"event energy");budget=positive(budget,"budget")
    eta=finite(eta,"deposition fraction")
    if not 0<=eta<=1:raise ValueError("eta")
    return None if eta==0 else budget/(eta*energy)
