import unittest

from src.verifier.parser import OutputParser


class TestOutputParser(unittest.TestCase):

    def test_decimal_register(self):
        state = OutputParser.parse_state("0:x5=1;")
        self.assertEqual(state, {"0:x5": 1})

    def test_hexadecimal_register(self):
        state = OutputParser.parse_state("0:x5=0x10;")
        self.assertEqual(state, {"0:x5": 16})

    def test_herd_memory_location(self):
        state = OutputParser.parse_state("[x]=10;")
        self.assertEqual(state, {"[x]": 10})

    def test_rmem_memory_location(self):
        state = OutputParser.parse_state("x=0xa;")
        self.assertEqual(state, {"[x]": 10})

    def test_equivalent_model_states(self):
        herd = OutputParser.parse_state(
            "0:x5=1; [y]=1114113;"
        )

        rmem = OutputParser.parse_state(
            "y=0x110001; 0:x5=0x1;"
        )

        self.assertEqual(herd, rmem)

    def test_negative_value(self):
        state = OutputParser.parse_state("0:x5=-1;")
        self.assertEqual(state, {"0:x5": -1})

    def test_duplicate_location(self):
        with self.assertRaises(ValueError):
            OutputParser.parse_state("x=1; [x]=2;")

    def test_invalid_assignment(self):
        with self.assertRaises(ValueError):
            OutputParser.parse_state("x=invalid;")

    def test_empty_state(self):
        with self.assertRaises(ValueError):
            OutputParser.parse_state("")


if __name__ == "__main__":
    unittest.main()
