import fitz, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import norm
from scipy.optimize import minimize_scalar, linprog
from pathlib import Path
p=Path('figs'); d=fitz.open('/mnt/data/main (2).pdf'); s=fitz.open('/mnt/data/main (4).pdf')
def crop(doc,page,rect,name):
    doc[page-1].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(*rect),alpha=False).save(p/(name+'.png'))
for n,pg,top,bot in [('architecture',2,245,415),('wallgrove',6,65,234),('wall_validation',6,350,505),('distribution',10,65,222),('participation_original',11,65,241),('liability_original',12,65,206),('price_context',5,65,274),('event_prices',7,215,367),('fpp',8,65,219)]:crop(d,pg,(62,top,550,bot),n)
for n,pg,top,bot in [('hybrid_original',7,250,412),('mixed',6,168,296),('power_original',3,285,452),('geometry',27,463,695),('weight_original',28,65,286)]:crop(s,pg,(61,top,550,bot),n)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':12,'xtick.labelsize':11,'ytick.labelsize':11,'figure.dpi':160,'savefig.dpi':220,'axes.titleweight':'normal'})
blue='#315b78'; gray='#7a828a'; rust='#a65d32';
def save(fig,name):fig.tight_layout(pad=1.1);fig.savefig(p/(name+'.png'),bbox_inches='tight',facecolor='white');fig.savefig(p/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
def group(name,labels,a,b,ylabel,legend=('Anchor','Vortex'),scale=1):
 fig,ax=plt.subplots(figsize=(7.5,3.8)); x=np.arange(len(labels)); w=.33; ax.bar(x-w/2,np.array(a)/scale,w,label=legend[0],color=gray);ax.bar(x+w/2,np.array(b)/scale,w,label=legend[1],color=blue);ax.set_xticks(x,labels);ax.set_ylabel(ylabel);ax.legend(frameon=False,ncol=2,loc='upper left'); lo,hi=ax.get_ylim(); ax.set_ylim(lo,hi+0.16*(hi-lo)); ax.axhline(0,color='black',lw=.6); ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);save(fig,name)
group('gain',['Energy','Inverter','Line','All'],[254,457,2402,3195],[324,400,4569,5652],'Additional profit (USD thousands/site-day)',scale=1000)
group('capacity',['40%','60%','80%','Nonbinding'],[4973,3195,2054,873],[8898,5652,3571,1320],'Additional profit (USD thousands/site-day)',scale=1000)
group('participation',['Anchor','Vortex'],[-1479,-2729],[997,1755],'Increment vs energy-only (USD/site-day)',('Fixed block','Flexible compliant offers'))
fig,ax=plt.subplots(figsize=(8,3.8));labs=['No charge','Battery pays','Equal shares','Wind pays','Compensation'];a=np.array([401.23,401.23,462.8,510.18,431.84]);b=np.array([183.41,0,0,74.46,0]);ax.bar(labs,a,color=blue,label='Available');ax.bar(labs,b,bottom=a,color=rust,label='Unavailable');ax.set_ylabel('Reserve (MW·h/day)');ax.legend(frameon=False,ncol=2);ax.set_ylim(0,690);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);save(fig,'liability')
fig,ax=plt.subplots(figsize=(6.8,3.3));ax.bar(['Original','Calibrated'],[3.56,1.25],color=[gray,blue],width=.5);ax.set_ylabel('Mean absolute daily-end SOC error (MWh)');ax.set_ylim(0,4.1);[ax.text(i,v+.08,f'{v:.2f}',ha='center') for i,v in enumerate([3.56,1.25])];save(fig,'wall')
fig,ax=plt.subplots(figsize=(7,3.6));mu=np.linspace(0,8,401);ax.plot(mu,norm.cdf(mu-norm.ppf(.95)),color=blue,lw=2,label='Aligned');from scipy.stats import chi2,ncx2
ax.plot(mu,ncx2.sf(chi2.ppf(.95,168),168,mu**2),color=gray,lw=2,label='Omnibus, least-favorable direction');ax.axhline(.8,ls=':',color=rust);ax.axvline(2.486,ls=':',color=blue);ax.axvline(7.141,ls=':',color=gray);ax.set(xlabel='Linear gain / gain uncertainty',ylabel='Alarm probability',ylim=(0,1.02));ax.legend(frameon=False,loc='lower right',fontsize=10);save(fig,'power')
fig,ax=plt.subplots(figsize=(7,3));ax.hlines(2,1164.62,1407.49,color=gray,lw=7,label='Certified interval');ax.plot(1407.481764,1,'o',color=blue,ms=9);ax.hlines(0,1975.21,1981.39,color=rust,lw=9);ax.set_yticks([0,1,2],['Omnibus','Aligned','Minimax optimum']);ax.set_xlim(0,2150);ax.set_ylim(-.5,2.5);ax.set_xlabel('Exact gain (synthetic monetary units)');ax.grid(axis='x',alpha=.15);save(fig,'exact')
fig,ax=plt.subplots(figsize=(7,3.4));ax.bar(['SD 0.75 MW','SD 0.30 MW'],[45.40,27.49],color=blue,width=.48);ax.axhline(70.27,ls='--',color=rust,label='Aggregate-only invisible-gain witness (not a frontier)');ax.set_ylabel('Gain (synthetic monetary units)');ax.set_ylim(0,82);ax.legend(frameon=False,fontsize=9,loc='upper center');[ax.text(i,v+1,f'{v:.2f}',ha='center') for i,v in enumerate([45.4,27.49])];save(fig,'hybrid')
fig,ax=plt.subplots(figsize=(7,3.6));mu=np.linspace(.00001,6,6000);beta=norm.cdf(mu-norm.ppf(.95));f=mu*(1/beta-1);opt=minimize_scalar(lambda u:-u*(1/norm.cdf(u-norm.ppf(.95))-1),bounds=(1e-7,6),method='bounded');ax.plot(mu,f,color=blue,lw=2);ax.plot(opt.x,-opt.fun,'o',color=rust);ax.annotate(f'Binding gain {opt.x:.3f}\nAlarm {norm.cdf(opt.x-norm.ppf(.95)):.1%}',(opt.x,-opt.fun),xytext=(1.5,2.9),arrowprops=dict(arrowstyle='-',color=gray));ax.set(xlabel='Normalized gain',ylabel='Required fixed fine / gain uncertainty',ylim=(0,4));save(fig,'fine')
# independently re-solve the archived scalar LP grid
mu=np.linspace(.05,6,11901);G=2*mu;beta=norm.cdf(mu-norm.ppf(.95));rows=[]
for f in [4,7,10,20]:
 z=linprog([.05,.95],A_ub=np.vstack([-np.c_[beta,1-beta],[-1,1]]),b_ub=np.r_[-G/(G+f),0],bounds=[(0,1),(0,1)],method='highs');assert z.success;rows.append((f,*z.x,z.fun,max(G/(G+f))))
print('LP',rows,'fine',opt.x,-opt.fun);group('lp',[str(r[0]) for r in rows],[100*r[3] for r in rows],[100*r[4] for r in rows],'Expected audit rate under compliance (%)',('Conditional','Uniform'));
# Add a clear x-axis title to the audit plot.
fig,ax=plt.subplots(figsize=(7.5,3.8)); x=np.arange(len(rows)); w=.33; ax.bar(x-w/2,[100*r[3] for r in rows],w,color=gray,label='Conditional'); ax.bar(x+w/2,[100*r[4] for r in rows],w,color=blue,label='Uniform'); ax.set_xticks(x,[str(r[0]) for r in rows]); ax.set_xlabel('Fixed fine (synthetic monetary units)'); ax.set_ylabel('Expected audit rate under compliance (%)'); ax.set_ylim(0,90); ax.legend(frameon=False,ncol=2,loc='upper left'); ax.grid(axis='y',alpha=.15); ax.set_axisbelow(True); save(fig,'lp')
fig,ax=plt.subplots(figsize=(7,3.5));ax.bar(['5','10','25','50'],[1.72,4.11,10.71,13.78],color=gray);ax.set(xlabel='Synthetic operator count (fixed total capacity)',ylabel='Archived deficiency index');save(fig,'scale')
