"""Small reproducible Qdrant retrieval evaluation with optional LangSmith tracing."""

from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

COLLECTION = "homework_knowledge_base"
MODEL = "BAAI/bge-small-en-v1.5"
REPORT = Path("results/evaluation_report.json")

DOCUMENTS = [
    ("qdrant", "Qdrant is an open-source vector database for semantic search and recommendation."),
    ("vectors", "A vector embedding represents the semantic meaning of text as a list of numbers."),
    ("filtering", "Qdrant supports payload filtering together with vector similarity search."),
    ("persistence", "Qdrant stores collections on disk so data survives container restarts."),
    ("langsmith", "LangSmith records traces of LLM and retrieval workflows for debugging and evaluation."),
    ("recall", "Recall at k measures whether the expected relevant document occurs among the first k search results."),
    ("hnsw", "Qdrant uses HNSW indexes for efficient approximate nearest-neighbor search."),
    ("docker", "Docker runs Qdrant in an isolated container with a persistent named volume."),
]

QUERIES = [
    ("What is Qdrant used for?", "qdrant"),
    ("How do embeddings represent text meaning?", "vectors"),
    ("How does Qdrant filter vectors with metadata payload conditions?", "filtering"),
    ("Why does the database retain data after restart?", "persistence"),
    ("What tool helps inspect retrieval workflow traces?", "langsmith"),
    ("How is retrieval quality measured when the answer must be in top results?", "recall"),
]


def wait_for_qdrant(client: QdrantClient) -> None:
    for _ in range(30):
        try:
            client.get_collections()
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Qdrant did not become ready on http://127.0.0.1:6333")


def main() -> None:
    client = QdrantClient(url=os.getenv("QDRANT_URL", "http://127.0.0.1:6333"))
    wait_for_qdrant(client)
    embedding_model = TextEmbedding(model_name=MODEL)
    document_vectors = list(embedding_model.embed([text for _, text in DOCUMENTS]))
    vector_size = len(document_vectors[0])

    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
    )
    client.upload_collection(
        collection_name=COLLECTION,
        vectors=document_vectors,
        payload=[{"document_id": doc_id, "text": text} for doc_id, text in DOCUMENTS],
        ids=list(range(len(DOCUMENTS))),
    )

    latencies_ms: list[float] = []
    hits_at_1 = 0
    hits_at_3 = 0
    examples: list[dict[str, object]] = []

    def search(query: str):
        query_vector = next(embedding_model.embed([query]))
        return client.query_points(
            collection_name=COLLECTION,
            query=query_vector,
            limit=3,
            with_payload=True,
        ).points

    trace_enabled = False
    if os.getenv("LANGSMITH_API_KEY"):
        try:
            from langsmith import traceable

            search = traceable(name="qdrant-vector-search", run_type="retriever")(search)
            trace_enabled = True
        except Exception as exc:  # tracing must not hide a valid Qdrant result
            print(f"LangSmith tracing unavailable: {exc}")

    for query, expected_id in QUERIES:
        started = time.perf_counter()
        result = search(query)
        latency_ms = (time.perf_counter() - started) * 1000
        ids = [point.payload["document_id"] for point in result]
        latencies_ms.append(latency_ms)
        hits_at_1 += ids[0] == expected_id
        hits_at_3 += expected_id in ids
        examples.append(
            {"query": query, "expected": expected_id, "top_3": ids, "latency_ms": round(latency_ms, 2)}
        )

    report = {
        "collection": COLLECTION,
        "embedding_model": MODEL,
        "documents_indexed": len(DOCUMENTS),
        "queries": len(QUERIES),
        "recall_at_1": round(hits_at_1 / len(QUERIES), 3),
        "recall_at_3": round(hits_at_3 / len(QUERIES), 3),
        "latency_ms": {
            "mean": round(statistics.mean(latencies_ms), 2),
            "p50": round(statistics.median(latencies_ms), 2),
            "max": round(max(latencies_ms), 2),
        },
        "langsmith_trace_sent": trace_enabled,
        "examples": examples,
    }
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
