import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
with open('paired_cost.csv') as f: rows=list(csv.DictReader(f))
labels=[r['scenario'] for r in rows]; v=np.array([float(r['mean_single_minus_dual']) for r in rows]); se=np.array([float(r['se']) for r in rows]); y=np.arange(len(v))
fig,ax=plt.subplots(figsize=(7.0,2.6)); ax.errorbar(v,y,xerr=1.96*se,fmt='o',color='#176B75',ecolor='#566F7C',capsize=2,markersize=4); ax.axvline(0,color='#84929c',ls='--',lw=.8); ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlabel('Paired mean cost saving (single minus dual), normalized units'); ax.grid(axis='x',alpha=.18); ax.spines[['top','right','left']].set_visible(False); ax.tick_params(axis='both',labelsize=8); ax.xaxis.label.set_size(8); fig.tight_layout(pad=.4); fig.savefig('stress_figure.pdf',bbox_inches='tight'); plt.close(fig)
