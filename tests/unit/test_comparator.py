import unittest

from src.verifier.parser import ParsedResult
from src.verifier.comparator import StateComparator


class TestStateComparator(unittest.TestCase):

    def setUp(self):
        self.comparator = StateComparator()

    def make_result(
        self,
        tool,
        states,
        observation="Sometimes",
        valid=True,
        test="Example",
    ):
        return ParsedResult(
            tool=tool,
            test=test,
            state_count=len(states),
            states=states,
            observation=observation,
            valid=valid,
        )

    def test_identical_states(self):
        herd = self.make_result("herd7", [{"x": 1}])
        rmem = self.make_result("rmem", [{"x": 1}])

        result = self.comparator.compare(herd, rmem)

        self.assertTrue(result.valid)
        self.assertEqual(result.classification, "AGREEMENT")
        self.assertEqual(result.common_count, 1)

    def test_herd_superset(self):
        herd = self.make_result(
            "herd7", [{"x": 0}, {"x": 1}]
        )
        rmem = self.make_result("rmem", [{"x": 0}])

        result = self.comparator.compare(herd, rmem)

        self.assertEqual(
            result.classification, "HERD_SUPERSET"
        )
        self.assertEqual(result.herd_only_count, 1)

    def test_rmem_superset(self):
        herd = self.make_result("herd7", [{"x": 0}])
        rmem = self.make_result(
            "rmem", [{"x": 0}, {"x": 1}]
        )

        result = self.comparator.compare(herd, rmem)

        self.assertEqual(
            result.classification, "RMEM_SUPERSET"
        )
        self.assertEqual(result.rmem_only_count, 1)

    def test_bidirectional_difference(self):
        herd = self.make_result("herd7", [{"x": 1}])
        rmem = self.make_result("rmem", [{"x": 2}])

        result = self.comparator.compare(herd, rmem)

        self.assertEqual(
            result.classification, "BIDIRECTIONAL"
        )
        self.assertEqual(result.herd_only_count, 1)
        self.assertEqual(result.rmem_only_count, 1)

    def test_observation_only(self):
        herd = self.make_result(
            "herd7", [{"x": 1}], "Always"
        )
        rmem = self.make_result(
            "rmem", [{"x": 1}], "Never"
        )

        result = self.comparator.compare(herd, rmem)

        self.assertEqual(
            result.classification, "OBSERVATION_ONLY"
        )
        self.assertFalse(result.state_mismatch)
        self.assertTrue(result.observation_mismatch)

    def test_assignment_order_independence(self):
        herd = self.make_result(
            "herd7", [{"x": 1, "y": 2}]
        )
        rmem = self.make_result(
            "rmem", [{"y": 2, "x": 1}]
        )

        result = self.comparator.compare(herd, rmem)

        self.assertEqual(result.classification, "AGREEMENT")

    def test_invalid_input(self):
        herd = self.make_result(
            "herd7", [{"x": 1}], valid=False
        )
        rmem = self.make_result("rmem", [{"x": 1}])

        result = self.comparator.compare(herd, rmem)

        self.assertFalse(result.valid)
        self.assertEqual(result.classification, "INVALID")

    def test_incompatible_locations(self):
        herd = self.make_result("herd7", [{"x": 1}])
        rmem = self.make_result("rmem", [{"y": 1}])

        result = self.comparator.compare(herd, rmem)

        self.assertFalse(result.valid)

    def test_duplicate_states(self):
        herd = self.make_result(
            "herd7", [{"x": 1}, {"x": 1}]
        )
        rmem = self.make_result("rmem", [{"x": 1}])

        result = self.comparator.compare(herd, rmem)

        self.assertFalse(result.valid)

    def test_different_test_names(self):
        herd = self.make_result(
            "herd7", [{"x": 1}], test="Test1"
        )
        rmem = self.make_result(
            "rmem", [{"x": 1}], test="Test2"
        )

        result = self.comparator.compare(herd, rmem)

        self.assertFalse(result.valid)


if __name__ == "__main__":
    unittest.main()
