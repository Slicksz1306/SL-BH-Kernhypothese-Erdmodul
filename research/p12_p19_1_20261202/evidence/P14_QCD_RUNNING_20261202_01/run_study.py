import pathlib,sys,subprocess,hashlib,json,math
from running import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
P=D.parent/"P13_EFFECTIVE_INTERACTION_20261202_01"
Q=D.parent/"P13_REGRESSION_20261202_01"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
p=load(P/"report.json");q=load(Q/"p6_report.json")
assert p["status"]==q["status"]=="TECHNICAL_PASS" and q["total_tests"]==421
for d in (P,Q):assert (d/"runner.exitcode").read_text().strip()=="0"
for n,h in p["artifact_sha256"].items():assert sha(P/n)==h
for n,s in q["suites"].items():assert sha(Q/(n+".log"))==s["log_sha256"]
t=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_running"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(t.stdout+t.stderr,encoding="utf-8")
print(t.stdout+t.stderr,flush=True)
assert t.returncode==0 and "Ran 18 tests" in t.stderr and "OK" in t.stderr
# The hadronic input is the explicitly dated Nf=2+1+1 reference quoted in Buras 2022,
# not a new average. Meson masses rounded for this LO central-input screen.
inputs={"Bd":{"mB_GeV":5.2796,"Fhat_GeV":.2106,"Fhat_error_GeV":.0055,"dm_ps":.5069,"dm_error_ps":.0019},
        "Bs":{"mB_GeV":5.36693,"Fhat_GeV":.2561,"Fhat_error_GeV":.0057,"dm_ps":17.766,"dm_error_ps":.006}}
params=p["fixture_parameters"]
couplings={"Bd":complex(*params["g_bd"]),"Bs":complex(*params["g_bs"])}
cases=[]
for M in (30.,50.,100.):
 for name,b in inputs.items():
  g=couplings[name]
  r=mixing(M,g,b["mB_GeV"],b["Fhat_GeV"],b["dm_ps"])
  # Illustrative +/-1 input sensitivity rectangle, not confidence interval.
  ranges=[mixing(M,g,b["mB_GeV"],b["Fhat_GeV"]+i*b["Fhat_error_GeV"],b["dm_ps"]+j*b["dm_error_ps"],az=ASZ+k*.001)["necessary_abs_g_cap"] for i in (-1,1) for j in (-1,1) for k in (-1,1)]
  cases.append({"flavor":name,"M_X_TeV":M,"abs_fixture_g":abs(g),**r,"input_sensitivity_g_cap":[min(ranges),max(ranges)]})
checks=[]
for M in (100,173,1000,30000,50000,100000):
 a,u=numerical(M);err=abs(u/evolution(M)-1);assert err<1e-10
 checks.append({"high_GeV":M,"U":evolution(M),"ODE_U":u,"relative_error":err})
# Same new physics coefficients in H0/H+ by construction: no link to Hawking switch.
pair=[{"variant":x["variant"],"Hawking_mass_loss_kg_s":x["Hawking_mass_loss_kg_s"],
 "mixing_reference_at_50_TeV":{c["flavor"]:c["NP_over_observed"] for c in cases if c["M_X_TeV"]==50},
 "mediator_emission":None,"physical_SL_limit":None} for x in p["H0_Hplus"]]
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":18,
 "inputs":inputs,"alpha_s_MZ":ASZ,"alpha_s_mb_LO":alpha(MB),"alpha_s_50TeV_LO":alpha(50000),"UTfit_reference_hmax":.25,
 "UTfit_reference_year":2025,"UTfit_2026_full_source":"NOT_ACQUIRED","cases":cases,"solver_crosschecks":checks,"H0_Hplus":pair,
 "prior_P13_report_sha256":sha(P/"report.json"),"prior_regression_sha256":sha(Q/"p6_report.json"),
 "scope":"LO pure QCD only, threshold at 173 GeV with continuous alpha_s; no EW/Yukawa/QED, operator mixing or full SMEFT/WET running. H=-L, VLL matrix element with PL normalization. Necessary triangle-inequality screen of synthetic P13 fixture using rounded 2025 UTfit posterior summary and HFLAV central values plus dated lattice inputs; not a confidence limit or new global fit. Passing does not establish compatibility.",
 "SL_specific_matching":"UNDEFINED","sigma_SL_project":"UNDEFINED","SL_exclusion":"UNDEFINED","repo_unchanged":True}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
(D/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2),flush=True)
