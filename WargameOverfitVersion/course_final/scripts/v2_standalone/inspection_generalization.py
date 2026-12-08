"""Generic dimensionless textbook inspection game, no physical-system data or attack traces.
Compare fixed defensive commitments against two abstract decision rules.
Output only aggregate expected counts and costs. Not a historical or operational model.
"""
import csv
from pathlib import Path
import numpy as np
from statistics import NormalDist

T=12; B=4; G=1.; F=4.; COST=.25
# Same four abstract commitments as the pre-existing textbook check.
POLICIES=[('No verification',0.,0.),('Uniform',.25,.25),('Alarm-based',1.,0.),('Mixed',1.,.2)]
ALPHA=.05; BETA=NormalDist().cdf(1-NormalDist().inv_cdf(.95))

def evaluate(pa,pn,kind):
    # U, total audits, deviations, unverified deviations, verified deviations.
    values=np.zeros((T+1,B+1,5))
    for n in range(1,T+1):
        for b in range(B+1):
            candidates=[]
            for a,flag in ((0,ALPHA),(1,BETA)):
                p=(pn+(pa-pn)*flag) if b else 0.
                cont=(1-p)*values[n-1,b]+p*values[n-1,max(0,b-1)]
                immediate=np.array([a*(G-F*p),p,a,a*(1-p),a*p])
                value=cont+immediate
                criterion=value[0] if kind=='Forward-looking' else immediate[0] if kind=='Myopic' else -a
                candidates.append((criterion,-a,value))
            values[n,b]=max(candidates,key=lambda x:(x[0],x[1]))[2]
    u,a,d,m,v=values[-1,-1]; assert a<=B+1e-10 and abs(d-m-v)<1e-10 and abs(u-(G*d-F*v))<1e-10
    return dict(owner_utility=u,audits=a,deviations=d,unverified=m,verified=v,cost=m+COST*a)

if __name__=='__main__':
    rows=[dict(policy=name,behavior=kind,**evaluate(pa,pn,kind)) for name,pa,pn in POLICIES for kind in ['Honest','Forward-looking','Myopic']]
    # Select on forward-looking class only. Held-out rule not used for selection.
    selected=min([r for r in rows if r['behavior']=='Forward-looking'],key=lambda r:r['cost'])['policy']
    for r in rows: r['selected_on_reference']=r['policy']==selected
    with Path('inspection_generalization.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)
