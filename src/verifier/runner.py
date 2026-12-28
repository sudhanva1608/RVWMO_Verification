
"""Execute memory model verification tools."""

import os
import signal
import subprocess
import time

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ExecutionResult:
    tool: str
    test: str
    command: list[str]
    returncode: int | None
    stdout: str
    stderr: str
    runtime: float
    timed_out: bool = False
    error: str | None = None

    @property
    def success(self) -> bool:
        return (
            self.returncode == 0
            and not self.timed_out
            and self.error is None
        )


class ToolRunner:

    def __init__(self, timeout: int = 60):
        if timeout <= 0:
            raise ValueError("Timeout must be positive")

        self.timeout = timeout

    def run(
        self,
        tool: str,
        command: list[str],
        test: str,
        cwd: Path | None = None,
    ) -> ExecutionResult:

        start = time.perf_counter()

        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=cwd,
                start_new_session=True,
            )

        except OSError as exc:
            return ExecutionResult(
                tool=tool,
                test=test,
                command=command,
                returncode=None,
                stdout="",
                stderr="",
                runtime=time.perf_counter() - start,
                error=str(exc),
            )

        timed_out = False

        try:
            stdout, stderr = process.communicate(
                timeout=self.timeout
            )

        except subprocess.TimeoutExpired:
            timed_out = True

            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

            stdout, stderr = process.communicate()

        return ExecutionResult(
            tool=tool,
            test=test,
            command=command,
            returncode=process.returncode,
            stdout=stdout,
            stderr=stderr,
            runtime=time.perf_counter() - start,
            timed_out=timed_out,
        )
