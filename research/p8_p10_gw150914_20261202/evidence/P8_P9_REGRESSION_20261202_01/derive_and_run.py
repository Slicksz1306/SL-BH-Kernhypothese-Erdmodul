import pathlib,sys
root=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex")
deps=root/"2026-10-07/files-pasted-by-the-user-sl/work/schema-prefix/Lib/site-packages"
repo=root/"bh-hpair-20261019"
sys.path.append(str(deps))
import importlib.metadata as md
for line in (repo/"outputs/a35_cern_layer/requirements-collider.lock.txt").read_text().splitlines():
 if not line or line.startswith("#"):continue
 name,version=line.split()[0].split("==")
 assert md.version(name)==version,(name,md.version(name),version)
import numpy,jsonschema
assert numpy.__version__=="2.5.2"
out=pathlib.Path(__file__).parent
src=(root/"A35_EXTENSION_CMS_DIJET_20261201/p6-regression-1000-20261202-01/run_p6.py").read_text()
a='assert report["head"]=="6b294e6b5031703c25d4dac13e2cda0590dc0914"'
assert src.count(a)==1
src=src.replace(a,'assert report["head"]=="1475605289013e25ef443f7d7540eee8af8590e4"')
a='gate("previous_750_GitHub_bundle",archived_750)'
assert src.count(a)==1
src=src.replace(a,a+'''
def archived_1000():
 p=subprocess.run([sys.executable,"-B",str(R/"research/cms_exo_24_011_p4_1000_20261202/verify_bundle.py")],cwd=R,capture_output=True,text=True)
 assert p.returncode==0,p.stdout+p.stderr
 return {"output":p.stdout.strip()}
gate("previous_1000_GitHub_bundle",archived_1000)
def p8p9_integrity():
 counts=[]
 for name,n in (("P8_MERGER_REFERENCE_20261202_01",17),("P8_P9_FALSIFICATION_20261202_01",25)):
  d=R.parent/name
  r=json.loads((d/"report.json").read_bytes())
  assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==n
  assert (d/"runner.exitcode").read_text().strip()=="0"
  for f,h in r["artifact_sha256"].items():assert sha(d/f)==h,f
  counts.append(len(r["artifact_sha256"]))
  if n==25:
   m=json.loads((d/"falsification_matrix.json").read_bytes())
   assert m["status"]=="SPECIFICATION_AUDIT_COMPLETE" and len(m["matrix"])==8
   assert not m["SL_hypothesis_falsifiable_as_full_model"] and m["sigma_SL_project"]=="UNDEFINED"
 return {"artifact_counts":counts,"physical_status":"PARTIAL"}
gate("P8_P9_evidence_integrity",p8p9_integrity)
''')
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''suite("p8_classical",R.parent/"P8_MERGER_REFERENCE_20261202_01",["-m","unittest","-v","test_merger_bounds"],17)
suite("p8_p9_conditional",R.parent/"P8_P9_FALSIFICATION_20261202_01",["-m","unittest","-v","test_reference"],25)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
