"""Typed triple store with confidence merging and contradiction checks."""

from __future__ import annotations

from dataclasses import dataclass, field

# Functional predicates: at most one object per subject (a person is born
# in one place) or at most one subject per object (a country has one
# capital). Violations are reported as contradictions, never silently
# merged away.
FUNCTIONAL_BY_SUBJECT = {"born_in"}
FUNCTIONAL_BY_OBJECT = {"capital_of"}


@dataclass
class Provenance:
    doc_id: str
    sentence_index: int
    sentence: str


@dataclass
class Triple:
    subject: str
    predicate: str
    object: str
    confidence: float
    provenance: list[Provenance] = field(default_factory=list)
    inferred: bool = False
    trace: dict | None = None

    def key(self) -> tuple[str, str, str]:
        return (self.subject, self.predicate, self.object)


def _merge_confidence(existing: float, new: float) -> float:
    """Independent sources raise confidence, capped at 0.99."""
    return min(0.99, 1.0 - (1.0 - existing) * (1.0 - new))


class GraphStore:
    """A small deterministic knowledge-graph store."""

    def __init__(self, entity_types: dict[str, str] | None = None) -> None:
        self.entity_types: dict[str, str] = dict(entity_types or {})
        self.triples: dict[tuple[str, str, str], Triple] = {}

    # -- entities -------------------------------------------------------
    def add_entity(self, name: str, entity_type: str | None = None) -> None:
        if name not in self.entity_types:
            self.entity_types[name] = entity_type or "entity"
        elif entity_type and self.entity_types[name] == "entity":
            self.entity_types[name] = entity_type

    def entities(self) -> list[str]:
        return sorted(self.entity_types)

    def entity_type(self, name: str) -> str:
        return self.entity_types.get(name, "entity")

    # -- triples --------------------------------------------------------
    def add_triple(
        self,
        subject: str,
        predicate: str,
        object: str,
        confidence: float = 0.95,
        provenance: Provenance | None = None,
        inferred: bool = False,
        trace: dict | None = None,
    ) -> Triple:
        self.add_entity(subject)
        self.add_entity(object)
        key = (subject, predicate, object)
        if key in self.triples:
            existing = self.triples[key]
            existing.confidence = _merge_confidence(existing.confidence, confidence)
            if provenance is not None:
                existing.provenance.append(provenance)
            return existing
        triple = Triple(
            subject=subject,
            predicate=predicate,
            object=object,
            confidence=confidence,
            provenance=[provenance] if provenance else [],
            inferred=inferred,
            trace=trace,
        )
        self.triples[key] = triple
        return triple

    def has(self, subject: str, predicate: str, object: str) -> bool:
        return (subject, predicate, object) in self.triples

    def get(self, subject: str, predicate: str, object: str) -> Triple | None:
        return self.triples.get((subject, predicate, object))

    def all_triples(self) -> list[Triple]:
        return [self.triples[k] for k in sorted(self.triples)]

    def extracted_triples(self) -> list[Triple]:
        return [t for t in self.all_triples() if not t.inferred]

    def inferred_triples(self) -> list[Triple]:
        return [t for t in self.all_triples() if t.inferred]

    def match(
        self,
        subject: str | None = None,
        predicate: str | None = None,
        object: str | None = None,
    ) -> list[Triple]:
        """Return triples matching the given slots (None = wildcard)."""
        out = []
        for triple in self.all_triples():
            if subject is not None and triple.subject != subject:
                continue
            if predicate is not None and triple.predicate != predicate:
                continue
            if object is not None and triple.object != object:
                continue
            out.append(triple)
        return out

    def neighbors(self, entity: str) -> list[tuple[str, str, str]]:
        """Undirected neighbours as (predicate, other_entity, direction).

        direction is "->" when the edge leaves ``entity`` and "<-" when
        it arrives. Sorted for deterministic traversal.
        """
        out: list[tuple[str, str, str]] = []
        for triple in self.all_triples():
            if triple.subject == entity:
                out.append((triple.predicate, triple.object, "->"))
            elif triple.object == entity:
                out.append((triple.predicate, triple.subject, "<-"))
        return sorted(out)

    # -- contradictions ---------------------------------------------------
    def contradictions(self) -> list[dict]:
        """Functional-predicate violations, with the conflicting triples."""
        found: list[dict] = []
        for predicate in sorted(FUNCTIONAL_BY_SUBJECT):
            by_subject: dict[str, set[str]] = {}
            for triple in self.match(predicate=predicate):
                by_subject.setdefault(triple.subject, set()).add(triple.object)
            for subject in sorted(by_subject):
                objects = sorted(by_subject[subject])
                if len(objects) > 1:
                    found.append(
                        {
                            "predicate": predicate,
                            "kind": "multiple_objects",
                            "subject": subject,
                            "objects": objects,
                        }
                    )
        for predicate in sorted(FUNCTIONAL_BY_OBJECT):
            by_object: dict[str, set[str]] = {}
            for triple in self.match(predicate=predicate):
                by_object.setdefault(triple.object, set()).add(triple.subject)
            for obj in sorted(by_object):
                subjects = sorted(by_object[obj])
                if len(subjects) > 1:
                    found.append(
                        {
                            "predicate": predicate,
                            "kind": "multiple_subjects",
                            "object": obj,
                            "subjects": subjects,
                        }
                    )
        return found
