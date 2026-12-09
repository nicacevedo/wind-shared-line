"""Line-by-line check of the canonical Game 3 specification sentence against B@59fbe09 fleet.py (source + module values)."""
import sys, itertools, statistics
from pathlib import Path
B = Path(sys.argv[1]); src = (B/'simulation/multi-generator/fleet.py').read_text(); lines = src.splitlines()
sys.path.insert(0, str(B/'simulation/multi-generator')); import fleet
def where(s):
    hits = [i+1 for i, l in enumerate(lines) if s in l]; return hits
def chk(label, ok, ev): print(f'{"PASS" if ok else "FAIL"}  {label} :: {ev}')
chk('ten owners', fleet.N == 10, f'N={fleet.N} (line {where("N = 10")})')
arms = {n: fleet.arms_for(n) for n in range(71, 79)}
H = sorted({a[3] for n in arms for a in arms[n]}); chk('50 windows nominal (horizon)', all(a[3] == 50 for n in arms if n != 72 for a in arms[n]), f'horizons used: {H} (72 varies horizon 20/50/100)')
chk('two intervals per window ("two-hour")', 'for t in range(2)' in src and 'weather=[r(),r()]' in src, f'range(2) loops; weather line {where("weather=[r(),r()]")}')
grid = set(itertools.product((-5, 0, 5), repeat=2)); chk('delta in {-5,0,5}^2, nine actions', set(fleet.A) == grid and len(fleet.A) == 9, f'A={fleet.A}')
chk('report = capability + delta', 'l=[[v[t]+A[chosen[i]][t] for t in range(2)] for i,v in enumerate(q)]' in src, f'line {where("l=[[v[t]+A[chosen[i]][t]")}')
cap = 'q=[[10+5*(i%3)+5*(v[t]<.25+.5*weather[t]) for t in range(2)] for i,v in enumerate(u)]'
chk('capability 10+5((i-1) mod 3) + 5*1{U<.25+.5W} (i 0-indexed in code)', cap in src, f'line {where(cap)}')
chk('U per owner/interval independent uniform; W common, redrawn each window per interval', 'u=[[r() for _ in range(5)] for _ in range(N)]' in src and 'weather=[r(),r()]' in src, f'lines {where("u=[[r() for _ in range(5)]")}, {where("weather=[r(),r()]")}: inside for k in range(H)')
# empirical check of the conditional Bernoulli probability using the module RNG
rng = fleet.RNG(12345); hits = []; n = 200000
for _ in range(n):
    w = rng(); u = rng(); hits.append((u < .25+.5*w, w))
pw = statistics.fmean(h for h, _ in hits); chk('E[P(+5)] = E[.25+.5W] = .5 with W~U[0,1] (RNG check)', abs(pw-.5) < .005, f'empirical {pw:.4f} over {n} draws')
chk('reference noise SD 5 MW (nominal), independent per owner/interval', fleet.SD == 5 and 'noise=[[normal(),normal()] for _ in range(N)]' in src and 'actualSD=10 if scenario==\'noise\' and k>=H//2 else SD' in src, f'SD={fleet.SD}; noise line {where("noise=[[normal(),normal()]")}; actualSD=10 only in noise scenario after midpoint')
chk('discrepancy statistic uses (delta + SD*noise)/SD (equivalent in law to report minus reference)', 'a,b=[(A[chosen[i]][t]+actualSD*noise[i][t])/SD for t in range(2)]' in src, f'line {where("a,b=[(A[chosen[i]][t]+actualSD*noise[i][t])/SD")}')
chk('nominal K=125 MW', 'K=65 if rare else 90 if changed else 125' in src, f'line {where("K=65 if rare")}')
chk('nominal M=(50,-15)', 'M=(-15,55) if changed else (100,80) if rare else (50,-15)' in src, f'line {where("M=(-15,55)")}')
F = sorted({a[5] for n in arms for a in arms[n]}); chk('fine 1,200 nominal', all(a[5] == 1200 for n in arms if n != 75 for a in arms[n]), f'fines used: {F} (75 varies 600/1200/2400)')
Bs = {n: sorted({a[4] for a in arms[n]}) for n in arms}; chk('B1=50 nominal (B74/B77; B71 enforcement arm)', Bs[74] == [50] and Bs[77] == [50] and 50 in Bs[71], f'budgets by experiment: {Bs}')
chk('b_max = 3', 'target=min(3,budget/(H-k))' in src and 'assert budget>=0 and slots<=3' in src, f'lines {where("target=min(3,budget/(H-k))")}, {where("slots<=3")}')
chk('owners use own capability + past outcomes only (belief/q policies)', 'st=[int(v[0]>=20)+2*int(v[1]>=20) for v in q]' in src, 'q-learner context from own capability; belief scores use own v and past beliefs/prob')
chk('unused feasible export metric', 'unused=total([min(K,hon[t])-total([v[t] for v in xs]) for t in range(2)])' in src, f'line {where("unused=total([min(K,hon[t])")}')
chk('G_ik = sum_t M_t[x(l,R)-x(w,R)] with rivals fixed at actual reports', 'gs=[total([gain(x,A[chosen[i]][t],totals[t]-l[i][t],K,M[t]) for t,x in enumerate(v)]) for i,v in enumerate(q)]' in src and 'return m*(export(q,q+d,s,k)-export(q,q,s,k))' in src, f'lines {where("gs=[total([gain(")}, {where("return m*(export(q,q+d,s,k)")}')
chk('U_ik = sum M x - A*1{l!=w}(G+ + f0)', 'sanction=max(0,gs[i])+F if audit and v else 0' in src, f'line {where("sanction=max(0,gs[i])+F")}')
