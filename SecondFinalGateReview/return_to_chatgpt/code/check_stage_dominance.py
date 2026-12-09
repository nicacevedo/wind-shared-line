"""Check the no-audit Game 3 stage-game benchmark with the pinned engine's gain function.

Claim checked: without audits, on the nominal action grid {-5, 0, +5} MW per interval, the report
offset equal to +5 when the interval margin is positive and -5 when it is negative weakly dominates
the other offsets for every capability, rival total and capacity used by the engine. The engine's
gain is additive across the two intervals, so per-interval dominance implies dominance of the
joint action ((5,-5) = engine 'nash0' action 7 under nominal margins (50,-15)).
Also checks that, under nominal conditions, iterated strict dominance makes this the unique stage equilibrium.

Usage: python3 -I code/check_stage_dominance.py --pinned code/pinned_B_59fbe09
"""
import argparse, sys

ap = argparse.ArgumentParser(); ap.add_argument('--pinned', required=True); a = ap.parse_args()
sys.path.insert(0, a.pinned)
import fleet as f  # noqa: E402

cases = weak_fail = strict = 0
for M in ((50, -15), (-15, 55), (100, 80)):              # nominal, shift and rare margins
    for K in (125, 90, 65):                               # nominal, shift and rare capacities
        for q in (10, 15, 20, 25, 30):                    # every capability value the engine can draw
            for s in range(0, 400, 5):                    # rival totals on the 5 MW report grid (max 9*30+45)
                for m in M:
                    g = {d: f.gain(q, d, s, K, m) for d in (-5, 0, 5)}
                    best = 5 if m > 0 else -5
                    cases += 1
                    weak_fail += any(g[best] < g[d] - 1e-12 for d in g)
                    strict += all(g[best] > g[d] + 1e-12 for d in g if d != best)
print(f'cases {cases}; weak-dominance failures {weak_fail}; strictly better than both alternatives in {strict}')
print(f"engine nash0 action = A[7] = {f.A[7]}; nominal margins = (50, -15)")

# Uniqueness under nominal conditions (K=125, margins (50,-15)) by iterated strict dominance.
# Engine capabilities: owner i has base b_i = 10+5*(i%3) and draws q_i in {b_i, b_i+5} (fleet.episode), so the
# truthful total is at least sum(b_i) = 145 > 125. (1) Negative-margin interval: -5 strictly beats 0 and +5 for
# every q and rival total. (2) Positive-margin interval: -5 is strictly worse than 0 for every q and rival total,
# so it is eliminated. (3) After (2) every rival reports at least its capability in the positive interval, so the
# rival total s lies in [145-b_i, 145-b_i+90]; there +5 must strictly beat 0.
N, K, (mpos, mneg) = f.N, 125, (50, -15)
base = [10 + 5 * (i % 3) for i in range(N)]
assert sum(base) == 145 and N == 10
u1 = all(f.gain(q, -5, s, K, mneg) > max(f.gain(q, d, s, K, mneg) for d in (0, 5)) + 1e-12 for q in range(10, 26, 5) for s in range(0, 400, 5))
u2 = all(f.gain(q, -5, s, K, mpos) < f.gain(q, 0, s, K, mpos) - 1e-12 for q in range(10, 26, 5) for s in range(0, 400, 5))
u3 = all(f.gain(q, 5, s, K, mpos) > f.gain(q, 0, s, K, mpos) + 1e-12
         for i in range(N) for q in (base[i], base[i] + 5) for s in range(145 - base[i], 145 - base[i] + 91, 5))
print(f'nominal uniqueness: (1) -5 strictly best in negative-margin interval: {u1}; (2) -5 strictly dominated in '
      f'positive-margin interval: {u2}; (3) +5 strictly beats 0 once -5 is eliminated: {u3}')
print('=> unique no-audit stage equilibrium under nominal conditions: every owner reports (+5, -5)' if u1 and u2 and u3 else '=> uniqueness NOT established')
sys.exit(1 if weak_fail or not (u1 and u2 and u3) else 0)
