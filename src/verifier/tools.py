
"""Configure and execute RVWMO verification tools."""

from pathlib import Path

from src.verifier.runner import ToolRunner, ExecutionResult


PROJECT_ROOT = Path(__file__).resolve().parents[2]

HERD_ROOT = PROJECT_ROOT / "external/herdtools7-experimental"

HERD_BINARY = HERD_ROOT / "_build/install/default/bin/herd7"

HERD_LIBDIR = HERD_ROOT / "herd/libdir"

HERD_MODEL = HERD_LIBDIR / "riscv.cat"

HERD_SWITCH = "default"

RMEM_SWITCH = "opam-4.11.2-for-rmem"


class VerificationTools:

    def __init__(self, timeout: int = 60):
        self.runner = ToolRunner(timeout=timeout)

    def run_herd(self, test: Path) -> ExecutionResult:

        command = [
            "opam", "exec",
            f"--switch={HERD_SWITCH}",
            "--",
            str(HERD_BINARY),
            "-set-libdir", str(HERD_LIBDIR),
            "-model", str(HERD_MODEL),
            "-variant", "mixed,SplittedRMW",
            str(test.resolve()),
        ]

        return self.runner.run(
            tool="herd7",
            command=command,
            test=test.stem,
            cwd=PROJECT_ROOT,
        )

    def run_rmem(self, test: Path) -> ExecutionResult:

        command = [
            "opam", "exec",
            f"--switch={RMEM_SWITCH}",
            "--",
            "rmem",
            "-model", "flat",
            "-interactive", "false",
            "-pp_hex", "true",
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

    def verify(self, test: Path):

        test = test.resolve()

        if not test.is_file():
            raise FileNotFoundError(test)

        return {
            "herd7": self.run_herd(test),
            "rmem": self.run_rmem(test),
        }
