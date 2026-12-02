"""P18 conditional decision surfaces; not a physical SL exclusion.
SI units, constant-f BB, no accretion in vacuum age window.
"""
import math
def pos(x):
    if isinstance(x,bool) or not math.isfinite(x) or x<=0:raise ValueError("positive")
    return x
def frac(x):
    if isinstance(x,bool) or not math.isfinite(x) or not 0<=x<=1:raise ValueError("fraction")
    return x
def bounds(alpha,c,T,Q,f,eta,retained=.5):
    for x in (alpha,c,T,Q,f):pos(x)
    frac(eta);frac(retained)
    if not 0<retained<1:raise ValueError("retained")
    # Present mass, not formation mass.
    age=(3*f*alpha*T/(retained**-3-1))**(1/3)
    heat=math.sqrt(eta*f*alpha*c*c/Q)
    m=max(age,heat)
    return {"minimum_present_mass_age_window_kg":age,"minimum_present_mass_heat_kg":heat,
            "joint_minimum_present_mass_kg":m,
            "formation_mass_at_joint_boundary_kg":(m**3+3*f*alpha*T)**(1/3),
            "dominant_condition":"AGE_WINDOW" if age>=heat else "HEAT_BUDGET"}
def point(m,alpha,c,T,Q,f,eta,variant,min_mass):
    for x in (m,alpha,c,T,Q,f,min_mass):pos(x)
    frac(eta)
    if m<min_mass:raise ValueError("mass guard")
    if variant not in ("H0","H+"):raise ValueError("variant")
    a=f*alpha if variant=="H+" else 0.
    init=(m**3+3*a*T)**(1/3)
    # Calculate age guard from cubes, avoiding cancellation of retained fraction.
    within=3*a*T<=7*m**3*(1+1e-14)
    power=a*c*c/m**2
    dep=eta*power
    return {"variant":variant,"present_mass_kg":m,"formal_backward_initial_mass_kg":init,
            "initial_mass_within_half_window_kg":init if within else None,
            "age_window_status":"WITHIN_REFERENCE" if within else "OUTSIDE_REFERENCE",
            "Hawking_W":power,"conditional_surface_W":dep,
            "heat_status":"EXCEEDS_ASSUMED_BUDGET" if dep>Q*(1+1e-14) else "NOT_EXCLUDED_BY_HEAT_SCREEN",
            "physical_Earth_exclusion":None}
def max_f(m,alpha,c,T,Q,eta):
    for x in (m,alpha,c,T,Q):pos(x)
    frac(eta)
    return {"max_f_half_mass_age_window":7*m**3/(3*alpha*T),
            "max_f_heat":Q*m*m/(eta*alpha*c*c) if eta else None}
def compensation(m,R,rho0,rhoR):
    for x in (m,R,rho0,rhoR):pos(x)
    if rhoR>rho0:raise ValueError("monotone density reference required")
    rho_removed=m*105/(32*math.pi*R**3)
    center=rho_removed/rho0; upper=rho_removed/rhoR
    return {"center_depletion":center,"upper_depletion":upper,
            "status":"NEGATIVE_CENTER_DENSITY" if center>1 else
             "POSITIVE_DENSITY_SMALL_PERTURBATION_GUARD" if upper<=.1 else
             "NOT_CERTIFIED_BY_SMALL_PERTURBATION_GUARD"}
def cls_gate(lo,hi,threshold=.05):
    frac(lo);frac(hi);frac(threshold)
    if lo>hi or not 0<threshold<1:raise ValueError("interval")
    return "ROBUST_BELOW_THRESHOLD" if hi<threshold else "ROBUST_ABOVE_THRESHOLD" if lo>threshold else "INCONCLUSIVE_MC"
