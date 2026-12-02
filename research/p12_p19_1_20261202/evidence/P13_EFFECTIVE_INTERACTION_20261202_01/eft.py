"""P13 hypothetical SM-singlet heavy-vector EFT, not an SL derivation.
Units: masses/energies TeV, Lagrangian coefficients TeV^-2, hbar=c=1.
Tree-level, no RGE, no PDFs, no detector, no official statistical limit.
"""
import math
from dataclasses import dataclass
import numpy as np

LABELS=("uR","dR","Q23","Q32","Q13","Q31","L2","muR")
CONJ=(0,1,3,2,5,4,6,7)
def real(x,name):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError(name)
    return float(x)
def positive(x,name):
    x=real(x,name)
    if x<=0:raise ValueError(name)
    return x
def cx(x,name):
    if isinstance(x,bool) or not isinstance(x,(int,float,complex)):
        raise ValueError(name)
    z=complex(x)
    if not math.isfinite(z.real) or not math.isfinite(z.imag):
        raise ValueError(name)
    return z
def pack(z):
    z=complex(z)
    return [z.real,z.imag]

@dataclass(frozen=True)
class VectorEFT:
    mass_tev:float
    gu:float
    gd:float
    gs:complex
    gb_d:complex
    gl:float
    gr:float
    def __post_init__(self):
        positive(self.mass_tev,"mediator mass")
        for name in ("gu","gd","gl","gr"):
            real(getattr(self,name),name)
        for name in ("gs","gb_d"):cx(getattr(self,name),name)
        # Chosen conservative perturbative fixture domain, not a proof of UV unitarity.
        if max(map(abs,self.couplings()))>1:raise ValueError("outside declared coupling guard")
    def couplings(self):
        return (self.gu,self.gd,complex(self.gs),complex(self.gs).conjugate(),
                complex(self.gb_d),complex(self.gb_d).conjugate(),self.gl,self.gr)
    def ordered_matrix(self):
        # L6=sum_ab K_ab j_a.j_b; symmetric NOT Hermitian, no complex conjugate in outer.
        u=np.asarray(self.couplings(),dtype=complex)/self.mass_tev
        return -np.outer(u,u)/2
    def coeff(self,a,b):
        i=LABELS.index(a);j=LABELS.index(b)
        return self.ordered_matrix()[i,j]*(1 if i==j else 2)
    def wet(self,flavor,v_tev,alpha,lam):
        """At EW matching scale, neglecting running from mediator scale.
        H_eff=-(4GF/sqrt2) lambda alpha/(4pi) [C9 O9+C10 O10].
        lambda supplied in exactly the chosen Hamiltonian convention.
        """
        q={"s":"Q23","d":"Q13"}.get(flavor)
        if q is None:raise ValueError("flavor")
        v=positive(v_tev,"v");a=positive(alpha,"alpha")
        if a>=1:raise ValueError("alpha")
        l=cx(lam,"lambda")
        if l==0 or abs(l)>1:raise ValueError("lambda")
        kl=self.coeff(q,"L2");kr=self.coeff(q,"muR")
        norm=math.pi*v*v/(a*l)
        return {"kL_TeV^-2":kl,"kR_TeV^-2":kr,"kNu_TeV^-2":kl,
                "delta_C9_EW_tree":norm*(kl+kr),"delta_C10_EW_tree":norm*(kr-kl),
                "kDeltaF2_TeV^-2":self.coeff(q,q),"C9_C10_at_mb":None}
    def dijet(self,sqrt_s_tev):
        """Distinct massless flavors u d -> u d, uR dR only.
        Unpolarized color-averaged pure contact amplitude squared; no SM/EW,
        other crossings, PDFs or detector. Positive contribution NOT complete EFT O(M^-4).
        """
        E=positive(sqrt_s_tev,"partonic energy")
        r=(E/self.mass_tev)**2
        if r>.1:raise ValueError("outside chosen s_hat/M_X^2 <= 0.1 guard")
        k=self.coeff("uR","dR").real
        sigma=k*k*E*E/(16*math.pi) # TeV^-2, integral cos(theta) -1..1
        conv=389379.338 # fb per TeV^-2, rounded hbar*c conversion
        return {"s_over_M2":r,"contact_squared_fb":sigma*conv,
                "exact_t_channel_vector_squared_fb":sigma*conv/(1+r),
                "exact_over_contact_integrated":1/(1+r),
                "SM_QCD_tree_interference_color_factor":0,
                "physical_SL_sigma_fb":None}
def paired(m,alpha,variant,f=1):
    """Prior BB Hawking reference ONLY for admissible isolated neutral nonrotating 4D BH.
    No mediator emission included; new heavy sector may alter emissivity.
    """
    m=positive(m,"BH mass");alpha=positive(alpha,"alpha");f=positive(f,"f")
    if variant not in ("H0","H+"):raise ValueError("variant")
    return {"variant":variant,"Hawking_mass_loss_kg_s":0. if variant=="H0" else -f*alpha/m**2,
            "mediator_emission_kg_s":None,"total_mass_evolution":None,"SL_match":None}

def trace_check(s,z,k):
    """Independent Dirac-trace spin sum for u_R d_R distinct flavor contact.
    Minkowski (+---), initial spin average 1/4, color singlet factor 1.
    """
    E=math.sqrt(positive(s,"s"))/2
    z=real(z,"cos theta")
    if abs(z)>1:raise ValueError("angle")
    pa=np.array([E,0,0,E]);pb=np.array([E,0,0,-E])
    pc=np.array([E,E*math.sqrt(max(0,1-z*z)),0,E*z]);pd=pa+pb-pc
    I=np.eye(2,dtype=complex);O=np.zeros((2,2),complex)
    sig=[np.array([[0,1],[1,0]],complex),np.array([[0,-1j],[1j,0]],complex),np.diag([1,-1]).astype(complex)]
    gam=[np.block([[I,O],[O,-I]])]+[np.block([[O,t],[-t,O]]) for t in sig]
    g5=1j*gam[0]@gam[1]@gam[2]@gam[3]
    PR=(np.eye(4)+g5)/2
    metric=(1,-1,-1,-1)
    def slash(p):return sum(metric[i]*p[i]*gam[i] for i in range(4))
    A,B,C,D=map(slash,(pa,pb,pc,pd))
    V=[g@PR for g in gam]
    bar=[gam[0]@v.conj().T@gam[0] for v in V]
    total=sum(metric[i]*metric[j]*np.trace(C@V[i]@A@bar[j])*np.trace(D@V[i]@B@bar[j]) for i in range(4) for j in range(4))
    result=abs(k)**2*total/4
    if abs(result.imag)>1e-10*max(1,abs(result.real)):raise ArithmeticError("imaginary spin sum")
    return float(result.real)
