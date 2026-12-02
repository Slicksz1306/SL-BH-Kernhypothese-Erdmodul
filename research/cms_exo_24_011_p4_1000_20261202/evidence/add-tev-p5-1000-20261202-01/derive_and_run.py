from pathlib import Path
src=Path("/prior/run_p5.py").read_text()
assert '"/p4/merged_750.root"' in src and '==375' in src
src=src.replace('"/p4/merged_750.root"','"/p4/merged_1000.root"').replace('==375','==500')
src=src.replace("P5 expanded to 750 P4 toys","P5 full planned 1000 P4 toys")
start=src.index(' report["nominal_crossing_bracket_GeV"]=')
end=src.index(' report["interpolation_policy"]=',start)
src=src[:start]+''' masses=(13000,14000,15000)
 points=[report["points"][f"{m}_restored"] for m in masses]
 nominal=[[a,b] for a,b,x,y in zip(masses,masses[1:],points,points[1:]) if x["CLs"]<.05<=y["CLs"]]
 robust=[[a,b] for a,b,x,y in zip(masses,masses[1:],points,points[1:]) if x["classification"]=="EXCLUDED_MC_ROBUST" and y["classification"]=="NOT_EXCLUDED_MC_ROBUST"]
 report["nominal_crossing_brackets_GeV"]=nominal
 report["nominal_crossing_bracket_GeV"]=nominal[0] if len(nominal)==1 else None
 report["robust_crossing_brackets_GeV"]=robust
 report["robust_crossing_bracket_GeV"]=robust[0] if len(robust)==1 else None
'''+src[end:]
src=src.replace("P5_EXPANDED_SCOPE_COMPLETE","P5_FULL_PLANNED_SCOPE_COMPLETE")
Path("/out/run_p5.py").write_text(src)
exec(compile(src,"/out/run_p5.py","exec"))
