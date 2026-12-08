# Week 03: Real AI Telemetry and Batch Ingestion

## Project Information

- Project: AgentWatch AI
- Development date: 2 December 2026
- Branch: feature/ollama-telemetry-collector
- Milestone: Real AI Telemetry Collection
- Status: In progress

## 1. Objectives

The objective of this development session was to move
beyond synthetic data generation and introduce real
AI telemetry into AgentWatch AI.

I wanted to collect actual performance metrics from
a locally running AI model while maintaining
compatibility with the existing telemetry schema.

## 2. Work Completed

- Installed Ollama on macOS using Homebrew.
- Configured automatic Ollama service startup.
- Downloaded and executed Qwen 2.5 (0.5B).
- Tested the Ollama REST API using curl.
- Implemented a Python telemetry collector.
- Normalised real telemetry into our existing schema.
- Verified compatibility between real and synthetic data.
- Implemented failure handling.
- Standardised latency measurements.
- Implemented sequential batch ingestion.
- Added 19 new automated unit tests.
- Configured Git to ignore macOS system files.

## 3. Engineering Decisions

### 3.1 Local AI Inference

I chose Ollama because it allows AI models to run
locally without relying on paid external APIs.

Qwen 2.5 (0.5B) was selected because it is lightweight
and suitable for my MacBook Neo.

The primary objective is data engineering and AI
observability rather than training language models.

### 3.2 REST API and Python Requests

I chose the requests library to communicate with
Ollama through its REST API.

This separates the inference engine from the data
collection component and provides practical
experience with HTTP requests and JSON responses.

### 3.3 Telemetry Normalisation

Different data sources often return different field
names, formats and measurement units.

I implemented normalisation to ensure that real
and synthetic telemetry share the same 15 fields.

This reduces complexity in downstream processing,
database ingestion and analytics.

Matching field names is an initial compatibility
check rather than complete data validation.

### 3.4 Unique Identifiers

Real telemetry uses UUID version 4, while synthetic
telemetry uses deterministic UUID version 5.

Event IDs identify individual requests.

Session IDs group related requests into batches.

UUIDs allow identifiers to be generated without
depending on a central database counter.

### 3.5 Failure Handling

Failed requests are recorded instead of discarded
because failures provide valuable operational data.

Ignoring failed requests would produce misleading
system reliability metrics.

Supported error categories include:

- timeout
- connection_error
- model_unavailable
- http_error
- invalid_response
- request_error

Unavailable token counts are represented as null
rather than zero to preserve data accuracy.

### 3.6 Latency Measurement

The initial implementation measured successful and
failed requests differently.

I corrected this by using time.perf_counter()
inside the capture_event function.

This provides consistent end-to-end measurements
from the application's perspective.

A monotonic clock is suitable for elapsed-time
measurement because system clock adjustments do
not affect the measured duration.

### 3.7 Batch Ingestion

The batch collector accepts multiple prompts and
collects telemetry for every request.

All events in a batch share one session ID while
retaining unique event IDs.

Sequential processing was chosen to simplify the
implementation and manage local hardware resources.

Concurrent and streaming ingestion may be
introduced in future milestones.

### 3.8 Automated Testing

I used pytest, unittest.mock and monkeypatch to
test the collectors independently of Ollama.

Mocking allows controlled testing of successful
responses, network failures, timeouts and invalid
data without running an actual AI model.

Live integration checks remain important because
mocked tests cannot verify actual inference.

### 3.9 Incremental Git Workflow

I adopted smaller and more frequent Git commits.

This improves traceability, simplifies debugging
and makes individual changes easier to review.

Each completed feature is tested before being
committed and pushed to GitHub.

## 4. Real Telemetry Results

| Prompt | Latency (ms) | Output tokens | Status |
|---|---:|---:|---|
| Python | 1917 | 31 | Success |
| SQL | 224 | 17 | Success |
| Docker | 237 | 20 | Success |

### Batch Summary

- Total requests: 3
- Successful requests: 3
- Failed requests: 0
- Success rate: 100%
- Average latency: 792.67 ms
- Total output tokens: 68
- Unique sessions: 1
- Unique event IDs: 3

The first request took longer than subsequent
requests. Model loading and caching may explain
this difference, but further testing is required.

## 5. Challenges and Resolutions

### Ollama Server Availability

Ollama stopped running after shutting down my
MacBook.

I resolved this by configuring Ollama as a
Homebrew service.

### Python Import Errors

Several import errors occurred because Python
source files were empty or had unsaved changes.

I resolved these by saving the files and verifying
imports before running larger tests.

### Synthetic Generator Regression

The synthetic generator was accidentally replaced
with an earlier implementation.

I inspected the Git diff, backed up the modified
file and restored the committed implementation.

All existing tests passed after restoration.

### Syntax Error

An accidental character caused a SyntaxError.

Removing the character restored functionality.

### Ruff Validation

Ruff identified an inappropriate ValueError when
checking for an incorrect data type.

I replaced it with TypeError and successfully
passed subsequent linting checks.

## 6. Automated Testing Results

| Component | Passing tests |
|---|---:|
| Synthetic generator | 7 |
| Dirty data generator | 7 |
| JSONL writer | 3 |
| Ollama collector | 12 |
| Batch collector | 7 |
| Total | 36 |

Final test result:

    36 passed in 0.19s

Previous test count: 17

New tests introduced: 19

All 36 tests passed.

Ruff reported no issues in the checked files.

## 7. Git Commit History

| Commit | Description |
|---|---|
| f8fd016 | feat: implement real Ollama telemetry collection |
| 94791d5 | test: add Ollama collector unit tests |
| 8db6b75 | feat: implement batch telemetry collection |
| 1ca676c | test: add batch collector unit tests |
| 1b397ce | chore: ignore macOS system files |

All listed commits were successfully pushed to
the remote feature branch.

## 8. Skills Developed

- REST API data extraction
- Local AI inference
- JSON processing
- Data normalisation
- Schema compatibility
- Exception handling
- Performance measurement
- Batch ingestion
- Automated unit testing
- Mocking and dependency isolation
- Regression testing
- Git version control
- Service lifecycle management

## 9. Current Limitations

- Real telemetry batches remain in memory.
- Persistent Bronze storage integration is pending.
- Batch processing is currently sequential.
- Additional Ollama performance metrics are not
  retained in the standard telemetry schema.
- Full schema validation remains outstanding.
- Deduplication remains outstanding.
- Pipeline orchestration is not implemented.
- The feature branch has not been merged into main.

## 10. Next Development Session

1. Implement a reusable ingestion pipeline.
2. Integrate the existing JSONL writer.
3. Persist real telemetry into the Bronze layer.
4. Implement storage integration tests.
5. Complete the telemetry ingestion milestone.
6. Open and merge a pull request into main.
7. Begin Silver layer data validation.

## 11. Personal Reflection

This session helped me understand that data
engineering involves more than collecting and
storing information.

Reliable data pipelines require consistent schemas,
meaningful measurements, appropriate error handling
and comprehensive testing.

Introducing real AI telemetry has made AgentWatch AI
more practical because it can now collect actual
operational data instead of relying entirely on
simulated datasets.

I also recognised the importance of understanding
the reasoning behind each engineering decision.

Moving forward, I want to prioritise learning,
incremental development and reliable engineering
practices while building an end-to-end data
engineering platform for AI observability.
