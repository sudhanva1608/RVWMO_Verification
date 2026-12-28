
import sys
import unittest

from src.verifier.runner import ToolRunner


class TestToolRunner(unittest.TestCase):

    def test_successful_execution(self):
        runner = ToolRunner(timeout=5)

        result = runner.run(
            "python",
            [sys.executable, "-c", "print('RVWMO')"],
            "success_test",
        )

        self.assertTrue(result.success)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "RVWMO")

    def test_failed_execution(self):
        runner = ToolRunner(timeout=5)

        result = runner.run(
            "python",
            [sys.executable, "-c", "raise SystemExit(1)"],
            "failure_test",
        )

        self.assertFalse(result.success)
        self.assertEqual(result.returncode, 1)

    def test_timeout(self):
        runner = ToolRunner(timeout=1)

        result = runner.run(
            "python",
            [sys.executable, "-c", "import time; time.sleep(10)"],
            "timeout_test",
        )

        self.assertTrue(result.timed_out)
        self.assertFalse(result.success)

    def test_missing_executable(self):
        runner = ToolRunner(timeout=5)

        result = runner.run(
            "missing",
            ["/nonexistent/rvwmo_tool"],
            "missing_tool_test",
        )

        self.assertFalse(result.success)
        self.assertIsNotNone(result.error)

    def test_stderr_capture(self):
        runner = ToolRunner(timeout=5)

        result = runner.run(
            "python",
            [
                sys.executable,
                "-c",
                "import sys; print('warning', file=sys.stderr)",
            ],
            "stderr_test",
        )

        self.assertTrue(result.success)
        self.assertEqual(result.stderr.strip(), "warning")

    def test_runtime_measurement(self):
        runner = ToolRunner(timeout=5)

        result = runner.run(
            "python",
            [sys.executable, "-c", "import time; time.sleep(0.1)"],
            "runtime_test",
        )

        self.assertTrue(result.success)
        self.assertGreaterEqual(result.runtime, 0.1)


if __name__ == "__main__":
    unittest.main()
