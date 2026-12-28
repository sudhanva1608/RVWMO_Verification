
"""Parse herd7 and rmem memory model results."""

import re

from dataclasses import dataclass, field

from src.verifier.runner import ExecutionResult


@dataclass
class ParsedResult:
    tool: str
    test: str
    state_count: int = 0
    states: list[dict[str, int]] = field(default_factory=list)
    observation: str | None = None
    positive: int = 0
    negative: int = 0
    model_runtime: float | None = None
    process_runtime: float = 0.0
    valid: bool = False
    error: str | None = None


class OutputParser:

    def parse(self, execution: ExecutionResult) -> ParsedResult:

        result = ParsedResult(
            tool=execution.tool,
            test=execution.test,
            process_runtime=execution.runtime,
        )

        if not execution.success:
            result.error = (
                "Execution timed out"
                if execution.timed_out
                else execution.error
                or f"Exit code {execution.returncode}"
            )
            return result

        output = execution.stdout
        combined = output + "\n" + execution.stderr

        if re.search(
            r"Candidate rejected for remaining equations"
            r"|Mixed mode not implemented"
            r"|Fatal error"
            r"|Unhandled exceptions\s+[1-9]\d*",
            combined,
            re.IGNORECASE,
        ):
            result.error = "Model execution warning or failure"
            return result

        count = re.search(
            r"^States\s+(\d+)\s*$",
            output,
            re.MULTILINE,
        )

        if not count:
            result.error = "State count not found"
            return result

        result.state_count = int(count.group(1))

        if result.state_count == 0:
            result.error = "No execution states produced"
            return result

        observation = re.search(
            r"^Observation\s+(\S+)\s+"
            r"(Always|Sometimes|Never)\s+(\d+)\s+(\d+)",
            output,
            re.MULTILINE,
        )

        if not observation:
            result.error = "Observation not found"
            return result

        result.observation = observation.group(2)
        result.positive = int(observation.group(3))
        result.negative = int(observation.group(4))

        lines = output[count.end():].splitlines()

        for line in lines:

            line = line.strip()

            if not line:
                continue

            if execution.tool == "rmem":
                line = re.sub(r"^\d+\s*[:*]>\s*", "", line)
                line = line.split(" via ", 1)[0]

            if not re.match(
                r"^(?:\d+:|\[|[A-Za-z_]\w*\s*=)",
                line,
            ):
                break

            try:
                state = self.parse_state(line)
            except ValueError as exc:
                result.error = str(exc)
                return result

            result.states.append(state)

        if len(result.states) != result.state_count:
            result.error = (
                f"State count mismatch: expected "
                f"{result.state_count}, parsed "
                f"{len(result.states)}"
            )
            return result

        runtime = re.search(
            r"^Time\s+\S+\s+([\d.]+)",
            output,
            re.MULTILINE,
        )

        if not runtime:
            runtime = re.search(
                r"^Runtime:\s+([\d.]+)\s+sec",
                output,
                re.MULTILINE,
            )

        if runtime:
            result.model_runtime = float(runtime.group(1))

        result.valid = True
        return result


    @staticmethod
    def parse_state(line: str) -> dict[str, int]:

        state = {}

        for assignment in line.split(";"):

            assignment = assignment.strip()

            if not assignment:
                continue

            match = re.fullmatch(
                r"(\d+:[\w.]+|\[[^\]]+\]|[A-Za-z_]\w*)"
                r"\s*=\s*"
                r"(-?(?:0[xX][0-9a-fA-F]+|\d+))",
                assignment,
            )

            if not match:
                raise ValueError(
                    f"Unsupported state assignment: {assignment}"
                )

            key, value = match.groups()

            # Normalize unbracketed memory locations.
            if re.fullmatch(r"[A-Za-z_]\w*", key):
                key = f"[{key}]"

            if key in state:
                raise ValueError(
                    f"Duplicate state location: {key}"
                )

            base = 16 if "0x" in value.lower() else 10
            state[key] = int(value, base)

        if not state:
            raise ValueError("Empty execution state")

        return state
