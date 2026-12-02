from pathlib import Path
src=Path("/old/run_p5.py").read_text()
a=src.index(" ba=bool(h.GetBackgroundAsAlt())")
b=src.index(" result={",a)
src=src[:a]+''' kb=round(b*n);ks=round(s*n)
 assert abs(kb/n-b)<1e-12 and abs(ks/n-s)<1e-12
 matches=[ba for ba in (False,True) if ds["alt" if ba else "null"]["left"]==kb and ds["null" if ba else "alt"]["left"]==ks]
 assert len(matches)==1,(ds,kb,ks,matches)
 ba=matches[0]
 for getter in ("GetBackgroundAsAlt","GetBackGroundAsAlt"):
  if hasattr(h,getter):assert bool(getattr(h,getter)())==ba
'''+src[b:]
src=src.replace('"background_as_alt":ba,','"background_as_alt":ba,"hypothesis_assignment":"unique direct tail-count match against RooStats CLb and CLsb",')
Path("/out/run_p5.py").write_text(src)
exec(compile(src,"/out/run_p5.py","exec"))
