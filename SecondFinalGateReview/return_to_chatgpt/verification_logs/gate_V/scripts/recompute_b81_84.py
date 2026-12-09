"""Independent recomputation of the canonical report's B81-84 paragraph numbers.
(1) from committed JSON (unrounded), (2) from committed DAT block 0 and block 1 (day sums),
(3) from a fresh per-replication rerun of the two/three arms using the pinned kernel (scratch copy),
computing mean, paired difference, SE(ddof=1) and 1.96 normal interval here, plus a percentile bootstrap for comparison."""
import sys, json
from pathlib import Path
import numpy as np
B = Path(sys.argv[1]); out = {}
J82 = json.loads((B/'results/82-historical-fleet-learning.json').read_text())
J83 = json.loads((B/'results/83-historical-fleet-ranking.json').read_text())
def arm(J, **k):
    r = [s for s in J['summary'] if all(s[a] == v for a, v in k.items())]; assert len(r) == 1, (k, r); return r[0]
d0 = arm(J83, policy='belief', design='D0', budget=120); d2 = arm(J83, policy='belief', design='D2', budget=120)
om = arm(J83, policy='belief', design='omnibus-risk', budget=120)
d0_82 = arm(J82, policy='belief', design='D0', budget=120); d2_82 = arm(J82, policy='belief', design='D2', budget=120)
c82 = [c for c in J82['contrasts'] if c['id'] == d0_82['id'] and c['reference'] == d2_82['id']][0]
c83 = [c for c in J83['contrasts'] if c['id'] == d2['id'] and c['reference'] == d0['id']][0]
print('JSON runs/seed', J83['runs'], J83['seed'], '| hours', J83['operating']['hours'])
print('JSON83 belief D0 120 exposure', repr(d0['exposure']), 'audits', d0['audits'])
print('JSON83 belief D2 120 exposure', repr(d2['exposure']), 'audits', d2['audits'])
print('JSON83 belief omnibus 120 exposure', repr(om['exposure']), 'audits', om['audits'])
print('JSON82 same arms', repr(d0_82['exposure']), repr(d2_82['exposure']))
print('JSON82 contrast D0-D2', c82['exposure_difference'])
print('JSON83 contrast D2-D0', c83['exposure_difference'])
print('difference of JSON means', repr(d0['exposure'] - d2['exposure']))
# DAT
txt = (B/'results/83-historical-fleet-ranking.dat').read_text().split('\n\n\n')
b0 = np.loadtxt(txt[0].splitlines()[1:]); b1 = np.loadtxt(txt[1].splitlines()[1:])
for name, i in (('D0', d0['id']), ('omnibus', om['id']), ('D2', d2['id'])):
    days = b1[b1[:, 0] == i]
    print(f'DAT83 id {i} {name}: block0 exposure {b0[b0[:,0]==i,1][0]!r} audits {b0[b0[:,0]==i,4][0]!r}; block1 n_days={len(days)} sum day exposure {days[:,2].sum()!r} sum day audits {days[:,4].sum()!r}')
# Fresh per-replication rerun via pinned kernel
sys.path.insert(0, str(B/'simulation/historical'))
import historical_fleet as hf
q, p = hf.load()
print('windows H', q.shape[0], 'owners', q.shape[1], 'intervals/window', q.shape[2], 'hours', q.shape[0]*q.shape[2], 'owner-windows', q.shape[0]*q.shape[1])
tape = hf.tape(100, 20261210)
res = {}
for name, a in (('D0', ('belief','D0',120,1200)), ('D2', ('belief','D2',120,1200)), ('omnibus', ('belief','omnibus-risk',120,1200))):
    m, _ = hf.simulate(q, p, a, tape); res[name] = m
    print(f'rerun {name}: mean exposure {m[:,1].mean()!r}; audits per replication min/max {m[:,3].min()}/{m[:,3].max()}; reps {len(m)}')
x = res['D0'][:,1] - res['D2'][:,1]
mu = x.mean(); se = x.std(ddof=1)/np.sqrt(len(x))
print('paired D0-D2 per-replication: mean', repr(mu), 'SE', repr(se), 'normal 95%', repr(mu-1.96*se), repr(mu+1.96*se))
from scipy.stats import t
tc = t.ppf(.975, len(x)-1); print('t-interval (df=99) for comparison', repr(mu-tc*se), repr(mu+tc*se))
bs = np.random.default_rng(6974).choice(x, (10000, len(x))).mean(axis=1)
print('percentile bootstrap (10,000, seed 6974) for comparison', repr(np.quantile(bs,.025)), repr(np.quantile(bs,.975)))
print('share of replications with D0>D2', (x > 0).mean())
