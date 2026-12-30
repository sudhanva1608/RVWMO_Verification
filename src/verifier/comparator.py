"""Compare normalized memory model execution states."""

from dataclasses import dataclass, field

from src.verifier.parser import ParsedResult


State = tuple[tuple[str, int], ...]


@dataclass
class ComparisonResult:
    test: str
    valid: bool = False
    error: str | None = None

    herd_count: int = 0
    rmem_count: int = 0

    common_states: list[State] = field(default_factory=list)
    herd_only: list[State] = field(default_factory=list)
    rmem_only: list[State] = field(default_factory=list)

    observation_mismatch: bool = False
    state_mismatch: bool = False

    classification: str = "INVALID"

    @property
    def common_count(self) -> int:
        return len(self.common_states)

    @property
    def herd_only_count(self) -> int:
        return len(self.herd_only)

    @property
    def rmem_only_count(self) -> int:
        return len(self.rmem_only)


class StateComparator:

    def __init__(
        self,
        allow_duplicate_observations: bool = False,
    ):
        self.allow_duplicate_observations = (
            allow_duplicate_observations
        )

    @staticmethod
    def canonicalize(state: dict[str, int]) -> State:
        return tuple(sorted(state.items()))

    def compare(
        self,
        herd: ParsedResult,
        rmem: ParsedResult,
    ) -> ComparisonResult:

        result = ComparisonResult(test=herd.test)

        if herd.tool != "herd7" or rmem.tool != "rmem":
            result.error = "Incorrect model inputs"
            return result

        if herd.test != rmem.test:
            result.error = "Test name mismatch"
            return result

        if not herd.valid or not rmem.valid:
            result.error = "One or both model results are invalid"
            return result

        if not herd.states or not rmem.states:
            result.error = "Missing execution states"
            return result

        if (
            len(herd.states) != herd.state_count
            or len(rmem.states) != rmem.state_count
        ):
            result.error = "Inconsistent state counts"
            return result

        herd_locations = {
            frozenset(state.keys())
            for state in herd.states
        }

        rmem_locations = {
            frozenset(state.keys())
            for state in rmem.states
        }

        if (
            len(herd_locations) != 1
            or len(rmem_locations) != 1
            or herd_locations != rmem_locations
        ):
            result.error = "Incompatible observed locations"
            return result

        herd_states = {
            self.canonicalize(state)
            for state in herd.states
        }

        rmem_states = {
            self.canonicalize(state)
            for state in rmem.states
        }

        if not self.allow_duplicate_observations and (
            len(herd_states) != herd.state_count
            or len(rmem_states) != rmem.state_count
        ):
            result.error = "Duplicate normalized states"
            return result

        result.herd_count = len(herd_states)
        result.rmem_count = len(rmem_states)

        result.common_states = sorted(
            herd_states & rmem_states
        )

        result.herd_only = sorted(
            herd_states - rmem_states
        )

        result.rmem_only = sorted(
            rmem_states - herd_states
        )

        result.state_mismatch = herd_states != rmem_states

        result.observation_mismatch = (
            herd.observation != rmem.observation
        )

        if result.herd_only and result.rmem_only:
            result.classification = "BIDIRECTIONAL"

        elif result.herd_only:
            result.classification = "HERD_SUPERSET"

        elif result.rmem_only:
            result.classification = "RMEM_SUPERSET"

        elif result.observation_mismatch:
            result.classification = "OBSERVATION_ONLY"

        else:
            result.classification = "AGREEMENT"

        result.valid = True

        return result
