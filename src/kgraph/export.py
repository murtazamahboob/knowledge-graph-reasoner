"""Export the graph as JSON, Graphviz DOT, or a standalone SVG view."""

from __future__ import annotations

import json
import math
from xml.sax.saxutils import escape

from .graph import GraphStore


def to_json(graph: GraphStore) -> str:
    payload = {
        "entities": [
            {"name": name, "type": graph.entity_type(name)} for name in graph.entities()
        ],
        "triples": [
            {
                "subject": t.subject,
                "predicate": t.predicate,
                "object": t.object,
                "confidence": t.confidence,
                "inferred": t.inferred,
                "trace": t.trace,
                "provenance": [
                    {
                        "doc_id": p.doc_id,
                        "sentence_index": p.sentence_index,
                        "sentence": p.sentence,
                    }
                    for p in t.provenance
                ],
            }
            for t in graph.all_triples()
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


def to_dot(graph: GraphStore) -> str:
    lines = ["digraph knowledge_graph {", '  rankdir="LR";']
    for name in graph.entities():
        lines.append(f'  "{name}" [label="{name}\\n({graph.entity_type(name)})"];')
    for triple in graph.all_triples():
        style = ' [style="dashed"]' if triple.inferred else ""
        lines.append(
            f'  "{triple.subject}" -> "{triple.object}" [label="{triple.predicate}"]{style};'
        )
    lines.append("}")
    return "\n".join(lines) + "\n"


def to_svg(graph: GraphStore, width: int = 960, height: int = 720) -> str:
    """Circular-layout SVG. Deterministic: entities sorted, fixed layout."""
    entities = graph.entities()
    cx, cy = width / 2, height / 2
    radius = min(width, height) / 2 - 90
    positions: dict[str, tuple[float, float]] = {}
    for index, name in enumerate(entities):
        angle = 2 * math.pi * index / max(1, len(entities)) - math.pi / 2
        positions[name] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" fill="#0f172a"/>',
        "<title>Knowledge graph (solid = extracted, dashed = inferred)</title>",
    ]
    for triple in graph.all_triples():
        x1, y1 = positions[triple.subject]
        x2, y2 = positions[triple.object]
        dash = ' stroke-dasharray="5,4"' if triple.inferred else ""
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#64748b" stroke-width="1.2"{dash}/>'
        )
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        parts.append(
            f'<text x="{mx:.1f}" y="{my:.1f}" fill="#94a3b8" font-size="9" '
            f'text-anchor="middle">{escape(triple.predicate)}</text>'
        )
    for name in entities:
        x, y = positions[name]
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#38bdf8"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y - 12:.1f}" fill="#e2e8f0" font-size="11" '
            f'text-anchor="middle">{escape(name)}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
