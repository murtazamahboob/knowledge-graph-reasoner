"""Pattern queries and multi-hop path finding with explanations.

Pattern format: ``<subject> <predicate> <object>`` where any slot may be
a ``?variable`` and entity names may contain spaces. The predicate is
found by scanning for a known predicate name (extracted or inferred);
a ``?variable`` predicate is also accepted. Examples:

* ``?x works_for Northwind Labs``
* ``Ayesha Khan ?p Portside``
* ``?x located_in Zarnia``
"""

from __future__ import annotations

import re
from collections import deque

from .graph import GraphStore
from .reasoner import INVERSE, SYMMETRIC, TRANSITIVE

KNOWN_PREDICATES = sorted(
    {
        "works_for", "founded", "lives_in", "born_in", "located_in",
        "manages", "authored", "part_of", "capital_of", "married_to",
        "collaborates_with", "studied_at",
        *INVERSE.keys(),
        *SYMMETRIC,
        *TRANSITIVE,
    },
    key=len,
    reverse=True,
)

_VAR = re.compile(r"^\?[A-Za-z_][A-Za-z0-9_]*$")


def parse_pattern(text: str) -> tuple[str, str, str]:
    """Split a pattern string into (subject, predicate, object) slots."""
    text = text.strip()
    for predicate in KNOWN_PREDICATES:
        marker = f" {predicate} "
        if marker in text:
            subject, obj = text.split(marker, 1)
            return subject.strip(), predicate, obj.strip()
    # Variable predicate: "<subject> ?p <object>".
    match = re.match(r"^(.+?)\s+(\?[A-Za-z_][A-Za-z0-9_]*)\s+(.+)$", text)
    if match:
        return match.group(1).strip(), match.group(2), match.group(3).strip()
    raise ValueError(
        f"cannot parse pattern {text!r}: expected '<subject> <predicate> <object>' "
        f"with a known predicate or a ?variable predicate"
    )


def run_pattern(graph: GraphStore, text: str) -> list[dict[str, str]]:
    """Run a pattern query; return variable bindings, sorted."""
    subject, predicate, obj = parse_pattern(text)

    def slot(value: str) -> str | None:
        return None if _VAR.match(value) else value

    bindings: list[dict[str, str]] = []
    for triple in graph.match(slot(subject), slot(predicate), slot(obj)):
        binding: dict[str, str] = {}
        for token, actual in (
            (subject, triple.subject),
            (predicate, triple.predicate),
            (obj, triple.object),
        ):
            if _VAR.match(token):
                if token in binding and binding[token] != actual:
                    binding = None  # type: ignore[assignment]
                    break
                binding[token] = actual
        if binding is not None:
            bindings.append(binding)
    return sorted(bindings, key=lambda b: sorted(b.items()))


def find_path(graph: GraphStore, start: str, target: str) -> list[dict] | None:
    """Shortest undirected path between two entities, with each hop.

    Returns a list of steps ``{from, predicate, to, direction}`` where
    direction is ``->`` for a forward edge and ``<-`` for a traversed
    reverse edge. Returns ``None`` when no path exists (including when
    either entity is unknown).
    """
    if start not in graph.entity_types or target not in graph.entity_types:
        return None
    if start == target:
        return []
    queue: deque[str] = deque([start])
    parent: dict[str, tuple[str, str, str] | None] = {start: None}
    while queue:
        node = queue.popleft()
        for predicate, other, direction in graph.neighbors(node):
            if other in parent:
                continue
            parent[other] = (node, predicate, direction)
            if other == target:
                steps: list[dict] = []
                cursor = target
                while parent[cursor] is not None:
                    prev, pred, dirn = parent[cursor]  # type: ignore[misc]
                    steps.append(
                        {"from": prev, "predicate": pred, "to": cursor, "direction": dirn}
                    )
                    cursor = prev
                return list(reversed(steps))
            queue.append(other)
    return None


def explain_path(steps: list[dict]) -> str:
    """Render a path as one readable line."""
    if not steps:
        return "(same entity)"
    parts = [steps[0]["from"]]
    for step in steps:
        arrow = f"-{step['predicate']}->" if step["direction"] == "->" else f"<-{step['predicate']}-"
        parts.append(f"{arrow} {step['to']}")
    return " ".join(parts)
