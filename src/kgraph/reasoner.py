"""Inference rules with explanation traces.

Three rule families, applied to a fixpoint:

* **inverse** — ``works_for`` implies ``employs`` in the other direction;
* **symmetric** — ``married_to`` and ``collaborates_with`` hold both ways;
* **transitive** — ``located_in`` and ``part_of`` chain
  (city in region, region in country => city in country).

Every inferred triple carries a trace naming the rule and the premise
triple(s) it came from, and a slightly discounted confidence. No triple
is ever inferred without a trace — that invariant is tested.
"""

from __future__ import annotations

from .graph import GraphStore

INVERSE: dict[str, str] = {
    "works_for": "employs",
    "founded": "founded_by",
    "authored": "authored_by",
    "manages": "managed_by",
    "lives_in": "has_resident",
    "born_in": "birthplace_of",
    "located_in": "contains",
    "part_of": "has_part",
    "capital_of": "has_capital",
    "studied_at": "has_alumnus",
}
# Inverses of inverses, so inferred triples can themselves be inverted.
INVERSE.update({v: k for k, v in list(INVERSE.items())})

SYMMETRIC = {"married_to", "collaborates_with"}
TRANSITIVE = {"located_in", "part_of"}

_DISCOUNT = 0.95


def _infer_once(graph: GraphStore) -> list[tuple[str, str, str]]:
    """One inference pass; returns keys of newly added triples."""
    added: list[tuple[str, str, str]] = []
    current = graph.all_triples()

    def propose(subject: str, predicate: str, object: str, rule: str, premises, confidence: float) -> None:
        if subject == object or graph.has(subject, predicate, object):
            return
        graph.add_triple(
            subject,
            predicate,
            object,
            confidence=round(confidence * _DISCOUNT, 4),
            inferred=True,
            trace={"rule": rule, "premises": [list(p) for p in premises]},
        )
        added.append((subject, predicate, object))

    for triple in current:
        key = triple.key()
        inverse = INVERSE.get(triple.predicate)
        if inverse:
            propose(
                triple.object,
                inverse,
                triple.subject,
                f"inverse:{triple.predicate}",
                [key],
                triple.confidence,
            )
        if triple.predicate in SYMMETRIC:
            propose(
                triple.object,
                triple.predicate,
                triple.subject,
                f"symmetric:{triple.predicate}",
                [key],
                triple.confidence,
            )

    for predicate in sorted(TRANSITIVE):
        edges = graph.match(predicate=predicate)
        by_subject: dict[str, list] = {}
        for edge in edges:
            by_subject.setdefault(edge.subject, []).append(edge)
        for first in edges:
            for second in by_subject.get(first.object, []):
                propose(
                    first.subject,
                    predicate,
                    second.object,
                    f"transitive:{predicate}",
                    [first.key(), second.key()],
                    min(first.confidence, second.confidence),
                )
    return added


def infer(graph: GraphStore, max_rounds: int = 10) -> list[tuple[str, str, str]]:
    """Run inference to a fixpoint; return all newly inferred keys."""
    all_added: list[tuple[str, str, str]] = []
    for _ in range(max_rounds):
        added = _infer_once(graph)
        if not added:
            break
        all_added.extend(added)
    return all_added


def explain(triple) -> str:
    """Human-readable explanation for one triple."""
    if not triple.inferred:
        if triple.provenance:
            prov = triple.provenance[0]
            return f"extracted from {prov.doc_id} sentence {prov.sentence_index}: \"{prov.sentence}\""
        return "extracted (no provenance recorded)"
    trace = triple.trace or {}
    premises = "; ".join(f"{s} -{p}-> {o}" for s, p, o in trace.get("premises", []))
    return f"inferred by {trace.get('rule', 'unknown rule')} from [{premises}]"
