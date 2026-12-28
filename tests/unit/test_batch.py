"""Unit tests for resumable batch verification."""

import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from src.verifier.batch import BatchVerifier
from src.verifier.parser import ParsedResult
from src.verifier.runner import ExecutionResult


class TestBatchVerifier(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)
        self.test = self.root / "sample.litmus"
        self.test.write_text("Sample litmus test")

        self.batch = BatchVerifier(
            output_dir=self.root / "output",
            timeout=60,
        )

        self.executions = {
            tool: ExecutionResult(
                tool=tool,
                test="sample",
                command=[tool],
                returncode=0,
                stdout="Sample output",
                stderr="",
                runtime=0.1,
            )
            for tool in ("herd7", "rmem")
        }

        self.verify = patch.object(
            self.batch.tools,
            "verify",
            return_value=self.executions,
        ).start()

        self.addCleanup(patch.stopall)

        self.parse = patch.object(
            self.batch.parser,
            "parse",
            side_effect=self.mock_parse,
        ).start()

    @staticmethod
    def mock_parse(execution):

        return ParsedResult(
            tool=execution.tool,
            test="sample",
            state_count=1,
            states=[{"0:x1": 0}],
            observation="Never",
            negative=1,
            valid=True,
        )

    def checkpoint(self):

        return (
            self.batch.checkpoint_dir
            / f"{self.batch.test_id(self.test)}.json"
        )

    def test_fresh_execution(self):

        herd, rmem, cached = self.batch.run_test(
            self.test
        )

        self.assertFalse(cached)
        self.assertTrue(herd.valid)
        self.assertTrue(rmem.valid)
        self.assertTrue(self.checkpoint().exists())

    def test_checkpoint_resume(self):

        self.batch.run_test(self.test)

        _, _, cached = self.batch.run_test(self.test)

        self.assertTrue(cached)
        self.assertEqual(self.verify.call_count, 1)

    def test_changed_test_content(self):

        self.batch.run_test(self.test)

        self.test.write_text("Modified litmus test")

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_changed_configuration(self):

        self.batch.run_test(self.test)

        self.batch.config_hash = "modified-config"

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_changed_timeout(self):

        self.batch.run_test(self.test)

        self.batch.timeout = 120

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_invalid_checkpoint(self):

        self.batch.run_test(self.test)

        saved = json.loads(
            self.checkpoint().read_text()
        )

        saved["rmem"]["valid"] = False

        self.checkpoint().write_text(
            json.dumps(saved)
        )

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_corrupted_checkpoint(self):

        self.batch.run_test(self.test)

        self.checkpoint().write_text("invalid JSON")

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_resume_disabled(self):

        self.batch.run_test(self.test)

        self.batch.resume = False

        _, _, cached = self.batch.run_test(self.test)

        self.assertFalse(cached)
        self.assertEqual(self.verify.call_count, 2)

    def test_raw_log_preservation(self):

        self.batch.run_test(self.test)

        files = list(
            self.batch.log_dir.glob("*")
        )

        self.assertEqual(len(files), 6)

    def test_batch_reporting(self):

        summary = self.batch.run([self.test])

        self.assertEqual(summary["total_tests"], 1)
        self.assertEqual(summary["valid_comparisons"], 1)

        for name in (
            "comparison.csv",
            "comparison.json",
            "summary.json",
        ):

            self.assertTrue(
                (self.batch.output_dir / name).exists()
            )


if __name__ == "__main__":
    unittest.main()
