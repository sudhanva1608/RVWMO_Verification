"""Evaluate normalized observable states across the mixed-size dataset."""

import hashlib
import json
from pathlib import Path

from scripts.run_unaligned_experiment import (
    UnalignedVerificationTools,
)
from src.verifier.tools import (
    RMEM_SWITCH,
    PROJECT_ROOT,
)
from src.verifier.batch import BatchVerifier
from src.verifier.comparator import StateComparator


class V4VerificationTools(UnalignedVerificationTools):

    def run_rmem(self, test: Path):

        command = [
            "opam",
            "exec",
            f"--switch={RMEM_SWITCH}",
            "--",
            "rmem",
            "-model", "flat",
            "-interactive", "false",
            "-pp_hex", "true",
            "-pp_prefer_symbolic_values", "false",
            "-litmus_test_base_address", "8192",
            "-eager", "true",
            "-hash_prune", "true",
            str(test.resolve()),
        ]

        return self.runner.run(
            tool="rmem",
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

    output = Path("results/batch/mixed_size_v4")

    verifier = BatchVerifier(
        output_dir=output,
        timeout=60,
        resume=False,
    )

    verifier.tools = V4VerificationTools(timeout=60)

    verifier.comparator = StateComparator(
        allow_duplicate_observations=True
    )

    config = {
        "herd_variants": "mixed,SplittedRMW,unaligned",
        "rmem_model": "flat",
        "rmem_base_address": 8192,
        "rmem_prefer_symbolic_values": False,
        "rmem_eager": True,
        "rmem_hash_prune": True,
        "comparison_mode": "unique_observable_states",
        "timeout_seconds": 60,
        "resume": False,
        "base_config_hash": verifier.config_hash,
    }

    sources = sorted(
        Path("src/verifier").glob("*.py")
    ) + [
        Path("scripts/run_unaligned_experiment.py"),
        Path(__file__),
    ]

    config["source_checksums"] = {
        str(path): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in sources
    }

    config_text = json.dumps(
        config, indent=2, sort_keys=True
    ) + "\n"

    verifier.config_hash = hashlib.sha256(
        config_text.encode()
    ).hexdigest()

    (output / "experiment_config.json").write_text(
        config_text
    )

    (output / "config_sha256.txt").write_text(
        verifier.config_hash + "\n"
    )

    summary = verifier.run(tests)

    print("\nFINAL SUMMARY")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
