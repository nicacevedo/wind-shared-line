"""Standalone, synthetic monitoring reliability study (not a power-system attack model).
Run: python defensive_stress.py --runs 1000 --seed 6974 --out .
No network/data access. Labels and scores are simulated independently of audit policy.
The study measures verification coverage, not physical recovery or actual damages.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np
from statistics import NormalDist

SCENARIOS = [
    ('Nominal', 0., 1., 1., 4, 'normal'),
    ('Routine anomaly', .15, 1., 1., 4, 'normal'),
    ('Stochastic disturbance', .25, 1., 1., 4, 'normal'),
    ('Rare high-impact', .02, 10., 1., 4, 'normal'),
    ('Noisier reference', .15, 1., 1.5, 4, 'normal'),
    ('Heavy-tailed noise', .15, 1., 1., 4, 'heavy'),
    ('Reduced budget', .15, 1., 1., 2, 'normal'),
    ('Held-out severity', .15, 1., 1., 4, 'shift'),
]
DESIGNS = ('Random','Single','Dual')
T=24
THRESH=NormalDist().inv_cdf(.95)

def write_csv(path, rows):
    with path.open('w', newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--runs',type=int,default=1000); p.add_argument('--seed',type=int,default=6974); p.add_argument('--out',type=Path,default=Path('.')); a=p.parse_args()
    if a.runs<2: p.error('runs must be at least 2')
    a.out.mkdir(parents=True,exist_ok=True); summaries=[]; traces=[]; episodes=[]
    for k,(name,rate,weight,sigma,budget,noise) in enumerate(SCENARIOS):
        rng=np.random.default_rng(np.random.SeedSequence([a.seed,k])); shape=(a.runs,T)
        z=rng.random(shape)<rate
        severity=rng.uniform(.5,2.5,size=shape) if noise=='shift' else np.full(shape,2.)
        errors=(rng.standard_t(3,size=(2,*shape))/np.sqrt(3) if noise=='heavy' else rng.normal(size=(2,*shape)))*sigma
        y1,y2=errors+severity*z
        random_priority=rng.random(shape); randomized=np.argsort(random_priority,axis=1)[:,:budget]
        random_audit=np.zeros(shape,dtype=bool); np.put_along_axis(random_audit,randomized,True,axis=1)
        for design in DESIGNS:
            if design=='Random':
                alarm=None; audited=random_audit.copy()
            else:
                # A second independent diagnostic is fused using its nominal standard error.
                score=y1 if design=='Single' else (y1+y2)/np.sqrt(2)
                alarm=score>THRESH
                audited=alarm & (np.cumsum(alarm,axis=1)<=budget)
            assert np.all(audited.sum(axis=1)<=budget)
            n=z.sum(axis=1); miss=(z & ~audited).sum(axis=1); verified=(z & audited).sum(axis=1)
            assert np.all(miss+verified==n)
            audits=audited.sum(axis=1); false=(audited & ~z).sum(axis=1)
            loss=weight*miss; total=loss+.25*audits
            for j in range(a.runs):
                episodes.append(dict(scenario=name,design=design,rep=j,anomalies=int(n[j]),verified=int(verified[j]),audits=int(audits[j]),false_audits=int(false[j]),unverified_loss=float(loss[j]),cost=float(total[j])))
            for t in range(T):
                traces.append(dict(scenario=name,design=design,rep=0,period=t+1,anomaly=int(z[0,t]),audit=int(audited[0,t]),budget_remaining=budget-int(audited[0,:t+1].sum())))
            summaries.append(dict(scenario=name,design=design,runs=a.runs,budget=budget,mean_anomalies=float(n.mean()),verified_fraction=float(verified.sum()/n.sum()) if n.sum() else '',mean_audits=float(audits.mean()),mean_false_audits=float(false.mean()),false_alarm_rate=float(alarm[~z].mean()) if alarm is not None else '',mean_loss=float(loss.mean()),sd_loss=float(loss.std(ddof=1)),p95_loss=float(np.quantile(loss,.95)),worst_loss=float(loss.max()),mean_cost=float(total.mean()),se_cost=float(total.std(ddof=1)/np.sqrt(a.runs))))
    write_csv(a.out/'stress_summary.csv',summaries); write_csv(a.out/'stress_episodes.csv',episodes); write_csv(a.out/'stress_trace.csv',traces)
    # Paired cost differences: all designs see identical labels/noise within an episode.
    pairs=[]
    for name,*_ in SCENARIOS:
        x=np.array([e['cost'] for e in episodes if e['scenario']==name and e['design']=='Single']); y=np.array([e['cost'] for e in episodes if e['scenario']==name and e['design']=='Dual']); d=x-y
        pairs.append(dict(scenario=name,mean_single_minus_dual=float(d.mean()),se=float(d.std(ddof=1)/np.sqrt(a.runs))))
    write_csv(a.out/'paired_cost.csv',pairs)
    (a.out/'stress_metadata.json').write_text(json.dumps(dict(seed=a.seed,runs=a.runs,periods=T,threshold=THRESH,numpy=np.__version__,audit_cost=.25,scenarios=SCENARIOS,assumptions='Fixed synthetic anomaly processes; perfect audit classification; loss proxy counts unverified anomalies weighted by stipulated severity, not physical or monetary harm.'),indent=2))
    print(f'{len(summaries)} configurations, {len(episodes)} policy-episode records, {len(traces)} trace rows; budget and accounting assertions passed.')
if __name__=='__main__': main()
