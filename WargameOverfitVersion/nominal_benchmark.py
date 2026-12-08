"""Synthetic, normalized nominal planning game; no grid or attack simulation.
Same stylized planned-payoff structure as the documented upstream model.
Compare a feasible all-wind rule, an exact-potential solution and central plan.
No real asset or price data; results are planned quantities, not realized settlement.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy import sparse
N=5; T=24; P=.3; E=.6; ETA=.92; S0=.3; K=2.8; FEE=5.; DEG=.1; EPS=.001

def solve(w, price, mode='potential', rivals=None):
    n=len(w); nt=n*T; nv=4*nt+T
    def ix(k,i,t): return k*nt+i*T+t
    def vv(t): return 4*nt+t
    # variables c,d,r,s_after,v. All hours length 1; fixed initial/terminal.
    obj=np.zeros(nv); bounds=[]; rows=[]; rhs=[]; eq=[]; eqrhs=[]
    for k in range(4):
        for i in range(n):
            for t in range(T):
                bounds.append((0, P if k<2 else (w[i,t] if k==2 else E)))
                if k==0: obj[ix(k,i,t)]=price[t]+EPS
                elif k==1: obj[ix(k,i,t)]=-price[t]+DEG+EPS
                elif k==2: obj[ix(k,i,t)]=price[t]+EPS
    for t in range(T): bounds.append((0,0 if mode=='central' else None)); obj[vv(t)]=FEE/N if mode!='central' else 0.
    for i in range(n):
        for t in range(T):
            row={ix(0,i,t):1,ix(2,i,t):1}; rows.append(row); rhs.append(w[i,t])
            row={ix(3,i,t):1,ix(0,i,t):-ETA,ix(1,i,t):1/ETA}
            if t: row[ix(3,i,t-1)]=-1
            eq.append(row); eqrhs.append(0 if t else S0)
        rows.append({ix(3,i,T-1):-1}); rhs.append(-S0)
    for t in range(T):
        row={vv(t):-1}
        for i in range(n): row.update({ix(0,i,t):-1,ix(1,i,t):1,ix(2,i,t):-1})
        rows.append(row); rhs.append(K-w[:,t].sum()-(0 if rivals is None else rivals[t]))
    def matrix(rr):
        m=sparse.lil_matrix((len(rr),nv))
        for j,row in enumerate(rr):
            for k,v in row.items(): m[j,k]=v
        return m.tocsr()
    sol=linprog(obj,A_ub=matrix(rows),b_ub=rhs,A_eq=matrix(eq),b_eq=eqrhs,bounds=bounds,method='highs')
    if not sol.success: raise RuntimeError(sol.message)
    c,d,r,s=sol.x[:4*nt].reshape(4,n,T); q=w-c+d-r
    assert np.all(c+r<=w+1e-7) and np.all(s[:,-1]>=S0-1e-7)
    return q,c,d,r,s

def metrics(plan,price,rivals=None):
    q,c,d,r,s=plan; v=np.maximum(q.sum(axis=0)+(0 if rivals is None else rivals)-K,0)
    local=(price*q-DEG*d-EPS*(c+d+r)).sum(axis=1)
    u=local-FEE/N*v.sum(); return u,v.sum(),local.sum()-FEE/N*v.sum()

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--runs',type=int,default=60); p.add_argument('--seed',type=int,default=6974); p.add_argument('--out',type=Path,default=Path('.')); a=p.parse_args(); a.out.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(a.seed); out=[]; traces=[]
    for j in range(a.runs):
        # positive normalized prices and bounded synthetic wind. Same inputs in all arms.
        price=np.maximum(.15,1+.5*np.sin(2*np.pi*(np.arange(T)-10)/T)+rng.normal(0,.12,T))
        w=np.clip(.58+.18*np.sin(2*np.pi*np.arange(T)/T+rng.uniform(0,2*np.pi)) +rng.normal(0,.16,(N,T)),0,1)
        zero=np.zeros_like(w); fixed=(w,zero,zero,zero,np.full_like(w,S0))
        ne=solve(w,price); central=solve(w,price,'central'); ne_u,_,_=metrics(ne,price)
        residual=[]
        for i in range(N):
            rivals=ne[0].sum(axis=0)-ne[0][i]; br=solve(w[i:i+1],price,'potential',rivals); bu,_,_=metrics(br,price,rivals); residual.append(max(0.,float(bu[0]-ne_u[i])))
        assert max(residual)<1e-6, residual
        for name,plan in [('Rule',fixed),('Equilibrium',ne),('Central',central)]:
            u,v,pot=metrics(plan,price); out.append(dict(day=j,policy=name,fleet_planned_payoff=float(u.sum()),overflow=float(v),potential=float(pot),max_unilateral_gain=max(residual) if name=='Equilibrium' else ''))
            if j==0:
                q,c,d,r,s=plan
                for i in range(N):
                    for t in range(T): traces.append(dict(policy=name,owner=i,period=t+1,wind=w[i,t],price=price[t],charge=c[i,t],discharge=d[i,t],curtail=r[i,t],soc=s[i,t],request=q[i,t]))
    def save(name,rows):
        with (a.out/name).open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    save('nominal_episodes.csv',out); save('nominal_trace.csv',traces)
    summary=[]
    for name in ['Rule','Equilibrium','Central']:
        r=[z for z in out if z['policy']==name]; u=np.array([z['fleet_planned_payoff'] for z in r]); v=np.array([z['overflow'] for z in r]); summary.append(dict(policy=name,mean_payoff=u.mean(),sd_payoff=u.std(ddof=1),mean_overflow=v.mean(),sd_overflow=v.std(ddof=1),max_residual=max([z['max_unilateral_gain'] for z in r]) if name=='Equilibrium' else ''))
    save('nominal_summary.csv',summary)
    x=np.array([z['fleet_planned_payoff'] for z in out if z['policy']=='Equilibrium']); y=np.array([z['fleet_planned_payoff'] for z in out if z['policy']=='Rule']); d=x-y
    (a.out/'nominal_metadata.json').write_text(json.dumps(dict(seed=a.seed,runs=a.runs,periods=T,owners=N,paired_mean=float(d.mean()),paired_se=float(d.std(ddof=1)/np.sqrt(a.runs)),parameters=dict(P=P,E=E,eta=ETA,S0=S0,K=K,fee=FEE,degradation=DEG,epsilon=EPS),assumptions='normalized synthetic planning model; no realized dispatch or historical calibration'),indent=2))
    print(summary); print('Paired mean, SE',d.mean(),d.std(ddof=1)/np.sqrt(a.runs))
if __name__=='__main__': main()
