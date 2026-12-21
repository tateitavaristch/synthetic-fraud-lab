import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from synthetic_fraud_lab.cli import main
from synthetic_fraud_lab.evaluator import evaluate, score_case
from synthetic_fraud_lab.generator import generate
from synthetic_fraud_lab.io import (
    cases_from_csv,
    cases_from_json,
    cases_to_csv,
    cases_to_json,
    read_cases,
    write_cases,
)
from synthetic_fraud_lab.scenarios import SCENARIOS, scenario_cases


class TestEvaluator(unittest.TestCase):
    def test_score_bounds_and_reasons(self):
        for case in generate(2000, seed=42):
            verdict = score_case(case)
            self.assertTrue(0 <= verdict.score <= 100)
            if verdict.flagged:
                self.assertTrue(verdict.reasons)

    def test_rules_beat_chance_on_lab_data(self):
        report = evaluate(generate(20000, seed=42, fraud_rate=0.30))
        self.assertGreater(report["recall"], 0.40)
        self.assertGreater(report["precision"], 0.70)
        self.assertLess(report["false_positive_rate"], 0.10)

    def test_confusion_matrix_adds_up(self):
        cases = generate(3000, seed=42)
        report = evaluate(cases)
        c = report["confusion"]
        self.assertEqual(c["tp"] + c["fp"] + c["tn"] + c["fn"], len(cases))
        self.assertEqual(report["total"], len(cases))

    def test_per_typology_rates_present(self):
        report = evaluate(generate(10000, seed=42, fraud_rate=0.5))
        self.assertIn("legitimate", report["per_typology_flag_rate"])
        # Card testing has the sharpest signal pattern; it should be
        # flagged far more often than legitimate cases.
        rates = report["per_typology_flag_rate"]
        self.assertGreater(rates["card_testing"]["rate"],
                           rates["legitimate"]["rate"] + 0.3)

    def test_higher_threshold_flags_less(self):
        cases = generate(5000, seed=42)
        low = evaluate(cases, threshold=30)["confusion"]
        high = evaluate(cases, threshold=80)["confusion"]
        self.assertGreaterEqual(low["tp"] + low["fp"], high["tp"] + high["fp"])


class TestIO(unittest.TestCase):
    def test_json_round_trip(self):
        cases = generate(300, seed=42)
        self.assertEqual(cases_from_json(cases_to_json(cases)), cases)

    def test_csv_round_trip(self):
        cases = generate(300, seed=42)
        self.assertEqual(cases_from_csv(cases_to_csv(cases)), cases)

    def test_write_and_read_files(self):
        cases = generate(100, seed=42)
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("cases.json", "cases.csv"):
                path = write_cases(cases, Path(tmp) / name)
                self.assertEqual(read_cases(path), cases)


class TestScenarios(unittest.TestCase):
    def test_three_documented_scenarios(self):
        self.assertEqual(len(SCENARIOS), 3)
        for scenario in SCENARIOS.values():
            self.assertTrue(scenario.observable_signals_pt)
            self.assertTrue(scenario.defensive_controls_pt)
            self.assertIn("https://sumsub.com/", scenario.source)

    def test_scenario_cases_only_use_its_typologies(self):
        for slug, scenario in SCENARIOS.items():
            cases = scenario_cases(slug, n=1000, seed=7, fraud_rate=1.0)
            self.assertTrue(
                all(c.typology in scenario.typologies for c in cases), slug)

    def test_unknown_scenario_raises(self):
        with self.assertRaises(ValueError):
            scenario_cases("nao-existe")


class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_generate_json_to_stdout(self):
        code, out = self.run_cli(["generate", "--n", "50", "--seed", "42"])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 50)

    def test_generate_csv_to_file_and_evaluate_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "cases.csv")
            code, _ = self.run_cli(
                ["generate", "--n", "500", "--seed", "42",
                 "--format", "csv", "--out", path])
            self.assertEqual(code, 0)
            code, out = self.run_cli(["evaluate", "--input", path])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["total"], 500)

    def test_evaluate_generates_when_no_input(self):
        code, out = self.run_cli(["evaluate", "--n", "2000", "--seed", "42"])
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertIn("precision", report)
        self.assertIn("recall", report)

    def test_scenario_list_and_detail(self):
        code, out = self.run_cli(["scenario", "--list"])
        self.assertEqual(code, 0)
        for slug in SCENARIOS:
            self.assertIn(slug, out)
        code, out = self.run_cli(
            ["scenario", "ato-com-teste-de-cartao", "--n", "500"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload["defensive_controls"])
        self.assertIn("reference_rules_evaluation", payload)

    def test_explain_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "cases.json")
            write_cases(generate(500, seed=42, fraud_rate=0.5), path)
            code, out = self.run_cli(
                ["explain", "--input", path, "--only-flagged", "--limit", "5"])
            self.assertEqual(code, 0)
            self.assertIn("score=", out)


if __name__ == "__main__":
    unittest.main()
