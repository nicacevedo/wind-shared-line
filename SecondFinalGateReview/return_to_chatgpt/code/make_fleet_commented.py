"""Create fleet_commented.py: the pinned Game 3 engine (B @ 59fbe09, fleet.py) with explanatory # comments only.

The pinned file is not modified. The output is accepted only if its abstract syntax tree equals the pinned file's
(`ast.dump` identical), i.e. the two programs are the same apart from comments. Run as a check:
  python3 -I code/make_fleet_commented.py <pinned fleet.py> <output fleet_commented.py>
"""
import ast, hashlib, sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith('e6b52a80d2e3'), 'not the pinned fleet.py'

HEADER = """# =====================================================================================================
# COMMENTED COPY of repository B @ 59fbe09, simulation/multi-generator/fleet.py (Game 3, experiments 71-78).
# Only '#' comments were added; check_ast_equal (make_fleet_commented.py) proves the syntax tree is identical
# to the pinned file, so behaviour is identical. Run the pinned file; read this one.
#
# Model: N = 10 owners each report capability for the two intervals of a decision window; reports are cleared
# by proportional allocation of a shared export limit K; a monitor screens report-minus-reference residuals and
# audits under a hard episode budget (at most 3 audits per window). Audits reveal truth; a verified misreport pays
# the fine plus its positive gain. Owners follow fixed rules or learn (belief learner, contextual action-value).
# =====================================================================================================
"""

# (unique substring of a source line, comment lines inserted above it with the same indentation)
NOTES = [
    ("N = 10", ["Fleet size, nominal reference-noise SD (MW) and per-owner alarm size (5% fleet level / N owners)."]),
    ("A = ((0,0)", ["Nine report offsets (MW) for the window's two intervals. A[0] = truth; A[3] = (+5,+5) is the fixed",
                    "over-report; A[7] = (+5,-5) is the no-audit weakly dominant report under margins (+50, -15) $/MWh."]),
    ("GRID = tuple", ["Possible rival report totals (MW, step 5) over which belief learners hold beliefs."]),
    ("def audit_selection(", ["Choose this window's audits. risk = monitor priority per owner; order/tie = random draws for a",
                              "uniform order and tie-breaking; rho = probability that audits are drawn uniformly instead of by",
                              "rank; low/frac = integer/fractional part of the audit target; slots = audits taken; mix = uniform",
                              "draw choosing uniform vs ranked; optional = audit only alarmed owners (risk >= 2).",
                              "Returns the audited set, each owner's selection propensity, and the expected number of audits."]),
    ("def export(", ["Proportional allocation: capability q, report l, rival reports s, limit k. Delivered energy cannot",
                     "exceed true capability, the owner's own report, or its pro-rata share of k."]),
    ("def gain(", ["Unilateral gain of offset d in one interval: margin m times the change in delivered energy from",
                   "reporting q+d instead of the truth q, holding rival reports s fixed."]),
    ("def gain_bound(", ["Largest positive one-window gain over capabilities, rival totals and offsets (used by D3's certificate)."]),
    ("def arms_for(", ["Experiment definitions. Each arm = (owner policy, defense, scenario, horizon H, audit budget B, fine F)."]),
    ("def episode(", ["One episode of H windows; returns 19 summed metrics and a per-window trace.",
                      "Common random numbers: the xorshift32 stream is seeded by seed+(rep+1)*2654435761 and every window",
                      "consumes the same number of draws in every arm, so arms with the same rep share capabilities,",
                      "reference noise, weather and tie-breaks."]),
    ("beliefs=[[[1/G]", ["Belief learners: for each owner and interval, a distribution over rival report totals (uniform prior)."]),
    ("Q=[[[0.0]", ["Contextual action-value learner: Q[owner][context][action]; context = which of the two intervals",
                   "has capability >= 20 MW (4 contexts). counts = visits n_za for the 1/sqrt(n) step size."]),
    ("prob=[[B/(N*H)]", ["Each owner's estimated audit probability for each action, initialised at B/(N*H) (= .1 for 50 audits, 10 owners, 50 windows)."]),
    ("learned=[[1.,1.]", ["D2/D3 monitor: propensity-weighted running averages from audited owners -> learned interval weights."]),
    ("available=(0,1,2,3)", ["'over' / 'under' learners may use only truth plus over-reports / under-reports."]),
    ("def normal():", ["Box-Muller standard normal from the same stream."]),
    ("weather=[r(),r()]", ["---- window k: exogenous draws (a fixed number per window in every arm) ----"]),
    ("defense='D2' if scenario", ["defense-switch scenario: D0 before the midpoint, D2 from window H//2 (window 26 of 50)."]),
    ("changed=scenario=='shift'", ["shift: from the midpoint K = 90 MW and margins (-15, 55); rare: one window at the midpoint",
                                   "with K = 65 MW and margins (100, 80). Nominal: K = 125 MW, margins (50, -15) $/MWh."]),
    ("actualSD=10", ["noise: reference SD doubles to 10 MW after the midpoint; the monitor still standardizes by SD = 5."]),
    ("q=[[10+5*(i%3)", ["True capabilities (MW): 10/15/20 by owner type, plus 5 with probability .25 + .5*weather."]),
    ("hon=[total(", ["Total truthful capability per interval."]),
    ("target=min(3,budget/(H-k))", ["Audit pacing: spread the remaining budget evenly, at most 3 per window; slots = floor(target),",
                                    "plus one with probability equal to the fractional part."]),
    ("loose=5*(abs(M[0])", ["Gain bounds for D3's stage-incentive certificate (gmax must not exceed the loose bound)."]),
    ("need=gmax/(gmax+F)", ["D3 certificate: truth is a stage best response if the report-independent audit probability",
                            "coverage*rho exceeds gmax/(gmax+F). D3 picks rho accordingly (>= .1); uniform rules use rho = 1;",
                            "the other rules draw audits uniformly with probability .1 and by priority rank otherwise."]),
    ("weights=[]", ["Monitor interval weights: learned (D2, D3) or fixed public margin weights, clipped (tighter for D3)."]),
    ("st=[int(v[0]>=20)", ["Action-value context of each owner (0-3)."]),
    ("chosen=[]", ["---- owners choose report offsets (simultaneously; no owner sees current rival reports) ----"]),
    ("if policy=='truth': j=0", ["Fixed rules: truth; uniform random; fixed (+5,+5); no-audit dominant (+5,-5)."]),
    ("elif policy=='q':", ["Contextual action-value: explore uniformly with probability .12, otherwise greedy on Q[context]."]),
    ("elif u[i][2]<.08:", ["Belief learners (belief/over/under): explore uniformly over allowed actions with probability .08."]),
    ("eg=[[0.,0.,0.] for _ in range(2)]", ["Expected gain of -5 / +5 in each interval under the owner's beliefs about rival totals."]),
    ("scores.append(-float('inf')", ["Score = expected gain - estimated audit probability * (positive gain + fine); truth scores 0."]),
    ("l=[[v[t]+A[chosen[i]][t]", ["Reports, total reports per interval, delivered energy, and delivery under all-truthful clearing."]),
    ("gs=[total([gain(x,A[chosen[i]][t]", ["Each owner's unilateral gain G_ik over the window's two intervals."]),
    ("alarms=[]; risk=[]", ["---- monitor screening on standardized report-minus-reference residuals (a, b) ----"]),
    ("score=max(abs((w*a+(1-w)*b)/h)", ["Directional statistic (D1-D3) and omnibus chi-square statistic stat = a^2 + b^2 (D0/uniform/omnibus)."]),
    ("alarm=stat>-2*log(ALPHA)", ["Thresholds give a false-alarm size of ALPHA = 0.5% per owner-window under nominal noise (exact for the",
                                  "omnibus chi-square(2) test; about 0.5% for the directional statistic).",
                                  "Priority: binary alarm (D0, uniform), sqrt(stat) (omnibus), weighted score doubled if alarmed (D1-D3)."]),
    ("selected,prop,expected=audit_selection(", ["---- audits ----"]),
    ("raw=unrec=net=viol", ["---- settlement and learning updates ----"]),
    ("raw+=max(0,gs[i])", ["raw = positive gain; unrecovered (exposure) = positive gain of unaudited owners."]),
    ("sanction=max(0,gs[i])+F", ["An audited misreport pays the fine plus its positive gain; truthful owners are never sanctioned."]),
    ("net+=gs[i]-sanction", ["net = signed gain minus sanctions (not total settlement); observed = the owner's realized stage",
                             "payoff sum_t M_t x_it - sanction, used as the action-value learner's reward."]),
    ("Q[i][st[i]][j]+=(observed", ["Myopic update Q <- Q + (U - Q)/sqrt(n): no continuation value."]),
    ("prob[i][j]=.8*prob[i][j]+.2*audit", ["Audit-probability estimate for the chosen action: .8 * old + .2 * (1 if audited)."]),
    ("s=totals[t]-l[i][t]; censored", ["Rival total s: if capacity did not bind (censored) only s <= K - own report is learned,",
                                       "otherwise s is observed exactly from the curtailed schedule."]),
    ("c=abs(M[t])*K*s/(q[i][t]+s)**2", ["D2/D3 weight learning: c = value of a marginal misreport in interval t (|M| times the allocation",
                                        "slope when capacity binds, else the value of under-reporting at a negative margin)."]),
    ("unused=total([min(K,hon[t])", ["unused = feasible export min(K, truthful capability) not delivered (MWh);",
                                     "distortion = half the absolute reallocation of delivery vs all-truthful clearing (MWh);",
                                     "surplus = margin-weighted delivered export ($), not social welfare."]),
    ("row=[raw,unrec,net,viol", ["Metric order: raw, unrecovered, net, violations, audits, honest alarms, honest owner-windows,",
                                 "unused, distortion, surplus, action changes, certificate, over, under, mixed, compliant audits,",
                                 "sum of audit-probability estimates, gain bound, loose bound."]),
    ("assert design.startswith('optional-') or budget==0", ["The hard budget is spent exactly unless verification is optional."]),
    ("def interval(", ["Mean and normal 95% interval across replications."]),
    ("def campaign(", ["Run every arm of an experiment over `runs` replications; p95 = sorted[ceil(.95 n) - 1];",
                       "contrasts are paired by replication against the reference arm."]),
    ("assert gain(q,5,s,125,50)>=", ["Built-in check: +5 (positive margin) and -5 (negative margin) weakly dominate on the grid."]),
]

lines = SRC.read_text().splitlines(keepends=True)
out = [HEADER]
used = set()
for ln in lines:
    for key, note in NOTES:
        if key in ln:
            assert key not in used, f'substring matched twice: {key}'
            used.add(key)
            ind = ln[:len(ln) - len(ln.lstrip())]
            out += [f'{ind}# {c}\n' for c in note]
    out.append(ln)
missing = [k for k, _ in NOTES if k not in used]
assert not missing, f'unmatched: {missing}'
text = ''.join(out)
assert ast.dump(ast.parse(text)) == ast.dump(ast.parse(SRC.read_text())), 'AST differs'
OUT.write_text(text)
n_comment = sum(1 for l in text.splitlines() if l.lstrip().startswith('#'))
print(f'AST identical to pinned fleet.py; {n_comment} comment lines; wrote {OUT}')
