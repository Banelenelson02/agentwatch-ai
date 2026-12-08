# AgentWatch AI: completion plan

> Prepared 4 December 2026. Target: 31 January 2027. This is a proposed scope, not a claim of completion or a guarantee of delivery. Check the latest branch and update this checklist as work progresses.

## Release objective

Ship a reproducible local-first v1.0 batch telemetry pipeline and dashboard by 31 January 2027, using synthetic and local Ollama data without paid APIs.

## Audit baseline

Main has synthetic and dirty event generators, JSONL storage, test files and design docs. The feature/ollama-telemetry-collector branch contains a real Ollama collector with normalization and tests. No GitHub Actions runs were found during the audit.

Start by inspecting:
- `docs/roadmap.md`
- `docs/data-contracts.md`
- `docs/database-design.md`
- `src/generators/`
- `src/storage/`
- `feature/ollama-telemetry-collector:src/collectors/ollama_collector.py`

## Implementation checklist

### 1. Consolidate collection

- [ ] Compare feature/ollama-telemetry-collector with main; review dependencies and schema compatibility before merging through a reviewed PR.
- [ ] Run tests for synthetic, dirty and Ollama events. Ensure successful and failed requests use the same schema, timestamp rules and latency semantics.
- [ ] Persist raw data with source labels and stable event IDs. Do not store private prompts/responses by default.

**Acceptance criteria:** Repeatable seeded generation, real local collector with mocked tests, and raw JSONL output.

### 2. Bronze to Silver

- [ ] Implement contract-based parsing, type/range checks, timezone normalization and duplicate detection.
- [ ] Quarantine invalid events with safe reason codes; preserve raw input and ensure reruns are idempotent.
- [ ] Produce clean structured output (Parquet if straightforward) and report accepted/rejected/duplicate counts.

**Acceptance criteria:** Known dirty fixtures reconcile input/output counts and duplicates do not inflate results.

### 3. PostgreSQL and Gold analytics

- [ ] Implement migrations and transactional, idempotent loads with uniqueness constraints.
- [ ] Create SQL analytics for request counts, success/failure rate, latency percentiles and token usage by model/source; define denominators and missing-value behavior.
- [ ] Add one runnable local command or script to execute ingestion, validation, load and analytics.

**Acceptance criteria:** Fresh database can load fixtures twice without duplicates; SQL metrics agree with hand-checked fixtures.

### 4. Dashboard and engineering polish

- [ ] Build a minimal Streamlit or equivalent local dashboard with source/model/time filters and error breakdown.
- [ ] Add pytest and lint CI, sample configuration, setup instructions, architecture diagram and demo script.
- [ ] Benchmark only measured results and document machine/configuration and limitations. Update README and development journal.

**Acceptance criteria:** A reviewer can run the pipeline locally and see verifiable metrics; CI passes; no paid provider needed.

## Verification commands

```sh
python -m pytest
# Use the project's existing environment and dependency files; run lint if configured.
```

## Out of scope for this release

Kafka streaming, dbt, advanced orchestration, AWS deployment and scale benchmarking beyond the local MVP.

## Copy this prompt into Codex

```text
You are helping me finish AgentWatch AI for my portfolio. Read COMPLETION_PLAN.md and the current repository instructions, README, tests, git status and relevant source files. Compare the plan against the actual current branch; do not repeat completed work. Start with the first incomplete phase only. Report the baseline and proposed files to change. Work on a feature branch, preserve existing behavior, and make small testable changes. Use installed skills only where useful: Agent Skills for engineering, Ponytail for simplicity, Graphify for architecture and Playwright for applicable browser checks. Do not install tools, use paid APIs, expose secrets, push, merge, deploy, change production data or perform destructive actions without my explicit approval. Use synthetic data and an isolated test environment. Run relevant tests, report exact commands and results (including failures or unavailable checks), update the checklist only for verified work, and explain your engineering decisions so I can learn. Stop after the phase and recommend the next step.
```

For later sessions: tell Codex to read this file again, review the current branch and continue from the first unchecked acceptance criterion. Never mark a task complete just because code exists.

## Definition of done

- [ ] The core workflow works from a fresh checkout using documented setup.
- [ ] Relevant automated tests pass and actual results are recorded.
- [ ] Known limitations and security/privacy considerations are documented.
- [ ] README, screenshots or demo accurately describe implemented functionality.
- [ ] No secrets, personal data or paid dependencies are needed for the portfolio demo.

## Progress log

| Date | Phase / commit | Tests and outcome | Next step |
| --- | --- | --- | --- |
| 2026-12-04 | Completion plan added | Implementation not started by this documentation change | Verify baseline |
