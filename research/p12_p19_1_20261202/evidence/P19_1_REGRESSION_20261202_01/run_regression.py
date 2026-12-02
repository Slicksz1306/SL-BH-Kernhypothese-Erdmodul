import pathlib,subprocess,sys,os,json,hashlib,re,datetime
R=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex\bh-hpair-20261019")
B=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex\A35_EXTENSION_CMS_DIJET_20261201")
O=pathlib.Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
 return h.hexdigest()
def git(*a):return subprocess.check_output(["git",*a],cwd=R)
def save():
 t=O/"p6_report.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8");t.replace(O/"p6_report.json")
report={"status":"RUNNING","scope":"fresh local regression of all discovered core test suites, extension unit tests and stored evidence integrity; no new collider toys","python":sys.version,"head":git("rev-parse","HEAD").decode().strip(),"gates":{},"suites":{},"scientific_status":"PARTIAL"}
before=git("status","--porcelain").decode()
assert report["head"]=="aa20a213e8ab41f7f1e4d2b2c3fa264f5321a9bd"
report["git_status_before"]=before
report["dependency_path"]=str(deps)
report["dependency_lock_versions_verified"]=True
save()
def gate(name,fn):
 try:report["gates"][name]={"status":"PASS",**fn()}
 except Exception as e:report["gates"][name]={"status":"FAIL","error":repr(e)}
 print(name,report["gates"][name]["status"],flush=True);save()
pkg=R/"outputs/a35_cern_layer";snap=pkg/"data/cern_lhc_snapshot_2026_10_07/snapshots/cern_lhc_snapshot_2026_10_07.json"
def integrity():
 sys.path.insert(0,str(pkg))
 from sl_constraints.collider.sources import EvidenceStore
 from sl_constraints.collider.reproduce import SNAPSHOT
 store=EvidenceStore(pkg/"data"/SNAPSHOT)
 manifest=store.read_snapshot(SNAPSHOT)
 assert manifest["status"]=="FROZEN_PARTIAL" and len(manifest["artifacts"])==332
 assert sha(snap)=="bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190"
 return {"snapshot_sha256":sha(snap),"artifact_count":len(manifest["artifacts"]),"snapshot_status":manifest["status"],"verification":"EvidenceStore.read_snapshot"}
def blobs():
 p=R/"outputs/CERN_CODE_MANIFEST_INTEGRATION.json";m=json.loads(p.read_bytes());assert len(m)==64
 for path,digest in m.items():
  assert hashlib.sha256(git("show","HEAD:"+path)).hexdigest()==digest,path
 return {"git_blobs":len(m),"manifest_sha256":sha(p)}
gate("snapshot",integrity);gate("integration_manifest",blobs)
def evidence():
 paths={"reg":B/"add-tev-regression-20261202-01/regression_report.json","pilot":B/"add-tev-cls-pilot-20261202-01/pilot_report.json","p4":B/"add-tev-p4-250-20261202-01/p4_report.json","cause":B/"add-cause-diagnostics-20261202-01/cause_report.json"}
 p5p=B/"add-tev-p5-reduced-20261202-02/p5_report.json";p5=json.loads(p5p.read_bytes());assert p5["status"]=="P5_REDUCED_SCOPE_COMPLETE"
 assert (p5p.parent/"runner.exitcode").read_text().strip()=="0"
 for k,p in paths.items():assert sha(p)==p5["inputs"]["regression" if k=="reg" else k],k
 r=json.loads(paths["reg"].read_bytes());p4=json.loads(paths["p4"].read_bytes());pilot=json.loads(paths["pilot"].read_bytes())
 assert len(r["points"])==5 and all(v["consistent"] and abs(v["residual"])<r["tolerance_absolute"] for v in r["points"].values())
 assert p4["status"]=="TECHNICAL_PASS" and p4["merged"]["null_count"]==p4["merged"]["alt_count"]==125
 assert sha(paths["p4"].parent/"merged.root")==p4["merged"]["root_sha256"]
 for s,v in p4["batches"].items():
  files=list((paths["p4"].parent/f"seed_{s}").glob("higgsCombine*.root"));assert len(files)==1 and sha(files[0])==v["root_sha256"]
 for k,v in pilot["points"].items():
  files=list((paths["pilot"].parent/k).glob("higgsCombine*.root"));assert len(files)==1 and sha(files[0])==v["root_sha256"]
 for k,v in r["points"].items():
  files=list((paths["reg"].parent/k).glob("higgsCombine*.root"));assert len(files)==1 and sha(files[0])==v["output_sha256"]
  if k.endswith("restored"):assert sha(B/"add-cause-diagnostics-20261202-01"/k/"workspace.root")==v["workspace_sha256"]
 assert p5["robust_crossing_bracket_GeV"] is None and p5["nominal_crossing_bracket_GeV"]==[13000,14000]
 return {"p5_report_sha256":sha(p5p),"verified_root_outputs":12,"verified_restored_workspaces":3,"observed_tev_regression":5,"p4_toys":250,"robust_exclusion":"OPEN"}
gate("new_ADD_evidence",evidence)

def expanded_evidence():
 old=B/"add-tev-p4-250-20261202-01"
 new=B/"add-tev-p4-plus500-20261202-01"
 p5=B/"add-tev-p5-750-20261202-01"
 for d in (old,new,p5):
  assert (d/"runner.exitcode").read_text().strip()=="0",d
 a=json.loads((old/"p4_report.json").read_bytes())
 b=json.loads((new/"p4_report.json").read_bytes())
 c=json.loads((new/"combined_report.json").read_bytes())
 d=json.loads((p5/"p5_report.json").read_bytes())
 assert a["status"]==b["status"]==c["status"]=="TECHNICAL_PASS"
 assert c["old_report_sha256"]==sha(old/"p4_report.json")
 assert c["new_report_sha256"]==sha(new/"p4_report.json")
 assert d["inputs"]["p4"]==sha(new/"combined_report.json")
 for key,rel in (("pilot","add-tev-cls-pilot-20261202-01/pilot_report.json"),("cause","add-cause-diagnostics-20261202-01/cause_report.json"),("regression","add-tev-regression-20261202-01/regression_report.json")):
  assert d["inputs"][key]==sha(B/rel)
 assert a["workspace_sha256"]==b["workspace_sha256"]==c["workspace_sha256"]==sha(B/"add-cause-diagnostics-20261202-01/14000_restored/workspace.root")
 assert set(a["batches"])=={"456804","456805","456806"}
 assert set(b["batches"])=={"456807","456808","456809"}
 assert c["batches"]=={**a["batches"],**b["batches"]}
 for report0,folder,expected in ((a,old,125),(b,new,250)):
  assert report0["merged"]["null_count"]==report0["merged"]["alt_count"]==expected
  assert sha(folder/"merged.root")==report0["merged"]["root_sha256"]
  for seed,row in report0["batches"].items():
   assert row["valid_output"] and row["null_count"]==row["alt_count"]==row["planned_per_hypothesis"]
   files=list((folder/("seed_"+seed)).glob("higgsCombine*.root"))
   assert len(files)==1 and sha(files[0])==row["root_sha256"]
   assert (files[0].parent/"fit.exitcode").read_text().strip()=="0"
 for key in ("null_count","alt_count"):
  assert c["merged"][key]==sum(v[key] for v in c["batches"].values())==375
 assert sha(new/"merged_750.root")==c["merged"]["root_sha256"]
 assert c["merged"]["tail_counts"]=={"signal":15,"background":319}
 assert abs(c["merged"]["CLs"]-15/319)<1e-12
 assert d["status"]=="P5_EXPANDED_SCOPE_COMPLETE" and d["robust_crossing_bracket_GeV"] is None
 assert d["nominal_crossing_bracket_GeV"]==[14000,15000]
 for key in ("CLs","CLsError","CLb","CLsb","tail_counts","q_data_raw"):
  assert d["points"]["14000_restored"][key]==c["merged"][key]
 assert all(v["classification"]=="INCONCLUSIVE_MC" and v["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"][0]<=.05<=v["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"][1] for v in d["points"].values())
 assert c["per_toy_minimizer_gate"]==d["per_toy_minimizer_gate"]=="NOT_VALIDATED"
 return {"p4_combined_sha256":sha(new/"combined_report.json"),"p5_report_sha256":sha(p5/"p5_report.json"),"verified_root_outputs":9,"p4_toys":750,"robust_exclusion":"OPEN"}
gate("expanded_ADD_evidence",expanded_evidence)
def archived_bundle():
 p=subprocess.run([sys.executable,"-B",str(R/"research/cms_exo_24_011_20261202/verify_bundle.py")],cwd=R,capture_output=True,text=True)
 assert p.returncode==0,p.stdout+p.stderr
 return {"output":p.stdout.strip()}
gate("previous_GitHub_bundle",archived_bundle)

def final_evidence():
 old=B/"add-tev-p4-plus500-20261202-01"
 new=B/"add-tev-p4-final250-20261202-01"
 p5=B/"add-tev-p5-1000-20261202-01"
 for d in (old,new,p5):assert (d/"runner.exitcode").read_text().strip()=="0",d
 a=json.loads((old/"combined_report.json").read_bytes())
 b=json.loads((new/"p4_report.json").read_bytes())
 c=json.loads((new/"combined_report.json").read_bytes())
 d=json.loads((p5/"p5_report.json").read_bytes())
 assert a["status"]==b["status"]==c["status"]=="TECHNICAL_PASS"
 assert c["prior_750_report_sha256"]==sha(old/"combined_report.json")
 assert c["new_report_sha256"]==sha(new/"p4_report.json")
 assert d["inputs"]["p4"]==sha(new/"combined_report.json")
 for key,rel in (("pilot","add-tev-cls-pilot-20261202-01/pilot_report.json"),("cause","add-cause-diagnostics-20261202-01/cause_report.json"),("regression","add-tev-regression-20261202-01/regression_report.json")):
  assert d["inputs"][key]==sha(B/rel)
 assert a["workspace_sha256"]==b["workspace_sha256"]==c["workspace_sha256"]==sha(B/"add-cause-diagnostics-20261202-01/14000_restored/workspace.root")
 assert set(a["batches"])=={str(s) for s in range(456804,456810)}
 assert set(b["batches"])=={"456810","456811","456812"}
 assert c["batches"]=={**a["batches"],**b["batches"]}
 for key in ("null_count","alt_count"):
  assert a["merged"][key]==375 and b["merged"][key]==125
  assert c["merged"][key]==sum(v[key] for v in c["batches"].values())==500
 assert sha(old/"merged_750.root")==a["merged"]["root_sha256"]
 assert sha(new/"merged.root")==b["merged"]["root_sha256"]
 assert sha(new/"merged_1000.root")==c["merged"]["root_sha256"]
 for seed,row in b["batches"].items():
  assert row["valid_output"] and row["null_count"]==row["alt_count"]==row["planned_per_hypothesis"]
  files=list((new/("seed_"+seed)).glob("higgsCombine*.root"))
  assert len(files)==1 and sha(files[0])==row["root_sha256"]
  assert (files[0].parent/"fit.exitcode").read_text().strip()=="0"
 r=c["merged"];assert r["tail_counts"]["background"]>0
 assert abs(r["CLs"]-r["tail_counts"]["signal"]/r["tail_counts"]["background"])<1e-12
 assert d["status"]=="P5_FULL_PLANNED_SCOPE_COMPLETE"
 for key in ("CLs","CLsError","CLb","CLsb","tail_counts","q_data_raw"):assert d["points"]["14000_restored"][key]==r[key]
 masses=(13000,14000,15000)
 rows=[d["points"][f"{m}_restored"] for m in masses]
 for row in rows:
  lo,hi=row["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"]
  expected="EXCLUDED_MC_ROBUST" if hi is not None and hi<.05 else "NOT_EXCLUDED_MC_ROBUST" if lo>.05 else "INCONCLUSIVE_MC"
  assert row["classification"]==expected
 nominal=[[a,b] for a,b,x,y in zip(masses,masses[1:],rows,rows[1:]) if x["CLs"]<.05<=y["CLs"]]
 robust=[[a,b] for a,b,x,y in zip(masses,masses[1:],rows,rows[1:]) if x["classification"]=="EXCLUDED_MC_ROBUST" and y["classification"]=="NOT_EXCLUDED_MC_ROBUST"]
 assert d["nominal_crossing_brackets_GeV"]==nominal and d["robust_crossing_brackets_GeV"]==robust
 assert c["per_toy_minimizer_gate"]==d["per_toy_minimizer_gate"]=="NOT_VALIDATED"
 return {"p4_combined_sha256":sha(new/"combined_report.json"),"p5_report_sha256":sha(p5/"p5_report.json"),"verified_root_outputs":6,"p4_toys":1000,"robust_crossing_brackets_GeV":robust}
gate("final_ADD_evidence",final_evidence)
def archived_750():
 p=subprocess.run([sys.executable,"-B",str(R/"research/cms_exo_24_011_p4_750_20261202/verify_bundle.py")],cwd=R,capture_output=True,text=True)
 assert p.returncode==0,p.stdout+p.stderr
 return {"output":p.stdout.strip()}
gate("previous_750_GitHub_bundle",archived_750)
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



env=os.environ.copy();env["PYTHONDONTWRITEBYTECODE"]="1"
def suite(name,cwd,args,expected=None,extra_path=None):
 e=env.copy()
 if extra_path:e["PYTHONPATH"]=os.pathsep.join((str(extra_path),str(deps)))
 cmd=[sys.executable,"-B",*args]
 p=subprocess.run(cmd,cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 log=p.stdout.decode("utf-8",errors="replace");(O/(name+".log")).write_text(log,encoding="utf-8")
 m=re.search(r"Ran (\d+) tests? in",log);n=int(m.group(1)) if m else 0
 good=p.returncode==0 and n>0 and (expected is None or n==expected) and not re.search(r"\bskipped=\d+|\bexpected failures=\d+|\bunexpected successes=\d+",log)
 report["suites"][name]={"status":"PASS" if good else "FAIL","count":n,"expected":expected,"exitcode":p.returncode,"log_sha256":sha(O/(name+".log")),"command":cmd}
 print(name,n,report["suites"][name]["status"],flush=True);save()
suite("earth",R/"research/earth_accretion_20261019",["-m","unittest","-v","test_earth_bounds"],13)
suite("h0_hplus",R/"research/hplus_hzero_20261019",["-m","unittest","-v","test_model"],11)
suite("root_all",R,["-m","unittest","discover","-v","-s",".","-p","test_stage3_*.py"])
suite("a35_full",pkg,["-m","unittest","discover","-v","-s","tests"],212, pkg)
suite("extension_unit",B,["-m","unittest","discover","-v","-s","tests"],8)
suite("p8_classical",R.parent/"P8_MERGER_REFERENCE_20261202_01",["-m","unittest","-v","test_merger_bounds"],17)
suite("p8_p9_conditional",R.parent/"P8_P9_FALSIFICATION_20261202_01",["-m","unittest","-v","test_reference"],25)
def gw_evidence():
 p=R.parent/"P8_GW_SCALING_20261202_01"
 w=R.parent/"P8_GW_WAVEFORM_20261202_01"
 t=R.parent/"P8_GW_TRANSITION_20261202_01"
 for d in (p,w,t):assert (d/"runner.exitcode").read_text().strip()=="0"
 a=json.loads((p/"report.json").read_bytes());b=json.loads((w/"waveform_report.json").read_bytes());c=json.loads((t/"report.json").read_bytes())
 assert a["status"]==c["status"]=="TECHNICAL_PASS" and b["status"]=="NR_TEMPLATE_SCALED"
 for d,r,n in ((p,a,17),(t,c,14)):
  assert r["tests"]==n and r["scientific_status"]=="PARTIAL"
  for name,h in r["artifact_sha256"].items():assert sha(d/name)==h,name
 assert sha(p/"report.json")==b["prior_report_sha256"]==c["prior_report_sha256"]
 assert sha(w/"waveform_report.json")==c["waveform_report_sha256"]
 assert sha(w/"gwosc_nr_waveform.txt")==b["source_sha256"]
 assert sha(w/"scaled_waveform.csv")==b["scaled_sha256"]
 assert b["samples"]==c["waveform_samples_verified"]==3440
 assert c["independent_solver_crosschecks"]==15 and c["max_relative_event_time_error"]<1e-7
 assert a["paired_cases"]==33 and len(c["thresholds"])==6
 return {"waveform_samples":3440,"solver_crosschecks":15,"prior_pairs":33,"threshold_cases":6,"physical_status":"PARTIAL"}
gate("P8_GW_evidence",gw_evidence)
suite("p8_gw_paired",R.parent/"P8_GW_SCALING_20261202_01",["-m","unittest","-v","test_paired"],17)
suite("p8_gw_transition",R.parent/"P8_GW_TRANSITION_20261202_01",["-m","unittest","-v","test_transition"],14)
def matching_evidence():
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
def eft_evidence():
 p=R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==32
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P12_PHYSICAL_MATCHING_20261202_01/report.json")==r["prior_P12_report_sha256"]
 assert sha(R.parent/"P12_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert r["fixture_purpose"]=="TEST_FIXTURE" and r["ordered_matrix_rank"]==1 and r["hermiticity_residual"]<1e-15
 assert r["valid_parton_cases"]==15 and len(r["parton_cases"])==18 and r["trace_crosschecks"]==105
 assert r["max_trace_relative_error"]<1e-12 and r["max_propagator_quadrature_error"]<1e-13
 assert all(v["physical_SL_sigma_fb"] is None for v in r["parton_cases"] if v["status"]=="TEST_FIXTURE")
 assert all(v["SL_match"] is None for v in r["H0_Hplus"])
 return {"P13_report_sha256":sha(p/"report.json"),"trace_crosschecks":105,"physical_status":"PARTIAL"}
gate("P13_EFT_evidence",eft_evidence)
suite("p13_eft",R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01",["-m","unittest","-v","test_eft"],32)
def qcd_evidence():
 p=R.parent/"P14_QCD_RUNNING_20261202_01"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==18
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01/report.json")==r["prior_P13_report_sha256"]
 assert sha(R.parent/"P13_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert len(r["solver_crosschecks"])==6 and max(v["relative_error"] for v in r["solver_crosschecks"])<1e-10
 assert len(r["cases"])==6 and all(v["official_model_limit"] is None for v in r["cases"])
 h0,hp=r["H0_Hplus"]
 assert h0["variant"]=="H0" and hp["variant"]=="H+" and h0["Hawking_mass_loss_kg_s"]==0 and hp["Hawking_mass_loss_kg_s"]<0
 assert h0["mixing_reference_at_50_TeV"]==hp["mixing_reference_at_50_TeV"]
 return {"P14_report_sha256":sha(p/"report.json"),"solver_crosschecks":6,"physical_status":"PARTIAL"}
gate("P14_QCD_evidence",qcd_evidence)
suite("p14_qcd",R.parent/"P14_QCD_RUNNING_20261202_01",["-m","unittest","-v","test_running"],18)
def gr_evidence():
 p=R.parent/"P15_GR_MATCHING_20261202_03"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==18
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P14_QCD_RUNNING_20261202_01/report.json")==r["prior_P14_report_sha256"]
 assert sha(R.parent/"P14_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert sha(R/"THEORIE.md")==r["theory_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert len(r["thermal_cases"])==r["thermal_cases_count"]==9 and r["max_series_relative_error"]<1e-10
 assert all(v["H0"]["Hawking_term_kg_s"]==0 and v["Hplus"]["prior_BB_mass_loss_kg_s"]<0 and v["Hplus"]["physical_vector_emission_kg_s"] is None and v["SL_matching"] is None for v in r["thermal_cases"])
 return {"P15_report_sha256":sha(p/"report.json"),"thermal_cases":9,"physical_status":"PARTIAL"}
gate("P15_GR_matching_evidence",gr_evidence)
suite("p15_gr",R.parent/"P15_GR_MATCHING_20261202_03",["-m","unittest","-v","test_matching_gr"],18)

def recent_evidence():
 root=R.parent
 a=root/"P19_CRITICAL_AUDIT_20261202_01"
 c=root/"P19_1_CORRECTION_20261202_01"
 audit=json.loads((a/"audit_report.json").read_bytes())
 correction=json.loads((c/"report.json").read_bytes())
 assert audit["status"]=="AUDIT_COMPLETE_FINDINGS_OPEN"
 assert correction["status"]=="TECHNICAL_PASS" and correction["scientific_status"]=="PARTIAL"
 assert correction["audit_sha256"]==sha(a/"audit_report.json")
 assert correction["corrected_tests"]==32 and correction["additional_tests"]==11
 assert correction["prior_P16_pairs_revalidated"]==24 and correction["prior_P16_outcomes_unchanged"]
 assert correction["max_relative_event_time_change"]<1e-7
 assert correction["max_relative_ledger_residual"]<1e-8
 assert correction["waveform_samples_verified"]==3440
 assert correction["SL_exclusion"]=="UNDEFINED"
 for n,h in correction["artifact_sha256"].items():assert sha(c/n)==h,n
 assert (c/"runner.exitcode").read_text().strip()=="0"
 for name in ("P16_LONG_TERM_BALANCE_20261202_01","P17_GEOPHYSICAL_REFERENCE_20261202_01","P18_FALSIFICATION_LIMITS_20261202_01"):
  p=root/name;r=json.loads((p/"report.json").read_bytes())
  assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL"
  assert audit["prior_reports"][name]==sha(p/"report.json")
  for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
  assert (p/"runner.exitcode").read_text().strip()=="0"
 return {"correction_sha256":sha(c/"report.json"),"audit_sha256":sha(a/"audit_report.json"),"physical_status":"PARTIAL"}
gate("P16_P19_correction_evidence",recent_evidence)
suite("p16_corrected",R.parent/"P19_1_CORRECTION_20261202_01",["-m","unittest","-v","test_balance","test_near_balance"],32)
suite("p17_geo",R.parent/"P17_GEOPHYSICAL_REFERENCE_20261202_01",["-m","unittest","-v","test_geo"],12)
suite("p18_decision",R.parent/"P18_FALSIFICATION_LIMITS_20261202_01",["-m","unittest","-v","test_decision"],20)

def after():
 s=git("status","--porcelain").decode();assert s==before=="", (before,s)
 assert git("rev-parse","HEAD").decode().strip()==report["head"]
 assert sha(snap)=="bbc4b1580a3556fc2c4e7adce7c3429127bbe86d7e05f5d118032f221d8b0190"
 return {"head":report["head"],"worktree_clean":True}
gate("repo_unchanged",after)
report["total_tests"]=sum(v["count"] for v in report["suites"].values())
report["status"]="TECHNICAL_PASS" if all(v["status"]=="PASS" for v in list(report["suites"].values())+list(report["gates"].values())) else "PARTIAL"
save();print(json.dumps(report,indent=2),flush=True)
raise SystemExit(0 if report["status"]=="TECHNICAL_PASS" else 2)
