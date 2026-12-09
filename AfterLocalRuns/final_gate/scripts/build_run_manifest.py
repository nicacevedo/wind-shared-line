"""Assemble final_gate/run_manifest.json from the run-log headers and the evidence tables.

Each log in logs/runs/ starts with '## CMD:', '## CWD:' (with HEAD commit) and '## START:' lines and ends with
'## EXIT:' and '## DURATION_S:'. This script copies those fields verbatim; nothing is typed by hand except
the role/evidence annotations in RUNS below.

Usage: python -I scripts/build_run_manifest.py   (from final_gate/)
"""
import csv, json, re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
LOGS = HERE / "logs/runs"

COMMITS = {
    "A_dispatch": ("alcohol-freeWhisky/colocated-wind-storage-wargame", "2c542f3d733c2d76a79e57013b801dced9c2a47c", "public"),
    "A_workshop1_archive": ("alcohol-freeWhisky/colocated-wind-storage-wargame", "e98a794ae22c13500390699804d2a2fae5731042", "public"),
    "B_historical": ("subhamsaha1997/wargame", "eb7beeaf015ac673aab0f662ceb4ab32eb7376f4", "public"),
    "B_exp55": ("subhamsaha1997/wargame (branch paper/operational-storage)", "3460693dc81741f0129da4a4f4d7b0320a566549", "public"),
    "B_fleet": ("subhamsaha1997/wargame", "59fbe095119364b793e1398a83d5b1603a4d66af", "public"),
    "C_course_package": ("nicacevedo/wind-shared-line, WargameOverfitVersion/course_final", "a79cdc0 (unchanged at 4cf4701)", "private; copied verbatim into the prototype archive"),
}

# log stem -> (role, evidence type, seeds, compared with)
RUNS = {
    "A_pytest": ("A unit tests", "rerun", None, "23 passed expected"),
    "A_rerun_coordination_information": ("A documented script", "rerun", "config/base.yaml", "git status: committed results unchanged"),
    "A_rerun_opponent_learning": ("A documented script", "rerun", "config/base.yaml", "git status: committed results unchanged"),
    "A_rerun_strategic_violations": ("A documented script", "rerun", "config/base.yaml", "git status: committed results unchanged"),
    "A_rerun_violation_summary": ("A documented script", "rerun", None, "git status: committed results unchanged"),
    "A_rerun_monitor_records": ("A documented script", "rerun", None, "git status: committed results unchanged"),
    "C_smoke_A_matched_benchmark": ("Game 1 smoke (2 days x 4 policies)", "rerun", None, "first 2 days of saved 60-day run"),
    "C_rerun_A_matched_benchmark_highs": ("Game 1 60-day matched benchmark (HiGHS)", "rerun", None, "course_final/results/A_rule_benchmark/highs"),
    "C_rerun_A_matched_benchmark_gurobi": ("Game 1 Gurobi cross-check", "rerun", None, "course_final/results/A_rule_benchmark/gurobi_crosscheck"),
    "C_rerun_A_benchmark_analysis": ("Game 1 paired statistics and checks", "rerun", "bootstrap rng 6974, 10,000 draws", "course_final/results/A_rule_benchmark/analysis"),
    "C_rerun_A_learning_analysis": ("Game 1 learning reanalysis", "rerun", "bootstrap rng 6974", "course_final/results/A_learning"),
    "C_demo_trace": ("Demonstration trace", "rerun", None, None),
    "C_course_final_tests": ("Course-package tests (10)", "rerun", None, "report_candidate numbers and saved files"),
    "Beb_prepare": ("Game 2 adapter (reads A @ 2c542f3, verifies commit and hashes)", "rerun", None, "manifest verified=True"),
    "Beb_39-historical-strategic-response": ("Game 2 experiment 39", "rerun", "20261207, 100 runs", "course_final/results/B_historical (sha256)"),
    "Beb_41-historical-sequential-budget": ("Game 2 experiment 41", "rerun", "20261207, 100 runs", "course_final/results/B_historical (sha256)"),
    "Beb_45-historical-monitor-design": ("Game 2 experiment 45", "rerun", "20261207, 100 runs", "course_final/results/B_historical (sha256)"),
    "Beb_unittest": ("B regression tests at eb7beea", "rerun (FAILED: 3 plotting errors)", None, None),
    "B55_rerun_from_bundle": ("Experiment 55 observation designs, run from the prototype archive", "rerun", "20261207, 100 runs x 100 draws", "course_final/results/B_exp55"),
    "B59_check_repository": ("B tools/check-repository.py", "rerun", None, None),
    "B59_python_checks": ("B simulation/multi-generator/python_checks.py", "rerun", None, None),
    "B59_unittest": ("B regression tests at 59fbe09", "rerun (FAILED: 3 plotting errors)", None, None),
    "B59_rerun_64-multi-stage-games": ("Controlled benchmark 64", "rerun", "documented default 20261208", "B results/64-*.dat and check-baselines fingerprint"),
    "B59_rerun_65-multi-censored-learning": ("Controlled benchmark 65", "rerun", "documented default 20261208", "B results/65-*.dat and check-baselines fingerprint"),
    "B59_rerun_66-multi-repeated-learning": ("Controlled benchmark 66", "rerun", "documented default 20261208", "B results/66-*.dat and check-baselines fingerprint"),
    "B59_rerun_fleet_71_78": ("Fleet experiments 71-78", "rerun", "20261210; 100 runs (71-77), 50 (78)", "check-baselines fingerprints and committed summary JSON"),
    "B59_rerun_74": ("Fleet experiment 74 (single rerun)", "rerun", "20261210, 100 runs", "check-baselines fingerprint"),
}


def header(path):
    t = path.read_text(errors="replace")
    g = lambda k: (re.search(rf"^## {k}:\s*(.*)$", t, re.M) or [None, None])[1]  # noqa: E731
    cwd = g("CWD") or ""
    head = re.search(r"HEAD=([0-9a-f]{40})", cwd)
    return dict(command=g("CMD"), cwd=cwd.split(" HEAD=")[0] or None, head=head.group(1) if head else None,
                start=g("START"), exit_code=int(g("EXIT")) if g("EXIT") not in (None, "") else None,
                duration_s=int(g("DURATION_S")) if g("DURATION_S") not in (None, "") else None)


def read(p):
    return (HERE / p).read_text().strip() if (HERE / p).exists() else None


def main():
    runs = []
    for stem, (role, ev, seeds, cmp_) in RUNS.items():
        p = LOGS / f"{stem}.log"
        h = header(p)
        # Source commits for logs whose header has no HEAD line, taken from the runner scripts in scripts/gate_runners/.
        if not h["head"]:
            h["head"] = {"A_": "2c542f3d733c2d76a79e57013b801dced9c2a47c (run_A_checks.sh: cd <scratch>/wt/A_2c542f3)",
                         "C_": "C a79cdc0 scripts, upstream A 2c542f3d733c2d76a79e57013b801dced9c2a47c (run_C_checks.sh)",
                         "B59_": "59fbe095119364b793e1398a83d5b1603a4d66af (run_B_checks.sh: cd <scratch>/wt/B_59fbe09)",
                         "B55_": "B 3460693dc81741f0129da4a4f4d7b0320a566549 and C a79cdc0, from the unpacked prototype archive",
                         }[next(k for k in ("A_", "C_", "B59_", "B55_") if stem.startswith(k))]
        env = "PYTHONPATH=code (exported by scripts/gate_runners/run_A_checks.sh; not echoed in the CMD line)" if stem.startswith("A_") else None
        runs.append(dict(id=stem, role=role, evidence=ev, seeds=seeds, compared_with=cmp_, env=env, log=f"logs/runs/{stem}.log", **h))
    for p in sorted(LOGS.glob("*.log")):
        if p.stem not in RUNS:
            raise SystemExit(f"unannotated log {p.name}")
    comparisons = {}
    for name in ("reruns_vs_saved.csv", "b_reruns_vs_saved.csv"):
        rows = list(csv.DictReader(open(HERE / "evidence" / name)))
        comparisons[name] = dict(rows=len(rows), statuses=sorted({r["status"] for r in rows}))
    verify = (HERE / "logs/verify_claims.log").read_text()
    m = re.search(r"(\d+) claim rows; (\d+) pass; (\d+) mismatch", verify)
    manifest = dict(
        generated=datetime.now().astimezone().isoformat(timespec="seconds"),
        purpose="Final evidence gate: claim-level verification and reproducibility of the Wargame final report",
        system=read("evidence/env/system.txt"),
        environments=dict(
            venvA=dict(python="3.13.18", packages="evidence/env/pip_freeze_venvA.txt",
                       note="identical to course_final/env/requirements_A_py313.txt; used for A, C scripts, B experiments 55 and verification"),
            venvB=dict(python="3.13.18", packages="evidence/env/pip_freeze_venvB.txt",
                       note="B requirements.txt (numpy, scipy); used for B experiments 39/41/45, 64-66, 71-78 and B tests"),
            venvF=dict(python="3.13.18", packages="evidence/env/pip_freeze_venvF.txt",
                       note="course_final/env/requirements_figures_py313.txt plus PDF inspection tools added in this gate "
                            "(pymupdf, pypdf, PyYAML); the fresh-environment smoke test used the pinned list alone"),
            interpreter="conda-based Python 3.13.18 used to create the venvs"),
        sources=COMMITS,
        dirty_state=dict(
            A_after_reruns=read("logs/runs/A_git_status_after_rerun.txt"),
            B59_after_reruns=read("logs/runs/B59_git_status_after.txt"),
            note="'## HEAD (no branch)' only: no tracked file changed. Reruns wrote to scratch folders, except A's "
                 "documented scripts, which rewrite their committed results in place (verified unchanged)."),
        runner_scripts="scripts/gate_runners/ (the shell scripts that produced logs/runs/, with local paths replaced by <scratch>/<workspace>)",
        runs=runs,
        failed_checks=[
            dict(check="B unittest at eb7beea and 59fbe09", result="3 errors in test_makefile.test_plotting_backends",
                 cause="make figure step: 'Expected one dataset for 56-canonical-directional-weights; found 0' "
                       "(dataset absent from a clean checkout; GNU Make 3.81)", affects_reported_numbers=False),
            dict(check="FERC reference URL", result="HTTP 403 to automated requests",
                 cause="site blocks automated clients; recorded as manually rechecked in the baseline FINAL_AUDIT.md",
                 affects_reported_numbers=False),
        ],
        comparisons=comparisons,
        claim_verification=dict(rows=int(m.group(1)), passed=int(m.group(2)), mismatched=int(m.group(3)),
                                table="claims_verified.csv", log="logs/verify_claims.log"),
        smoke_test=dict(script="prototype/run_smoke.sh", log="logs/smoke_fresh_env.log"),
        report_build=dict(engine=(read("logs/tectonic_version.txt") or "Tectonic"), builds=2,
                          logs=["logs/report_build1_tectonic.log", "logs/report_build2_tectonic.log", "logs/report_latex.log"],
                          page_check="logs/report_pages.txt"),
    )
    (HERE / "run_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"run_manifest.json: {len(runs)} runs, claims {m.group(2)}/{m.group(1)} pass")


if __name__ == "__main__":
    main()
