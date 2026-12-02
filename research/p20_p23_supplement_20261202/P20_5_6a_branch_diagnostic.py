import json, numpy as np, flavio
from pathlib import Path
from flavio.physics.mesonmixing import observables as o
from flavio.physics.eft import WilsonCoefficients
from P20_5_6a_profile_v2 import direct, ROOT, NAMES, FIX
def inspect(ag,dec):
    a,g=ag[:,0],ag[:,1]
    h=a-.5j*g
    q=-np.sqrt((a.conjugate()-.5j*g.conjugate())/h)
    dm=-2*(q*h).real
    q=np.where(dm<0,-q,q)
    z=dec*q
    return np.angle(z,deg=True).tolist(),np.sign(z.real).tolist()
def main():
    ck=json.loads((ROOT/'P20_5_3b_20261202T100825174533Z.json').read_text())
    had=json.loads((ROOT/'P20_5_4_20261202T101206960499Z.json').read_text())
    d=json.loads((ROOT/'P20_5_6a_v2_20261202T102333274601Z.json').read_text())
    p=flavio.default_parameters.get_central_all();p.update(ck['new_CKM'])
    cp=o.conjugate_par(p)
    dec=np.array([-o.amplitude_BJpsiK(p)/o.amplitude_BJpsiK(cp),o.amplitude_Bspsiphi(p)/o.amplitude_Bspsiphi(cp)])
    sm=np.array([o.get_M12_G12(WilsonCoefficients(),p,m) for m in NAMES])
    print('SM ANGLES',inspect(sm,dec),flush=True)
    for mass,block in d['masses'].items():
        for name,r in block['scenarios'].items():
            par=dict(p)
            if name!='native':
                f=(np.array(had['scenarios'][name]['metadata']['Fhat_GeV'])/np.array(had['native_Fhat_GeV']))**2
                for i,m in enumerate(NAMES):par['bag_'+m+'_1']*=f[i]
            x=np.array(r['best']['g_bd']+r['best']['g_bs'])
            print('BEST',mass,name,inspect(direct(x,int(mass),par),dec),flush=True)
            for k,v in r['profiles'].items():
                q=[pt for pt in v['points'] if pt['chi2']-r['chi2_best_surrogate']<=3.841459]
                last=max(q,key=lambda pt:pt['radius'])
                print('EDGE',mass,name,k,last['radius'],inspect(direct(np.array(last['couplings']),int(mass),par),dec),flush=True)
if __name__=='__main__':main()
