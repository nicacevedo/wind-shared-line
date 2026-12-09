"""Rebuild B's five-farm-input.csv from A's strategic_violations/hourly.csv (compliant rows) and compare."""
import sys, hashlib
import numpy as np, pandas as pd
A_hourly, B_input = sys.argv[1], sys.argv[2]
d = pd.read_csv(A_hourly)
c = d[(d.case == 'compliant') & d.converged]
print('compliant converged rows', len(c), 'unique days', c.day.nunique(), 'farms', c.farm.nunique())
print('day range', c.day.min(), c.day.max())
print('rows per day-hour', c.groupby(['day','hour']).size().value_counts().to_dict())
# price must be common across farms
pv = c.groupby(['day','hour']).price.nunique()
print('max distinct prices per day-hour', pv.max())
w = c.pivot_table(index=['day','hour'], columns='farm', values='wind', aggfunc='first').sort_index()
p = c.groupby(['day','hour']).price.first().sort_index()
b = pd.read_csv(B_input)
print('B rows', len(b), 'B dates', b.date.min(), b.date.max(), 'unique dates', b.date.nunique())
bd = pd.to_datetime(b.date).dt.strftime('%Y-%m-%d').to_numpy(); ad = pd.to_datetime(w.index.get_level_values(0)).strftime('%Y-%m-%d').to_numpy()
print('date/hour sequence identical:', bool((bd == ad).all() and (b.hour.to_numpy() == w.index.get_level_values(1).to_numpy()).all()))
dp = np.abs(b.price_usd_per_mwh.to_numpy() - p.to_numpy()).max()
dw = np.abs(b[[f'wind{i}_mw' for i in range(1,6)]].to_numpy() - w[[f'ANCHOR_WIND{i}' for i in range(1,6)]].to_numpy()).max()
print('max |price diff|', dp, ' max |wind diff|', dw)
# regenerate the CSV text with the documented precision and compare bytes
lines = ['date,hour,price_usd_per_mwh,wind1_mw,wind2_mw,wind3_mw,wind4_mw,wind5_mw']
for (day, hr), row in w.iterrows():
    lines.append(','.join([pd.Timestamp(day).strftime('%Y-%m-%d'), str(int(hr)), f'{p.loc[(day,hr)]:.4f}'] + [f'{row[f"ANCHOR_WIND{i}"]:.3f}' for i in range(1,6)]))
txt = ('\n'.join(lines) + '\n').encode()
print('regenerated sha256', hashlib.sha256(txt).hexdigest())
print('committed  sha256', hashlib.sha256(open(B_input,'rb').read()).hexdigest())
print('byte-identical regeneration:', txt == open(B_input,'rb').read())
# compliance-study days (paired_summary/hourly) for comparison: same 20 April days
print('A compliance-study days (all cases):', sorted(pd.to_datetime(d.day).dt.strftime('%m-%d').unique()))
