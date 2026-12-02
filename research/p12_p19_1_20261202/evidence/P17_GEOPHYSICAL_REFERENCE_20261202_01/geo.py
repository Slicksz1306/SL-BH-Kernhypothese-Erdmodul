"""P17 instantaneous spherical compensated reference; no seismic inversion."""
import math
from scipy.integrate import quad

def pos(x):
    if not math.isfinite(x) or x<=0:raise ValueError("positive")
    return x

def weight(r,R):
    pos(R)
    if not math.isfinite(r) or r<0:raise ValueError("radius")
    if r>=R:return 0.
    u=r/R
    return 105/(32*math.pi*R**3)*(1-u*u)**2

def remaining(u):
    if not math.isfinite(u) or u<0:raise ValueError("radius")
    if u>=1:return 0.
    # factorized 1-F(u) avoids cancellation near outer boundary
    return (1-u)**3*(8+24*u+48*u*u+45*u**3+15*u**4)/8

def delta_g(m,r,R,G):
    return G*pos(m)*remaining(pos(r)/pos(R))/r**2

def inertia(m,R):
    return -2*pos(m)*pos(R)**2/9

def density_guard(m,R,rho_min):
    return pos(m)*weight(0,R)/pos(rho_min)

def chord_shift(m,R,b,rho,velocity):
    """Fixed elastic moduli, unperturbed straight chord, no path or EOS response."""
    if not 0<b<R:raise ValueError("noncentral chord inside support required")
    zmax=math.sqrt((R-b)*(R+b))
    def f(z):
        r=math.hypot(b,z)
        d=m*weight(r,R)/rho(r)
        if not 0<=d<1:raise ValueError("nonpositive density")
        # sqrt(1-d)-1 evaluated without cancellation
        return -d/(1+math.sqrt(1-d))/velocity(r)
    return 2*quad(f,0,zmax,epsabs=1e-22,epsrel=1e-10)[0]

def pressure_shift(m,R,r,G,rho,enc):
    """Newtonian hydrostatic pressure perturbation, same pressure at R.
    Fluid balance diagnostic only, NOT elastic inner-core equilibrium."""
    if not 0<r<R:raise ValueError("outside diagnostic domain")
    def f(x):
        dr=-m*weight(x,R);dg=delta_g(m,x,R,G);g=G*enc(x)/x**2
        return rho(x)*dg+dr*g+dr*dg
    return quad(f,r,R,epsabs=1e-13,epsrel=1e-9)[0]
