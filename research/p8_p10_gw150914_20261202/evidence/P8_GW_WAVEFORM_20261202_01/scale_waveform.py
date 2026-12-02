import csv,hashlib,json,math,pathlib,sys
D=pathlib.Path(__file__).resolve().parent
P=D.parent/"P8_GW_SCALING_20261202_01"
R=D.parent/"bh-hpair-20261019"
sys.path.insert(0,str(P));sys.path.insert(0,str(R))
from paired import Constants,scale_times,loss_fraction
from research.hplus_hzero_20261019.model import G,C,MIN_MASS,ALPHA_BB
K=Constants(G,C,ALPHA_BB,MIN_MASS)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((P/"report.json").read_bytes())
assert prior["status"]=="TECHNICAL_PASS" and (P/"runner.exitcode").read_text().strip()=="0"
for n,h in prior["artifact_sha256"].items():assert sha(P/n)==h
data=(D/"gwosc_nr_waveform.txt").read_bytes()
assert len(data)<1000001
lines=data.decode("ascii").splitlines()
assert lines[0].startswith("# time (seconds)") and "strain" in lines[0]
rows=[tuple(map(float,l.split())) for l in lines[1:] if l.strip()]
assert len(rows)==3440 and all(len(r)==2 and all(math.isfinite(x) for x in r) for r in rows)
assert all(b[0]>a[0] for a,b in zip(rows,rows[1:]))
assert all(abs((b[0]-a[0])-1/16384)<1e-10 for a,b in zip(rows,rows[1:]))
s0=prior["source"];sc=s0["scaled"]
t,s=scale_times([r[0] for r in rows],sc["total_mass_kg"],s0["m1_Msun"]+s0["m2_Msun"],s0["redshift"],K,1.988409870698051e30)
peak=max(abs(r[1]) for r in rows);assert peak>0
with (D/"scaled_waveform.csv").open("w",newline="",encoding="utf-8") as file:
 w=csv.writer(file);w.writerow(["relative_time_s","normalized_projected_NR_strain","original_time_detector_s"])
 for ti,(to,h) in zip(t,rows):w.writerow([ti,h/peak,to])
# Pure time scaling of published model waveform; no invented amplitude or frequency.
loss=max(loss_fraction(m,t[-1],K,1) for m in (sc["m1_kg"],sc["m2_kg"]))
r={"status":"NR_TEMPLATE_SCALED","source_url":"https://gwosc.org/GW150914data/P150914/fig2-unfiltered-waveform-H.txt","prior_report_sha256":sha(P/"report.json"),"samples":len(rows),"source_sha256":sha(D/"gwosc_nr_waveform.txt"),"scaled_sha256":sha(D/"scaled_waveform.csv"),"time_scale":s,"frequency_scale":1/s,"original_duration_s":rows[-1][0]-rows[0][0],"scaled_duration_s":t[-1],"max_component_Hplus_fractional_loss_over_window":loss,"Hplus_shape_approximation_eligible":loss<1e-6,"scope":"GWOSC Fig2 projected NR template, not raw detector strain; normalized amplitude, no actual Earth strain, no likelihood fit; Hplus diagnostic assumes same initial masses only over this brief template window; no strong-field evaporating merger solution."}
(D/"waveform_report.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(r,indent=2),flush=True)
