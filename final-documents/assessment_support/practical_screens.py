import sys, numpy as np
sys.path.insert(0,'/Users/nacevedo/Documents/Github/wind-shared-line/wargame/core')
from canonical import week, covariance, radius, lp, MU, N, CAP, SEED, ALPHA, Q
from scipy.stats import norm
from scipy.optimize import brentq
t,q,f,s,m,c,cm=week(SEED); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; sd=5.
print('positive-c hours',int((c>0).sum()),'of',N,' sigma_c',round(sig,2))
aligned=MU*sig; omni=radius(N)*sig
# unweighted sum screen: blind iff 1'delta <= MU*sqrt(1'C1)
one=np.ones(N); s1=np.sqrt(one@C@one)
g_sum,_=lp(c,upper,one,MU*s1)
# per-interval threshold screen, Bonferroni over 168 one-sided tests (familywise 5% under H0)
thr=norm.isf(ALPHA/N)
pos=np.flatnonzero(c>0)
def alarm_indep(a):  # equal deviation a on k best hours, independence approx (conservative for operator)
    return 1-np.prod(norm.cdf(thr-np.minimum(a,upper[pos])/sd))
# operator puts equal deviation a (capped) on every positive-c hour; solve alarm=0.8
a=brentq(lambda a: alarm_indep(a)-Q,0,200); g_max_indep=np.sum(c[pos]*np.minimum(a,upper[pos]))
# Monte Carlo with true AR(1) correlation for the same profile, then increase a until MC alarm = 0.8
rng=np.random.default_rng(1); L=np.linalg.cholesky(C); E=rng.standard_normal((40000,N))@L.T
def alarm_mc(a):
    d=np.zeros(N); d[pos]=np.minimum(a,upper[pos]); return np.mean(np.any((d+E)/sd>thr,axis=1))
a2=brentq(lambda a: alarm_mc(a)-Q,0,200); d=np.zeros(N); d[pos]=np.minimum(a2,upper[pos]); g_max_mc=c@d
print(f'aligned {aligned:.1f}  omnibus {omni:.1f} ({omni/aligned:.2f}x)')
print(f'unweighted sum {g_sum:.1f} ({g_sum/aligned:.2f}x)')
print(f'per-hour Bonferroni threshold (indep approx, lower bound) {g_max_indep:.1f} ({g_max_indep/aligned:.2f}x); per-hour dev {a:.2f} MW')
print(f'per-hour Bonferroni threshold (MC, AR1) >= {g_max_mc:.1f} ({g_max_mc/aligned:.2f}x); per-hour dev {a2:.2f} MW')
# per-hour test with NO multiplicity correction (each hour at 5%) -> honest familywise alarm rate:
E2=E/sd; print('per-hour 5% w/o correction: honest weekly flag prob',np.mean(np.any(E2>norm.isf(.05),axis=1)).round(3))
