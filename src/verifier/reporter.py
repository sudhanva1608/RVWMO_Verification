"""Generate structured verification experiment reports."""

import csv
import json

from pathlib import Path
from dataclasses import asdict

from src.verifier.comparator import ComparisonResult
from src.verifier.parser import ParsedResult


class ExperimentReporter:

    def __init__(self):
        self.records = []

    def add(
        self,
        comparison: ComparisonResult,
        herd: ParsedResult,
        rmem: ParsedResult,
    ):

        record = {
            "test": comparison.test,
            "valid": comparison.valid,
            "classification": comparison.classification,
            "herd_states": herd.state_count,
            "rmem_states": rmem.state_count,
            "common_states": (
                comparison.common_count
                if comparison.valid else None
            ),
            "herd_only_count": (
                comparison.herd_only_count
                if comparison.valid else None
            ),
            "rmem_only_count": (
                comparison.rmem_only_count
                if comparison.valid else None
            ),
            "herd_observation": herd.observation,
            "rmem_observation": rmem.observation,
            "state_mismatch": (
                comparison.state_mismatch
                if comparison.valid else None
            ),
            "observation_mismatch": (
                comparison.observation_mismatch
                if comparison.valid else None
            ),
            "herd_model_runtime": herd.model_runtime,
            "rmem_model_runtime": rmem.model_runtime,
            "herd_process_runtime": herd.process_runtime,
            "rmem_process_runtime": rmem.process_runtime,
            "error": comparison.error,
            "herd_error": herd.error,
            "rmem_error": rmem.error,
            "herd_only_states": [
                dict(state)
                for state in comparison.herd_only
            ],
            "rmem_only_states": [
                dict(state)
                for state in comparison.rmem_only
            ],
            "herd_result": asdict(herd),
            "rmem_result": asdict(rmem),
        }

        self.records.append(record)

    def summary(self):

        valid = [
            record for record in self.records
            if record["valid"]
        ]

        classifications = {}

        for record in self.records:
            label = record["classification"]

            classifications[label] = (
                classifications.get(label, 0) + 1
            )

        return {
            "total_tests": len(self.records),
            "valid_comparisons": len(valid),
            "invalid_comparisons": (
                len(self.records) - len(valid)
            ),
            "state_disagreements": sum(
                record["state_mismatch"]
                for record in valid
            ),
            "observation_disagreements": sum(
                record["observation_mismatch"]
                for record in valid
            ),
            "classifications": classifications,
        }

    def write_csv(self, path: Path):

        path.parent.mkdir(
            parents=True, exist_ok=True
        )

        excluded = {
            "herd_only_states",
            "rmem_only_states",
            "herd_result",
            "rmem_result",
        }

        fields = [
            "test",
            "valid",
            "classification",
            "herd_states",
            "rmem_states",
            "common_states",
            "herd_only_count",
            "rmem_only_count",
            "herd_observation",
            "rmem_observation",
            "state_mismatch",
            "observation_mismatch",
            "herd_model_runtime",
            "rmem_model_runtime",
            "herd_process_runtime",
            "rmem_process_runtime",
            "error",
            "herd_error",
            "rmem_error",
        ]

        with path.open(
            "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file, fieldnames=fields, lineterminator="\n"
            )

            writer.writeheader()

            for record in self.records:

                writer.writerow({
                    key: value
                    for key, value in record.items()
                    if key not in excluded
                })

    def write_json(self, path: Path):

        path.parent.mkdir(
            parents=True, exist_ok=True
        )

        data = {
            "summary": self.summary(),
            "experiments": self.records,
        }

        with path.open(
            "w", encoding="utf-8"
        ) as file:

            json.dump(data, file, indent=2)
