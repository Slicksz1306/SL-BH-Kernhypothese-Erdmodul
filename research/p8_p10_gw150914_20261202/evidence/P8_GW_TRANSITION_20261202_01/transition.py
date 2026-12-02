"""P8.8: independent quadrature of the declared circular adiabatic reference.
No strong-field, matter, or quantum-gravity evolution. Not a new GW fit."""
import math
import numpy as np
from functools import lru_cache

@lru_cache(maxsize=8)
def nodes(n):
    x,w=np.polynomial.legendre.leggauss(n)
    return (x+1)/2,w/2

def factors(x,m1,m2):
    # x=t/t_half(min mass), all masses >= half initial mass.
    s=min(m1,m2)
    u=math.exp(math.log1p(-.875*x*(s/m1)**3)/3)
    v=math.exp(math.log1p(-.875*x*(s/m2)**3)/3)
    return u,v,(m1*u+m2*v)/(m1+m2)

def quadrature(x,m1,m2,n=64,lam=1):
    if not 0<=x<=1:raise ValueError("outside half-mass window")
    p,w=nodes(n)
    def g(z):
        u,v,w=factors(z,m1,m2)
        return u*v*w**(1+4*lam)
    return x*math.fsum(float(wi)*g(float(pi)*x) for pi,wi in zip(p,w))

def boundary(m1,m2,G,c,alpha,f=1,n=64,lam=1):
    """Threshold a0^4 = K*t_half*I(1)+cut^4*w(1)^(4+4lam).
    lam=1 is prior no-thrust closure; other lam is sensitivity only.
    Prove monotonicity via conservative derivative bound on x in [0,1].
    """
    if any(not math.isfinite(v) or v<=0 for v in (m1,m2,G,c,alpha,f)) or lam not in (1,3):
        raise ValueError("domain")
    M=m1+m2;s=min(m1,m2)
    th=7*s**3/(24*f*alpha)
    K=256/5*G**3*m1*m2*M/c**5
    cut=100*G*M/c**2
    p=4+4*lam
    # w>=.5, |dw/dx|<=7/6.  Integrand >= 2^-(3+4lam).
    lower=K*th*2**(-(3+4*lam))-cut**4*p*7/6
    if not lower>0:raise ValueError("monotonicity not certified")
    I=quadrature(1,m1,m2,n,lam)
    u,v,w=factors(1,m1,m2)
    critical=(K*th*I+cut**4*w**p)**.25
    return {"a_crit_m":critical,"half_s":th,"I":I,"cut_initial_m":cut,
            "monotonic_derivative_lower_m4":lower,
            "cutoff_term_relative":cut**4*w**p/(K*th*I),
            "m1_at_half_kg":m1*u,"m2_at_half_kg":m2*v,"closure_lambda":lam}

def independent_event(a,m1,m2,G,c,alpha,f=1,n=64,lam=1):
    b=boundary(m1,m2,G,c,alpha,f,n,lam)
    M=m1+m2;K=256/5*G**3*m1*m2*M/c**5;th=b["half_s"];cut=b["cut_initial_m"]
    if a<=cut:raise ValueError("initial cutoff")
    if abs(a/b["a_crit_m"]-1)<1e-10:return {"status":"NUMERIC_BOUNDARY_UNRESOLVED","t_s":None}
    def delta(x):
        w=factors(x,m1,m2)[2]
        return 1-K*th*quadrature(x,m1,m2,n,lam)/a**4-(cut/a)**4*w**(4+4*lam)
    if a>b["a_crit_m"]:return {"status":"HALF_MASS_STOP","t_s":th}
    # Narrow bracket even for ultrashort event: g>=2^-(3+4lam).
    lo=0.;hi=min(1.,a**4/(K*th)*2**(3+4*lam))
    if delta(hi)>0:raise ArithmeticError("bracket")
    for _ in range(75):
        mid=(lo+hi)/2
        if delta(mid)>0:lo=mid
        else:hi=mid
    return {"status":"WEAK_FIELD_CUTOFF","t_s":th*(lo+hi)/2}
