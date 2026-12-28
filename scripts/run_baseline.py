"""Execute and report baseline verification experiments."""

import json

from pathlib import Path

from src.verifier.tools import VerificationTools
from src.verifier.parser import OutputParser
from src.verifier.comparator import StateComparator
from src.verifier.reporter import ExperimentReporter


def main():

    tools = VerificationTools(timeout=60)
    parser = OutputParser()
    comparator = StateComparator()
    reporter = ExperimentReporter()

    tests = [
        Path("tests/baseline/LB-mixed1.litmus"),
        Path("tests/baseline/LB-mixed2.litmus"),
        Path("tests/mixed_size/LB-mixed2-targeted.litmus"),
    ]

    log_dir = Path("results/logs/baseline_automated")
    log_dir.mkdir(parents=True, exist_ok=True)

    for test in tests:

        print(f"Running {test.stem}...", flush=True)

        executions = tools.verify(test)

        for name, execution in executions.items():

            prefix = log_dir / f"{test.stem}-{name}"

            prefix.with_suffix(".stdout.log").write_text(
                execution.stdout
            )

            prefix.with_suffix(".stderr.log").write_text(
                execution.stderr
            )

        herd = parser.parse(executions["herd7"])
        rmem = parser.parse(executions["rmem"])

        comparison = comparator.compare(herd, rmem)

        reporter.add(comparison, herd, rmem)

        print(
            f"  Classification: "
            f"{comparison.classification}"
        )

    reporter.write_csv(
        Path("results/metrics/automated_baseline.csv")
    )

    reporter.write_json(
        Path("results/metrics/automated_baseline.json")
    )

    print("\nEXPERIMENT SUMMARY")

    print(json.dumps(reporter.summary(), indent=2))

    print("\nReports generated successfully.")


if __name__ == "__main__":
    main()
