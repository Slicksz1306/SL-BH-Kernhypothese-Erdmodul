import pathlib,sys,json,subprocess,hashlib,math
from matching import *
D=pathlib.Path(__file__).resolve().parent
R=D.parent/"bh-hpair-20261019"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(["git",*a],cwd=R).decode().strip()
def write(n,r):(D/n).write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
head=git("rev-parse","HEAD")
assert head=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd" and not git("status","--porcelain")
P=R/"research/p8_p10_gw150914_20261202"
A=R/"outputs/a35_cern_layer"
for n in ("cms_exo_24_011_20261202","cms_exo_24_011_p4_750_20261202","cms_exo_24_011_p4_1000_20261202","p8_p10_gw150914_20261202"):
 p=subprocess.run([sys.executable,"-B",str(R/"research"/n/"verify_bundle.py")],cwd=R,capture_output=True,text=True)
 assert p.returncode==0,p.stdout+p.stderr
 print(n,"PASS",flush=True)
sys.path.insert(0,str(R))
from research.hplus_hzero_20261019.model import G,C,HBAR
p9=P/"evidence/P8_P9_FALSIFICATION_20261202_01/p9_report.json"
p5=R/"research/cms_exo_24_011_p4_1000_20261202/evidence/add-tev-p5-1000-20261202-01/p5_report.json"
r9=load(p9);r5=load(p5)
assert r9["P9"]["SL_exclusion"]=="UNDEFINED" if "P9" in r9 else r9["SL_exclusion"]=="UNDEFINED"
assert r5["robust_crossing_bracket_GeV"] is None
g=[gravity_scales(1e-21,e,G,C,HBAR) for e in (13.,14.)]
f=AmplitudeFixture((10.,20.,30.),(-4.,0.,4.),(1.,2.,3.),((.8,.1,0.),(.1,.7,.2),(0.,.1,.6)),2.,10.)
fixtures=[{"g":x,**f.predict(x,138)} for x in (-1.,-.5,0.,.5,1.)]
flavors={}
for name,row in r9["observables"].items():
 rate=row["central"]/row["sm_central"]
 assert math.isclose(rate,row["rate_ratio"],rel_tol=1e-14)
 branches=c10_real_branches(rate)
 assert all(math.isclose(c10_rate(x),rate,rel_tol=1e-14) for x in branches)
 flavors[name]={"rate_ratio":rate,"real_delta_C10_over_SM_branches":branches,
                "complex_circle_center":[-1,0],"complex_circle_radius":math.sqrt(rate),
                "example_degenerate_complex_points":[c10_circle(rate,a) for a in (0,math.pi/2,math.pi,3*math.pi/2)],
                "prior_illustrative_interval":row["illustrative_rate_envelope"],
                "official_SL_limit":None}
# Independent coefficients: three observables cannot identify four or more unrelated parameters.
# Even rates alone leave a continuous phase degeneracy in each flavor.
channels={name:readiness(name,{}) for name in REQUIRED}
sources=[R/"THEORIE.md",A/"sl_constraints/collider/contracts.py",A/"sl_constraints/collider/benchmark.py",
 A/"schemas/observable.schema.json",A/"schemas/constraint.schema.json",p9,p5,P/"manifest.json"]
tests=subprocess.run([sys.executable,"-B","-m","unittest","-v","test_matching"],cwd=D,capture_output=True,text=True)
(D/"tests.log").write_text(tests.stdout+tests.stderr,encoding="utf-8")
print(tests.stdout+tests.stderr,flush=True)
assert tests.returncode==0 and "Ran 30 tests" in tests.stderr and "OK" in tests.stderr
assert git("rev-parse","HEAD")==head and not git("status","--porcelain")
report={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","base_commit":head,"tests":30,
 "kinematic_4D_reference":g,"synthetic_amplitude_fixture":fixtures,"LHCb_conditional_amplitude_geometry":flavors,
 "readiness":channels,"CMS_ARCHIVED_BENCHMARK":{"nominal_bracket_GeV":r5["nominal_crossing_bracket_GeV"],"robust_bracket_GeV":r5["robust_crossing_bracket_GeV"],"meaning":"ADD benchmark only; x is hypothesis interpolation, not a physical SL coupling"},
 "H0_Hplus":{"shared_production_model":None,"H0":"phenomenological Hawking switch; decay/lifetime not derived","Hplus":"semiclassical emission reference, not a collider decay model"},
 "source_sha256":{p.relative_to(R).as_posix():sha(p) for p in sources},
 "sigma_SL_project":"UNDEFINED","SL_exclusion":"UNDEFINED","repo_unchanged":True,
 "scope":"Kinematics is a necessary energy condition in isolated 4D GR; alpha_G is dimensionless power-counting, not a cross section. Test fixtures are not measurements. No official recast, no Wilson coefficient matching or coupled UV theory."}
report["artifact_sha256"]={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ("report.json","runner.exitcode")}
write("report.json",report)
print(json.dumps({k:v for k,v in report.items() if k not in ("synthetic_amplitude_fixture","source_sha256","artifact_sha256")},indent=2),flush=True)
