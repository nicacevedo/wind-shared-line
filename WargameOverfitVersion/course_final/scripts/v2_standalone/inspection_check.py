"""Independent aggregate check of a generic, dimensionless inspection game.
No power-system data, physical operations, or per-period adversary policy output.
Outputs aggregate expected outcomes under fixed abstract commitments.
"""
import csv
from pathlib import Path
from statistics import NormalDist
import numpy as np

def summarize(horizon, budget, after_alarm, otherwise):
    # Binary actions in a textbook finite inspection game.
    alpha=.05; beta=NormalDist().cdf(1-NormalDist().inv_cdf(.95))
    gain=1.; sanction=4.
    value=np.zeros((horizon+1,budget+1)); checks=np.zeros_like(value); deviations=np.zeros_like(value)
    for n in range(1,horizon+1):
        for b in range(budget+1):
            options=[]
            for a,flag in ((0,alpha),(1,beta)):
                p=(otherwise+(after_alarm-otherwise)*flag) if b else 0.
                prev=max(0,b-1)
                utility=a*(gain-p*sanction)+(1-p)*value[n-1,b]+p*value[n-1,prev]
                expected_checks=p+(1-p)*checks[n-1,b]+p*checks[n-1,prev]
                expected_deviations=a+(1-p)*deviations[n-1,b]+p*deviations[n-1,prev]
                options.append((utility,-a,expected_checks,expected_deviations))
            v,_,c,d=max(options,key=lambda z:(z[0],z[1]))
            value[n,b]=v; checks[n,b]=c; deviations[n,b]=d
    assert checks[-1,-1]<=budget+1e-9
    return dict(expected_owner_utility=value[-1,-1],expected_audits=checks[-1,-1],expected_deviations=deviations[-1,-1])

if __name__=='__main__':
    rows=[]
    for name,pa,pn in [('No verification',0,0),('Uniform verification',.25,.25),('Alarm-based verification',1,0),('Mixed verification',1,.2)]:
        rows.append(dict(policy=name,horizon=12,budget=4,**summarize(12,4,pa,pn)))
    with Path('inspection_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(*rows,sep='\n')
