"""P16 reduced mass-energy ledger. No physical Earth capture or merger rates."""
import math
from dataclasses import dataclass
from scipy.integrate import solve_ivp

def nonnegative(x):
    if isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x) or x<0:raise ValueError("nonnegative finite")
    return float(x)
def positive(x):
    x=nonnegative(x)
    if x==0:raise ValueError("positive")
    return x
def fraction(x):
    x=nonnegative(x)
    if x>1:raise ValueError("fraction")
    return x

@dataclass(frozen=True)
class Scenario:
    mass:float
    alpha:float
    c:float
    age:float
    a:float # effective accreted mass-energy coefficient kg^-1 s^-1
    gross:float # supplied mass-energy from merger channel kg/s, not rate of BH encounters
    eps:float # fraction of gross supplied energy radiated in toy merger channel
    reservoir:float # shared available mass-energy equivalent kg; no replenishment
    f:float=1.
    etaH:float=1.
    etaGW:float=1.
    def __post_init__(self):
        for v in (self.mass,self.alpha,self.c,self.age,self.f):positive(v)
        for v in (self.a,self.gross,self.reservoir):nonnegative(v)
        for v in (self.eps,self.etaH,self.etaGW):fraction(v)
        if self.eps==1:raise ValueError("zero retained fraction outside toy domain")

def equilibrium(a,j,H):
    a=nonnegative(a);j=nonnegative(j);H=nonnegative(H)
    if H==0 or a==j==0:return None
    # y=M^2 solves a*y^2+j*y-H=0, stable positive-root formula
    y=2*H/(j+math.sqrt(j*j+4*a*H))
    m=math.sqrt(y)
    return {"mass_kg":m,"derivative_s^-1":2*a*m+2*H/m**3,"stable":False}

def thermal(s,m,variant):
    hawk=(s.f*s.alpha/m**2 if variant=="H+" else 0.)
    gw=s.eps*s.gross
    return {"Hawking_W":hawk*s.c**2,"GW_toy_W":gw*s.c**2,
            "conditional_deposition_W":(s.etaH*hawk+s.etaGW*gw)*s.c**2}

def solve(s,variant,rtol=1e-10):
    if variant not in ("H0","H+"):raise ValueError("variant")
    m=s.mass;H=s.f*s.alpha if variant=="H+" else 0.
    acc=s.a*m*m;gross=s.gross;net=(1-s.eps)*gross;emit=H/m**2
    rate=max(acc,gross,emit)
    initial=math.fsum((acc,net,-emit))
    def output(status,t,x,A,B,L,shift=None):
        # A and B gross inputs normalized to m; L Hawking mass equivalent.
        gw=s.eps*B
        residual=math.fsum((x-1 if shift is None else shift,-A,-B,gw,L))
        norm=max(1.,abs(x),A+B,L+gw)
        return {"status":status,"elapsed_s":t,"mass_kg":x*m,
         "acc_input_kg":A*m,"merger_gross_input_kg":B*m,"GW_loss_equiv_kg":gw*m,"Hawking_loss_equiv_kg":L*m,
         "relative_ledger_residual":residual/norm,"gross_reservoir_used_kg":(A+B)*m,
         "initial_net_kg_s":initial,"initial_power":thermal(s,m,variant),
         "final_power":thermal(s,x*m,variant),
         "equilibrium":equilibrium(s.a,net,H),"physical_Earth_history":None}
    if rate==0:return output("AGE_REACHED_NO_FLUX",s.age,1.,0.,0.,0.)
    if s.reservoir==0 and acc+gross>0:return output("RESERVOIR_STOP",0.,1.,0.,0.,0.)
    if initial==0:
        t=min(s.age,s.reservoir/(acc+gross)) if acc+gross else s.age
        return output("AGE_REACHED_EXACT_BALANCE" if t==s.age else "RESERVOIR_STOP",t,1.,acc*t/m,gross*t/m,emit*t/m)
    A0=acc/rate;B0=gross/rate;F0=emit/rate;D0=initial/rate
    # dimensionless t*rate/m; window guard is explicit; no age extrapolation
    end=s.age*rate/m
    horizon=min(end,10000.)
    cap=s.reservoir/m
    def fun(t,y):
        z=y[0]
        x=1+z
        if x<=0:raise ArithmeticError("nonpositive intermediate mass")
        q=z*(2+z)
        return [math.fsum((D0,A0*q,F0*q/(x*x))),A0*x*x,B0,F0/(x*x)]
    def lower(t,y):return y[0]+.5
    def upper(t,y):return 1-y[0]
    def fuel(t,y):return cap-y[1]-y[2]
    lower.terminal=upper.terminal=fuel.terminal=True
    lower.direction=upper.direction=fuel.direction=-1
    # Restrict initial step to avoid intermediate negative masses during fast shrinkage.
    if D0==0:raise ArithmeticError("initial drift underflow")
    drift_atol=min(rtol*.001,abs(D0)*rtol*.01)
    if drift_atol==0:raise ArithmeticError("drift tolerance underflow")
    r=solve_ivp(fun,(0.,horizon),[0.,0.,0.,0.],events=(lower,upper,fuel),method="DOP853",
                rtol=rtol,atol=[drift_atol,rtol*.001,rtol*.001,rtol*.001],max_step=.05)
    if not r.success:raise ArithmeticError(r.message)
    hit=[i for i,v in enumerate(r.t_events) if len(v)]
    status=("HALF_MASS_STOP","DOUBLE_MASS_STOP","RESERVOIR_STOP")[hit[0]] if hit else ("AGE_REACHED" if horizon==end else "NUMERIC_WINDOW_STOP")
    z,A,B,L=map(float,r.y[:,-1]);t=float(r.t[-1])*m/rate
    return output(status,t,1+z,A,B,L,shift=z)

def bounds(m,alpha,c,age,heat,f=1.):
    for v in (m,alpha,c,age,heat,f):positive(v)
    loss=f*alpha/m**2
    return {"vacuum_half_time_s":7*m**3/(24*f*alpha),
        "vacuum_min_initial_mass_for_half_over_age_kg":(24*f*alpha*age/7)**(1/3),
        "H0_a_max_for_10pct_growth_kg^-1_s^-1":.1/(1.1*m*age),
        "balance_a_kg^-1_s^-1":loss/m**2,
        "balance_feed_kg_s":loss,"balance_feed_over_age_kg":loss*age,
        "balance_instability_efold_s":m/(4*loss),
        "Hplus_BB_W":loss*c*c,"eta_cap_if_steady_surface_heat_W":min(1.,heat/(loss*c*c))}
