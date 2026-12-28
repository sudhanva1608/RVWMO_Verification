
"""Test structured parsing of baseline experiments."""

from pathlib import Path

from src.verifier.tools import VerificationTools
from src.verifier.parser import OutputParser


def main():

    tools = VerificationTools(timeout=60)
    parser = OutputParser()

    tests = [
        Path("tests/baseline/LB-mixed1.litmus"),
        Path("tests/baseline/LB-mixed2.litmus"),
        Path("tests/mixed_size/LB-mixed2-targeted.litmus"),
    ]

    for test in tests:

        print("\n" + "=" * 60)
        print(f"TEST: {test.stem}")

        results = tools.verify(test)

        for name, execution in results.items():

            parsed = parser.parse(execution)

            print(f"\nTool: {name}")
            print(f"Valid: {parsed.valid}")
            print(f"Error: {parsed.error}")
            print(f"States: {parsed.state_count}")
            print(f"Observation: {parsed.observation}")
            print(f"Positive: {parsed.positive}")
            print(f"Negative: {parsed.negative}")
            print(f"Model runtime: {parsed.model_runtime}")

            print("Parsed states:")

            for index, state in enumerate(parsed.states, 1):
                print(f"  {index}: {state}")


if __name__ == "__main__":
    main()
