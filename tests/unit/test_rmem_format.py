"""Regression tests for rmem output formatting."""

import unittest

from src.verifier.parser import OutputParser
from src.verifier.runner import ExecutionResult


class TestRmemFormat(unittest.TestCase):

    def parse(self, rows, count, observation):

        output = (
            "Test sample Allowed\n"
            f"States {count}\n"
            + "\n".join(rows)
            + "\nUnhandled exceptions 0\n"
            + f"Observation sample {observation}\n"
            + "Runtime: 0.1 sec\n"
        )

        execution = ExecutionResult(
            tool="rmem",
            test="sample",
            command=["rmem"],
            returncode=0,
            stdout=output,
            stderr="",
            runtime=0.1,
        )

        return OutputParser().parse(execution)

    def test_normal_marker(self):

        result = self.parse(
            ['3 :>0:x4=0x0; via "0"'],
            1,
            "Never 0 1",
        )

        self.assertTrue(result.valid)
        self.assertEqual(result.state_count, 1)

    def test_star_marker(self):

        result = self.parse(
            ['3 *>0:x4=0x13221110; via "0"'],
            1,
            "Always 1 0",
        )

        self.assertTrue(result.valid)
        self.assertEqual(
            result.states[0]["0:x4"],
            0x13221110,
        )

    def test_mixed_markers(self):

        result = self.parse(
            [
                '3 :>1:x5=0x0; via "0"',
                '1 *>1:x5=0x1; via "1"',
                '2 :>1:x5=0x2; via "2"',
            ],
            3,
            "Sometimes 1 2",
        )

        self.assertTrue(result.valid)
        self.assertEqual(len(result.states), 3)

    def test_incomplete_output(self):

        result = self.parse(
            ['3 :>0:x4=0x0; via "0"'],
            2,
            "Never 0 2",
        )

        self.assertFalse(result.valid)

    def test_symbolic_value_rejected(self):

        result = self.parse(
            ['3 :>1:x8=x; via "0"'],
            1,
            "Never 0 1",
        )

        self.assertFalse(result.valid)


if __name__ == "__main__":
    unittest.main()
