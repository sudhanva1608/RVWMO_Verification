"""Evaluate the experimental herd7 unaligned variant."""

import json
from pathlib import Path

from src.verifier.tools import VerificationTools
from src.verifier.batch import BatchVerifier


class UnalignedVerificationTools(VerificationTools):

    def run_herd(self, test: Path):

        from src.verifier.tools import (
            HERD_BINARY,
            HERD_LIBDIR,
            HERD_MODEL,
            HERD_SWITCH,
            PROJECT_ROOT,
        )

        command = [
            "opam",
            "exec",
            f"--switch={HERD_SWITCH}",
            "--",
            str(HERD_BINARY),
            "-set-libdir",
            str(HERD_LIBDIR),
            "-model",
            str(HERD_MODEL),
            "-variant",
            "mixed,SplittedRMW,unaligned",
            str(test.resolve()),
        ]

        return self.runner.run(
            tool="herd7",
            command=command,
            test=test.stem,
            cwd=PROJECT_ROOT,
        )


def main():

    manifest = Path(
        "experiments/manifests/mixed_size_tests.txt"
    )

    tests = [
        Path(line.strip())
        for line in manifest.read_text().splitlines()
        if line.strip()
    ]

    assert len(tests) == 32
    assert all(test.is_file() for test in tests)

    output = Path("results/batch/mixed_size_v3")

    verifier = BatchVerifier(
        output_dir=output,
        timeout=60,
        resume=False,
    )

    verifier.tools = UnalignedVerificationTools(
        timeout=60
    )

    config = {
        "herd_variants": "mixed,SplittedRMW,unaligned",
        "rmem_model": "flat",
        "timeout_seconds": 60,
        "resume": False,
        "purpose": "Exploratory unaligned evaluation",
    }

    (output / "experiment_config.json").write_text(
        json.dumps(config, indent=2) + "\n"
    )

    summary = verifier.run(tests)

    print("\nFINAL SUMMARY")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
