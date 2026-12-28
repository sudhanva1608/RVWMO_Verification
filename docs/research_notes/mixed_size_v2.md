# Mixed-Size RVWMO Experiment V2

Date: 2026-12-28

## Dataset

32 archived RISC-V mixed-size litmus tests.

## Parser correction

Added support for both rmem state markers:
- :>
- *>

This resolved 21 state-count parsing failures.

## Experimental results

- Total tests: 32
- Valid comparisons: 14
- Invalid comparisons: 18
- Agreement: 6
- State-set disagreements: 8
- Observation disagreements: 5
- Herd superset: 7
- Rmem superset: 1
- Runtime: approximately 29.13 seconds

## Improvements over V1

- Valid comparisons increased from 9 to 14.
- Comparison coverage increased from 28.125% to 43.75%.
- Rmem parser coverage increased from 31.25% to 96.875%.
- All eight candidate disagreement cases remained present.
- Five additional agreement cases were recovered.

## Remaining limitations

- 16 herd7 unaligned or out-of-bound access failures.
- One unsupported symbolic address comparison.
- One duplicate projected-state comparison.
- Experimental herd7 mixed-size semantics.
- Independent semantic validation pending.

## Preliminary conclusion

State-set comparison detected eight candidate
disagreements, compared with five detected through
observation-label comparison.

These findings are exploratory and do not establish
confirmed RVWMO specification violations or novelty.
