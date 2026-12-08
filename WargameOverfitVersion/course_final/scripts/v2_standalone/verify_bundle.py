"""Independently verify saved synthetic results and prepare report-ready aggregate checks.
No upstream data is loaded; do not interpret this as a verification of either repository.
"""
import csv, json, hashlib, math
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.special import expit, logit
from scipy.stats import t as student_t

HERE=Path(__file__).resolve().parent

def load(name):
    with (HERE/name).open() as f: return list(csv.DictReader(f))
def groups(rows, keys):
    out=defaultdict(list)
    for r in rows: out[tuple(r[k] for k in keys)].append(r)
    return out

def close(a,b): assert np.isclose(float(a),float(b),atol=1e-9,rtol=1e-9),(a,b)
def vec(rows,key): return np.array([float(r[key]) for r in rows])
def ci(x):
    n=len(x); m=x.mean(); se=x.std(ddof=1)/np.sqrt(n); h=student_t.ppf(.975,n-1)*se
    return dict(n=n,mean=float(m),se=float(se),lo=float(m-h),hi=float(m+h))

nom=load('nominal_episodes.csv'); assert len(nom)==240
ng=groups(nom,['policy']); ns={r['policy']:r for r in load('nominal_summary.csv')}
for (name,),rs in ng.items():
    assert len(rs)==60 and len({r['day'] for r in rs})==60
    x=vec(rs,'fleet_planned_payoff'); v=vec(rs,'overflow')
    for key,val in [('mean_payoff',x.mean()),('sd_payoff',x.std(ddof=1)),('mean_overflow',v.mean()),('sd_overflow',v.std(ddof=1))]: close(ns[name][key],val)
    assert np.all(v>=-1e-9)
assert max(vec(ng[('Equilibrium',)],'max_unilateral_gain'))<1e-6
assert max(vec(ng[('Central',)],'overflow'))<1e-6
for rs in groups(nom,['day']).values(): assert len(rs)==4 and len({r['policy'] for r in rs})==4
nom_pairs={}
for name in ('Rule','Threshold'):
    x={r['day']:float(r['fleet_planned_payoff']) for r in ng[('Equilibrium',)]}; y={r['day']:float(r['fleet_planned_payoff']) for r in ng[(name,)]}
    assert x.keys()==y.keys(); nom_pairs[name]=ci(np.array([x[k]-y[k] for k in x]))

stress=load('stress_episodes.csv'); assert len(stress)==24000
sg=groups(stress,['scenario','design']); assert len(sg)==24
ss={(r['scenario'],r['design']):r for r in load('stress_summary.csv')}
for key,rs in sg.items():
    assert len(rs)==1000 and len({r['rep'] for r in rs})==1000
    n=vec(rs,'anomalies'); v=vec(rs,'verified'); a=vec(rs,'audits'); f=vec(rs,'false_audits'); l=vec(rs,'unverified_loss'); c=vec(rs,'cost'); budget=float(ss[key]['budget'])
    assert np.all((0<=v)&(v<=n)&(v<=a)&(a<=budget)) and np.all(v+f==a)
    assert np.allclose(l,(n-v)*(10 if key[0]=='Rare high-impact' else 1)) and np.allclose(c,l+.25*a)
    for k,val in [('mean_anomalies',n.mean()),('mean_audits',a.mean()),('mean_false_audits',f.mean()),('mean_loss',l.mean()),('sd_loss',l.std(ddof=1)),('p95_loss',np.quantile(l,.95)),('worst_loss',l.max()),('mean_cost',c.mean()),('se_cost',c.std(ddof=1)/np.sqrt(len(c)))]: close(ss[key][k],val)
    if n.sum(): close(ss[key]['verified_fraction'],v.sum()/n.sum())
for key,rs in groups(stress,['scenario','rep']).items():
    assert len(rs)==3 and len({r['anomalies'] for r in rs})==1
pairs={}
for r in load('paired_cost.csv'):
    name=r['scenario']; x={e['rep']:float(e['cost']) for e in sg[(name,'Single')]}; y={e['rep']:float(e['cost']) for e in sg[(name,'Dual')]}; assert x.keys()==y.keys()
    q=ci(np.array([x[k]-y[k] for k in x])); close(q['mean'],r['mean_single_minus_dual']); close(q['se'],r['se']); pairs[name]=q

# A data-independent property of the published prior-mixing update. When likelihoods
# coincide, it has a unique fixed point .5; this is not empirical learning convergence.
for initial in [0,.1,.5,.9,1]:
    b=initial
    for k in range(1,101):
        p=.02+.96*b; b=float(expit(logit(p)))
        close(b,.5+(initial-.5)*.96**k)

# Reconcile original aggregate inspection check against its extended textbook check.
old=load('inspection_summary.csv'); new=load('inspection_generalization.csv'); mapping={'No verification':'No verification','Uniform verification':'Uniform','Alarm-based verification':'Alarm-based','Mixed verification':'Mixed'}
for r in old:
    a=next(z for z in new if z['policy']==mapping[r['policy']] and z['behavior']=='Forward-looking')
    for k,j in [('expected_owner_utility','owner_utility'),('expected_audits','audits'),('expected_deviations','deviations')]: close(r[k],a[j])
assert len(new)==12
selected={r['policy'] for r in new if r['selected_on_reference']=='True'}; assert len(selected)==1
for r in new:
    close(float(r['verified'])+float(r['unverified']),r['deviations']); assert 0<=float(r['audits'])<=4+1e-9
    close(float(r['unverified'])+.25*float(r['audits']),r['cost'])

out=dict(scope='standalone synthetic results only',nominal_paired_t_intervals=nom_pairs,stress_paired_t_intervals=pairs,learning_no_information={'fixed_point':.5,'contraction':.96,'max_distance_from_half_after_24':.5*.96**24,'max_distance_after_100':.5*.96**100},inspection_reference_choice=next(iter(selected)),checks='all passed')
(HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
