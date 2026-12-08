"""Count windows whose shift is visible to each design (noncentrality > 1e-12) in experiment 55."""
import os, sys; from pathlib import Path; import numpy as np
sys.path.insert(0, os.path.join(os.environ["B_OPS"], "core"))
from operational import scenario, optimize, shifts
lams=[]
for r in range(100):
    s=scenario(168,np.random.default_rng(np.random.SeedSequence([20261207,55,r,0]))); h,z=optimize(s)
    for j in range(42):
        sl=slice(j*4,(j+1)*4)
        lams.append([float(x@x) for x in shifts(h[sl],z[sl])])
L=np.array(lams)
for k in range(4):
    x=L[:,k]; print(k, 'lam>1e-12:',int((x>1e-12).sum()),' 1e-12<lam<1e-4:',int(((x>1e-12)&(x<1e-4)).sum()),' lam>=0.01:',int((x>=0.01).sum()), 'max',x.max())
