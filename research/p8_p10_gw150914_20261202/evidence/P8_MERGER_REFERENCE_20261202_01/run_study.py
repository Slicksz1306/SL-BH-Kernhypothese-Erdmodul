import csv,hashlib,itertools,json,math,pathlib,subprocess,sys
from merger_bounds import *
D=pathlib.Path(__file__).resolve().parent
R=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex\bh-hpair-20261019")
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
head=git("rev-parse","HEAD");assert head=="1475605289013e25ef443f7d7540eee8af8590e4" and not git("status","--porcelain")
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,HBAR,MP,LP,MIN_MASS
from research.earth_accretion_20261019.earth_bounds import HEAT_REFERENCE
k=Constants(G,C,HBAR,MP,LP,MIN_MASS,HEAT_REFERENCE)
sources=[R/"research/hplus_hzero_20261019/model.py",R/"research/earth_accretion_20261019/earth_bounds.py",R/"research/hplus_hzero_20261019/REPORT.md",R/"research/earth_accretion_20261019/REPORT.md"]
for name in ("cms_exo_24_011_20261202","cms_exo_24_011_p4_750_20261202","cms_exo_24_011_p4_1000_20261202"):
 subprocess.run([sys.executable,"-B",str(R/"research"/name/"verify_bundle.py")],cwd=R,check=True)
p=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_merger_bounds"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(p.stdout+p.stderr,encoding="utf-8")
assert p.returncode==0 and "Ran 17 tests" in p.stderr and "OK" in p.stderr
grid=[]
for q,x,y,z,e in itertools.product((.001,.01,.05,.1,.25,.5,.75,1.),(0,.5,.9,1.),(0,.5,.9,1.),(0,.25,.5,.686,.9,1.),(0,.01,.048,.1,.2,.3,.5)):
 a=area_ratio(q,x,y,z,e);b=max_loss(q,x,y,z)
 margin=e-b
 if abs(margin)>1e-12:assert (a>=1)==(margin<0)
 grid.append({"q":q,"chi1_abs":x,"chi2_abs":y,"chif_abs":z,"epsilon":e,"area_ratio":a,"epsilon_max_area":b,"area_compatible":a>=1-1e-12})
with (D/"area_grid.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=grid[0]);w.writeheader();w.writerows(grid)
m=radius_mass(1e-21,k)
ref=scales(2*m,1,0,0,.686,.048,k)
ref["initial_each_schwarzschild_radius_m"]=1e-21
ref["conditional_event_rates_s_for_heat_budget"]={str(eta):heat_rate_bound(ref["radiated_energy_J"],eta,k.heat_reference) for eta in (0,.001,.01,.1,1)}
tev=energy_mass_tev(14,k)
result={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","scope":"isolated neutral classical 4D Kerr merger; no dynamical solution; zero recoil reference","base_commit":head,"source_hashes":{str(p.relative_to(R)):sha(p) for p in sources},"tests":17,"grid_cases":len(grid),"area_compatible":sum(r["area_compatible"] for r in grid),"area_incompatible":sum(not r["area_compatible"] for r in grid),"equal_nonspin_final_nonspin_epsilon_max":max_loss(1,0,0,0),"equal_nonspin_final_spin_0686_epsilon_max":max_loss(1,0,0,.686),"zeptometer_reference":ref,"mass_for_1zm_kg":m,"14TeV_mass_equivalent_kg":tev,"14TeV_over_4D_Planck_mass":tev/k.mp,"14TeV_formal_4D_rs_m":2*k.G*tev/k.c**2,"planck_mass_kg":k.mp,"classical_project_guard_kg":k.min_mass,"physical_earth_merger_rate":"UNDEFINED","physical_H0_Hplus_evolution":"UNDEFINED","sigma_SL_project":"UNDEFINED","missing":["initial mass/spin/charge/position/velocity distribution","capture and binary formation kernel in matter","energy and angular momentum fluxes, recoil, local matching","Hplus spin-dependent emission and H0 physical closure","quantum/extra-dimensional merger law and CMS mapping"],"scope_caveat":"Area compatibility is necessary only. The grid is a parameter scan, not sampled probabilities, simulated mergers or observations. No Hawking radiation inference from the area law."}
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
result["repo_unchanged"]=True
result["artifact_sha256"]={n:sha(D/n) for n in ("merger_bounds.py","test_merger_bounds.py","run_study.py","tests.log","area_grid.csv","SOURCES.md")}
(D/"report.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2),flush=True)
