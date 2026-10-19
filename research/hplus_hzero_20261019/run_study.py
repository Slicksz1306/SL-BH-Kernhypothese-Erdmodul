"""Offline study generator; study outputs plus a local ignored plotting cache."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import unittest
import numpy as np
import scipy
from scipy.integrate import solve_ivp
_plot_cache = Path(__file__).resolve().parent / '.mpl-cache'
_plot_cache.mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(_plot_cache)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import (Reference, scales, time_to_fraction, vacuum_exact, hzero_exact,
                   equilibrium, earth_prediction, dimensions, A_BB, ALPHA_BB,
                   G, G_STD, C, HBAR, KB, MP, LP, EV, YEAR)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / 'generated'
BASE = 'c9876a25d06a37cff55278e9f8753113dc272d2f'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(data): return hashlib.sha256(data).hexdigest()


def dump(name, data):
    (OUT/name).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False)+'\n',encoding='utf-8',newline='\n')


def csvout(name, rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def baseline_check():
    # Tree paths -> object IDs avoids Windows git-show long-path ambiguity.
    tree={}
    for rec in git('ls-tree','-rz',BASE).split(b'\0'):
        if rec:
            meta,path=rec.split(b'\t',1);tree[path.decode()]=meta.split()[2].decode()
    def blob(path): return git('cat-file','blob',tree[path])
    manifest=json.loads(blob('outputs/CERN_CODE_MANIFEST_INTEGRATION.json'))
    code_bad=[p for p,h in manifest.items() if sha(blob(p))!=h]
    checkout_eol=[]
    physical_code_bad=[]
    for p,h in manifest.items():
        data=(ROOT/p).read_bytes()
        if sha(data)!=h:
            # Classify, do not rewrite or silently call these byte-identical.
            if sha(data.replace(b'\r\n',b'\n'))==h:
                checkout_eol.append({'path':p,'commit_sha256':h,'worktree_sha256':sha(data),
                                     'cause':'CRLF_CHECKOUT_OF_LF_BLOB'})
            else:
                physical_code_bad.append(p)
    snaproot='outputs/a35_cern_layer/data/cern_lhc_snapshot_2026_10_07/'
    snapname=snaproot+'snapshots/cern_lhc_snapshot_2026_10_07.json'
    snapbytes=blob(snapname); snap=json.loads(snapbytes)['manifest']
    bad=[a['path'] for a in snap['artifacts'] if sha(blob(snaproot+a['path']))!=a['sha256']]
    # Verify actual fresh worktree frozen files too (not just Git object identity).
    physical_bad=[a['path'] for a in snap['artifacts']
                  if sha((ROOT/snaproot/a['path']).read_bytes())!=a['sha256']]
    current_changes=git('diff',BASE,'--name-only').decode().splitlines()
    forbidden=[p for p in current_changes if not p.startswith('research/hplus_hzero_20261019/')]
    expected='bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190'
    assert len(manifest)==64 and len(snap['artifacts'])==332
    assert not code_bad and not physical_code_bad and not bad and not physical_bad and not forbidden
    assert sha(snapbytes)==expected and sha((ROOT/snapname).read_bytes())==expected
    assert snap['status']=='FROZEN_PARTIAL'
    sources=['THEORIE.md','README.md','TEST_STATUS.md',
             'STAGE3_95B_A35_WDM_CHARGE_CLOSURE_SPEC.md',
             'STAGE3_95C_A35_WDM_THEORETICAL_CLOSURE_ARCHITECTURE.md',
             'outputs/HEPDATA_RETRIEVAL_DIAGNOSIS.md']
    return {'base_commit':BASE,'code_manifest_entries':64,'snapshot_artifacts':332,
            'snapshot_status':snap['status'],'snapshot_sha256':sha(snapbytes),
            'fresh_worktree_frozen_bytes':'PASS',
            'fresh_worktree_code_exact_bytes':len(manifest)-len(checkout_eol),
            'fresh_worktree_code_eol_only':checkout_eol,
            'fresh_worktree_code_unexplained':physical_code_bad,
            'historical_manifest_sha256':
            sha(blob('outputs/CERN_CODE_MANIFEST.json')),
            'integration_manifest_sha256':sha(blob('outputs/CERN_CODE_MANIFEST_INTEGRATION.json')),
            'scope_changes_outside_study':forbidden,
            'project_sources_commit_byte_sha256':{p:sha(blob(p)) for p in sources}}


def savefig(name):
    plt.tight_layout()
    plt.savefig(OUT/(name+'.png'),dpi=170)
    svg=io.BytesIO()
    plt.savefig(svg,format='svg')
    # Matplotlib emits trailing spaces in multiline SVG path attributes.
    # Retain newline separators while avoiding whitespace-only diff findings.
    svg_bytes=b'\n'.join(line.rstrip() for line in svg.getvalue().splitlines())+b'\n'
    (OUT/(name+'.svg')).write_bytes(svg_bytes)
    plt.close()


def main():
    started=time.perf_counter(); OUT.mkdir(exist_ok=True)
    # A failed rerun must not leave an older validation report looking current.
    dump('validation.json',{'validation_status':'INCOMPLETE','base_commit':BASE})
    validation=baseline_check()
    suite=unittest.defaultTestLoader.discover(str(HERE),pattern='test_model.py')
    with (OUT/'test_results.txt').open('w',encoding='utf-8',newline='\n') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    if not result.wasSuccessful(): raise RuntimeError('unit tests failed')
    validation['new_tests']={'run':result.testsRun,'failures':len(result.failures),
                             'errors':len(result.errors),'skips':len(result.skipped)}
    collider = subprocess.run(
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py', '-v'],
        cwd=ROOT/'outputs/a35_cern_layer', capture_output=True, check=False)
    # These are new test logs, not preserved experimental evidence bytes.
    collider_log = (collider.stdout + collider.stderr).replace(b'\r\n',b'\n')
    (OUT/'collider_regression.txt').write_bytes(collider_log)
    if (collider.returncode != 0 or b'Ran 212 tests' not in collider_log
            or not collider_log.rstrip().endswith(b'OK')):
        raise RuntimeError('original 212-test collider gate failed; see collider_regression.txt')
    validation['collider_regression']={'run':212, 'failures':0, 'errors':0, 'skips':0,
                                       'returncode':collider.returncode}
    masses=sorted(set(np.logspace(8,15,29).tolist()+[4.82e11,5e11,5.49e11]))
    rows=[]
    for mass in masses:
        row=scales(mass)
        row.update(time_to_half_BB_year=time_to_fraction(mass,.5,1)/YEAR,
                   H0_vacuum_Mdot_kg_s=0.0,
                   full_SM_lifetime='UNDEFINED',earth_Mdot='UNDEFINED',
                   model='CONDITIONAL_CONSTANT_F_BB_NOT_MEASUREMENT')
        rows.append(row)
    csvout('vacuum_scales.csv',rows)
    curves=[]; convergence=[]; controls=[]; ledger=[]; pairs={}
    for beta in (0,.25,1,2):
        model=Reference(1e11,beta,1)
        for hyp in ('H+','H0'):
            traj=model.solve(hyp,steps=400); pairs[beta,hyp]=np.array(traj)
            for s,x,ein,eh in traj:
                curves.append({'beta':beta,'variant':hyp,'s':s,'time_year':s*model.time_scale/YEAR,
                               'mass_kg':x*model.mass0,'x':x,
                               'Ein_J':ein*model.mass0*C**2,'EH_J':eh*model.mass0*C**2,
                               'P_in_W':beta*x**2*A_BB/model.mass0**2,
                               'P_H_W':(1/x**2 if hyp=='H+' else 0)*A_BB/model.mass0**2,
                               'P_other_W':0.0,
                               'energy_residual_over_M0c2':x+eh-ein-1})
            sol=solve_ivp(lambda s,y:model.rhs(y,hyp),(0,.2),(1,0,0),method='DOP853',
                          rtol=2e-12,atol=2e-14,t_eval=np.array(traj)[:,0])
            if not sol.success: raise RuntimeError(sol.message)
            delta=float(np.max(abs(sol.y[0]-np.array(traj)[:,1])))
            assert delta < 1e-9
            controls.append({'beta':beta,'variant':hyp,'RK4_vs_DOP853_max_abs_x':delta})
            ledger.append(max(abs(x+eh-ein-1) for _,x,ein,eh in traj))
    for hyp,beta in [('H+',0),('H0',2)]:
        exact=vacuum_exact(.2,1) if hyp=='H+' else hzero_exact(.2,beta)
        for steps in (20,40,80,160):
            x=Reference(1e11,beta,1).solve(hyp,steps=steps)[-1][1]
            convergence.append({'variant':hyp,'beta':beta,'steps':steps,
                                'abs_mass_ratio_error':abs(x-exact),'analytic_x':exact})
    csvout('trajectories.csv',curves);csvout('convergence.csv',convergence)
    sensitivity=[]
    for f in (.5,1,2):
        model=Reference(1e11,.25,f)
        for hyp in ('H+','H0'):
            sensitivity.append({'f':f,'variant':hyp,'beta':.25,'s_end':.1,
                                'x_end':model.solve(hyp,end=.1)[-1][1],
                                'status':'DESIGN_SENSITIVITY_NOT_CONFIDENCE_INTERVAL'})
    csvout('sensitivity.csv',sensitivity)
    # A dimensional/geometric illustration only, not an Earth capture rate.
    rho=13088.5; cs=10435.5; temp=6000.0; mion=56*1.66053906892e-27
    spacing=(mion/rho)**(1/3); vi=math.sqrt(3*KB*temp/mion)
    example=scales(1e11)
    diagnostic={'status':'PROJECT_PREM_PROXY_AND_IDEAL_FE56_SCALE_ONLY',
                'rho_kg_m3':rho,'c_eff_m_s':cs,'T_illustrative_K':temp,
                'interion_spacing_m':spacing,'rB_m':G*1e11/cs**2,
                'rs_m':example['rs_m'],'ion_reduced_deBroglie_m':HBAR/(mion*vi),
                'classical_ion_bcrit_m':4*G*1e11/(C*vi),
                'mean_free_path_m':None,'Knudsen_number':None,'physical_capture_rate':None,
                'mass_rB_equals_spacing_kg':spacing*cs**2/G,
                'mass_rs_equals_1fm_kg':1e-15*C**2/(2*G),
                'mass_temperature_6000K_kg':HBAR*C**3/(8*math.pi*G*KB*temp),
                '13p6_TeV_mass_kg':13.6e12*EV/C**2,
                '13p6_TeV_mass_over_planck':13.6e12*EV/(C**2*MP)}
    dump('earth_scale_diagnostics.json',diagnostic)
    dump('undefined_branches.json',{'earth_H+':earth_prediction(),'earth_H0':earth_prediction(),
         'charged_rotating_evolution':'UNDEFINED: torque/current/emission kernels absent',
         'collider_prediction':'UNDEFINED: production, branching, lifetime, detector response absent',
         'full_Hawking_standard_model':'UNDEFINED in this study: no greybody spectral solver',
         'HEPData':'SOURCE_MISSING: historical HTTP403 receipts, not re-requested'})
    plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.25})
    fig,axs=plt.subplots(2,2,figsize=(11,8))
    for ax,beta in zip(axs.flat,(0,.25,1,2)):
        for hyp in ('H+','H0'):
            tr=pairs[beta,hyp];ax.plot(tr[:,0],tr[:,1],label=hyp)
        ax.set(title=f'beta={beta}; f=1',xlabel='s = t alpha_BB / M0^3',ylabel='M / M0');ax.legend(loc='upper left')
    fig.suptitle('Konditionale Referenz: identische Anfangswerte, kein Erdkernmodell')
    savefig('mass_comparison')
    fig,axs=plt.subplots(1,2,figsize=(11,4.8))
    for hyp in ('H+','H0'):
        tr=pairs[.25,hyp];x=tr[:,1]
        axs[0].plot(tr[:,0],.25*x*x,label=f'{hyp} Zufuhr')
        axs[0].plot(tr[:,0],1/x**2 if hyp=='H+' else np.zeros_like(x),'--',label=f'{hyp} Hawking')
    axs[0].set(xlabel='s',ylabel='P / (A_BB/M0^2)',title='beta=0.25; P_other=0');axs[0].legend(loc='upper left')
    for beta in (0,.25,1,2):
        a,b=pairs[beta,'H+'],pairs[beta,'H0']
        axs[1].plot(a[:,0],(a[:,1]-b[:,1])/b[:,1],label=f'beta={beta}')
    axs[1].set(xlabel='s',ylabel='(M_H+ - M_H0) / M_H0',title='Relative Unterschiede');axs[1].legend(loc='lower left')
    fig.suptitle('Referenzmodell: keine gemessenen Leistungen oder Wahrscheinlichkeiten')
    savefig('power_and_difference')
    # Phase diagram uses prescribed a, not a fabricated density-to-capture map.
    ms=np.logspace(8,15,200);aa=np.logspace(-48,-14,220)
    ratio=aa[:,None]*ms[None,:]**4/ALPHA_BB
    plt.figure(figsize=(9,5.5));plt.pcolormesh(ms,aa,np.log10(ratio),vmin=-5,vmax=5,
              cmap='coolwarm',shading='auto',rasterized=True);plt.colorbar(label='log10(Zufuhr / BB-Verlust), f=1')
    plt.plot(ms,ALPHA_BB/ms**4,'k--',label='H+: Gleichgewicht, instabil')
    plt.xscale('log');plt.yscale('log');plt.xlim(ms[0],ms[-1]);plt.ylim(aa[0],aa[-1])
    plt.xlabel('M [kg]');plt.ylabel('vorgegebenes a [1/(kg s)]')
    plt.title('Konditionale Wachstumsgrenze: dM/dt = a M^2 - alpha_BB/M^2\nH0: Wachstum fuer jedes a>0; keine Erdkern-Stabilitaetskarte')
    plt.legend(loc='upper right');savefig('conditional_growth_boundary')
    validation.update({'validation_status':'PASS','numerical_status':'PASS_FOR_CONDITIONAL_REFERENCE_ONLY',
        'scientific_status':'PARTIAL','earth_and_collider_predictions':'UNDEFINED',
        'max_energy_residual_over_M0c2':max(ledger),'independent_DOP853_controls':controls,
        'dimensions':dimensions(),'G_relative_standard_uncertainty':G_STD/G,
        'constants_only_relative_power_uncertainty':2*G_STD/G,
        'constants_only_relative_time_uncertainty':2*G_STD/G,
        'parameters':{'mass_scan_kg':[1e8,1e15],'M0_trajectories_kg':1e11,
                      'beta':[0,.25,1,2],'f_sensitivity':[.5,1,2],
                      'growth_diagram_prescribed_a_per_kg_s':[1e-48,1e-14],
                      'main_s_end':.2,'steps':400,'allowed_mass_ratio':[.5,2]},
        'constants':{'G':G,'c':C,'hbar':HBAR,'kB':KB,'A_BB':A_BB,'alpha_BB':ALPHA_BB,
                     'planck_mass_kg':MP,'planck_length_m':LP},
        'environment':{'python':sys.version,'platform':platform.platform(),
                       'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,
                       'resources':'local CPU only, no GPU/QE/network'},
        'wall_time_s':time.perf_counter()-started,
        'source_sha256':{p.name:sha(p.read_bytes()) for p in HERE.glob('*.py')}})
    dump('validation.json',validation)
    dump('artifact_hashes.json',{p.name:sha(p.read_bytes()) for p in sorted(OUT.iterdir())
                                if p.is_file() and p.name!='artifact_hashes.json'})
    print(json.dumps({'status':validation['numerical_status'],'new_tests':result.testsRun,
          'energy_residual':max(ledger),'max_DOP853_delta':max(x['RK4_vs_DOP853_max_abs_x'] for x in controls),
          'generated':str(OUT),'wall_time_s':validation['wall_time_s']},indent=2))


if __name__=='__main__':main()
