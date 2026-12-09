"""Light check of appendix.tex numbers against committed outputs (B@44ef53e for B81-84; B@59fbe09 for B74)."""
import json, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import numpy as np
B44, B59 = Path(sys.argv[1]), Path(sys.argv[2])
def r(x, nd=0): return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
def show(label, reported, value, nd=0):
    v = r(value, nd); ok = Decimal(str(reported).replace(',', '')) == v
    print(f'{"PASS" if ok else "FAIL"}  {label}: reported {reported} | recomputed {value!r} -> {v}')
J81 = json.loads((B44/'results/81-historical-fleet-regimes.json').read_text())
J82 = json.loads((B44/'results/82-historical-fleet-learning.json').read_text())
J83 = json.loads((B44/'results/83-historical-fleet-ranking.json').read_text())
J84 = json.loads((B44/'results/84-historical-fleet-certification.json').read_text())
def arm(J, **k):
    x = [s for s in J['summary'] if all(s[a] == v for a, v in k.items())]; assert len(x) == 1; return x[0]
op = J81['operating']; show('hours', 480, op['hours']); show('congested hours', 215, op['congested_hours']); show('negative-price hours', 42, op['negative_hours'])
print('runs 82-84', J82['runs'], J83['runs'], J84['runs'])
for pol, lab, rep in (('belief', 'Belief', ('9,072', '7,189', '16.01', '14.02')), ('q', 'Action-value', ('6,286', '5,744', '41.67', '38.89'))):
    a0 = arm(J82, policy=pol, design='D0', budget=120); a2 = arm(J82, policy=pol, design='D2', budget=120)
    show(f'{lab} D0 exposure', rep[0], a0['exposure']); show(f'{lab} D2 exposure', rep[1], a2['exposure'])
    show(f'{lab} D0 violation %', rep[2], 100*a0['violation'], 2); show(f'{lab} D2 violation %', rep[3], 100*a2['violation'], 2)
    c = [c for c in J82['contrasts'] if c['id'] == a0['id'] and c['reference'] == a2['id']][0]['exposure_difference']
    print(f'      {lab} paired D0-D2 {c}')
show('belief saving', '1,883', 1882.79132035263); 
c = [c for c in J82['contrasts'] if c['id'] == 11][0]['exposure_difference']
show('q saving', '542', c[0]); show('q lo', '112', c[1]); show('q hi', '972', c[2])
tab = {'uniform': ('20,323', '9,976', '2,453'), 'D0': ('19,628', '9,072', '2,034'), 'omnibus-risk': ('17,615', '7,071', '1,405'), 'D1': ('17,533', '7,230', '1,398'), 'D2': ('17,535', '7,189', '1,504')}
for d, vals in tab.items():
    for b, v in zip((60, 120, 240), vals): show(f'B83 {d} {b}', v, arm(J83, policy='belief', design=d, budget=b)['exposure'])
show('B83 D0 120 p95', '12,318', arm(J83, design='D0', budget=120)['p95']); show('B83 D2 120 p95', '10,428', arm(J83, design='D2', budget=120)['p95'])
show('B83 D0 120 unused', '175.49', arm(J83, design='D0', budget=120)['unused'], 2); show('B83 D2 120 unused', '163.69', arm(J83, design='D2', budget=120)['unused'], 2)
for b in (60, 120, 240):
    m = min(('uniform', 'D0', 'omnibus-risk', 'D1', 'D2'), key=lambda d: arm(J83, design=d, budget=b)['exposure']); print(f'      lowest mean at {b}: {m}')
d3 = arm(J84, design='D3', budget=240, fine=1200); d2 = arm(J84, design='D2', budget=240, fine=1200)
show('B84 D3 cert % (240,1200)', '64.58', 100*d3['certified']/240, 2); show('B84 D3 exposure', '2,129', d3['exposure']); show('B84 D2 exposure', '1,504', d2['exposure'])
c = [c for c in J84['contrasts'] if c['id'] == d3['id']][0]['exposure_difference']; show('B84 paired', '625', c[0]); show('B84 lo', '442', c[1]); show('B84 hi', '807', c[2])
show('B84 D3 cert % (240,2400)', '93.33', 100*arm(J84, design='D3', budget=240, fine=2400)['certified']/240, 2)
# Appendix C table from B74
J74 = json.loads((B59/'results/multi-generator/74-fleet-resilience-summary.json').read_text())
rows = {'stationary': ('3.19', '2.65', '5.09', '6.52'), 'shift': ('2.32', '2.40', '2.74', '3.96'), 'noise': ('3.23', '3.34', '3.49', '5.05'), 'rare': ('2.80', '2.63', '4.74', '6.11'), 'holdout': ('3.79', '3.16', '3.66', '4.93')}
for sc, rep in rows.items():
    a0 = [s for s in J74['summary'] if s['scenario'] == sc and s['defense'] == 'D0'][0]; a2 = [s for s in J74['summary'] if s['scenario'] == sc and s['defense'] == 'D2'][0]
    sd = lambda s: (s['interval'][2] - s['interval'][0]) * np.sqrt(100) / 1.96 / 1000
    show(f'B74 {sc} SD D0 (k$)', rep[0], sd(a0), 2); show(f'B74 {sc} SD D2 (k$)', rep[1], sd(a2), 2)
    c = [c for c in J74['contrasts'] if c['id'] == a2['id']][0]['unrecovered']  # D2 minus D0
    show(f'B74 {sc} D2 saving lo (k$)', rep[2], -c[2]/1000, 2); show(f'B74 {sc} D2 saving hi (k$)', rep[3], -c[1]/1000, 2)
