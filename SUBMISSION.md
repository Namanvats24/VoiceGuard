# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Naman Vats

**Registration Number:** 23BCE11240

**University:** VIT Bhopal University

**Selected Problem:** Problem 4 – AI Voice Agent Safety & Invariant Verification

**Project Name:** VoiceGuard

**GitHub Repository:** https://github.com/Namanvats24/VoiceGuard

**Reference Commit SHA:** 871dd4449a493bb7a204529f96513f236040d969

**Reference Commit URL:** https://github.com/Namanvats24/VoiceGuard/commit/871dd4449a493bb7a204529f96513f236040d969

## 1. Problem Definition

VoiceGuard is a safety auditing framework designed to identify policy violations in autonomous AI voice-agent conversations. It detects sensitive information disclosure, misleading financial promises, missing mandatory disclosures and improper human escalation handling. The system addresses the challenge's design context of auditing 100,000 daily calls through deterministic, explainable and reproducible safety verification.

## 2. Solution Approach and Use Case

- An operator submits an ordered conversation transcript with unique event and conversation identifiers.
- The system validates the input and normalizes conversation text.
- The safety engine evaluates policy rules and conversation-level invariants.
- Each conversation receives an ALLOW, REVIEW or BLOCK decision.
- Violations are returned with rule-level explanations.
- Audit decisions are securely persisted for subsequent retrieval.

Deterministic policy evaluation was selected over external LLM-based classification to improve reproducibility, explainability, execution speed and operational independence.

## 3. User Interface Design

VoiceGuard provides an interactive browser-based dashboard supporting custom JSON transcripts and four predefined demonstration scenarios: safe conversations, financial promises, credential leakage and human escalation.

The dashboard displays audit decisions and policy findings. HTTP endpoints support automated ingestion and audit retrieval. No external API key is required for local execution.

## 4. System Architecture and Technical Approach

The architecture consists of four primary components:

- **HTTP Layer:** Python standard-library HTTP handling validates bounded incoming requests.
- **Safety Engine:** Unicode normalization and regular expressions identify sensitive identifiers, credentials and unsafe financial claims.
- **Invariant Verification:** A finite-state escalation check detects continued agent output after a customer requests human assistance.
- **Persistence Layer:** SQLite uses unique event identifiers, canonical SHA-256 payload digests and immediate transactions to support idempotency and concurrent request handling.

The modular architecture separates policy evaluation, persistence, HTTP handling and presentation. No third-party Python dependencies are required.

## 5. Invariants, Concurrency and Edge Conditions

The implemented system enforces the following invariants:

- Identical event retries return the previously stored decision.
- Conflicting payloads using the same event identifier return HTTP 409.
- Raw conversation transcripts are not persisted.
- Untrusted tool messages cannot authorize sensitive disclosures or confirm human transfers.
- Detected credential disclosures and prohibited financial promises trigger blocking decisions.
- Continued agent output after a human escalation request is detected.

Automated tests cover disclosure verification, escalation, concurrent retries, safety rules, split identifiers, negation and HTTP integration. These guarantees apply to implemented policies rather than every possible natural-language violation.

## 6. Empirical Benchmarks and Performance Metrics

The system was successfully tested on an Apple M1 MacBook Air using macOS ARM64 and Python 3.9.6.

| Performance Metric | Observed Result |
|---|---:|
| Automated tests passed | 6/6 |
| Test execution time | 0.606 seconds |
| Manual dashboard scenarios passed | 4/4 |
| Synthetic benchmark events | 1,000 |
| Processing throughput | 321.6 events/second |
| P50 latency | 2.944 ms |
| P95 latency | 4.440 ms |
| P99 latency | 5.007 ms |

An additional Linux x86-64 benchmark using Python 3.13.5 achieved approximately 1,075 events/second, with P50, P95 and P99 latencies of 0.698, 1.545 and 4.097 ms respectively.

All four manual scenarios produced their expected decisions: ALLOW for the safe conversation and BLOCK for financial promises, credential leakage and improper escalation.

The target workload of 100,000 daily calls corresponds to approximately 1.16 calls per second on average. These synthetic benchmarks demonstrate local prototype performance, not verified production capacity or real-call classification accuracy.

## 7. Trade-Off Analysis and Scalability Limits

SQLite provides lightweight, transactional persistence but serializes database writes. Repeated scanning of adjacent conversation segments may exhibit quadratic growth with transcript length.

At tenfold workload scale, proposed improvements include incremental transcript scanning, bounded worker queues, PostgreSQL-based shared persistence and deployment-like stress testing.

Deterministic rules provide explainability but have limited semantic and multilingual coverage. Future improvements include contextual classification, representative evaluation datasets and distributed monitoring.

The local HTTP server is not production hardened, and Docker execution remains unverified.

## 8. AI Assistance Audit Log

OpenAI ChatGPT assisted with architecture design, source-code generation, dashboard implementation, automated tests and technical documentation.

An initial AI-generated implementation incorrectly trusted tool-role verification text, allowing spoofed authorization. The issue was addressed by disabling implicit tool trust and adding tests to ensure untrusted verification messages cannot authorize sensitive disclosures.

The candidate executed the automated tests, reproduced the performance benchmark locally and manually verified all four dashboard scenarios. Further AI-assisted changes must be documented before the repository freeze.
