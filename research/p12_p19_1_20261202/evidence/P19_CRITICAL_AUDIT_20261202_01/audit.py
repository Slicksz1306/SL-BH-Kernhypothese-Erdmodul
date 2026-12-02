"""P19 independent internal audit, not a peer review. No prior files modified."""
import pathlib,sys,subprocess,hashlib,json,math,csv
from decimal import Decimal,localcontext
from scipy.integrate import solve_ivp
B=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex")
D=pathlib.Path(__file__).resolve().parent
R=B/"bh-hpair-20261019"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
names=("P12_PHYSICAL_MATCHING_20261202_01","P13_EFFECTIVE_INTERACTION_20261202_01","P14_QCD_RUNNING_20261202_01","P15_GR_MATCHING_20261202_03","P16_LONG_TERM_BALANCE_20261202_01","P17_GEOPHYSICAL_REFERENCE_20261202_01","P18_FALSIFICATION_LIMITS_20261202_01")
reports={};nfiles=0
for name in names:
 p=B/name;r=load(p/"report.json")
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["base_commit"]==head
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,(name,n);nfiles+=1
 reports[name]=sha(p/"report.json")
reg=load(B/"P15_REGRESSION_20261202_01/p6_report.json")
assert reg["total_tests"]==457 and reg["status"]=="TECHNICAL_PASS"
for n,row in reg["suites"].items():assert sha(B/"P15_REGRESSION_20261202_01"/(n+".log"))==row["log_sha256"]
# Original published Fig. 2 template exact detector-frame normalization, LVC guide sec 10.1.
W=B/"P8_GW_WAVEFORM_20261202_01";P=B/"P8_GW_SCALING_20261202_01"
w=load(W/"waveform_report.json");p=load(P/"report.json")
assert sha(W/"gwosc_nr_waveform.txt")==w["source_sha256"]
assert sha(W/"scaled_waveform.csv")==w["scaled_sha256"]
assert sha(P/"report.json")==w["prior_report_sha256"]
raw=[tuple(map(float,l.split())) for l in (W/"gwosc_nr_waveform.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
assert len(raw)==3440
M=p["source"]["scaled"]["total_mass_kg"];solar=1.988409870698051e30
factor=M/(74.6*solar);old=w["time_scale"];peak=max(abs(h) for t,h in raw)
q=.819;m1=M/(1+q);m2=M-m1
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,ALPHA_BB
from research.earth_accretion_20261019.earth_bounds import EARTH_AGE,HEAT_REFERENCE
with (D/"corrected_waveform.csv").open("w",newline="",encoding="utf-8") as f:
 out=csv.writer(f);out.writerow(("relative_time_s","normalized_projected_NR_strain","original_time_detector_s"))
 for t,h in raw:out.writerow(((t-raw[0][0])*factor,h/peak,t))
dt=(raw[-1][0]-raw[0][0])*factor
loss=-math.expm1(math.log1p(-3*ALPHA_BB*dt/m2**3)/3)
wave={"status":"CORRECTED_TEMPLATE_TIME_SCALE","source":"https://dcc.ligo.org/public/0158/P1900004/014/LVC-CQG_submit.pdf#page=43","source_scope":"section 10.1 indexed text, screenshot retrieval unavailable; crosschecked against published guide indexed page 45","template":"SXS:BBH:0305","detector_frame_mass_Msun":74.6,"q":q,"chi1":.330,"chi2":-.440,"m1_kg":m1,"m2_kg":m2,"samples":len(raw),"old_time_scale":old,"corrected_time_scale":factor,"relative_time_change":factor/old-1,"relative_frequency_change":old/factor-1,"corrected_duration_s":dt,"corrected_frequency_scale":1/factor,"Hplus_BB_loss_diagnostic_smaller_mass":loss,"source_sha256":sha(W/"gwosc_nr_waveform.txt"),"corrected_sha256":sha(D/"corrected_waveform.csv"),"old_orbits_remain_separate_nonspinning_fixture":True}
assert len(raw)==3440 and 0<factor<old and abs(loss)<1e-20
# Adversarial roundoff example in original P16: mathematical initial net rate nonzero,
# but adding small gross feed to 1 loses it before subtracting 1.
sys.path.insert(0,str(B/names[4]))
from balance import Scenario,solve
s=Scenario(1.,1.,1.,100.,1.,1e-17,0.,1000.)
prior=solve(s,"H+")
assert prior["status"]=="AGE_REACHED_EXACT_BALANCE"
delta=math.fsum([1.,1e-17,-1.]);assert delta>0
# Independent shifted variable z=x-1, no cancellation in derivative near equilibrium.
def rhs(t,y):
 z=y[0];u=z*(2+z)
 return [delta+u+u/(1+z)**2]
def upper(t,y):return y[0]-1
upper.terminal=True;upper.direction=1
def independent(rtol):
 r=solve_ivp(rhs,(0,100),[0.],events=upper,rtol=rtol,atol=1e-30,method="DOP853",max_step=.025)
 assert r.success and len(r.t_events[0])==1
 return float(r.t_events[0][0])
t1=independent(1e-10);t2=independent(1e-12)
assert abs(t1/t2-1)<1e-8
roundoff={"status":"DEFECT_REPRODUCED","input":"dimensionless SI-style unit fixture m=alpha=c=a=1; gross=1e-17; epsilon=0; age=100; reservoir=1000","prior_status":prior["status"],"prior_initial_net":prior["initial_net_kg_s"],"compensated_initial_net":delta,"independent_double_mass_time":t2,"relative_convergence":abs(t1/t2-1),"impact":"unresolved near-balance initial drift can be classified as exact equilibrium; no claim that previous 24 cases change","required_fix":"compensated sum and shifted state, guard exact equilibrium and independently revalidate P16"}
# P16 independent analytic derivative for a-only and constant-feed-only balance.
m=p["source"]["scaled"]["total_mass_kg"]/2
loss0=ALPHA_BB/m**2
tau_a=m/(4*loss0);tau_j=m/(2*loss0)
# P18 backward age tuning at same mass, formal vacuum only. Decimal to avoid lost digits.
with localcontext() as ctx:
 ctx.prec=70
 a=Decimal(str(ALPHA_BB));T=Decimal(str(EARTH_AGE));mm=Decimal(str(m))
 formation0=(3*a*T)**(Decimal(1)/3);formation=(mm**3+3*a*T)**(Decimal(1)/3)
 relative=(formation-formation0)/formation0
 remaining=mm**3/(3*a)
tuning={"formal_remaining_to_zero_s":float(remaining),"relative_formation_mass_offset":str(relative),"absolute_formation_mass_offset_kg":str(formation-formation0),"scope":"formal constant-f vacuum law, beyond half-mass window and not a physical final evaporation calculation; no probability assigned"}
# Finite-wavelength diagnostic, illustrative 1 Hz, not a measured frequency.
geo=[{"R_m":r,"P_wavelength_over_R_at_1Hz":11262.2/r,"S_wavelength_over_R_at_1Hz":3667.8/r} for r in (10,100,1000,10000)]
assert geo[0]["P_wavelength_over_R_at_1Hz"]>1000
# Explicitly check archived boundary and the known uncertainty (not rerunning Combine).
cms=load(R/"research/cms_exo_24_011_p4_1000_20261202/evidence/add-tev-p5-1000-20261202-01/p5_report.json")
assert cms["robust_crossing_bracket_GeV"] is None
findings=[
 {"id":"P19-01","severity":"HIGH","status":"CORRECTED_IN_NEW_ARTIFACT","scope":"GW scaling provenance","detail":"74.6 Msun template mass replaces proxy 65.3*(1+.09); do not infer spin-dependent merger energy from marginal masses"},
 {"id":"P19-02","severity":"HIGH","status":"DEFECT_REPRODUCED_OPEN_FIX","scope":"P16 near-balance precision","detail":"roundoff counterexample demonstrates false exact balance; shifted solver required"},
 {"id":"P19-03","severity":"HIGH","status":"OPEN_PHYSICAL","scope":"P17 finite frequency","detail":"straight chord fixed moduli sensitivity not a seismic observable; finite-frequency kernels and EOS needed"},
 {"id":"P19-04","severity":"HIGH","status":"OPEN_PHYSICAL","scope":"H0/H+","detail":"H0 not a theory of emission suppression; H+ BB not full greybody; no self-consistent energy deposition"},
 {"id":"P19-05","severity":"HIGH","status":"OPEN_MATCHING","scope":"P12-P15","detail":"P13 vector independent of GR; no derived BH coupling, no full RGE, no collider or flavor SL exclusion"},
 {"id":"P19-06","severity":"MEDIUM","status":"OPEN_INTERPRETATION","scope":"P18","detail":"half-mass window is a chosen retention condition, not survival theorem; formal backward mass can be tuned but no formation prior"},
 {"id":"P19-07","severity":"HIGH","status":"OPEN_DATA","scope":"P1-P7/P9","detail":"CMS MC intervals cross threshold and per-toy minimizer validation incomplete; LHCb full likelihood missing"},
 {"id":"P19-08","severity":"HIGH","status":"OPEN_EXTERNAL_REVIEW","scope":"whole hypothesis","detail":"internal crosschecks are not independent third-party validation; null model not discriminated at present"}]
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
result={"status":"AUDIT_COMPLETE_FINDINGS_OPEN","scientific_status":"PARTIAL","base_commit":head,"prior_reports":reports,"prior_artifact_hashes_verified":nfiles,"prior_regression_log_hashes_verified":len(reg["suites"]),"prior_full_regression":457,"new_full_regression_run":False,"waveform":wave,"near_balance_counterexample":roundoff,"equilibrium_efold_a_s":tau_a,"equilibrium_efold_constant_feed_s":tau_j,"formal_age_tuning":tuning,"finite_frequency_diagnostic":geo,"findings":findings,"SL_exclusion":"UNDEFINED","external_review":"NOT_PERFORMED","repo_unchanged":True}
(D/"audit_report.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2,allow_nan=False),flush=True)
