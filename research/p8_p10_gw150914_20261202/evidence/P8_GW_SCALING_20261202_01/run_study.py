import csv,hashlib,json,math,pathlib,subprocess,sys,urllib.request
from paired import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,r):(D/n).write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
head=git("rev-parse","HEAD")
assert head=="1475605289013e25ef443f7d7540eee8af8590e4" and not git("status","--porcelain")
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,MIN_MASS,ALPHA_BB
K=Constants(G,C,ALPHA_BB,MIN_MASS)
p=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_paired"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(p.stdout+p.stderr,encoding="utf-8")
print(p.stdout+p.stderr,flush=True)
assert p.returncode==0 and "Ran 17 tests" in p.stderr and "OK" in p.stderr
for d in ("P8_MERGER_REFERENCE_20261202_01","P8_P9_FALSIFICATION_20261202_01"):
 r=json.loads((D.parent/d/"report.json").read_bytes());assert r["status"]=="TECHNICAL_PASS"
 for name,digest in r["artifact_sha256"].items():assert sha(D.parent/d/name)==digest
# Updated GWOSC medians; separate posterior summaries are not joint samples.
source={"url":"https://gwosc.org/events/GW150914/","m1_Msun":36.2,"m2_Msun":29.1,"mf_Msun":62.3,"radiated_Msun":3.0,"spin_final":.68,"redshift":.09,"scope":"published updated source-frame marginal medians, not independent samples or an uncertainty propagation"}
M=2*C*C*1e-21/(2*G)
m1=M*36.2/65.3;m2=M*29.1/65.3
eps=3/65.3
solar=1.988409870698051e30
source["scaled"]={"total_mass_kg":M,"m1_kg":m1,"m2_kg":m2,"remnant_classical_kg":M*(1-eps),"GW_energy_J":M*eps*C*C,"fraction":eps,"spin_final":.68,"Hplus_remnant_evolution":None}
source["Hplus_m2_half_mass_s"]=half_time(m2,K)
source["initial_balance_a_m"]=critical_a(m1,m2,K)
source["reference_GM_c3_s"]=G*M/C**3
wave={"url":"https://gwosc.org/GW150914data/P150914/fig2-unfiltered-waveform-H.txt","status":"SOURCE_NOT_ACQUIRED"}
try:
 req=urllib.request.Request(wave["url"],headers={"User-Agent":"P8-reference/1.0"})
 with urllib.request.urlopen(req,timeout=12) as res:
  assert res.geturl().startswith("https://gwosc.org/"),"unexpected redirect"
  data=res.read(1000001)
 assert len(data)<1000001
 lines=data.decode("ascii").splitlines()
 assert lines[0].startswith("# time (seconds)") and "strain" in lines[0]
 rows=[tuple(map(float,l.split())) for l in lines[1:] if l.strip()]
 assert len(rows)==3440 and all(len(r)==2 and all(math.isfinite(x) for x in r) for r in rows)
 assert all(b[0]>a[0] for a,b in zip(rows,rows[1:]))
 (D/"gwosc_nr_waveform.txt").write_bytes(data)
 t,s=scale_times([r[0] for r in rows],M,65.3,.09,K,solar)
 # Only shape, time and frequency rescaled. No absolute Earth detector strain.
 peak=max(abs(r[1]) for r in rows);assert peak>0
 with (D/"scaled_waveform.csv").open("w",newline="",encoding="utf-8") as file:
  w=csv.writer(file);w.writerow(["relative_time_s","normalized_projected_NR_strain","original_time_detector_s"])
  for ti,(to,h) in zip(t,rows):w.writerow([ti,h/peak,to])
 # H+ mass-loss diagnostic across waveform window at same assumed initial mass.
 loss=max(loss_fraction(m,t[-1],K,1) for m in (m1,m2))
 wave.update(status="NR_TEMPLATE_SCALED",samples=len(rows),source_sha256=sha(D/"gwosc_nr_waveform.txt"),time_scale=s,frequency_scale=1/s,original_duration_s=rows[-1][0]-rows[0][0],scaled_duration_s=t[-1],max_component_Hplus_fractional_loss_over_window=loss,Hplus_shape_approximation_eligible=loss<1e-6,scope="GWOSC Fig2 NR template projected onto H1; not raw strain, no likelihood fit; redshift removed; shape normalized; same vacuum waveform only an adiabatic leading-order reference for H+ over this short window, not a spin-dependent evaporation simulation")
except Exception as e:
 wave["error"]=str(e)
 print("WAVE_SOURCE_BLOCKED",repr(e),flush=True)
rows=[]
for a in (1e-18,1e-15,1e-14,3e-14,5e-14,7e-14,1e-13,1e-12,1e-9,1e-6,1e-3):
 for f in (1.,10.,100.):
  r=orbit(m1,m2,a,K,"H0",f=f)
  s=orbit(m1,m2,a,K,"H+",f=f,n=256)
  s2=orbit(m1,m2,a,K,"H+",f=f,n=512)
  assert s["status"]==s2["status"],(a,f)
  if s["t_s"] is not None:
   assert math.isclose(s["t_s"],s2["t_s"],rel_tol=1e-7), (a,f,s,s2)
   assert math.isclose(s["a_m"],s2["a_m"],rel_tol=1e-7)
  rows.append({"a0_m":a,"f":f,"H0":r,"Hplus":s2})
write("paired_orbits.json",rows)
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":17,"paired_cases":len(rows),"source":source,"waveform":wave,"f1_cases":[r for r in rows if r["f"]==1],"scope":"circular nonspinning point mass weak-field inspiral, no-thrust isotropic adiabatic loss d(aM)/dt=0 absent GW; H0 phenomenological switch; constant-f BB coefficient, f=10 and 100 sensitivities not measured; no matter, capture or strong-field solver; no spin evolution after merger","physical_earth_merger":"UNDEFINED","sigma_SL_project":"UNDEFINED","repo_unchanged":True}
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
write("report.json",report)
print(json.dumps(report,indent=2,allow_nan=False),flush=True)
