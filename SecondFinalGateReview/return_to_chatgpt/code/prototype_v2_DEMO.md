# Prototype demonstration for the 12-minute presentation

About 2 minutes of live terminal time, three commands. Run `bash run_smoke.sh` beforehand so that `smoke_out/venvA` exists. Then, from the archive root:

```sh
PY=smoke_out/venvA/bin/python
mkdir -p demo
```

## 1. Game 1: one day of strategic dispatch and learning (about 1 s)

```sh
$PY -I course_package/scripts/demo_trace.py --day 2025-04-15 --regime switch
```

What to point out (values printed for 15 April 2025):

* **Part 1: ε-Nash dispatch, five owners, K = 156.95 MW.** Requests sit exactly at the connection limit overnight (hours 1–7). Requests exceed K at hour 0 and in the evening wind peak (hours 21–23: 183–210 MW), which is the attempted overflow that the shared charge prices. The fleet charges overnight, discharges into the evening price peak (hours 19–20, $76–83/MWh), and ends the day at its initial SOC of 56.90 MWh. Fleet operating margin is $96,359.19.
* **Part 2: the focal owner's belief that the largest rival changed its rule (regime "switch", rival changes at noon).** Hours 0–5: the two candidate rival models predict the same aggregate, so even exact observations leave the belief at 0.500. Hour 6: an exact (curtailed) observation moves it to 0.958, before the switch. Hours 7–20 give only bounds (full acceptance), so the belief decays toward 0.5 by b − .5 → .96(b − .5): 0.958, 0.940, 0.922 and so on. The evening exact observations at hours 21–23 move it again, ending at 0.794. This is the report's section e point: settlements are weakly informative, and an uninformative belief can stabilize without discovering the rival's type.

## 2. Game 3: the defense comparison behind Figure 1 (about 1 s each)

```sh
$PY -I examples/fleet_episode.py --policy belief --defense D0 --scenario stationary --reps 100 --out demo/d0
$PY -I examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 100 --out demo/d2
```

Ten belief-learning owners, 50 windows, 50 audits, fine $1,200, the same 100 paired seeds as experiment 74. Expected output:

* D0 (binary alarm): mean unrecovered gain $32,082/episode, violation rate 49.0%.
* D2 (learned weights): $26,278/episode, 41.7%: an 18.1% reduction with the same 50 audits.

Open `demo/d2/trace.csv` to show the per-window record (unrecovered gain, violating owners, audits). Other controls: `--scenario shift|noise|rare|holdout`, `--defense D1|D3|uniform`, `--policy q` (action-value learner), `--budget`, `--fine`.

## 3. Evidence check (about 2 s)

```sh
$PY -I verification/scripts/verify_claims.py --cf course_package --a repos/A_2c542f3 --a-w1 repos/A_e98a794 \
    --b59 repos/B_59fbe09 --b55 repos/B_3460693 --logs verification/logs/runs --evidence verification/evidence \
    --fig-csv report/fleet74_paired.csv --out demo/claims.csv
```

This prints `116 claim rows; 116 pass; 0 mismatch`. Each number in the report is recomputed from its saved source record.

## 4. Optional: one owner's decisions, and the defender switch (about 1 s)

```sh
$PY -I gate2/code/write_example_action_logs.py --pinned repos/B_59fbe09/simulation/multi-generator --out demo/actions
```

Open `demo/actions/B74_stationary_D2_belief_rep0_owners.csv` and filter one owner. It shows each window's capability, report offsets, whether the owner was audited, the sanction, and its audit-probability estimate rising after audits. Figures `gate2/results/figures/L1_B72_within_episode.pdf` and `L2_B77_switch.pdf` show the learning path and the identical pre-switch histories.

## If something fails live

Show the saved outputs instead: `smoke_out/3_demo_trace.log`, `smoke_out/fleet_episode/`, `verification/claims_verified.csv` and `report/fleet_paired.pdf`. For the slides, use `gate2/results/figures/L1_B72_within_episode.pdf` (learning within one 100-window episode) and `gate2/results/figures/L2_B77_switch.pdf`. `slides_assets/b72_learning.pdf` shows B72's whole-episode rates at 20, 50 and 100 windows; those runs are prefixes of one learning path (gate2 L1).

Note: `course_package/COURSE_README.md` says that before noon exact observations leave the belief at 0.5. The 15 April trace above shows one exception (hour 6). Use the description in this file.
