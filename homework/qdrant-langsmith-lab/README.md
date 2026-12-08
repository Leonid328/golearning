# Qdrant evaluation and LangSmith tracing

This homework deploys Qdrant on a Linux VM with Docker, loads a small semantic-search collection, and measures retrieval recall and latency.

## Run on the VM

```bash
cp .env.example .env
docker compose up -d
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
set -a; . ./.env; set +a
python evaluate_qdrant.py
```

Qdrant is bound to `127.0.0.1` on the VM; it is not publicly exposed. Results are saved in `results/evaluation_report.json`.

## LangSmith

Add a personal LangSmith key to `.env` before running the evaluation:

```bash
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=qdrant-homework
```

The key is intentionally excluded from Git. With a valid key, the run appears in the selected LangSmith project and `langsmith_trace_sent` is `true` in the result file.

## What to submit

1. Screenshot of `docker compose ps` and the Qdrant health endpoint.
2. Screenshot of `evaluate_qdrant.py` showing recall and latency.
3. Screenshot of the LangSmith trace (only after adding a personal key).
4. A Google Drive folder link containing those screenshots and this repository link.
