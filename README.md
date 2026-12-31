# ple-harness-corco

Agent harness for the Kaggle competition **Google – Agent Harness on Physical-Engineering's Last Exam (PLE)**.

- `serve.py` – WebSocket entrypoint (PLE serve protocol, via `taskbridge.py` from the official kit).
- `harness.py` – the agent: engineering system prompt → tool loop (bash / read / write / edit / task MCP tools)
  → deliverable gate (required output paths checked in the container) → independent read-only verifier
  → one fix round. Engine (streaming, retries, compaction, MCP catalog) is the official `custom-openai` sample.
- `submission.yaml` – declares `google-cloud/gemini-3.8-flash`; `TIME_BUDGET_SEC` caps wall-clock per task.
- `artifacts/` – dev-set outputs exported by `eval/run.py` (see the Writeup for the generating model and judge).
- `.github/workflows/dev-run.yml` – runs `kit check` / `eval/run.py` on GitHub-hosted runners.

License: Apache-2.0. `taskbridge.py` and the engine in `harness.py` are © Google LLC (Apache-2.0).
