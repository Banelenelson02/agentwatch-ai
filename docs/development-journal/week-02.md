# Week 02: Synthetic Data Generation

## Date

1 December 2026

## Objective

Implement the first working data source for AgentWatch AI
using deterministic synthetic AI telemetry.

## Implementation

- Configured a Python 3.12 virtual environment using uv.
- Installed and pinned project dependencies.
- Implemented synthetic AI event generation.
- Introduced reproducible random generation using seeds.
- Implemented stable event identifiers using UUID5.
- Generated timezone-aware UTC timestamps.
- Simulated successful and failed AI requests.
- Implemented JSONL persistence in the Bronze layer.
- Protected existing raw files from accidental overwrites.
- Created deliberately invalid and duplicate records.

## Generated Datasets

| Dataset | Records |
| --- | ---: |
| agent_events.jsonl | 100 |
| agent_events_v2.jsonl | 1000 |
| agent_events_dirty.jsonl | 101 |
| Total | 1201 |

Generated datasets are excluded from version control.

## Testing

- Synthetic generator: 7 tests passed.
- Dirty data generator: 7 tests passed.
- JSONL storage: 3 tests passed.
- Total: 17 tests passed.
- Final execution time: 0.04 seconds.
- Ruff linting: passed.
- Ruff formatting: passed.

## Lessons Learned

- Deterministic generation enables reproducible testing.
- Stable identifiers support replay and deduplication.
- Failed AI requests are valid operational data.
- Missing measurements should not be represented as zero.
- Raw data should be protected from accidental overwrites.
- Automated tests help prevent regressions.
- Formatting and linting address different code quality concerns.

## Known Limitations

- Only synthetic telemetry is currently supported.
- JSONL writes are not yet atomic.
- Generated sessions contain one event per session.
- Failure probabilities are simulated assumptions.
- Code coverage has not yet been measured.
- Data validation and transformation are not implemented.
- Dirty datasets must be processed as isolated test fixtures.

## Next Steps

- Integrate real telemetry collection using Ollama.
- Implement Pydantic data validation.
- Implement Bronze-to-Silver transformations.
- Introduce quarantine and deduplication.
- Develop the PostgreSQL warehouse.

## Related Issue

GitHub Issue #4: Deterministic Synthetic Event Generator
