# VoiceGuard — Yubi Problem 4
Naman Vats | VIT Bhopal University | B.Tech CSE 2023–2027

## Quick start
Python 3.10+ (tested on 3.13.5). No external packages or API keys.

- `python3 run.py` — run tests and sample benchmark end to end.
- `python3 run.py --server` — start dashboard at http://127.0.0.1:8000.
- `docker build -t voiceguard . && docker run --rm voiceguard` — optional container verification (not tested here).

Choose a sample or edit the JSON in the dashboard. Use a new event ID for changed inputs. The HTTP interface accepts POST /v1/conversations/events, GET /v1/audits/{event_id}, and GET /health. Optional VOICEGUARD_API_TOKEN enables bearer authentication. Local demonstration only; do not expose the server to the internet.

## Architecture
Browser/HTTP → bounded input validation → Unicode and spoken-digit normalization → deterministic policy rules and escalation state → SQLite transaction → decision and rule IDs. The database stores a payload digest and decision, not raw transcript. Tool text is untrusted in the HTTP interface: it cannot authorize account disclosure or confirm transfer. The engine has a trusted-tools mode for future authenticated integrations, tested separately. A block is an audit recommendation, not live call interception.

## Verification
`benchmark.txt` contains actual test and synthetic benchmark output. Tests cover financial claims, negation, credentials, split identifiers, disclosure, escalation, duplicate writes, spoofed tool verification and HTTP conflict handling. 100,000 calls/day corresponds to 1.16 calls/s average; peak load and production capacity are not established. Benchmark uses 1,000 short sequential synthetic events through engine and SQLite, not HTTP. No representative accuracy estimate. English patterns may miss paraphrases and overblock; repeated scans of adjacent output can be quadratic. No audio transcription, distributed storage, production rate limiting or real authenticated tool integration. Docker base tag is version-pinned but not digest-pinned. No third-party dependencies.

## Submission
Fill in your actual roll number and GitHub URL in SUBMISSION.md. Commit, push, then obtain `git rev-parse HEAD` and send the exact SHA to the coordinator. A commit cannot contain its own final SHA; record the final SHA in the external submission. Do not commit database files or secrets. Review and understand the code and AI assistance disclosure before submission.
