
"""Run an initial end-to-end verification experiment."""

from pathlib import Path

from src.verifier.tools import VerificationTools


def main():

    tools = VerificationTools(timeout=60)

    test = Path("tests/baseline/LB-mixed1.litmus")

    results = tools.verify(test)

    for name, result in results.items():

        print("\n" + "=" * 60)
        print(f"Tool: {name}")
        print(f"Test: {result.test}")
        print(f"Success: {result.success}")
        print(f"Exit code: {result.returncode}")
        print(f"Timed out: {result.timed_out}")
        print(f"Runtime: {result.runtime:.6f} seconds")
        print(f"Error: {result.error}")

        print("\nSTDOUT:")
        print(result.stdout)

        print("\nSTDERR:")
        print(result.stderr)


if __name__ == "__main__":
    main()
