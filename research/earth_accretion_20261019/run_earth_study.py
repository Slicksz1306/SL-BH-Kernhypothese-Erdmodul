"""Offline reproducible conditional study; all writes confined to this directory."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import platform

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'generated'
BASE='06edb1e05b7e4100447520cf74e836f3c204eb69'
PREFIX='research/earth_accretion_20261019/'
cache=HERE/'.mpl-cache';cache.mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR']=str(cache)
import numpy as np
import scipy
from scipy.integrate import quad,solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from earth_bounds import *
from research.hplus_hzero_20261019.model import Reference,HBAR,KB,dimensions,G_STD


def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def csvout(name,rows):
    with (OUT/name).open('w',encoding='utf8',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def plot(name):
    plt.tight_layout();plt.savefig(OUT/(name+'.png'),dpi=150)
    buf=io.BytesIO();plt.savefig(buf,format='svg')
    (OUT/(name+'.svg')).write_bytes(b'\n'.join(l.rstrip() for l in buf.getvalue().splitlines())+b'\n')
    plt.close()


def baseline():
    changes=git('diff',BASE,'--name-only').decode().splitlines()
    assert not [p for p in changes if not p.startswith(PREFIX)]
    old=ROOT/'research/hplus_hzero_20261019'
    v=json.loads((old/'generated/validation.json').read_bytes())
    for name,h in v['source_sha256'].items():assert sha((old/name).read_bytes())==h
    for name,h in json.loads((old/'generated/artifact_hashes.json').read_bytes()).items():
        assert sha((old/'generated'/name).read_bytes())==h
    tree={}
    for row in git('ls-tree','-rz',BASE).split(b'\0'):
        if row:
            meta,p=row.split(b'\t',1);tree[p.decode()]=meta.split()[2].decode()
    def blob(p):return git('cat-file','blob',tree[p])
    checks=json.loads(blob('outputs/CERN_CODE_MANIFEST_INTEGRATION.json'))
    assert len(checks)==64
    sroot='outputs/a35_cern_layer/data/cern_lhc_snapshot_2026_10_07/'
    sname=sroot+'snapshots/cern_lhc_snapshot_2026_10_07.json'
    sbytes=blob(sname);s=json.loads(sbytes)['manifest']
    assert len(s['artifacts'])==332 and s['status']=='FROZEN_PARTIAL'
    assert sha(sbytes)=='bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190'
    assert (ROOT/sname).read_bytes()==sbytes
    checks.update({sroot+a['path']:a['sha256'] for a in s['artifacts']})
    for a in s['artifacts']:assert sha((ROOT/sroot/a['path']).read_bytes())==a['sha256']
    raw=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,
        input=''.join(tree[p]+'\n' for p in checks).encode())
    stream=io.BytesIO(raw)
    for p,h in checks.items():
        hdr=stream.readline().split();b=stream.read(int(hdr[2]));assert stream.read(1)==b'\n'
        assert sha(b)==h,p
    return {'base_commit':BASE,'previous_research_hashes':'PASS','code_commit_blobs':64,
            'frozen_commit_and_worktree_artifacts':332,'snapshot_sha256':sha(sbytes),
            'snapshot_status':s['status'],'changes_outside_new_study':[]}


def tests():
    suites=[('new_earth_tests',ROOT,['discover','-s',str(HERE),'-p','test_*.py'],13),
            ('previous_research_tests',ROOT,['discover','-s','research/hplus_hzero_20261019','-p','test_*.py'],11),
            ('cern_tests',ROOT/'outputs/a35_cern_layer',['discover','-s','tests','-p','test_*.py'],212),
            ('root_ci_tests',ROOT,['test_stage3_80_f8_substructure_scan.py','test_stage3_94_multi_gate_closure.py'],None)]
    results={}
    for name,cwd,args,expected in suites:
        r=subprocess.run([sys.executable,'-B','-m','unittest','-v',*args] if args[0]!='discover'
                         else [sys.executable,'-B','-m','unittest',*args,'-v'],
                         cwd=cwd,capture_output=True,timeout=120)
        log=(r.stdout+r.stderr).replace(b'\r\n',b'\n')
        (OUT/(name+'.txt')).write_bytes(log)
        match=re.search(rb'Ran (\d+) tests?',log)
        if r.returncode or not match or not log.rstrip().endswith(b'OK'):
            known_environment_failure=(name=='root_ci_tests' and match is not None
                and int(match.group(1))==26 and log.rstrip().endswith(b'FAILED (errors=1)')
                and b'ERROR: test_compatibility_grid_shape' in log
                and b'PermissionError' in log and b'AppData' in log)
            if known_environment_failure:
                results[name]={'run':26,'errors':1,'failures':0,'skips':0,
                               'status':'BLOCKED_TEMP_DIRECTORY_PERMISSION'}
                continue  # Preserve a RED gate; independent calculations may still be reported.
            raise RuntimeError(name+' failed; inspect new log')
        count=int(match.group(1))
        if expected is not None:assert count==expected
        results[name]={'run':count,'errors':0,'failures':0,'skips':0}
    return results


def pressure_delta(radius):
    # Hydrostatic pressure ABOVE the unknown CMB anchor, not an absolute EOS.
    def integrand(r):return 0 if r==0 else G*enclosed_mass(r)*density(r)/r**2
    return sum(quad(integrand,max(radius,lo),hi,epsabs=.01,epsrel=1e-10)[0]
               for lo,hi,_,_ in SEGMENTS if hi>radius)


def main():
    started=time.perf_counter();OUT.mkdir(exist_ok=True)
    dump('validation.json',{'status':'INCOMPLETE'})
    v=baseline();v['tests']=tests()
    masses=sorted(set(np.logspace(8,15,29).tolist()+[4.82e11,5e11,5.49e11]))
    times=[1,YEAR,1e3*YEAR,1e6*YEAR,1e9*YEAR,EARTH_AGE]
    history=[{'mass0_kg':m,'elapsed_s':t,'elapsed_years':t/YEAR,**vacuum_pair(m,t)}
             for m in masses for t in times]
    csvout('vacuum_time_comparison.csv',history)
    bounds=[];gravity=[];regimes=[]
    omega=2*math.pi/(23.9345*3600)
    for m in masses:
        bounds.append({'mass0_kg':m,'a_max_10percent_per_kg_s':growth_limit(m,EARTH_AGE,.1),
                       'a_max_doubling_per_kg_s':growth_limit(m,EARTH_AGE,1),
                       'Hplus_instant_balance_a_per_kg_s':ALPHA_BB/m**4,
                       'P_BB_W':A_BB/m**2,'heat_fraction_eta1':deposited_power(m,1)/HEAT_REFERENCE,
                       'status':'MODEL_DEPENDENT_NOT_EXCLUSION'})
        radius=10*(3*m/(4*math.pi*density(0)))**(1/3)
        peak=105*m/(32*math.pi*radius**3)
        assert peak<density(radius) and radius<ICB
        gravity.append({'mass_kg':m,'compensation_radius_m':radius,
                        'peak_density_reduction_fraction':peak/density(0),
                        'uncompensated_surface_delta_g_m_s2':G*m/EARTH_RADIUS**2,
                        'compensated_surface_delta_g_m_s2':gravity_change(m,EARTH_RADIUS,radius),
                        'delta_I_kg_m2':inertia_change(m,radius),
                        'delta_I_over_Earth_I':inertia_change(m,radius)/(.3308*EARTH_MASS*EARTH_RADIUS**2),
                        'mass_fraction':m/EARTH_MASS,'status':'KINEMATIC_TEMPLATE_NOT_EQUILIBRIUM'})
        for node in (CORE[0],CORE[14],CORE[-1]):
            rho=node['rho_g_cm3']*1000
            cs=1000*math.sqrt(node['vp_km_s']**2-4/3*node['vs_km_s']**2)
            rb=G*m/cs**2;spacing=(56*1.66053906892e-27/rho)**(1/3)
            regimes.append({'mass_kg':m,'reference_radius_km':node['radius_km'],
                'rho_kg_m3':rho,'bulk_speed_proxy_m_s':cs,'rB_m':rb,'spacing_Fe56_m':spacing,
                'rB_over_spacing':rb/spacing,'coriolis_crossing_proxy':2*omega*rb/cs,
                'mean_free_path_m':None,'Knudsen':None,'physical_capture_rate':None})
    csvout('geological_bounds.csv',bounds);csvout('compensated_gravity.csv',gravity)
    csvout('regime_checks.csv',regimes)
    radial=[]
    for r in np.linspace(0,CMB,100):
        radial.append({'radius_m':float(r),'rho_kg_m3':density(r),
                       'enclosed_core_mass_kg':enclosed_mass(r),
                       'g_m_s2':0 if r==0 else G*enclosed_mass(r)/r**2,
                       'P_minus_Pcmb_Pa':pressure_delta(r),'BH_extra_power_W':0.0})
    csvout('no_SL_core_reference.csv',radial)
    mass_quad=sum(quad(lambda r:4*math.pi*r*r*density(r),lo,hi,epsabs=1e5,epsrel=1e-11)[0]
                  for lo,hi,_,_ in SEGMENTS)
    mass_error=abs(mass_quad/enclosed_mass(CMB)-1)
    assert mass_error<1e-12
    hydro_errors=[]
    for r in (150000.,2050000.,3050000.):
        numerical=-(pressure_delta(r+10)-pressure_delta(r-10))/20
        expected=G*enclosed_mass(r)*density(r)/r**2
        hydro_errors.append(abs(numerical/expected-1))
    assert max(hydro_errors)<1e-7
    norm=quad(lambda u:105/8*u**2*(1-u*u)**2,0,1)[0]
    second_moment=quad(lambda u:105/8*u**4*(1-u*u)**2,0,1)[0]
    assert abs(norm-1)<1e-12 and abs(second_moment-1/3)<1e-12
    # Paired supply benchmark: a is designed for 10% H0 growth over Earth age.
    m0=5e11;a=growth_limit(m0,EARTH_AGE,.1);beta=a*m0**4/ALPHA_BB
    end=EARTH_AGE*ALPHA_BB/m0**3;curves=[];controls=[];convergence=[]
    ref=Reference(m0,beta,1)
    for hyp in ('H0','H+'):
        tr=ref.solve(hyp,end=end,steps=400);arr=np.array(tr)
        if hyp=='H0':assert abs(tr[-1][1]-1.1)<1e-11
        sol=solve_ivp(lambda t,y:ref.rhs(y,hyp),(0,end),(1,0,0),t_eval=arr[:,0],
                      method='DOP853',rtol=2e-12,atol=2e-14)
        assert sol.success
        error=float(np.max(np.abs(sol.y-arr[:,1:].T)))
        residual=max(abs(x+eh-ein-1) for _,x,ein,eh in tr)
        assert error<1e-9 and residual<1e-13
        controls.append({'variant':hyp,'DOP853_max_error':error,'energy_residual':residual})
        for n in (1,2,4,8):
            coarse=ref.solve(hyp,end=end,steps=n)[-1][1]
            convergence.append({'variant':hyp,'steps':n,'error_to_DOP853':abs(coarse-sol.y[0,-1])})
        errors=[r['error_to_DOP853'] for r in convergence if r['variant']==hyp]
        assert all(a/b>12 for a,b in zip(errors,errors[1:]))
        curves.extend({'variant':hyp,'time_years':s*ref.time_scale/YEAR,'mass_ratio':x,
                       'Ein_over_M0c2':ein,'EH_over_M0c2':eh} for s,x,ein,eh in tr)
    csvout('paired_geological_reference.csv',curves);csvout('convergence.csv',convergence)
    threshold=(3*ALPHA_BB*EARTH_AGE/.875)**(1/3)
    conclusions={'scientific_status':'PARTIAL',**physical_status(),
        'half_mass_survival_BB_f1_threshold_kg':threshold,
        'heat_gross_budget_BB_eta1_threshold_kg':math.sqrt(A_BB/HEAT_REFERENCE),
        'heat_deposition_eta':'UNDEFINED; only sensitivity values 0..1',
        'no_SL_control':'PREM core excerpt; no BH mass/capture/emission; ordinary Earth heat nonzero',
        'pressure_at_center_above_CMB_Pa':pressure_delta(0),
        'core_mass_kg':enclosed_mass(CMB),
        'paired_supply_a_per_kg_s':a,'paired_supply_initial_mass_kg':m0,
        'white_dwarf':'FEASIBILITY_ONLY; no accretion calculation',
        'HEPData':'SOURCE_MISSING; prior HTTP403 not re-requested'}
    dump('results.json',conclusions)
    plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.25})
    fig,axs=plt.subplots(1,2,figsize=(11,4.5))
    # Preserve both one-sided ICB samples visually; do not bridge a coarse gap.
    axs[0].plot([r['radius_km'] for r in CORE],[r['rho_g_cm3'] for r in CORE])
    axs[0].set(xlabel='Radius [km]',ylabel='Dichte [g/cm3]',title='Kontrolle ohne SL: PREM-Kernauszug')
    axs[1].plot(np.array([r['radius_m'] for r in radial])/1000,[r['P_minus_Pcmb_Pa']/1e9 for r in radial])
    axs[1].set(xlabel='Radius [km]',ylabel='P(r) - P(CMB) [GPa]',title='Hydrostatik; absoluter Druckanker fehlt')
    plot('earth_control')
    fig,axs=plt.subplots(1,2,figsize=(11,4.5))
    for hyp in ('H0','H+'):
        rows=[r for r in curves if r['variant']==hyp]
        axs[0].plot([r['time_years']/1e9 for r in rows],[r['mass_ratio'] for r in rows],label=hyp)
    axs[0].set(xlabel='Zeit [Milliarden Jahre]',ylabel='M/M0',title='Vorgegebene Zufuhr; M0=5e11 kg');axs[0].legend()
    for m in (1e11,5e11,1e12):
        ts=np.geomspace(1,EARTH_AGE,350);pairs=[vacuum_pair(m,t) for t in ts]
        ys=[p['Hplus_loss_kg']/m if p['Hplus_loss_kg'] is not None else np.nan for p in pairs]
        axs[1].loglog(ts/YEAR,ys,label=f'H+ {m:.0e} kg')
    axs[1].set(xlabel='Zeit [Jahre]',ylabel='Vakuum-Massenverlust / M0',title='BB f=1; H0-Verlust exakt null');axs[1].legend()
    fig.suptitle('MODELLABHAENGIGE Referenzen, keine Erdkern-Akkretionsvorhersage')
    plot('long_time_comparison')
    fig,axs=plt.subplots(1,2,figsize=(11,4.5))
    axs[0].loglog(masses,[r['a_max_10percent_per_kg_s'] for r in bounds],label='H0: max. 10% Wachstum')
    axs[0].loglog(masses,[r['a_max_doubling_per_kg_s'] for r in bounds],label='H0: max. Verdopplung')
    axs[0].loglog(masses,[r['Hplus_instant_balance_a_per_kg_s'] for r in bounds],'--',label='H+: instabile Balance')
    axs[0].set(xlabel='Anfangsmasse [kg]',ylabel='a [1/(kg s)]',title='Bedingte Grenzen fuer 4.54 Gyr');axs[0].legend()
    for eta in (1,.1,.01):
        axs[1].loglog(masses,[deposited_power(m,eta)/HEAT_REFERENCE for m in masses],label=f'eta={eta}')
    axs[1].axhline(1,color='k',ls='--');axs[1].legend()
    axs[1].set(xlabel='Masse [kg]',ylabel='eta P_BB / 47 TW',title='Grobe stationaere Waermepruefung; f=1')
    fig.suptitle('Keine unbedingten Ausschluss- oder realen Stabilitaetsbereiche')
    plot('conditional_bounds')
    root_blocked=v['tests']['root_ci_tests']['errors']!=0
    v.update(status='PARTIAL_ENVIRONMENT' if root_blocked else 'PASS_TECHNICAL_ONLY',
        all_technical_gates_passed=not root_blocked,scientific_status='PARTIAL',
        controls=controls,core_mass_quadrature_relative_error=mass_error,
        hydrostatic_derivative_relative_errors=hydro_errors,
        compensation_quadrature={'normalization':norm,'second_moment_over_R2':second_moment},
        source_sha256={p.name:sha(p.read_bytes()) for p in HERE.iterdir() if p.suffix in ('.py','.csv')},
        constants_dimensions=dimensions(),
        uncertainties={'G_relative_standard':G_STD/G,'heat_reference_TW':47,'heat_published_uncertainty_TW':2,
                       'age_reference_years':4.54e9,'capture_rate':None,'deposition_fraction':None,
                       'half_mass_threshold_age_relative_sensitivity':1/3,
                       'half_mass_threshold_G_relative_sensitivity':-2/3},
        environment={'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,
                     'matplotlib':matplotlib.__version__,'platform':platform.platform(),
                     'resources':'local CPU; no GPU/QE; no network during generation'},
        elapsed_s=time.perf_counter()-started)
    dump('validation.json',v)
    dump('artifact_hashes.json',{p.name:sha(p.read_bytes()) for p in sorted(OUT.iterdir())
                                if p.is_file() and p.name!='artifact_hashes.json'})
    print(json.dumps({'status':v['status'],'all_technical_gates_passed':not root_blocked,
                      'tests':v['tests'],'results':conclusions,'controls':controls,
                      'elapsed_s':v['elapsed_s']},indent=2))


if __name__=='__main__':main()
