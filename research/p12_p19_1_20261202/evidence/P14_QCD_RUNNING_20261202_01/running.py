"""P14 LO pure-QCD VLL reference; no global fit, no SL matching.
Scales GeV; Wilson coefficients TeV^-2; f*sqrt(Bhat) GeV.
"""
import math
from scipy.integrate import solve_ivp
MZ=91.1876
MT=173.
MB=4.18
ASZ=.118
HBAR_PS=6.582119569e-13 # GeV ps
def positive(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0:raise ValueError("positive finite value")
    return float(x)
def beta0(n):
    if n not in (5,6):raise ValueError("nf")
    return 11-2*n/3
def alpha_step(a,lo,hi,n):
    a=positive(a);lo=positive(lo);hi=positive(hi)
    den=1+a*beta0(n)/(2*math.pi)*math.log(hi/lo)
    if den<=0:raise ValueError("Landau pole")
    return a/den
def alpha(mu,az=ASZ):
    mu=positive(mu)
    if mu<MB or mu>1e8:raise ValueError("declared scale domain")
    if mu<=MT:return alpha_step(az,MZ,mu,5)
    return alpha_step(alpha_step(az,MZ,MT,5),MT,mu,6)
def segments(high,low):
    high=positive(high);low=positive(low)
    if not MB<=low<=high<=1e8:raise ValueError("scale ordering/domain")
    return [(high,MT,6),(MT,low,5)] if high>MT>low else [(high,low,6 if low>=MT else 5)]
def evolution(high,low=MB,az=ASZ):
    return math.prod((alpha(h,az)/alpha(l,az))**(2/beta0(n)) for h,l,n in segments(high,low))
def numerical(high,low=MB,az=ASZ):
    a=alpha(high,az);logc=0.
    for h,l,n in segments(high,low):
        if h==l:continue
        def rhs(t,y):return [-beta0(n)*y[0]**2/(2*math.pi),4*y[0]/(4*math.pi)]
        r=solve_ivp(rhs,(math.log(h),math.log(l)),[a,logc],method="DOP853",rtol=1e-12,atol=1e-14)
        if not r.success:raise ArithmeticError(r.message)
        a,logc=map(float,r.y[:,-1])
    return a,math.exp(logc)
def mixing(mass_tev,g,mB,Fhat,dm_ps,hmax=.25,az=ASZ):
    M=positive(mass_tev);mB=positive(mB);F=positive(Fhat);dm=positive(dm_ps)
    h=positive(hmax)
    if h>=1:raise ValueError("hmax < 1 required")
    if isinstance(g,bool) or not isinstance(g,(int,float,complex)) or not math.isfinite(abs(g)):raise ValueError("coupling")
    # H=-L; Q=(bar q gamma PL b)^2, <Q>=2/3 mB^2 f^2 B.
    C0=complex(g)**2/(2*M*M)
    U=evolution(M*1000,MB,az)
    # LO RGI Bhat = B(mu)*alpha(mu)^(-6/23).
    B_factor=alpha(MB,az)**(6/23)
    matrix=mB*F**2/3 # <Qhat>/(2*mB), GeV^3
    np_amp=C0*U*B_factor*matrix*1e-6 # GeV
    obs_amp=dm*HBAR_PS/2
    # h=|NP|/|SM|; |total|>= (1-h)|SM|.
    # Necessary bound |NP| <= h/(1-h)|total|.
    cap=h/(1-h)*obs_amp
    c_cap=cap/(U*B_factor*matrix*1e-6)
    gcap=M*math.sqrt(2*c_cap)
    return {"U_LO":U,"C_high_TeV^-2":[C0.real,C0.imag],"C_low_TeV^-2":[(C0*U).real,(C0*U).imag],
        "M12_NP_abs_GeV":abs(np_amp),"M12_observed_abs_GeV":obs_amp,"NP_over_observed":abs(np_amp)/obs_amp,
        "necessary_NP_cap_GeV":cap,"necessary_C_high_abs_cap_TeV^-2":c_cap,
        "necessary_abs_g_over_M_TeV^-1":gcap/M,"necessary_abs_g_cap":gcap,
        "passes_necessary_reference":abs(np_amp)<=cap,"official_model_limit":None}
