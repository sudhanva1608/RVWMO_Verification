"""Compare baseline memory model experiments."""

from pathlib import Path

from src.verifier.tools import VerificationTools
from src.verifier.parser import OutputParser
from src.verifier.comparator import StateComparator


def main():

    tools = VerificationTools(timeout=60)
    parser = OutputParser()
    comparator = StateComparator()

    tests = [
        Path("tests/baseline/LB-mixed1.litmus"),
        Path("tests/baseline/LB-mixed2.litmus"),
        Path("tests/mixed_size/LB-mixed2-targeted.litmus"),
    ]

    for test in tests:

        print("\n" + "=" * 60)
        print(f"TEST: {test.stem}")

        executions = tools.verify(test)

        herd = parser.parse(executions["herd7"])
        rmem = parser.parse(executions["rmem"])

        result = comparator.compare(herd, rmem)

        print(f"Valid: {result.valid}")
        print(f"Error: {result.error}")
        print(f"Classification: {result.classification}")

        if not result.valid:
            print(f"herd7 parser error: {herd.error}")
            print(f"rmem parser error: {rmem.error}")
            continue

        print(f"herd7 states: {result.herd_count}")
        print(f"rmem states: {result.rmem_count}")
        print(f"Common states: {result.common_count}")
        print(f"herd-only states: {result.herd_only_count}")
        print(f"rmem-only states: {result.rmem_only_count}")
        print(f"State mismatch: {result.state_mismatch}")
        print(
            f"Observation mismatch: "
            f"{result.observation_mismatch}"
        )

        print("\nStates reported only by herd7:")

        for state in result.herd_only:
            print(dict(state))

        print("\nStates reported only by rmem:")

        for state in result.rmem_only:
            print(dict(state))


if __name__ == "__main__":
    main()
