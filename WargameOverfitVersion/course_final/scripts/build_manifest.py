"""Write course_final/run_manifest.json: commits, environments, input/output SHA-256, seeds, commands.

Usage: python build_manifest.py --a-pin DIR --b-clone DIR [--b-ops DIR] [--py-a PY] [--py-fig PY] [--py-b PY]
Commands, exit codes and start times are transcribed from logs/ (each entry names its log).
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path

CF = Path(__file__).resolve().parents[1]

COMMANDS = [
    # id, environment, cwd, command, exit, started_utc (None -> log mtime), wall_s, log
    ("A_tests", "py-a", "A@2c542f3", "python -m pytest -q", 0, None, 33, "A_pytest_venv313.log"),
    ("A_rule_benchmark_highs", "py-a", "course_final", "python -I scripts/A_matched_benchmark.py --upstream $A_PIN --out results/A_rule_benchmark/highs --workers 4", 0, "2026-12-08T20:41:02Z", 63, "A_matched_benchmark.log"),
    ("A_rule_benchmark_gurobi", "py-a", "course_final", "python -I scripts/A_matched_benchmark.py --upstream $A_PIN --out results/A_rule_benchmark/gurobi_crosscheck --workers 4 --solver GUROBI", 0, None, 67, "A_matched_benchmark.log"),
    ("A_benchmark_analysis", "py-a", "course_final", "python -I scripts/A_benchmark_analysis.py --bench results/A_rule_benchmark --committed $A_PIN/results/coordination_information/daily.csv --out results/A_rule_benchmark/analysis", 0, None, None, "A_benchmark_analysis.log"),
    ("A_learning_analysis", "py-a", "course_final", "python -I scripts/A_learning_analysis.py --upstream $A_PIN --out results/A_learning", 0, None, None, "A_learning_analysis.log"),
    ("A_rerun_opponent_learning", "py-a", "A@2c542f3 clone", "python code/scripts/opponent_learning.py", 0, "2026-12-08T20:45:09Z", 30, "A_documented_rerun.log"),
    ("A_rerun_strategic_violations", "py-a", "A@2c542f3 clone", "python code/scripts/strategic_violations.py", 0, "2026-12-08T20:45:39Z", 74, "A_documented_rerun.log"),
    ("A_rerun_violation_summary", "py-a", "A@2c542f3 clone", "python code/scripts/violation_summary.py", 0, "2026-12-08T20:46:53Z", 0, "A_documented_rerun.log"),
    ("A_rerun_monitor_records", "py-a", "A@2c542f3 clone", "python code/scripts/monitor_records.py", 0, "2026-12-08T20:46:53Z", 12, "A_documented_rerun.log"),
    ("A_smoke", "py-a", "course_final", "python -I scripts/A_matched_benchmark.py --upstream $A_PIN --out $TMP/smoke --limit 2 --workers 2", 0, "2026-12-08T21:05:28Z", 9, "smoke_A_matched_benchmark.log"),
    ("B_tests", "py-b", "B@eb7beea clone", "python -m unittest discover -s tests", 1, "2026-12-08T20:36:00Z", 31, "B_unittest.log"),
    ("B_prepare", "py-b", "B@eb7beea clone", "WARGAME_UPSTREAM=$A_PIN python historical/prepare.py --mode cached", 0, "2026-12-08T20:36:25Z", None, "B_prepare.log"),
    ("B_experiments_24_25_39_41_44_45", "py-b", "B@eb7beea clone", "python scripts/B_runners/run_B.py  (6 experiments, --runs 100 --seed 20261207)", 0, "2026-12-08T20:37:02Z", 7, "B_runs.log"),
    ("B_exp55_tests", "py-b", "B@3460693 export", "python -m unittest tests.test_operational -v", 0, None, 1, "B_exp55_unittest.log"),
    ("B_exp55_runs", "py-b", "B@3460693 export", "python scripts/B_runners/b_exp55_runner.py  (default x2, T=1/8/24; --runs 100 --draws 100 --seed 20261207)", 0, "2026-12-08T20:36:53Z", 15, "B_exp55_runs.log"),
    ("B_exp55_analysis", "py-b", "course_final", "python scripts/B_runners/b_exp55_analyze.py", 0, None, None, "B_exp55_analysis.log"),
    ("B_multigen", "node 22", "B@eb7beea clone", "bash scripts/B_runners/run_B_multigen.sh  (6 node scripts; gnuplot steps skipped)", 0, "2026-12-08T20:36:48Z", 54, "B_multigen_runs.log"),
    ("V2_standalone", "py-fig", "course_final/scripts/v2_standalone", "nominal_benchmark.py --runs 60 --seed 6974; defensive_stress.py --runs 1000 --seed 6974; inspection_check.py; inspection_generalization.py; verify_bundle.py; make_figure.py", 0, "2026-12-08T20:37:19Z", 22, "V2_rerun.log"),
    ("figures", "py-fig", "course_final/figures", "python -I make_figures.py", 0, None, None, None),
    ("tables", "py-fig", "course_final/tables", "python -I make_tables.py", 0, None, None, None),
    ("course_tests", "py-fig", "course_final", "python -m unittest discover -s tests -v", 0, None, 1, "course_final_tests.log"),
    ("report_compile", "tectonic 0.17.0", "course_final/report_candidate", "tectonic -X compile report.tex", 0, None, None, "report_compile.log"),
]

SEEDS = {"bootstrap_over_days (A analyses, tables)": 6974, "B historical and synthetic experiments": 20261207,
         "B experiment 55": 20261207, "B multi_generator": 20261208, "V2 standalone studies": 6974}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(path, *args):
    try:
        return subprocess.check_output(["git", "-C", str(path), *args], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def freeze(py):
    if not py:
        return None
    try:
        v = subprocess.check_output([py, "-V"], text=True).strip()
        pk = subprocess.check_output([py, "-m", "pip", "freeze"], text=True, stderr=subprocess.DEVNULL).split()
        return {"python": v, "packages": pk}
    except Exception as e:
        return {"error": str(e)}


def tree(base, patterns=("**/*",)):
    out = {}
    for pat in patterns:
        for p in sorted(base.glob(pat)):
            if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts:
                out[str(p.relative_to(CF))] = {"sha256": sha(p), "bytes": p.stat().st_size}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a-pin", type=Path, required=True); ap.add_argument("--b-clone", type=Path, required=True)
    ap.add_argument("--b-ops", type=Path); ap.add_argument("--py-a"); ap.add_argument("--py-fig"); ap.add_argument("--py-b")
    a = ap.parse_args()
    logs = CF / "logs"
    cmds = []
    for cid, env, cwd, cmd, rc, start, wall, log in COMMANDS:
        if start is None and log and (logs / log).exists():
            start = dt.datetime.fromtimestamp((logs / log).stat().st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + " (log mtime)"
        cmds.append(dict(id=cid, environment=env, cwd=cwd, command=cmd, exit_code=rc, started_utc=start,
                         wall_seconds=wall, log=f"logs/{log}" if log else None))
    inputs = {}
    for p in sorted((a.a_pin / "data/processed").glob("*")):
        if p.is_file():
            inputs[f"A:data/processed/{p.name}"] = sha(p)
    for p in sorted((a.b_clone / "results/historical/baseline").glob("*")):
        if p.is_file():
            inputs[f"B:results/historical/baseline/{p.name} (prepared from A@2c542f3, mode=cached)"] = sha(p)
    m = dict(
        generated_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        commits=dict(
            repo_A=dict(remote="alcohol-freeWhisky/colocated-wind-storage-wargame", ref="origin/main",
                        commit=git(a.a_pin, "rev-parse", "HEAD")),
            repo_B=dict(remote="subhamsaha1997/wargame", ref="origin/main", commit=git(a.b_clone, "rev-parse", "HEAD")),
            repo_B_operational_storage=dict(ref="origin/paper/operational-storage",
                                            commit="3460693dc81741f0129da4a4f4d7b0320a566549",
                                            note="exported tree (no .git); commit recorded in results/B_exp55/runs.json"),
            local_checkouts_not_used=dict(
                note="The user's working copies were not modified. Their HEADs differ from the pins.",
                colocated=git(CF.parents[1] / "colocated-wind-storage-wargame", "rev-parse", "HEAD"),
                wargame=git(CF.parents[1] / "wargame", "rev-parse", "HEAD")),
        ),
        environments={"py-a": freeze(a.py_a), "py-fig": freeze(a.py_fig), "py-b": freeze(a.py_b),
                      "node": subprocess.check_output(["node", "-v"], text=True).strip(),
                      "tectonic": subprocess.check_output(["tectonic", "--version"], text=True).strip()},
        seeds=SEEDS,
        commands=cmds,
        known_failures=["B unittest: 3 plotting tests in test_makefile.py fail at the make figure step (known, gnuplot/plotter absent); 28/31 pass.",
                        "gnuplot not installed: B multi_generator .gp figure steps skipped (data files produced)."],
        inputs_sha256=inputs,
        outputs_sha256={**tree(CF / "results"), **tree(CF / "figures"), **tree(CF / "tables"),
                        **tree(CF / "report_candidate", ("report.tex", "report.pdf"))},
    )
    (CF / "run_manifest.json").write_text(json.dumps(m, indent=1) + "\n")
    print("wrote run_manifest.json:", len(m["outputs_sha256"]), "outputs,", len(inputs), "inputs,", len(cmds), "commands")


if __name__ == "__main__":
    main()
