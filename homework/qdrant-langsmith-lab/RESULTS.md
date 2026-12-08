# Evaluation results

The run was completed on the KVM8 Linux VM on 8 December 2026. Qdrant `v1.16.3` was running in Docker and its health endpoint returned `healthz check passed`.

| Measure | Result |
| --- | ---: |
| Indexed documents | 8 |
| Evaluation queries | 6 |
| Recall@1 | 1.00 |
| Recall@3 | 1.00 |
| Mean search latency | 16.19 ms |
| P50 search latency | 15.92 ms |
| Maximum search latency | 23.46 ms |

The embedding model was `BAAI/bge-small-en-v1.5`. Each expected document was returned as the first result, so this controlled evaluation reached 6/6 correct top-one retrievals. The Qdrant storage volume is persistent and the database service listens only on the VM loopback interface.

LangSmith tracing is implemented in `evaluate_qdrant.py`, but this run has no `LANGSMITH_API_KEY`; therefore no trace was claimed or submitted. Add a personal key to the untracked `.env` file and run the command in the README to produce the trace screenshot.
