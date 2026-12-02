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
src=(root/"P8_GW_REGRESSION_20261202_01/run_regression.py").read_text()
a='assert report["head"]=="1475605289013e25ef443f7d7540eee8af8590e4"'
assert src.count(a)==1
src=src.replace(a,'assert report["head"]=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd"')
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''def matching_evidence():
 p=R.parent/"P12_PHYSICAL_MATCHING_20261202_01"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==30
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 for n,h in r["source_sha256"].items():assert sha(R/n)==h,n
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert all(v["status"]=="BLOCKED_MATCHING" and v["SL_exclusion"] is None for v in r["readiness"].values())
 p11=subprocess.run([sys.executable,"-B",str(R/"research/p8_p10_gw150914_20261202/verify_bundle.py")],cwd=R,capture_output=True,text=True)
 assert p11.returncode==0,p11.stdout+p11.stderr
 return {"P12_report_sha256":sha(p/"report.json"),"P11_verifier":"PASS","physical_status":"PARTIAL"}
gate("P12_matching_evidence",matching_evidence)
suite("p12_matching",R.parent/"P12_PHYSICAL_MATCHING_20261202_01",["-m","unittest","-v","test_matching"],30)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
