import csv
import json
import hashlib

from pathlib import Path
from dataclasses import asdict

from src.verifier.runner import ToolRunner
from src.verifier.parser import OutputParser

ROOT = Path(__file__).resolve().parents[1]

HERD = ROOT / "external/herdtools7-experimental"
BIN = HERD / "_build/install/default/bin/herd7"
LIB = HERD / "herd/libdir"

OUT = ROOT / "results/semantic_validation/non_mixed_regression"
OUT.mkdir(parents=True, exist_ok=True)

LOGS = OUT / "logs"
LOGS.mkdir(exist_ok=True)

MANIFEST = ROOT / "experiments/manifests/non_mixed_regression.txt"

COMMON = [
    "-set-libdir", str(LIB),
    "-model", str(LIB / "riscv.cat")
]

PREFIX = [
    "opam", "exec", "--switch=default", "--"
]

CONFIGS = {
    "A": PREFIX + ["herd7"] + COMMON,
    "B": PREFIX + [str(BIN)] + COMMON,
    "C": PREFIX + [str(BIN)] + COMMON
         + ["-variant", "SplittedRMW"],
    "D": PREFIX + [str(BIN)] + COMMON
         + ["-variant", "mixed,SplittedRMW,unaligned"],
}

runner = ToolRunner(timeout=60)
parser = OutputParser()


def canonical(states):
    return {
        tuple(sorted(state.items()))
        for state in states
    }


def compare(reference, candidate):

    if not reference.valid or not candidate.valid:
        return "INVALID"

    if canonical(reference.states) != canonical(candidate.states):
        return "STATE_MISMATCH"

    if reference.observation != candidate.observation:
        return "OBSERVATION_MISMATCH"

    return "AGREEMENT"


def main():

    tests = [
        ROOT / line.strip()
        for line in MANIFEST.read_text().splitlines()
        if line.strip()
    ]

    records = []
    details = []

    for index, test in enumerate(tests, 1):

        relative = str(test.relative_to(ROOT))

        identifier = (
            test.stem + "-" +
            hashlib.sha256(
                relative.encode()
            ).hexdigest()[:12]
        )

        print(
            f"[{index}/{len(tests)}] {relative}",
            flush=True
        )

        parsed = {}

        for label, command in CONFIGS.items():

            result = runner.run(
                tool="herd7",
                command=command + [str(test)],
                test=test.stem,
                cwd=ROOT
            )

            prefix = LOGS / f"{identifier}-{label}"

            Path(str(prefix) + ".stdout.log").write_text(
                result.stdout
            )

            Path(str(prefix) + ".stderr.log").write_text(
                result.stderr
            )

            parsed[label] = parser.parse(result)

            details.append({
                "test": relative,
                "configuration": label,
                "execution": asdict(result),
                "parsed": asdict(parsed[label])
            })

        record = {
            "test": relative,
            "sha256": hashlib.sha256(
                test.read_bytes()
            ).hexdigest()
        }

        for label, result in parsed.items():

            record[f"{label}_valid"] = result.valid
            record[f"{label}_states"] = result.state_count
            record[f"{label}_unique_states"] = len(
                canonical(result.states)
            )
            record[f"{label}_observation"] = result.observation
            record[f"{label}_error"] = result.error

        for left, right in [
            ("A", "B"),
            ("A", "C"),
            ("A", "D"),
            ("B", "C"),
            ("C", "D")
        ]:
            key = f"{left}_vs_{right}"

            record[key] = compare(
                parsed[left],
                parsed[right]
            )

        records.append(record)

        print(
            "  A/B:", record["A_vs_B"],
            "| A/C:", record["A_vs_C"],
            "| A/D:", record["A_vs_D"],
            flush=True
        )

    with (OUT / "comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(records[0]),
            lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)

    (OUT / "details.json").write_text(
        json.dumps(details, indent=2) + "\n"
    )

    (OUT / "configurations.json").write_text(
        json.dumps(CONFIGS, indent=2) + "\n"
    )

    print("\nREGRESSION SUMMARY")
    print("Tests:", len(tests))
    print("Executions:", len(details))

    for key in [
        "A_vs_B", "A_vs_C", "A_vs_D",
        "B_vs_C", "C_vs_D"
    ]:

        counts = {}

        for record in records:
            value = record[key]
            counts[value] = counts.get(value, 0) + 1

        print(key, counts)


if __name__ == "__main__":
    main()
