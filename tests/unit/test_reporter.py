import csv
import json
import tempfile
import unittest

from pathlib import Path

from src.verifier.parser import ParsedResult
from src.verifier.comparator import StateComparator
from src.verifier.reporter import ExperimentReporter


class TestExperimentReporter(unittest.TestCase):

    def setUp(self):

        self.reporter = ExperimentReporter()

        self.herd = ParsedResult(
            tool="herd7",
            test="Example",
            state_count=2,
            states=[{"x": 0}, {"x": 1}],
            observation="Sometimes",
            valid=True,
        )

        self.rmem = ParsedResult(
            tool="rmem",
            test="Example",
            state_count=1,
            states=[{"x": 0}],
            observation="Never",
            valid=True,
        )

        self.comparison = StateComparator().compare(
            self.herd, self.rmem
        )

        self.reporter.add(
            self.comparison,
            self.herd,
            self.rmem,
        )

    def test_summary(self):

        summary = self.reporter.summary()

        self.assertEqual(summary["total_tests"], 1)
        self.assertEqual(summary["valid_comparisons"], 1)
        self.assertEqual(summary["state_disagreements"], 1)
        self.assertEqual(
            summary["observation_disagreements"], 1
        )

    def test_classification(self):

        summary = self.reporter.summary()

        self.assertEqual(
            summary["classifications"]["HERD_SUPERSET"],
            1,
        )

    def test_csv_output(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "report.csv"

            self.reporter.write_csv(path)

            with path.open() as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
            self.assertEqual(
                rows[0]["classification"],
                "HERD_SUPERSET",
            )
            self.assertEqual(rows[0]["herd_only_count"], "1")

    def test_json_output(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "report.json"

            self.reporter.write_json(path)

            data = json.loads(path.read_text())

            self.assertEqual(
                data["summary"]["total_tests"], 1
            )

            self.assertEqual(
                data["experiments"][0]["herd_only_states"],
                [{"x": 1}],
            )

    def test_invalid_comparison(self):

        self.rmem.valid = False
        self.rmem.error = "Execution timed out"

        comparison = StateComparator().compare(
            self.herd, self.rmem
        )

        self.reporter.add(
            comparison, self.herd, self.rmem
        )

        summary = self.reporter.summary()

        self.assertEqual(summary["total_tests"], 2)
        self.assertEqual(summary["invalid_comparisons"], 1)
        self.assertEqual(summary["state_disagreements"], 1)
        self.assertIsNone(
            self.reporter.records[-1]["state_mismatch"]
        )

    def test_empty_report(self):

        reporter = ExperimentReporter()

        self.assertEqual(
            reporter.summary()["total_tests"], 0
        )


if __name__ == "__main__":
    unittest.main()
