"""Resumable batch differential verification."""

import hashlib
import json
import time

from dataclasses import asdict
from pathlib import Path

from src.verifier.tools import VerificationTools
from src.verifier.parser import OutputParser, ParsedResult
from src.verifier.comparator import StateComparator
from src.verifier.reporter import ExperimentReporter


class BatchVerifier:

    def __init__(
        self,
        output_dir: Path,
        timeout: int = 60,
        resume: bool = True,
    ):

        self.output_dir = output_dir
        self.timeout = timeout
        self.resume = resume

        config = Path(
            "experiments/config/verification_config.txt"
        )

        self.config_hash = hashlib.sha256(
            config.read_bytes()
        ).hexdigest()

        self.tools = VerificationTools(timeout=timeout)
        self.parser = OutputParser()
        self.comparator = StateComparator()
        self.reporter = ExperimentReporter()

        self.checkpoint_dir = output_dir / "checkpoints"
        self.log_dir = output_dir / "logs"

        self.checkpoint_dir.mkdir(
            parents=True, exist_ok=True
        )

        self.log_dir.mkdir(
            parents=True, exist_ok=True
        )

    @staticmethod
    def test_id(test: Path) -> str:

        digest = hashlib.sha256(
            str(test.resolve()).encode()
        ).hexdigest()[:12]

        return f"{test.stem}-{digest}"

    @staticmethod
    def file_hash(test: Path) -> str:

        return hashlib.sha256(
            test.read_bytes()
        ).hexdigest()

    @staticmethod
    def atomic_json(path: Path, data):

        temporary = path.with_suffix(".tmp")

        temporary.write_text(
            json.dumps(data, indent=2) + "\n",
            encoding="utf-8",
        )

        temporary.replace(path)

    def save_execution(
        self,
        identifier,
        execution,
    ):

        prefix = (
            self.log_dir
            / f"{identifier}-{execution.tool}"
        )

        Path(str(prefix) + ".stdout.log").write_text(
            execution.stdout,
            encoding="utf-8",
        )

        Path(str(prefix) + ".stderr.log").write_text(
            execution.stderr,
            encoding="utf-8",
        )

        metadata = asdict(execution)

        metadata.pop("stdout")
        metadata.pop("stderr")

        self.atomic_json(
            Path(str(prefix) + ".metadata.json"),
            metadata,
        )

    def run_test(self, test: Path):

        identifier = self.test_id(test)

        checkpoint = (
            self.checkpoint_dir
            / f"{identifier}.json"
        )

        digest = self.file_hash(test)

        if self.resume and checkpoint.exists():

            try:
                saved = json.loads(
                    checkpoint.read_text()
                )

                if (
                    saved["sha256"] == digest
                    and saved["timeout"] == self.timeout
                    and saved.get("config_hash") == self.config_hash
                    and saved["herd"]["valid"]
                    and saved["rmem"]["valid"]
                ):

                    herd = ParsedResult(**saved["herd"])
                    rmem = ParsedResult(**saved["rmem"])

                    return herd, rmem, True

            except (
                ValueError,
                KeyError,
                TypeError,
            ):
                pass

        executions = self.tools.verify(test)

        for execution in executions.values():

            self.save_execution(
                identifier,
                execution,
            )

        herd = self.parser.parse(
            executions["herd7"]
        )

        rmem = self.parser.parse(
            executions["rmem"]
        )

        self.atomic_json(
            checkpoint,
            {
                "test": str(test),
                "sha256": digest,
                "timeout": self.timeout,
                "config_hash": self.config_hash,
                "herd": asdict(herd),
                "rmem": asdict(rmem),
            },
        )

        return herd, rmem, False

    def run(self, tests: list[Path]):

        self.reporter = ExperimentReporter()

        start = time.perf_counter()
        total = len(tests)

        resumed = 0

        for index, test in enumerate(tests, 1):

            print(
                f"[{index}/{total}] {test.stem}",
                flush=True,
            )

            herd, rmem, cached = self.run_test(test)

            if cached:
                resumed += 1

            comparison = self.comparator.compare(
                herd, rmem
            )

            self.reporter.add(
                comparison,
                herd,
                rmem,
            )

            print(
                f"  {comparison.classification}"
                f" | resumed={cached}",
                flush=True,
            )

            if not comparison.valid:

                print(
                    f"  herd7: {herd.error}"
                    f" | rmem: {rmem.error}",
                    flush=True,
                )

            self.reporter.write_csv(
                self.output_dir / "comparison.csv"
            )

            self.reporter.write_json(
                self.output_dir / "comparison.json"
            )

            summary = self.reporter.summary()

            summary.update({
                "planned_tests": total,
                "completed_tests": index,
                "resumed_tests": resumed,
                "timeout_seconds": self.timeout,
                "elapsed_seconds": (
                    time.perf_counter() - start
                ),
            })

            self.atomic_json(
                self.output_dir / "summary.json",
                summary,
            )

        return self.reporter.summary()
