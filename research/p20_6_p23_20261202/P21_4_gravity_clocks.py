"""P21.4: exterior GR clocks, distinct mass/length scales, conditional outgoing Vaidya toy."""
import hashlib,json,math,time,unittest
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
PARENT="P21_3_20261202T130552097534Z.json"
PH="9aeade0a8f4a7a1a9414e824e293c119d532e66af60a41b9fa8f42d355bfc97c"
G=6.67430e-11; C=299792458.; HBAR=6.62607015e-34/(2*math.pi); EV=1.602176634e-19
LP=math.sqrt(HBAR*G/C**3); MP=math.sqrt(HBAR*C/G); TAU=2.1969811e-6
E=200e12*EV; ME=E/C**2; L=HBAR*C/E
MZ=C*C*L/(2*G); MU=.1056583755e9*EV; LMU=HBAR*C/MU
ALPHA=HBAR*C**4/(15360*math.pi*G**2)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rs(m):
    if not math.isfinite(m) or m<=0:raise ValueError("mass")
    return 2*G*m/C**2
def compact(m,r):
    x=rs(m)/r if math.isfinite(r) and r>0 else math.inf
    if not 0<=x<1:raise ValueError("outside static exterior")
    return x
def clock(m,r):
    x=compact(m,r);f=math.sqrt(1-x)
    # Cancellation-safe lapse deficit, and K^-1/4 curvature scale.
    deficit=x/(1+f);K=12*x*x/r**4;curv=K**(-.25)
    acc=C*C*x/(2*r*f);alen=C*C/acc
    return {"r_m":r,"r_over_rs":r/rs(m),"compactness":x,"lapse":f,"lapse_deficit":deficit,
       "muon_lifetime_coordinate_s":TAU/f,"coordinate_lifetime_excess_s":TAU*deficit/f,
       "K_m_minus4":K,"K_lPlanck4":K*LP**4,"curvature_length_m":curv,"static_proper_accel_m_s2":acc,
       "acceleration_length_m":alen,"r_over_muon_compton":r/LMU,"curvature_length_over_muon_compton":curv/LMU,
       "accel_length_over_muon_compton":alen/LMU,
       "local_clock_scale_gate":bool(min(r,curv,alen)>100*LMU)}
def evap_time(m):return m**3/(3*ALPHA)
def vaidya(m,r,t,fac=1.,order=32):
    x=compact(m,r);f=math.sqrt(1-x)
    if not math.isfinite(t) or t<0 or fac<0 or not math.isfinite(fac):raise ValueError("time/rate")
    if rs(m)<100*LP or r<10*rs(m):raise ValueError("outside toy domain")
    q=fac*t/evap_time(m)
    if q>=.01:raise ValueError("small mass loss domain")
    u,w=np.polynomial.legendre.leggauss(order);z=(u+1)*q/2
    loss=-np.expm1(np.log1p(-z)/3)
    # For outgoing Vaidya at fixed r: d proper time = sqrt(1-r_s(u)/r) du.
    # Integrate difference directly, avoiding cancellation against H0.
    df=x*loss/(np.sqrt(1-x+x*loss)+f)
    delta=float(t/2*np.dot(w,df))
    return {"duration_retarded_s":t,"rate_multiplier":fac,"fractional_mass_loss":-math.expm1(math.log1p(-q)/3),
        "H0_proper_time_s":t*f,"Hplus_minus_H0_proper_time_s":delta,"relative_proper_time_shift":delta/(t*f) if t else 0.,
        "H0_survival":math.exp(-t*f/TAU),"Hplus_minus_H0_survival":math.exp(-t*f/TAU)*math.expm1(-delta/TAU),
        "linear_mass_loss_delta_s":x*t*q/(12*f),"evap_time_reference_s":evap_time(m)}
class Tests(unittest.TestCase):
    def test_mass_radius_inverse(self):self.assertTrue(math.isclose(rs(MZ),L,rel_tol=1e-15))
    def test_energy_length_product(self):self.assertTrue(math.isclose(E*L,HBAR*C,rel_tol=1e-15))
    def test_planck_identity(self):self.assertTrue(math.isclose(rs(MP),2*LP,rel_tol=1e-14))
    def test_scale_identity(self):self.assertTrue(math.isclose(rs(ME)/L,2*(ME/MP)**2,rel_tol=1e-14))
    def test_domain(self):
        for r in (0,-1,rs(MZ),rs(MZ)/2,float("nan")):
            with self.assertRaises(ValueError):clock(MZ,r)
        with self.assertRaises(ValueError):rs(-1)
    def test_lapse(self):
        for n in (2,3,10,100,1000):self.assertAlmostEqual(clock(MZ,n*L)["lapse"],math.sqrt(1-1/n),places=14)
    def test_weak_field(self):
        x=clock(ME,L);self.assertGreater(x["lapse_deficit"],0)
        self.assertTrue(math.isclose(x["lapse_deficit"],x["compactness"]/2,rel_tol=1e-14))
    def test_curvature(self):
        a,b=clock(MZ,10*L),clock(MZ,20*L);self.assertTrue(math.isclose(a["K_m_minus4"]/b["K_m_minus4"],64,rel_tol=1e-14))
    def test_static_accel(self):
        a=clock(MZ,10*L);self.assertTrue(math.isclose(a["static_proper_accel_m_s2"],G*MZ/(a["r_m"]**2*a["lapse"]),rel_tol=1e-14))
    def test_lifetime(self):
        a=clock(MZ,10*L);self.assertTrue(math.isclose(a["muon_lifetime_coordinate_s"]*a["lapse"],TAU,rel_tol=1e-14))
    def test_zero_flux(self):
        a=vaidya(MZ,10*L,TAU,0);self.assertEqual(a["Hplus_minus_H0_proper_time_s"],0)
    def test_zero_time(self):self.assertEqual(vaidya(MZ,10*L,0)["relative_proper_time_shift"],0)
    def test_mass_loss_sign(self):
        a=vaidya(MZ,10*L,TAU);self.assertGreater(a["Hplus_minus_H0_proper_time_s"],0);self.assertLess(a["Hplus_minus_H0_survival"],0)
    def test_quadrature(self):
        a,b=vaidya(MZ,10*L,TAU,order=16),vaidya(MZ,10*L,TAU,order=64)
        self.assertTrue(math.isclose(a["Hplus_minus_H0_proper_time_s"],b["Hplus_minus_H0_proper_time_s"],rel_tol=1e-12))
    def test_linear_limit(self):
        a=vaidya(MZ,10*L,TAU);self.assertTrue(math.isclose(a["Hplus_minus_H0_proper_time_s"],a["linear_mass_loss_delta_s"],rel_tol=1e-6))
    def test_rate_scaling(self):
        a,b=vaidya(MZ,10*L,TAU),vaidya(MZ,10*L,TAU,2)
        self.assertTrue(math.isclose(b["Hplus_minus_H0_proper_time_s"]/a["Hplus_minus_H0_proper_time_s"],2,rel_tol=1e-6))
    def test_evap_domain(self):
        for m,r,t in ((ME,L,TAU),(MZ,2*L,TAU),(MZ,10*L,evap_time(MZ)),(MZ,10*L,-1)):
            with self.assertRaises(ValueError):vaidya(m,r,t)
    def test_local_clock(self):
        self.assertFalse(clock(MZ,10*L)["local_clock_scale_gate"]);self.assertTrue(clock(MZ,1.)["local_clock_scale_gate"])
    def test_width_degeneracy(self):
        # Survival depends on accumulated proper time and proper decay rate product.
        a=clock(MZ,10*L);self.assertAlmostEqual(math.exp(-a["muon_lifetime_coordinate_s"]*a["lapse"]/TAU),math.exp(-1))
def main():
    start=time.perf_counter();assert sha(ROOT/PARENT)==PH
    parent=json.loads((ROOT/PARENT).read_text());assert parent["status"]=="TECHNICAL_PASS"
    inputs={**parent["inputs"],PARENT:PH,"P21_3_dispersion.py":parent["script_sha256"]}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    t=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));assert t.wasSuccessful()
    scales={"EFT_mass_kg":ME,"EFT_length_m":L,"formal_EFT_rs_m":rs(ME),"formal_EFT_rs_over_Planck":rs(ME)/LP,
        "EFT_mass_over_Planck":ME/MP,"horizon_matched_mass_kg":MZ,"horizon_mass_over_EFT_mass":MZ/ME,
        "planck_length_m":LP,"planck_mass_kg":MP,"muon_reduced_Compton_m":LMU,"horizon_matched_mass_over_Planck":MZ/MP}
    rows={"EFT_mass_at_EFT_length":clock(ME,L),"Earth_exterior_surface":clock(5.9722e24,6371000.),
          "horizon_mass_exterior":[clock(MZ,n*L) for n in (2,3,10,100,1000,1e6,1e9)]+[clock(MZ,1.)]}
    flux=[]
    for r in (10*L,100*L,1000*L,1e9*L,1.):
        st=clock(MZ,r);tt=st["muon_lifetime_coordinate_s"]
        flux.append({"r_m":r,"r_over_rs":r/L,"local_clock_scale_gate":st["local_clock_scale_gate"],"H0":vaidya(MZ,r,tt,0),"Hplus_reference":vaidya(MZ,r,tt),"Hplus_rate_x100_sensitivity":vaidya(MZ,r,tt,100)})
    r={"status":"TECHNICAL_PASS","scientific_status":"PARTIAL","inputs":inputs,"script_sha256":sha(__file__),
       "scales":scales,"static":rows,"outgoing_Vaidya_clock_comparison":flux,"evaporation_reference":{"mass_loss_kg_s":ALPHA/MZ**2,"lifetime_s":evap_time(MZ),"power_W":ALPHA*C*C/MZ**2},
       "H0_Hplus":{"status":"CONDITIONAL_DIFFERENCE_IN_TOY_EXTERIOR_ONLY","same_initial_mass":True,"EFT_mass_Hplus":"NOT_EVALUATED_SUB_PLANCK","direct_decay_rate":"NOT_DERIVED"},
       "sources":{"Vaidya":"https://doi.org/10.1007/s10714-024-03345-2","evaporation_reference":"https://doi.org/10.1140/epjc/s10052-023-11379-0"},
       "limitations":["classical formal Schwarzschild radius of sub-Planck 200 TeV mass is not a physical BH prediction; H+ disabled in that regime",
       "horizon-length matched mass is a different object, not P13 mediator; no formation, stability or Earth interior model claimed",
       "static test clocks require support; no free-fall or bound muon trajectory, no local quantum decay calculation; local clock scale gate >100 reduced muon Compton lengths is an illustrative necessary diagnostic, not sufficient",
       "outgoing Vaidya exterior null-fluid model at r>=10rs; prescribed evaporation law, no near-horizon quantum stress tensor, greybody factors, species, accretion, radiation interaction or endpoint; rate x100 is arbitrary sensitivity only",
       "retarded coordinate interval fixed by H0 mean lifetime, same initial mass and radius; proper time difference not direct Hawking modification of weak decay; no experimental detection",
       "Earth spherical static exterior reference only; surface radius and mass representative, no rotation or internal profile",
       "no microscopic SL matching; existing flavor identifiability result unchanged"],
       "tests":{"run":t.testsRun,"failures":len(t.failures),"errors":len(t.errors),"skipped":len(t.skipped)},"runtime_s":time.perf_counter()-start}
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    out=ROOT/("P21_4_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding="utf-8");tmp.replace(out)
    print("SCALES",json.dumps(scales),flush=True)
    print("STATIC",[(v["r_over_rs"],v["lapse"],v["muon_lifetime_coordinate_s"],v["local_clock_scale_gate"]) for v in rows["horizon_mass_exterior"]],flush=True)
    print("EARTH",rows["Earth_exterior_surface"],"EFT",rows["EFT_mass_at_EFT_length"],flush=True)
    print("FLUX",[(v["r_over_rs"],v["local_clock_scale_gate"],v["Hplus_reference"]["relative_proper_time_shift"],v["Hplus_reference"]["Hplus_minus_H0_proper_time_s"],v["Hplus_rate_x100_sensitivity"]["relative_proper_time_shift"]) for v in flux],flush=True)
    print("EVAP",r["evaporation_reference"],flush=True)
    print("P21.4 PASS",out,sha(out),len(inputs),"inputs",t.testsRun,"tests",r["runtime_s"],flush=True)
if __name__=="__main__":main()
