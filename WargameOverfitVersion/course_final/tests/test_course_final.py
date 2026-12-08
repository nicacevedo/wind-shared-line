"""Consistency tests for the course_final package (stdlib + numpy + matplotlib only).

Run:  python -m unittest discover -s tests -v      (from course_final/)

They check that (1) saved results meet the reproduction/validity gates reported in the
paper, (2) tables and figures regenerate deterministically from results/, and (3) the
numbers quoted in report_candidate/report.tex equal the values in the saved CSV/JSON files.
Repository tests are separate: A (pytest, 23 tests) and B (unittest) logs are in logs/.
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
TEX = (ROOT / "report_candidate/report.tex").read_text()


def rows(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def jload(p):
    return json.loads(Path(p).read_text())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def in_tex(s):
    return s in TEX


class ReproductionGates(unittest.TestCase):
    def test_benchmark_reproduces_committed_cells(self):
        c = jload((RES / "A_rule_benchmark/analysis/benchmark_checks.json"))
        for cell, r in c["reproduction"].items():
            self.assertEqual(r["days"], 60)
            self.assertLess(r["max_abs_margin_diff_usd"], 1e-6, cell)
            self.assertLess(r["max_abs_overflow_diff_mwh"], 1e-6, cell)
        for cell, r in c["gurobi_crosscheck"].items():
            self.assertLess(r["max_abs_fleet_margin_diff_usd"], 0.05, cell)
        for key, r in c["convergence"].items():
            self.assertEqual(r["nonconverged_days"], 0, key)
            self.assertLessEqual(r["max_unilateral_gain_usd_max"], 1.0, key)
            self.assertEqual(r["min_game_converged_hours_frac"], 1.0, key)
        pc = c["physical_checks"]
        self.assertLess(pc["max_realized_overflow_mwh"], 1e-6)
        self.assertGreater(pc["min_terminal_soc_gap_mwh"], -1e-5)
        self.assertEqual(pc["simultaneous_charge_discharge_hours"], 0)

    def test_learning_matches_published(self):
        c = jload((RES / "A_learning/learning_checks.json"))
        self.assertLess(c["daily_match_max_abs_focal_net"], 1e-9)
        self.assertTrue(c["daily_match_focal_changes"])
        self.assertTrue(c["recognition_matches_published"])
        self.assertLess(c["no_information_rule_max_err"], 1e-12)

    def test_documented_A_rerun_identical(self):
        self.assertIn("byte-identical", (ROOT / "logs/A_documented_rerun.log").read_text())

    def test_exp55_deterministic(self):
        d = RES / "B_exp55"
        self.assertEqual(sha(d / "55-operational-storage-masking_default_run1_H168_T4.dat"),
                         sha(d / "55-operational-storage-masking_default_run2_H168_T4.dat"))

    def test_multigen_reproduces(self):
        for r in rows(RES / "B_multi_generator/reproduction_check.csv"):
            self.assertTrue(r["identical"] == "true" or r["note"].startswith("numerically equal"), r["file"])


class Regeneration(unittest.TestCase):
    def test_tables_and_figure_data_deterministic(self):
        targets = sorted((ROOT / "tables").glob("table*.csv")) + sorted((ROOT / "figures").glob("fig*_data.csv"))
        before = {p.name: sha(p) for p in targets}
        for script in ("tables/make_tables.py", "figures/make_figures.py"):
            subprocess.run([sys.executable, "-I", str(ROOT / script)], check=True, capture_output=True)
        after = {p.name: sha(p) for p in targets}
        self.assertEqual(before, after)


class ReportNumbers(unittest.TestCase):
    def test_dispatch_numbers(self):
        t = {r["policy"]: r for r in rows(ROOT / "tables/table1_dispatch.csv")}
        nash, none, cp = t["D_P_EQ_FULL"], t["D_P_EQ_NONE"], t["C_P"]
        self.assertTrue(in_tex(f"\\${float(nash['margin_minus_rule_mean']):,.0f}/day"))
        self.assertTrue(in_tex(f"\\${float(nash['margin_minus_rule_median']):,.0f})"))
        self.assertTrue(in_tex(f"{int(nash['days_positive_of_60'])} of 60 days"))
        info = float(nash["fleet_margin_usd_day"]) - float(none["fleet_margin_usd_day"])
        cen = float(cp["fleet_margin_usd_day"]) - float(nash["fleet_margin_usd_day"])
        self.assertTrue(in_tex(f"\\${info:,.0f}"))
        self.assertTrue(in_tex(f"\\${cen:,.0f}"))
        comp = {(r["subset"], r["policy"]): r for r in rows(RES / "A_rule_benchmark/analysis/matched_policy_comparison.csv")}
        lo, hi = comp[("all 60 days", "D_P_EQ_NONE")]["margin_minus_D_P_EQ_FULL_boot95"].strip("[]").split(",")
        self.assertTrue(in_tex(f"[{-float(hi):,.0f}, {-float(lo):,.0f}]"))

    def test_learning_numbers(self):
        c = jload((RES / "A_learning/learning_checks.json"))
        self.assertTrue(in_tex(f"{c['recognition_counts']['switch']}/20 switch days"))
        self.assertTrue(in_tex(f"{c['recognition_counts']['fixed']}/20 control days"))
        self.assertTrue(in_tex(f"verified on {c['no_information_hours']} such updates"))
        s = {(r["reference"], r["metric"]): r for r in rows(RES / "A_learning/paired_summary_recomputed.csv")}
        self.assertTrue(in_tex(f"{float(s[('frozen', 'focal_net')]['mean']):.2f}"[1:]))
        self.assertTrue(in_tex(f"{float(s[('frozen', 'focal_changes_total_tol1e-05')]['mean']):.0f} of 480"))

    def test_contested_and_design_numbers(self):
        self.assertTrue(in_tex("24.2\\%"))
        self.assertTrue(in_tex("141 shortfall hours"))
        g = {(r["policy"], r["behavior"]): r for r in rows(RES / "V2_standalone/inspection_generalization.csv")}
        self.assertTrue(in_tex(f"{float(g[('Mixed', 'Myopic')]['cost']):.2f}"))
        self.assertTrue(in_tex(f"{float(g[('Alarm-based', 'Forward-looking')]['cost']):.2f}"))
        pc = {r["scenario"]: r for r in rows(RES / "V2_standalone/paired_cost.csv")}
        m = float(pc["Routine anomaly"]["mean_single_minus_dual"]); n = float(pc["Nominal"]["mean_single_minus_dual"])
        self.assertTrue(in_tex(f"{m - n:.4f}p{n:+.4f}".replace("+", "+").replace("p-", "p-")))
        an = jload((RES / "B_exp55/analysis_default_H168_T4.json"))
        self.assertTrue(in_tex(f"{100 * an['per_week']['components']['power']['mean']:.1f}\\%"))

    def test_no_unverified_page_numbers_for_kiekintveld(self):
        block = TEX[TEX.index("\\bibitem{kiekintveld}"):TEX.index("\\bibitem{repoA}")]
        self.assertIsNone(re.search(r"pages\s+\d", block))


if __name__ == "__main__":
    unittest.main()
