"""Plot source-checked aggregate defensive comparisons; not a simulation.
Source: B commit 59fbe095119364b793e1398a83d5b1603a4d66af,
results/multi-generator/74-fleet-resilience-summary.json, arms 4/6, 8/10,
12/14, 16/18, 20/22 and matched contrasts. CSV is a transcription of
retrieved JSON fields, not original episode records. Run from any directory.
"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
with (p/'fleet74_paired.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==5
for r in rows:
    assert abs(float(r['d2_mean'])-float(r['d0_mean'])-float(r['delta_d2_minus_d0']))<1e-7
    assert float(r['delta_lo'])<=float(r['delta_d2_minus_d0'])<=float(r['delta_hi'])<0
    assert float(r['d2_p95'])<float(r['d0_p95'])
    assert int(r['runs'])==100
v=-np.array([float(r['delta_d2_minus_d0']) for r in rows])/1000
lo=-np.array([float(r['delta_hi']) for r in rows])/1000
hi=-np.array([float(r['delta_lo']) for r in rows])/1000
plt.rcParams.update({'font.size':9,'axes.labelsize':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(7.0,2.0)); y=np.arange(5)
ax.errorbar(v,y,xerr=[v-lo,hi-v],fmt='o',color='#176B75',capsize=3)
ax.axvline(0,color='#999999',lw=.8);ax.set_xlim(0,7);ax.set_yticks(y,[r['scenario'] for r in rows]);ax.invert_yaxis();ax.set_xlabel('Reduction in modeled unrecovered gain (thousand $/episode)');ax.grid(axis='x',alpha=.2);fig.tight_layout(pad=.6);fig.savefig(p/'fleet_paired.pdf');plt.close(fig)
# Check the report's derived comparisons directly from retrieved aggregate fields.
r=rows[0]; m0=float(r['d0_mean']);m2=float(r['d2_mean']);sd0=(float(r['d0_hi'])-m0)*10/1.96;sd2=(float(r['d2_hi'])-m2)*10/1.96
assert round(100*(1-m2/m0),1)==18.1
assert round(100*(1-float(r['d2_p95'])/float(r['d0_p95'])),1)==17.6
assert round(sd0)==3192 and round(sd2)==2648
# B78 current pinned JSON: 50 paired replications, arms 32/33/44/45.
gap=29965.483979915945-26645.194558936433
nominal_saving=50-35.16;contested_saving=50-44.12
threshold=.1*gap/(.9*nominal_saving+.1*contested_saving)
assert round(gap,2)==3320.29 and round(threshold,2)==23.81
print(f'All aggregate arithmetic checks passed; B74 stationary SDs {sd0:.2f}, {sd2:.2f}; B78 break-even ${threshold:.4f}/audit.')
