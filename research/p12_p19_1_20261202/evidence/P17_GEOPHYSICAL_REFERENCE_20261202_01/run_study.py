import pathlib,sys,subprocess,hashlib,json,math
from geo import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P16_LONG_TERM_BALANCE_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
p=json.loads((P/"report.json").read_bytes());assert p["status"]=="TECHNICAL_PASS" and (P/"runner.exitcode").read_text().strip()=="0"
for n,h in p["artifact_sha256"].items():assert sha(P/n)==h
sys.path.insert(0,str(R))
from research.earth_accretion_20261019.earth_bounds import CORE,density,enclosed_mass,G,C,HEAT_REFERENCE,gravity_change,inertia_change
from research.hplus_hzero_20261019.model import ALPHA_BB
t=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_geo"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(t.stdout+t.stderr,encoding="utf-8")
print(t.stdout+t.stderr,flush=True)
assert t.returncode==0 and "Ran 12 tests" in t.stderr
# Restrict all compensation radii to first PREM segment (0-100 km).
first,second=CORE[:2];edge=second["radius_km"]*1000
def vel(r,key):
 assert 0<=r<=edge
 return 1000*(first[key]+r/edge*(second[key]-first[key]))
rows=[]
for m in (p["reference_mass_kg"],p["reference_mass_kg"]*10,p["reference_mass_kg"]*100):
 for R0 in (1.,10.,100.,1000.,10000.):
  ratio=density_guard(m,R0,density(R0))
  row={"mass_kg":m,"compensation_radius_m":R0,"density_depletion_upper_fraction":ratio}
  if ratio>=1:row["status"]="DENSITY_GUARD_FAIL";rows.append(row);continue
  # Only a sufficient positivity check; small-perturbation guard separately.
  if ratio>.1:row["status"]="PERTURBATION_GUARD_FAIL";rows.append(row);continue
  b=R0/2
  dg=delta_g(m,b,R0,G);di=inertia(m,R0)
  assert math.isclose(dg,gravity_change(m,b,R0),rel_tol=1e-14)
  assert math.isclose(di,inertia_change(m,R0),rel_tol=1e-14)
  P=chord_shift(m,R0,b,density,lambda r:vel(r,"vp_km_s"))
  S=chord_shift(m,R0,b,density,lambda r:vel(r,"vs_km_s"))
  hp=ALPHA_BB*C*C/m**2
  row.update(status="CONDITIONAL_REFERENCE",delta_g_at_half_radius_m_s2=dg,delta_inertia_kg_m2=di,
    delta_g_outside_m_s2=delta_g(m,2*R0,R0,G),pressure_proxy_at_half_radius_Pa=pressure_shift(m,R0,b,G,density,enclosed_mass),
    fixed_moduli_delta_P_time_s=P,fixed_moduli_delta_S_time_s=S,
    H0_Hawking_W=0.,Hplus_BB_W=hp,Hplus_steady_surface_heat_fraction_cap=min(1.,HEAT_REFERENCE/hp),
    physical_seismic_prediction=None)
  rows.append(row)
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":12,"cases":rows,
"reference_cases":sum(x["status"]=="CONDITIONAL_REFERENCE" for x in rows),"prior_P16_report_sha256":sha(D.parent/"P16_LONG_TERM_BALANCE_20261202_01/report.json"),
"PREM_excerpt_sha256":sha(R/"research/earth_accretion_20261019/prem_core_excerpt.csv"),
"physical_seismic_signature":"UNDEFINED","physical_transport":"UNDEFINED","physical_Q_eq":"UNDEFINED","repo_unchanged":True,
"scope":"Instantaneous Newtonian spherical mass compensation at same mass H0/H+. Prescribed support scales, not physical redistribution. Fixed elastic moduli and straight noncentral chord only; fluid pressure proxy not inner-core elastodynamics. No true ray tracing, normal-mode likelihood, full PREM inversion, EOS or thermal transport. No time evolution of compensated density or energy ledger inferred. Heat cap conditional on steady surface transfer. No SL detection."}
r["artifact_sha256"]={q.name:sha(q) for q in sorted(D.iterdir()) if q.is_file() and q.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(r,indent=2),flush=True)
