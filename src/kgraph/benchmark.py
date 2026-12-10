"""Benchmark extraction and multi-hop QA against the bundled gold data."""

from __future__ import annotations

from .corpus import DOCUMENTS, ENTITY_TYPES, GOLD_PATHS, GOLD_TRIPLES
from .extractor import extract_documents
from .graph import GraphStore, Provenance
from .query import find_path
from .reasoner import infer


def build_graph() -> GraphStore:
    """Extract the bundled corpus into a graph (no inference yet)."""
    graph = GraphStore(ENTITY_TYPES)
    result = extract_documents(DOCUMENTS)
    for triple in result.triples:
        graph.add_triple(
            triple.subject,
            triple.predicate,
            triple.object,
            confidence=triple.confidence,
            provenance=Provenance(triple.doc_id, triple.sentence_index, triple.sentence),
        )
    return graph


def run_benchmark() -> dict:
    graph = build_graph()
    extracted = {t.key() for t in graph.extracted_triples()}
    true_pos = len(extracted & GOLD_TRIPLES)
    precision = true_pos / len(extracted) if extracted else 0.0
    recall = true_pos / len(GOLD_TRIPLES) if GOLD_TRIPLES else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    inferred = infer(graph)
    qa_correct = 0
    for start, target, expected_hops in GOLD_PATHS:
        path = find_path(graph, start, target)
        if path is not None and len(path) == expected_hops:
            qa_correct += 1

    return {
        "extracted": len(extracted),
        "gold": len(GOLD_TRIPLES),
        "true_positives": true_pos,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "inferred": len(inferred),
        "total_triples": len(graph.all_triples()),
        "contradictions": graph.contradictions(),
        "qa_correct": qa_correct,
        "qa_total": len(GOLD_PATHS),
        "qa_accuracy": round(qa_correct / len(GOLD_PATHS), 4) if GOLD_PATHS else 0.0,
    }
