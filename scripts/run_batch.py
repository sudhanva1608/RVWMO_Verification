"""Command-line interface for batch verification."""

import argparse
import json

from pathlib import Path

from src.verifier.batch import BatchVerifier


def main():

    parser = argparse.ArgumentParser(
        description="RVWMO batch verification"
    )

    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(
            "experiments/manifests/mixed_size_tests.txt"
        ),
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/batch/mixed_size"),
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
    )

    parser.add_argument(
        "--no-resume",
        action="store_true",
    )

    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("Timeout must be positive")

    if args.limit is not None and args.limit <= 0:
        parser.error("Limit must be positive")

    tests = [
        Path(line.strip())
        for line in args.manifest.read_text().splitlines()
        if line.strip()
    ]

    if args.limit is not None:
        tests = tests[:args.limit]

    if not tests:
        parser.error("Manifest contains no tests")

    for test in tests:
        if not test.is_file():
            parser.error(f"Missing test: {test}")

    print("RVWMO BATCH VERIFICATION")
    print("=" * 60)
    print("Tests:", len(tests))
    print("Timeout:", args.timeout)
    print("Output:", args.output)
    print("Resume:", not args.no_resume)
    print("=" * 60)

    verifier = BatchVerifier(
        output_dir=args.output,
        timeout=args.timeout,
        resume=not args.no_resume,
    )

    summary = verifier.run(tests)

    print("\nFINAL SUMMARY")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
