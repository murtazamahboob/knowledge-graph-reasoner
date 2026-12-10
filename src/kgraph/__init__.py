"""Knowledge Graph Builder & Reasoner.

Rule-based entity/relation extraction from text into a typed triple
store, with provenance for every fact, contradiction detection for
functional predicates, inference rules (inverse / symmetric /
transitive) that carry explanation traces, pattern queries, multi-hop
path finding, and JSON / Graphviz DOT / SVG export.

Offline, deterministic, standard library only — no model, no API key.
"""

from .benchmark import build_graph, run_benchmark
from .extractor import extract_documents, extract_sentence
from .graph import GraphStore, Triple
from .query import explain_path, find_path, run_pattern
from .reasoner import explain, infer

__all__ = [
    "GraphStore",
    "Triple",
    "build_graph",
    "run_benchmark",
    "extract_documents",
    "extract_sentence",
    "explain",
    "explain_path",
    "find_path",
    "infer",
    "run_pattern",
]

__version__ = "1.0.0"
