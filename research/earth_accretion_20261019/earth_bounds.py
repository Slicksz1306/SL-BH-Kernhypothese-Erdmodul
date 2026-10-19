"""Conditional Earth bounds. No physical capture rate is inferred from PREM."""
import csv
import math
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from research.hplus_hzero_20261019.model import (G,C,ALPHA_BB,A_BB,YEAR,
                                                positive,admissible_mass)

EARTH_AGE=4.54e9*YEAR
EARTH_RADIUS=6371000.0
EARTH_MASS=5.9722e24
HEAT_REFERENCE=47e12
ICB=1221500.0
CMB=3480000.0
with Path(__file__).with_name('prem_core_excerpt.csv').open(encoding='utf-8') as stream:
    CORE=tuple({k:(v if k=='region' else float(v)) for k,v in row.items()}
               for row in csv.DictReader(stream))
SEGMENTS=tuple((a['radius_km']*1000,b['radius_km']*1000,
                a['rho_g_cm3']*1000,b['rho_g_cm3']*1000)
               for a,b in zip(CORE,CORE[1:]) if a['region']==b['region'])


def nonnegative(value,name):
    if isinstance(value,bool) or not math.isfinite(value) or value<0:
        raise ValueError(name+' must be finite and nonnegative')
    return value


def density(radius, side='outer'):
    """Piecewise-linear, core-only PREM implementation excerpt, SI units."""
    nonnegative(radius,'radius')
    if radius>CMB or side not in ('inner','outer'):raise ValueError('outside core/unknown side')
    if radius==ICB:
        return next(row['rho_g_cm3']*1000 for row in CORE
                    if row['radius_km']*1000==ICB and row['region']==side)
    for lo,hi,rlo,rhi in SEGMENTS:
        if lo<=radius<=hi:return rlo+(rhi-rlo)*(radius-lo)/(hi-lo)
    raise ValueError('uncovered radius')


def enclosed_mass(radius):
    nonnegative(radius,'radius')
    if radius>CMB:raise ValueError('outside core')
    result=0.0
    for lo,hi,rlo,rhi in SEGMENTS:
        if radius<=lo:break
        upper=min(radius,hi);slope=(rhi-rlo)/(hi-lo);intercept=rlo-slope*lo
        result+=4*math.pi*(intercept*(upper**3-lo**3)/3+slope*(upper**4-lo**4)/4)
    return result


def growth_limit(mass,duration,fraction):
    """Necessary/sufficient bound for dM/dt=a M^2 ONLY, fixed positive a."""
    positive(mass,'mass');positive(duration,'duration');positive(fraction,'fraction')
    return fraction/((1+fraction)*mass*duration)


def vacuum_pair(mass,duration,f=1):
    admissible_mass(mass);nonnegative(duration,'duration');positive(f,'f')
    u=3*f*ALPHA_BB*duration/mass**3
    out={'H0_mass_kg':mass,'H0_loss_kg':0.0,'H0_status':'MODEL_DEPENDENT',
         'Hplus_mass_kg':None,'Hplus_loss_kg':None,
         'Hplus_status':'UNDEFINED_OUTSIDE_HALF_MASS_WINDOW'}
    # Stop at half mass, not at an assumed evaporation endpoint.
    if u<=.875:
        loss=-mass*math.expm1(math.log1p(-u)/3)
        out.update(Hplus_mass_kg=mass-loss,Hplus_loss_kg=loss,Hplus_status='MODEL_DEPENDENT')
    return out


def deposited_power(mass,eta,f=1):
    admissible_mass(mass);positive(f,'f');nonnegative(eta,'eta')
    if eta>1:raise ValueError('eta must be <=1')
    return eta*f*A_BB/mass**2


def compensated_fraction(radius,scale):
    nonnegative(radius,'radius');positive(scale,'scale')
    if radius>=scale:return 1.0
    u=radius/scale
    return 105/8*(u**3/3-2*u**5/5+u**7/7)


def gravity_change(mass,radius,scale):
    nonnegative(mass,'mass');positive(radius,'radius')
    return G*mass*(1-compensated_fraction(radius,scale))/radius**2


def inertia_change(mass,scale):
    nonnegative(mass,'mass');positive(scale,'scale')
    return -2*mass*scale**2/9


def physical_status():
    return {'H0':'UNDEFINED','H+':'UNDEFINED','physical_accretion_kg_s':None,
            'physical_lifetime_s':None,'physical_seismic_signature':None,
            'missing':['capture kernels','energy partition','charge/current matching',
                       'material EOS and transport','feedback and boundary history']}
