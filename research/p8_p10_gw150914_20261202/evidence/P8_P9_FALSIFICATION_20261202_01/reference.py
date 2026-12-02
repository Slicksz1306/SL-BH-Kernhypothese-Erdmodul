"""Conditional P8/P9 reference calculations. No physical Earth or SL collider rate."""
import math
from dataclasses import dataclass

def real(x,name):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError(name)
    return float(x)

def pos(x,name):
    x=real(x,name)
    if x<=0:raise ValueError(name)
    return x

def frac(x,name,upper=1):
    x=real(x,name)
    if not 0<=x<=upper:raise ValueError(name)
    return x

@dataclass(frozen=True)
class Constants:
    G:float
    c:float
    min_mass:float
    alpha:float
    year:float
    rho:float

def masses(m1,m2,k):
    m1=pos(m1,"m1");m2=pos(m2,"m2")
    if min(m1,m2)<k.min_mass:raise ValueError("outside classical reference guard")
    return m1,m2,m1+m2

def capture(m1,m2,v,k):
    """Parabolic quadrupole estimate, exclude strong-field annulus.
    The local homogeneous-density tidal ratio is only a diagnostic.
    This is not a material capture or merger cross section.
    """
    m1,m2,M=masses(m1,m2,k)
    v=pos(v,"v");u=v/k.c
    if u>.01:raise ValueError("outside chosen slow-encounter guard")
    rg=k.G*M/k.c**2
    eta=(m1/M)*(m2/M)
    rmax=rg*(85*math.pi*eta/(6*math.sqrt(2)*u*u))**(2/7)
    rmin=100*rg
    def b2(r):return r*r+2*rg*r/u**2
    bmax=math.sqrt(b2(rmax))
    tidal=4*math.pi*k.rho*bmax**3/(3*M)
    focus=rmax*u*u/rg
    status="REFERENCE_ONLY"
    annulus=None
    if rmax<=rmin:status="NO_CONTROLLED_ANNULUS"
    elif focus>.01:status="PARABOLIC_GUARD_FAIL"
    elif tidal>.01:status="LOCAL_TIDAL_GUARD_FAIL"
    else:annulus=math.pi*(b2(rmax)-b2(rmin))
    return {"r_p_max_m":rmax,"r_p_min_guard_m":rmin,"b_max_m":bmax,
            "focus_parameter":focus,"homogeneous_tidal_ratio":tidal,
            "weak_field_capture_annulus_m2":annulus,"status":status,
            "physical_merger_cross_section_m2":None}

def inspiral(m1,m2,a0,af,k):
    """Circular quadrupole evolution only to a weak-field cutoff."""
    m1,m2,M=masses(m1,m2,k)
    a0=pos(a0,"a0");af=pos(af,"af")
    rg=k.G*M/k.c**2
    if af<100*rg*(1-1e-14) or a0<af:raise ValueError("outside weak-field interval")
    # Use dimensionless radius, avoiding cancellation when a0~af.
    x=a0/rg;y=af/rg
    delta=(a0-af)/rg*(x+y)*(x*x+y*y)
    eta=(m1/M)*(m2/M)
    t=5*rg*delta/(256*k.c*eta)
    tidal=4*math.pi*k.rho*a0**3/(3*M)
    return {"duration_s":t,"a_initial_m":a0,"a_final_m":af,
            "homogeneous_tidal_ratio":tidal,
            "local_tidal_guard":tidal<=.01,
            "physical_merger_time_s":None}

def vacuum_half(m,k,f=1):
    m=pos(m,"mass");f=pos(f,"f")
    if m/2<k.min_mass:raise ValueError("half-mass outside project guard")
    return (7/8)*m**3/(3*f*k.alpha)

def vacuum_mass(m,t,k,f=1,variant="H+"):
    """Same initial mass, H+ constant-f Schwarzschild BB; stop at half mass."""
    m=pos(m,"mass");t=real(t,"t");f=pos(f,"f")
    if t<0 or m<k.min_mass or variant not in ("H0","H+"):raise ValueError("domain")
    if variant=="H0":return m
    if t>vacuum_half(m,k,f)*(1+1e-14):return None
    return m*math.exp(math.log1p(-3*f*k.alpha*t/m**3)/3)

def recoil_ledger(M,epsilon,beta,k):
    """Energy fractions at initial COM; radiation momentum must be causal.
    Spin/orbital angular momentum closure is NOT inferred.
    """
    M=pos(M,"M");e=frac(epsilon,"epsilon");beta=frac(beta,"beta")
    if e>=1 or beta>=1:raise ValueError("degenerate remnant")
    if beta*(1-e)>e+1e-14:raise ValueError("radiation momentum exceeds E/c")
    g=1/math.sqrt((1-beta)*(1+beta))
    mf=M*(1-e)/g
    if mf<k.min_mass:raise ValueError("remnant outside guard")
    E0=M*k.c**2;Ef=g*mf*k.c**2;Er=e*E0;pf=beta*Ef/k.c
    return {"rest_mass_final_kg":mf,"E_rad_J":Er,"E_final_J":Ef,
            "recoil_m_s":beta*k.c,"remnant_momentum_kg_m_s":pf,
            "energy_relative_residual":(Ef+Er-E0)/E0,
            "radiation_momentum_compatible":True,"angular_momentum_closure":None}

def amplitude_ratio(measured,sm,stat_lo,stat_hi,sys_lo,sys_hi):
    """Fixed SM central value, only C10-like amplitude rescaling.
    Quadrature 1.96-sigma envelope is illustrative, NOT an official CL.
    No lifetime, phase, covariance or nuisance likelihood inferred.
    """
    m=pos(measured,"measurement");s=pos(sm,"SM")
    errors=[real(v,"error") for v in (stat_lo,stat_hi,sys_lo,sys_hi)]
    if min(errors)<0:raise ValueError("negative uncertainty")
    lo=max(0,m-1.96*math.hypot(errors[0],errors[2]))/s
    hi=(m+1.96*math.hypot(errors[1],errors[3]))/s
    l,h=math.sqrt(lo),math.sqrt(hi)
    return {"rate_ratio":m/s,"amplitude_abs_central":math.sqrt(m/s),
            "illustrative_rate_envelope":[lo,hi],"illustrative_amplitude_envelope":[l,h],
            "real_delta_C10_over_SM_branches":[[-1-h,-1-l],[l-1,h-1]],
            "official_confidence_interval":None,"SL_coupling_limit":None}

def signal_yield(lumi_fb,sigma_fb,branching,acceptance,efficiency):
    L=pos(lumi_fb,"L");s=real(sigma_fb,"sigma")
    if s<0:raise ValueError("sigma")
    return L*s*frac(branching,"branching")*frac(acceptance,"acceptance")*frac(efficiency,"efficiency")
