<div align="center">

# AgentWatch AI

<img src="https://capsule-render.vercel.app/api?type=waving&height=150&color=0:0d1117,100:0d9488&section=header&text=AgentWatch%20AI&fontColor=ffffff&fontSize=34" alt="AgentWatch AI banner" />

**Local-first data engineering for AI observability.**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python)
![Data](https://img.shields.io/badge/Data-JSONL-4b5563?style=for-the-badge)
![Testing](https://img.shields.io/badge/Testing-pytest-0A9EDC?style=for-the-badge&logo=pytest)
![Status](https://img.shields.io/badge/Status-Active%20development-d97706?style=for-the-badge)

[**Completion roadmap**](COMPLETION_PLAN.md)

</div>

---

## Overview

AI applications generate operational events that can reveal latency, token usage and reliability problems. AgentWatch is designed to turn those events into reproducible analytical datasets without requiring a paid AI API.

The project currently focuses on collection and raw storage. The analytical warehouse and dashboard are planned, not yet available on main.

## Current capabilities

| Component | Status |
| --- | --- |
| Seeded synthetic event generator | Implemented on main |
| Dirty data fixtures (invalid records and duplicate) | Implemented on main |
| JSONL raw storage with exclusive file creation | Implemented on main |
| Generator and writer tests | Present on main |
| Local Ollama collector and collector tests | Available on [feature branch](https://github.com/Banelenelson02/agentwatch-ai/tree/feature/ollama-telemetry-collector) |
| Validation, quarantine and Silver transformation | Planned |
| PostgreSQL analytics and dashboard | Planned |

Synthetic events include model and agent IDs, timestamps, token counts, request status, latency and error codes. The generator uses a seeded random number generator and deterministic identifiers. Deliberately invalid fixtures support future data-quality testing.

## Architecture

### Implemented on main

```mermaid
flowchart LR
    A[Synthetic generator] --> B[Raw events]
    C[Dirty event generator] --> B
    B --> D[JSONL writer]
    D --> E[(Bronze files)]
```
### Target MVP (planned)

```mermaid
flowchart LR
    A[Ollama and synthetic events] --> B[Bronze JSONL]
    B --> C[Validate and deduplicate]
    C --> D[Silver records]
    C --> E[Quarantine]
    D --> F[(PostgreSQL)]
    F --> G[Gold metrics]
    G --> H[Dashboard]
```
Later phases may introduce FastAPI, Airflow, Kafka, Parquet, dbt and optional AWS integration. These are design targets rather than implemented services.

## Tech stack

| Layer | Technology |
| --- | --- |
| Collection and storage | Python, standard library, JSONL |
| Development dependencies | pandas, NumPy, Pydantic |
| Testing and style | pytest, Ruff |
| Local AI telemetry (feature branch) | Ollama, HTTP requests |
| Planned warehouse and presentation | PostgreSQL, SQL, dashboard |

## Getting started

Use Python 3.12 or later and a virtual environment. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.generators.synthetic_generator
python -m src.generators.dirty_data_generator
python -m pytest
```
Write a fresh sample dataset:

```bash
python -c "from src.generators.synthetic_generator import generate_events; from src.storage.jsonl_writer import write_jsonl; print(write_jsonl(generate_events(100, 42), 'data/bronze/demo.jsonl'))"
```
The writer refuses to overwrite an existing file. Choose a new output path for another run. The synthetic demo needs no external AI service.

## Repository structure

```text
src/
  generators/       Synthetic and deliberately dirty events
  storage/          JSONL writer
tests/              Generator and storage tests
data/               Local generated data (not for Git)
docs/               Architecture, contracts, ADRs and development journal
COMPLETION_PLAN.md  Release checklist and Codex prompt
```
## Engineering focus

- Deterministic fixtures and reproducible runs.
- Separate synthetic and observed telemetry.
- Data quality and idempotent processing as release criteria.
- Privacy: avoid committing credentials, private conversations or generated datasets.
- Measure performance before claiming benchmark results.

## Documentation

| Topic | Reference |
| --- | --- |
| Requirements and overview | [Overview](docs/project-overview.md) · [Requirements](docs/requirements.md) |
| Architecture | [High-level design](docs/high-level-design.md) · [Low-level design](docs/low-level-design.md) |
| Data engineering | [Contracts](docs/data-contracts.md) · [Database](docs/database-design.md) · [Quality](docs/data-quality.md) |
| Reliability | [Failure recovery](docs/failure-recovery.md) · [Capacity planning](docs/capacity-planning.md) |
| Decisions and progress | [ADRs](docs/adr/README.md) · [Journal](docs/development-journal/week-01.md) · [Roadmap](docs/roadmap.md) |

## Roadmap

- [ ] Consolidate the local Ollama collector.
- [ ] Build validation, deduplication and quarantine.
- [ ] Load clean events into PostgreSQL and verify SQL metrics.
- [ ] Deliver a local dashboard and automated CI checks.

See [COMPLETION_PLAN.md](COMPLETION_PLAN.md) for acceptance criteria. Tests and benchmarks have not been rerun for this documentation update.

## Inspiration

Inspired by the AI evaluation and monitoring concept in [Net-Africa-2026](https://github.com/adeline-pepela/Net-Africa-2026). AgentWatch is a separate data engineering design, not a copy of that implementation.
