# =====================================================================================================
# COMMENTED COPY of repository B @ 59fbe09, simulation/multi-generator/fleet.py (Game 3, experiments 71-78).
# Only '#' comments were added; check_ast_equal (make_fleet_commented.py) proves the syntax tree is identical
# to the pinned file, so behaviour is identical. Run the pinned file; read this one.
#
# Model: N = 10 owners each report capability for the two intervals of a decision window; reports are cleared
# by proportional allocation of a shared export limit K; a monitor screens report-minus-reference residuals and
# audits under a hard episode budget (at most 3 audits per window). Audits reveal truth; a verified misreport pays
# the fine plus its positive gain. Owners follow fixed rules or learn (belief learner, contextual action-value).
# =====================================================================================================
"""Python implementation of the finite-horizon fleet campaigns 71--78."""
from functools import lru_cache
from math import ceil, cos, floor, hypot, log, pi as PI, sqrt
from random_stream import RNG, argmax, mean, total

# Fleet size, nominal reference-noise SD (MW) and per-owner alarm size (5% fleet level / N owners).
N = 10
SD = 5
ALPHA = .05/N
# Nine report offsets (MW) for the window's two intervals. A[0] = truth; A[3] = (+5,+5) is the fixed
# over-report; A[7] = (+5,-5) is the no-audit weakly dominant report under margins (+50, -15) $/MWh.
A = ((0,0),(5,0),(0,5),(5,5),(-5,0),(0,-5),(-5,-5),(5,-5),(-5,5))
# Possible rival report totals (MW, step 5) over which belief learners hold beliefs.
GRID = tuple(range(0,275,5))
G = len(GRID)


# Choose this window's audits. risk = monitor priority per owner; order/tie = random draws for a
# uniform order and tie-breaking; rho = probability that audits are drawn uniformly instead of by
# rank; low/frac = integer/fractional part of the audit target; slots = audits taken; mix = uniform
# draw choosing uniform vs ranked; optional = audit only alarmed owners (risk >= 2).
# Returns the audited set, each owner's selection propensity, and the expected number of audits.
def audit_selection(n, risk, order, tie, rho, low, frac, slots, mix, optional):
    coverage = (low+frac)/n
    uniform = sorted(range(n), key=lambda i: order[i])
    ranked = sorted(range(n), key=lambda i: (-risk[i], tie[i]))
    eligible = [i for i in ranked if not optional or risk[i]>=2]
    selected = set((uniform if mix<rho else eligible)[:slots])
    ranks = {i:j for j,i in enumerate(eligible)}
    prop = [rho*coverage+(1-rho)*((1-frac)*(ranks[i]<low)+frac*(ranks[i]<low+1) if i in ranks else 0) for i in range(n)]
    expected = rho*(low+frac)+(1-rho)*((1-frac)*min(low,len(eligible))+frac*min(low+1,len(eligible)))
    return selected,prop,expected


# Proportional allocation: capability q, report l, rival reports s, limit k. Delivered energy cannot
# exceed true capability, the owner's own report, or its pro-rata share of k.
def export(q,l,s,k):
    return min(q,l,k*l/(l+s) if l+s>0 else 0)


@lru_cache(maxsize=None)
# Unilateral gain of offset d in one interval: margin m times the change in delivered energy from
# reporting q+d instead of the truth q, holding rival reports s fixed.
def gain(q,d,s,k,m):
    return m*(export(q,q+d,s,k)-export(q,q,s,k))


@lru_cache(maxsize=None)
# Largest positive one-window gain over capabilities, rival totals and offsets (used by D3's certificate).
def gain_bound(k,m):
    return total([max(gain(q,d,s,k,mt) for q in range(10,26,5) for s in range(45,271,5) for d in (-5,0,5)) for mt in m])


def clip(x,l,h):
    return max(l,min(h,x))


# Experiment definitions. Each arm = (owner policy, defense, scenario, horizon H, audit budget B, fine F).
def arms_for(number):
    if number == 71:
        return [(p,'D0','stationary',50,b,1200) for b in (0,50) for p in ('truth','random','fixed','nash0','belief','q')]
    if number == 72:
        return [(p,'D2','stationary',h,h,1200) for h in (20,50,100) for p in ('belief','q','fixed')]
    if number == 73:
        return [('belief',d,'stationary',50,b,1200) for b in (25,50,100) for d in ('uniform','D0','D1','D2','D3')]
    if number == 74:
        return [('truth' if s=='nominal' else 'q' if s=='holdout' else 'belief',d,s,50,50,1200) for s in ('nominal','stationary','shift','noise','rare','holdout') for d in ('D0','D1','D2','D3')]
    if number == 75:
        return [('belief',d,'stationary',50,b,f) for f in (600,1200,2400) for b in (50,100,150) for d in ('D2','D3')]
    if number == 76:
        return [('belief',d,'stationary',50,100,1200) for d in ('uniform','D0','omnibus-risk','weighted-uniform','D1','D2','D3')]
    if number == 77:
        return [(p,'D0',s,50,50,1200) for p in ('fixed','belief','q','over','under') for s in ('stationary','defense-switch')]
    if number == 78:
        return [('truth' if s=='nominal' else 'belief',d,s,50,b,1200) for b in (25,50,100) for d in ('D0','D1','D2','D3','optional-omnibus','optional-economic') for s in ('nominal','stationary','shift','rare')]
    raise ValueError('invalid fleet experiment')


# One episode of H windows; returns 19 summed metrics and a per-window trace.
# Common random numbers: the xorshift32 stream is seeded by seed+(rep+1)*2654435761 and every window
# consumes the same number of draws in every arm, so arms with the same rep share capabilities,
# reference noise, weather and tie-breaks.
def episode(arm,rep,seed):
    policy,design,scenario,H,B,F = arm
    r=RNG(seed+(rep+1)*2654435761)
    budget=B; metrics=[0.0]*19; trace=[]; prev=[0]*N
    # Belief learners: for each owner and interval, a distribution over rival report totals (uniform prior).
    beliefs=[[[1/G]*G for _ in range(2)] for _ in range(N)]
    # Contextual action-value learner: Q[owner][context][action]; context = which of the two intervals
    # has capability >= 20 MW (4 contexts). counts = visits n_za for the 1/sqrt(n) step size.
    Q=[[[0.0]*len(A) for _ in range(4)] for _ in range(N)]
    counts=[[[0]*len(A) for _ in range(4)] for _ in range(N)]
    # Each owner's estimated audit probability for each action, initialised at B/(N*H) (= .1 for 50 audits, 10 owners, 50 windows).
    prob=[[B/(N*H)]*len(A) for _ in range(N)]
    # D2/D3 monitor: propensity-weighted running averages from audited owners -> learned interval weights.
    learned=[[1.,1.] for _ in range(N)]; den=[[1.,1.] for _ in range(N)]
    # 'over' / 'under' learners may use only truth plus over-reports / under-reports.
    available=(0,1,2,3) if policy=='over' else (0,4,5,6) if policy=='under' else tuple(range(len(A)))
    # Box-Muller standard normal from the same stream.
    def normal():
        return sqrt(-2*log(max(1e-15,r())))*cos(2*PI*r())
    for k in range(H):
        # ---- window k: exogenous draws (a fixed number per window in every arm) ----
        weather=[r(),r()]; u=[[r() for _ in range(5)] for _ in range(N)]
        noise=[[normal(),normal()] for _ in range(N)]; pace=r(); mix=r()
        order=[r() for _ in range(N)]; tie=[r() for _ in range(N)]
        # defense-switch scenario: D0 before the midpoint, D2 from window H//2 (window 26 of 50).
        defense='D2' if scenario=='defense-switch' and k>=H//2 else design
        # shift: from the midpoint K = 90 MW and margins (-15, 55); rare: one window at the midpoint
        # with K = 65 MW and margins (100, 80). Nominal: K = 125 MW, margins (50, -15) $/MWh.
        changed=scenario=='shift' and k>=H//2; rare=scenario=='rare' and k==H//2
        K=65 if rare else 90 if changed else 125
        M=(-15,55) if changed else (100,80) if rare else (50,-15)
        # noise: reference SD doubles to 10 MW after the midpoint; the monitor still standardizes by SD = 5.
        actualSD=10 if scenario=='noise' and k>=H//2 else SD
        # True capabilities (MW): 10/15/20 by owner type, plus 5 with probability .25 + .5*weather.
        q=[[10+5*(i%3)+5*(v[t]<.25+.5*weather[t]) for t in range(2)] for i,v in enumerate(u)]
        # Total truthful capability per interval.
        hon=[total([v[t] for v in q]) for t in range(2)]
        # Audit pacing: spread the remaining budget evenly, at most 3 per window; slots = floor(target),
        # plus one with probability equal to the fractional part.
        target=min(3,budget/(H-k)); low=floor(target); frac=target-low; slots=low+(pace<frac); coverage=target/N
        optional=defense.startswith('optional-')
        # Gain bounds for D3's stage-incentive certificate (gmax must not exceed the loose bound).
        loose=5*(abs(M[0])+abs(M[1])); gmax=gain_bound(K,M)
        assert gmax<=loose+1e-8
        # D3 certificate: truth is a stage best response if the report-independent audit probability
        # coverage*rho exceeds gmax/(gmax+F). D3 picks rho accordingly (>= .1); uniform rules use rho = 1;
        # the other rules draw audits uniformly with probability .1 and by priority rank otherwise.
        need=gmax/(gmax+F)
        rho=clip(max(.1,(need+1e-6)/coverage) if coverage else 1,0,1) if defense=='D3' else 1 if defense in ('uniform','weighted-uniform') else .1
        cert=defense=='D3' and coverage*rho>need+1e-12
        # Monitor interval weights: learned (D2, D3) or fixed public margin weights, clipped (tighter for D3).
        weights=[]
        for i in range(N):
            a,b=[learned[i][t]/den[i][t] for t in range(2)]
            w=a/(a+b) if defense in ('D2','D3') else abs(M[0])/(abs(M[0])+abs(M[1]))
            weights.append(clip(w,.36 if defense=='D3' else .15,.64 if defense=='D3' else .85))
        # Action-value context of each owner (0-3).
        st=[int(v[0]>=20)+2*int(v[1]>=20) for v in q]
        # ---- owners choose report offsets (simultaneously; no owner sees current rival reports) ----
        chosen=[]
        for i,v in enumerate(q):
            # Fixed rules: truth; uniform random; fixed (+5,+5); no-audit dominant (+5,-5).
            if policy=='truth': j=0
            elif policy=='random': j=int(u[i][2]*len(A))
            elif policy=='fixed': j=3
            elif policy=='nash0': j=7
            # Contextual action-value: explore uniformly with probability .12, otherwise greedy on Q[context].
            elif policy=='q': j=int(u[i][3]*len(A)) if u[i][2]<.12 else argmax(Q[i][st[i]])
            # Belief learners (belief/over/under): explore uniformly over allowed actions with probability .08.
            elif u[i][2]<.08: j=available[int(u[i][3]*len(available))]
            else:
                # Expected gain of -5 / +5 in each interval under the owner's beliefs about rival totals.
                eg=[[0.,0.,0.] for _ in range(2)]
                for t in range(2):
                    for h,p in enumerate(beliefs[i][t]):
                        if p:
                            eg[t][0]+=p*gain(v[t],-5,GRID[h],K,M[t]); eg[t][2]+=p*gain(v[t],5,GRID[h],K,M[t])
                scores=[]
                for idx,a in enumerate(A):
                    g=eg[0][a[0]//5+1]+eg[1][a[1]//5+1]
                    # Score = expected gain - estimated audit probability * (positive gain + fine); truth scores 0.
                    scores.append(-float('inf') if idx not in available else 0. if idx==0 else g-prob[i][idx]*(max(0,g)+F))
                j=argmax(scores)
            chosen.append(j)
        # Reports, total reports per interval, delivered energy, and delivery under all-truthful clearing.
        l=[[v[t]+A[chosen[i]][t] for t in range(2)] for i,v in enumerate(q)]
        totals=[total([v[t] for v in l]) for t in range(2)]
        xs=[[export(v[t],l[i][t],totals[t]-l[i][t],K) for t in range(2)] for i,v in enumerate(q)]
        truthful=[[export(x,x,hon[t]-x,K) for t,x in enumerate(v)] for v in q]
        # Each owner's unilateral gain G_ik over the window's two intervals.
        gs=[total([gain(x,A[chosen[i]][t],totals[t]-l[i][t],K,M[t]) for t,x in enumerate(v)]) for i,v in enumerate(q)]
        # ---- monitor screening on standardized report-minus-reference residuals (a, b) ----
        alarms=[]; risk=[]
        for i in range(N):
            a,b=[(A[chosen[i]][t]+actualSD*noise[i][t])/SD for t in range(2)]; w=weights[i]; h=hypot(w,1-w)
            # Directional statistic (D1-D3) and omnibus chi-square statistic stat = a^2 + b^2 (D0/uniform/omnibus).
            score=max(abs((w*a+(1-w)*b)/h),abs((w*a-(1-w)*b)/h))
            omnibus=defense in ('D0','uniform','omnibus-risk','optional-omnibus'); stat=a*a+b*b
            # Thresholds give a false-alarm size of ALPHA = 0.5% per owner-window under nominal noise (exact for the
            # omnibus chi-square(2) test; about 0.5% for the directional statistic).
            # Priority: binary alarm (D0, uniform), sqrt(stat) (omnibus), weighted score doubled if alarmed (D1-D3).
            alarm=stat>-2*log(ALPHA) if omnibus else score>3.023341439739
            alarms.append(alarm); risk.append(int(alarm) if defense in ('D0','uniform') else sqrt(stat) if omnibus else score*(2 if alarm else 1))
        # ---- audits ----
        selected,prop,expected=audit_selection(N,risk,order,tie,rho,low,frac,slots,mix,optional)
        budget-=len(selected)
        assert budget>=0 and slots<=3 and len(selected)<=slots
        assert abs(total(prop)-expected)<1e-8
        # ---- settlement and learning updates ----
        raw=unrec=net=viol=fa=honest=changes=over=under=mixed=compliant=ab=0.
        for i,j in enumerate(chosen):
            audit=i in selected; v=j!=0; a=A[j]
            # raw = positive gain; unrecovered (exposure) = positive gain of unaudited owners.
            raw+=max(0,gs[i]); unrec+=0 if audit else max(0,gs[i]); viol+=v
            if not v: honest+=1; fa+=alarms[i]
            # An audited misreport pays the fine plus its positive gain; truthful owners are never sanctioned.
            sanction=max(0,gs[i])+F if audit and v else 0
            # net = signed gain minus sanctions (not total settlement); observed = the owner's realized stage
            # payoff sum_t M_t x_it - sanction, used as the action-value learner's reward.
            net+=gs[i]-sanction; observed=total([M[t]*x for t,x in enumerate(xs[i])])-sanction
            pos=max(a)>0; neg=min(a)<0
            over+=pos and not neg; under+=neg and not pos; mixed+=pos and neg
            compliant+=audit and not v; ab+=prob[i][j]
            if k>0: changes+=j!=prev[i]
            if policy=='q':
                counts[i][st[i]][j]+=1
                # Myopic update Q <- Q + (U - Q)/sqrt(n): no continuation value.
                Q[i][st[i]][j]+=(observed-Q[i][st[i]][j])/sqrt(counts[i][st[i]][j])
            # Audit-probability estimate for the chosen action: .8 * old + .2 * (1 if audited).
            prob[i][j]=.8*prob[i][j]+.2*audit
            for t in range(2):
                # Rival total s: if capacity did not bind (censored) only s <= K - own report is learned,
                # otherwise s is observed exactly from the curtailed schedule.
                s=totals[t]-l[i][t]; censored=totals[t]<=K
                # Exact likelihood collapses the posterior to a point mass.
                # Skip unused beliefs for fixed and action-value policies.
                if policy in ('belief','over','under'):
                    if censored:
                        p=[(.98*v+.02/G)*(l[i][t]+GRID[h]<=K) for h,v in enumerate(beliefs[i][t])]
                        dp=total(p); assert dp>0
                        beliefs[i][t]=[v/dp for v in p]
                    else:
                        assert s in GRID
                        p=[0.]*G; p[int(s)//5]=1.; beliefs[i][t]=p
                if audit:
                    assert prop[i]>0
                    # D2/D3 weight learning: c = value of a marginal misreport in interval t (|M| times the allocation
                    # slope when capacity binds, else the value of under-reporting at a negative margin).
                    c=abs(M[t])*K*s/(q[i][t]+s)**2 if q[i][t]+s>K else max(0,-M[t])
                    learned[i][t]=.9*learned[i][t]+.1*c/prop[i]; den[i][t]=.9*den[i][t]+.1/prop[i]
        # unused = feasible export min(K, truthful capability) not delivered (MWh);
        # distortion = half the absolute reallocation of delivery vs all-truthful clearing (MWh);
        # surplus = margin-weighted delivered export ($), not social welfare.
        unused=total([min(K,hon[t])-total([v[t] for v in xs]) for t in range(2)])
        distortion=.5*total([total([abs(x-truthful[i][t]) for t,x in enumerate(v)]) for i,v in enumerate(xs)])
        surplus=total([total([x*M[t] for t,x in enumerate(v)]) for v in xs])
        assert unused>=-1e-8 and all(0<=x<=q[i][t]+1e-9 for i,v in enumerate(xs) for t,x in enumerate(v))
        # Metric order: raw, unrecovered, net, violations, audits, honest alarms, honest owner-windows,
        # unused, distortion, surplus, action changes, certificate, over, under, mixed, compliant audits,
        # sum of audit-probability estimates, gain bound, loose bound.
        row=[raw,unrec,net,viol,len(selected),fa,honest,unused,distortion,surplus,changes,int(cert),over,under,mixed,compliant,ab,gmax,loose]
        metrics=[a+b for a,b in zip(metrics,row)]
        trace.append([unrec,viol,over,under,mixed,ab,len(selected)]); prev=chosen
    # The hard budget is spent exactly unless verification is optional.
    assert design.startswith('optional-') or budget==0
    return metrics,trace


# Mean and normal 95% interval across replications.
def interval(x):
    m=mean(x); n=len(x); se=sqrt(total([(v-m)**2 for v in x])/(n-1)/n) if n>1 else 0
    return [m,m-1.96*se,m+1.96*se]


# Run every arm of an experiment over `runs` replications; p95 = sorted[ceil(.95 n) - 1];
# contrasts are paired by replication against the reference arm.
def campaign(number,runs=100,seed=20261210):
    if not isinstance(runs,int) or runs<1 or not 0<=seed<2**32: raise ValueError('invalid settings')
    arms=arms_for(number)
    for q in range(10,26,5):
        for s in range(45,271,5):
            for d in (-5,0,5):
                # Built-in check: +5 (positive margin) and -5 (negative margin) weakly dominate on the grid.
                assert gain(q,5,s,125,50)>=gain(q,d,s,125,50)-1e-8
                assert gain(q,-5,s,125,-15)>=gain(q,d,s,125,-15)-1e-8
    summary=[]; losses_by_arm=[]
    for i,arm in enumerate(arms):
        policy,defense,scenario,H,B,F=arm
        m=[0.]*19; path_sum=[[0.]*7 for _ in range(H)]; losses=[]
        for rep in range(runs):
            metrics,path=episode(arm,rep,seed)
            m=[a+b for a,b in zip(m,metrics)]; losses.append(metrics[1])
            for k,row in enumerate(path):
                for j,v in enumerate(row): path_sum[k][j]+=v
        m=[v/runs for v in m]; losses_by_arm.append(losses); ordered=sorted(losses)
        path=[[k+1,v[0]/runs,*[v[j]/runs/N for j in range(1,6)],v[6]/runs] for k,v in enumerate(path_sum)]
        summary.append(dict(id=i,policy=policy,defense=defense,scenario=scenario,horizon=H,budget=B,fine=F,raw=m[0],unrecovered=m[1],net=m[2],violation=m[3]/(N*H),audits=m[4],falseAlarm=m[5]/m[6] if m[6] else None,honest=m[6],unused=m[7],distortion=m[8],surplus=m[9],changes=m[10],certificate=m[11]/H,over=m[12]/(N*H),under=m[13]/(N*H),mixed=m[14]/(N*H),compliantAudits=m[15],auditBel=m[16]/(N*H),bound=m[17]/H,loose=m[18]/H,interval=interval(ordered),p95=ordered[ceil(.95*runs)-1],path=path))
    contrasts=[]
    for i,a in enumerate(arms):
        j=next(j for j,b in enumerate(arms) if (b[0]==a[0] and b[2]=='stationary' if number==77 else b[2]==a[2]) and b[3:]==a[3:])
        contrasts.append(dict(id=i,reference=j,unrecovered=interval([x-y for x,y in zip(losses_by_arm[i],losses_by_arm[j])])))
    return dict(summary=summary,contrasts=contrasts)
