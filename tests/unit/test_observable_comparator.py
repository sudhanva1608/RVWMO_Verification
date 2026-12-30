import unittest

from src.verifier.parser import ParsedResult
from src.verifier.comparator import StateComparator


class TestObservableComparator(unittest.TestCase):

    def make_result(self, tool, states):
        return ParsedResult(
            tool=tool,
            test="Example",
            states=states,
            state_count=len(states),
            observation="Sometimes",
            valid=True,
        )

    def test_strict_mode_preserved(self):
        herd = self.make_result(
            "herd7", [{"x": 1}, {"x": 1}]
        )
        rmem = self.make_result("rmem", [{"x": 1}])

        result = StateComparator().compare(herd, rmem)

        self.assertFalse(result.valid)

    def test_duplicate_observation_agreement(self):
        herd = self.make_result(
            "herd7", [{"x": 1}, {"x": 1}]
        )
        rmem = self.make_result("rmem", [{"x": 1}])

        result = StateComparator(
            allow_duplicate_observations=True
        ).compare(herd, rmem)

        self.assertTrue(result.valid)
        self.assertEqual(result.classification, "AGREEMENT")
        self.assertEqual(result.herd_count, 1)

    def test_rmem_superset(self):
        herd = self.make_result(
            "herd7", [{"x": 1}, {"x": 1}]
        )
        rmem = self.make_result(
            "rmem", [{"x": 1}, {"x": 2}]
        )

        result = StateComparator(
            allow_duplicate_observations=True
        ).compare(herd, rmem)

        self.assertEqual(
            result.classification, "RMEM_SUPERSET"
        )
        self.assertEqual(result.rmem_only_count, 1)

    def test_raw_states_preserved(self):
        herd = self.make_result(
            "herd7", [{"x": 1}, {"x": 1}]
        )
        rmem = self.make_result("rmem", [{"x": 1}])

        StateComparator(
            allow_duplicate_observations=True
        ).compare(herd, rmem)

        self.assertEqual(herd.state_count, 2)
        self.assertEqual(len(herd.states), 2)

    def test_inconsistent_count_rejected(self):
        herd = self.make_result("herd7", [{"x": 1}])
        rmem = self.make_result("rmem", [{"x": 1}])

        herd.state_count = 5

        result = StateComparator(
            allow_duplicate_observations=True
        ).compare(herd, rmem)

        self.assertFalse(result.valid)


if __name__ == "__main__":
    unittest.main()
