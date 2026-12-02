"""P8.7 conditional vacuum benchmark. SI; no Earth capture or QG claim."""
import math
from dataclasses import dataclass

@dataclass(frozen=True)
class Constants:
    G:float
    c:float
    alpha:float
    min_mass:float

def positive(x):
    if isinstance(x,bool) or not math.isfinite(x) or x<=0:raise ValueError("positive finite value required")
    return x

def masses(m1,m2,k):
    for m in (m1,m2):
        positive(m)
        if m/2<k.min_mass:raise ValueError("outside half-mass reference guard")
    return m1+m2

def scale_times(times,M,source_total,z,k,solar):
    positive(M);positive(source_total);positive(solar)
    if not math.isfinite(z) or z<0:raise ValueError("redshift")
    s=M/(source_total*solar*(1+z))
    return [(t-times[0])*s for t in times],s

def half_time(m,k,f=1):
    return 7*positive(m)**3/(24*positive(f)*k.alpha)

def mass_factor(m,t,k,f):
    if f==0:return 1.
    u=3*f*k.alpha*t/m**3
    if not 0<=u<=.875+1e-12:raise ValueError("half-mass domain")
    return math.exp(math.log1p(-u)/3)

def loss_fraction(m,t,k,f):
    if f==0:return 0.
    return -math.expm1(math.log1p(-3*f*k.alpha*t/m**3)/3)

def simpson(fun,t,n):
    if n<2 or n%2:raise ValueError("even n")
    if t==0:return 0.
    h=t/n
    return h/3*math.fsum([fun(0),fun(t)]+[(4 if i%2 else 2)*fun(i*h) for i in range(1,n)])

def orbit(m1,m2,a0,k,variant,f=1,n=256):
    """Circular Newtonian/Peters + no-thrust isotropic adiabatic mass loss.
    Specific relative orbital angular momentum conserved by mass loss alone.
    No extra varying-mass quadrupole terms. Stop at 100 GM(t)/c^2 or half mass.
    """
    M=masses(m1,m2,k);positive(a0);positive(f)
    if variant not in ("H0","H+"):raise ValueError("variant")
    rg=k.G*M/k.c**2;cut=100*rg
    if a0<=cut:raise ValueError("initial separation must exceed cutoff")
    eta=(m1/M)*(m2/M);x=a0/rg
    tcc=5*rg*x**4/(256*k.c*eta)
    t0=tcc*(1-(cut/a0)**4)
    if variant=="H0":
        return {"status":"WEAK_FIELD_CUTOFF","t_s":t0,"a_m":cut,"m1_kg":m1,"m2_kg":m2,
                "H_loss_J":0.,"max_adiabatic_mass_fraction_per_orbit_bound":0.,"physical_merger":None}
    th=min(half_time(m1,k,f),half_time(m2,k,f))
    # Global conservative bound: a<=2*a0, M>=M0/2, m_i>=m_i0/2.
    period0=2*math.pi*math.sqrt(a0**3/(k.G*M))
    adiabatic=32*period0*f*k.alpha/min(m1,m2)**3
    if adiabatic>.01:
        return {"status":"ADIABATIC_GUARD_FAIL","t_s":None,"a_m":None,"m1_kg":None,"m2_kg":None,
                "H_loss_J":None,"max_adiabatic_mass_fraction_per_orbit_bound":adiabatic,"physical_merger":None}
    def factors(t):
        u=mass_factor(m1,t,k,f);v=mass_factor(m2,t,k,f)
        w=(m1*u+m2*v)/M
        return u,v,w
    def integrand(t):
        u,v,w=factors(t);return u*v*w**5
    def integral(t):
        if m1==m2:
            tev=m1**3/(3*f*k.alpha)
            return -tev*.3*math.expm1((10/3)*math.log1p(-t/tev))
        return simpson(integrand,t,n)
    # b=a*M(t)/M0; b^4/a0^4=1-integral(g)/tcc.
    # Cutoff condition b^4/a0^4=(cut/a0)^4*(M(t)/M0)^8.
    def delta(t):
        return 1-integral(t)/tcc-(cut/a0)**4*factors(t)[2]**8
    # Positive integrand decreases. The derivative of delta can change sign
    # near a boundary; bracket earliest crossing by a fine time scan.
    horizon=min(th,128*tcc)
    # If tcc is very small, g>=1/128 until half-mass; horizon suffices.
    lo=0.;hi=None
    for i in range(1,129):
        t=horizon*i/128
        if delta(t)<=0:hi=t;break
        lo=t
    if hi is not None:
        for _ in range(70):
            mid=(lo+hi)/2
            if delta(mid)>0:lo=mid
            else:hi=mid
        t=(lo+hi)/2;status="WEAK_FIELD_CUTOFF"
        a=cut*factors(t)[2]
    else:
        if horizon<th:raise ArithmeticError("missing cutoff bracket")
        t=th;status="HALF_MASS_STOP"
        u,v,w=factors(t)
        y=1-integral(t)/tcc
        if y<=0:raise ArithmeticError("negative orbit")
        a=a0*y**.25/w
    u,v,w=factors(t)
    return {"status":status,"t_s":t,"a_m":a,"m1_kg":m1*u,"m2_kg":m2*v,
            "H_loss_J":k.c**2*(m1*loss_fraction(m1,t,k,f)+m2*loss_fraction(m2,t,k,f)),
            "max_adiabatic_mass_fraction_per_orbit_bound":adiabatic,"physical_merger":None}

def critical_a(m1,m2,k,f=1):
    M=masses(m1,m2,k);f=positive(f)
    mdot=f*k.alpha*(1/m1**2+1/m2**2)
    return ((64/5)*k.G**3*m1*m2*M**2/(k.c**5*mdot))**.25
