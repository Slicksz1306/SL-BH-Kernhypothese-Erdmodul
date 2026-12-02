"""Verify archived P8-P10 evidence and rerun the 73 portable reference tests."""
import csv, hashlib, json, math, pathlib, re, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent
E=ROOT/"evidence"
NAMES=("P8_MERGER_REFERENCE_20261202_01","P8_P9_FALSIFICATION_20261202_01","P8_P9_REGRESSION_20261202_01","P8_GW_SCALING_20261202_01","P8_GW_WAVEFORM_20261202_01","P8_GW_TRANSITION_20261202_01","P8_GW_REGRESSION_20261202_01")
def require(ok,label):
    if not ok:raise RuntimeError(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def verify():
    m=load(ROOT/"manifest.json")
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and p!=ROOT/"manifest.json" and "__pycache__" not in p.parts}
    require(actual==set(m["files"]),"file set")
    for rel,e in m["files"].items():
        p=ROOT/rel
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),rel)
        require(sha(p)==e["sha256"] and p.stat().st_size==e["bytes"],rel)
    for name,h in m["previous_manifest_sha256"].items():
        require(sha(ROOT.parent/name/"manifest.json")==h,name)
    def orig(d,n):return m["files"]["evidence/"+d+"/"+n]["source_sha256"]
    def report(d,n="report.json"):return load(E/d/n)
    for d in NAMES:
        require((E/d/"runner.exitcode").read_text().strip()=="0",d)
    for i,n in ((0,17),(1,25),(3,17),(5,14)):
        d=NAMES[i];r=report(d)
        require(r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==n,d)
        require(r["base_commit"]==m["base_commit"] and r["repo_unchanged"],d)
        for f,h in r["artifact_sha256"].items():require(orig(d,f)==h,d+"/"+f)
    a,b,p,w,t=report(NAMES[0]),report(NAMES[1]),report(NAMES[3]),report(NAMES[4],"waveform_report.json"),report(NAMES[5])
    require(a["grid_cases"]==5376 and a["area_compatible"]+a["area_incompatible"]==5376,"area grid")
    with (E/NAMES[0]/"area_grid.csv").open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    require(len(rows)==5376 and sum(row["area_compatible"]=="True" for row in rows)==a["area_compatible"],"area counts")
    require(b["P8"]["capture_cases"]==84 and b["P8"]["capture_guard_pass"]==72,"capture")
    require(b["P8"]["prior_report_sha256"]==orig(NAMES[0],"report.json"),"P8 link")
    f=report(NAMES[1],"falsification_matrix.json")
    require(len(f["matrix"])==8 and not f["SL_hypothesis_falsifiable_as_full_model"] and f["sigma_SL_project"]=="UNDEFINED","falsifiability")
    require(b["P9"]["full_likelihood"]==b["P9"]["full_article"]=="SOURCE_NOT_ACQUIRED" and b["P9"]["SL_exclusion"]=="UNDEFINED","LHCb limits")
    require(p["paired_cases"]==33 and len(load(E/NAMES[3]/"paired_orbits.json"))==33,"paired cases")
    require(w["status"]=="NR_TEMPLATE_SCALED" and w["prior_report_sha256"]==t["prior_report_sha256"]==orig(NAMES[3],"report.json"),"waveform link")
    require(t["waveform_report_sha256"]==orig(NAMES[4],"waveform_report.json"),"transition link")
    raw=E/NAMES[4]/"gwosc_nr_waveform.txt";scaled=E/NAMES[4]/"scaled_waveform.csv"
    require(sha(raw)==w["source_sha256"] and sha(scaled)==w["scaled_sha256"],"wave bytes")
    raw_rows=[tuple(map(float,l.split())) for l in raw.read_text().splitlines() if l.strip() and not l.startswith("#")]
    with scaled.open(newline="") as stream:scaled_rows=list(csv.DictReader(stream))
    require(len(raw_rows)==len(scaled_rows)==w["samples"]==t["waveform_samples_verified"]==3440,"wave count")
    source=p["source"]
    factor=source["scaled"]["total_mass_kg"]/((source["m1_Msun"]+source["m2_Msun"])*1.988409870698051e30*(1+source["redshift"]))
    require(math.isclose(factor,w["time_scale"],rel_tol=1e-14),"scaling proxy")
    peak=max(abs(h) for _,h in raw_rows)
    for (x,h),row in zip(raw_rows,scaled_rows):
        require(float(row["original_time_detector_s"])==x and math.isclose(float(row["relative_time_s"]),(x-raw_rows[0][0])*factor,rel_tol=1e-14,abs_tol=1e-39) and math.isclose(float(row["normalized_projected_NR_strain"]),h/peak,rel_tol=1e-14,abs_tol=1e-14),"wave sample")
    require(len(t["thresholds"])==6 and t["independent_solver_crosschecks"]==15 and t["max_relative_event_time_error"]<1e-7,"transition")
    for i,n in ((2,328),(6,359)):
        d=NAMES[i];r=report(d,"p6_report.json")
        require(r["status"]=="TECHNICAL_PASS" and r["head"]==m["base_commit"] and r["total_tests"]==n,"regression")
        require(sum(s["count"] for s in r["suites"].values())==n and all(s["status"]=="PASS" and s["exitcode"]==0 for s in r["suites"].values()),"suite status")
        require(all(g["status"]=="PASS" for g in r["gates"].values()),"gate status")
        require(r["gates"]["snapshot"]["artifact_count"]==332 and r["gates"]["snapshot"]["snapshot_status"]=="FROZEN_PARTIAL" and r["gates"]["integration_manifest"]["git_blobs"]==64,"frozen evidence")
        for name,s in r["suites"].items():
            require(orig(d,name+".log")==s["log_sha256"],name)
    require(m["scientific_status"]=="PARTIAL" and m["sigma_SL_project"]=="UNDEFINED","scientific scope")
    print(f"PASS: {len(actual)} files; 3440 waveform samples; 359 archived local regressions; scientific PARTIAL.",flush=True)
def portable_tests():
    total=0
    for i,mod,n in ((0,"test_merger_bounds",17),(1,"test_reference",25),(3,"test_paired",17),(5,"test_transition",14)):
        p=subprocess.run([sys.executable,"-B","-m","unittest","-v",mod],cwd=E/NAMES[i],capture_output=True,text=True)
        print(p.stdout+p.stderr,flush=True)
        require(p.returncode==0 and re.search(rf"Ran {n} tests? in",p.stderr) is not None and not re.search(r"skipped=|expected failures=|unexpected successes=",p.stderr),mod)
        total+=n
    print(f"PASS: {total} fresh portable P8-P10 unit tests.",flush=True)
if __name__=="__main__":
    verify()
    portable_tests()
