"""Command-line interface: demo, build, query, path, infer, export, bench."""

from __future__ import annotations

import argparse
from pathlib import Path

from .benchmark import build_graph, run_benchmark
from .export import to_dot, to_json, to_svg
from .query import explain_path, find_path, run_pattern
from .reasoner import explain, infer


def _graph_with_inference():
    graph = build_graph()
    infer(graph)
    return graph


def cmd_demo(args) -> int:
    graph = build_graph()
    extracted = graph.extracted_triples()
    print(f"Extracted {len(extracted)} triples from the bundled fictional corpus.")
    for triple in extracted[:5]:
        print(f"  {triple.subject} -{triple.predicate}-> {triple.object}")
    print("  ...")

    added = infer(graph)
    print(f"\nInference added {len(added)} triples (inverse / symmetric / transitive).")
    for key in added[:3]:
        triple = graph.get(*key)
        print(f"  {key[0]} -{key[1]}-> {key[2]}  [{explain(triple)}]")

    conflicts = graph.contradictions()
    print(f"\nContradictions detected: {len(conflicts)}")
    for conflict in conflicts:
        print(f"  {conflict}")

    path = find_path(graph, "Clockwork Garden", "Portside")
    print("\nHow is Clockwork Garden connected to Portside?")
    print(f"  {explain_path(path) if path else 'no path'}")

    out = Path("outputs")
    out.mkdir(exist_ok=True)
    (out / "demo_graph.json").write_text(to_json(graph), encoding="utf-8")
    (out / "demo_graph.svg").write_text(to_svg(graph), encoding="utf-8")
    print("\nWrote outputs/demo_graph.json and outputs/demo_graph.svg")
    return 0


def cmd_build(args) -> int:
    graph = build_graph()
    for triple in graph.extracted_triples():
        print(f"{triple.subject}\t{triple.predicate}\t{triple.object}\t{triple.confidence}")
    return 0


def cmd_query(args) -> int:
    graph = _graph_with_inference()
    for binding in run_pattern(graph, args.pattern):
        print(binding)
    return 0


def cmd_path(args) -> int:
    graph = _graph_with_inference()
    path = find_path(graph, args.start, args.target)
    if path is None:
        print(f"no path from {args.start!r} to {args.target!r}")
        return 1
    print(explain_path(path))
    return 0


def cmd_infer(args) -> int:
    graph = build_graph()
    added = infer(graph)
    for key in added:
        triple = graph.get(*key)
        print(f"{key[0]} -{key[1]}-> {key[2]}  [{explain(triple)}]")
    print(f"{len(added)} inferred triples")
    return 0


def cmd_export(args) -> int:
    graph = _graph_with_inference()
    renderers = {"json": to_json, "dot": to_dot, "svg": to_svg}
    text = renderers[args.format](graph)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


def cmd_bench(args) -> int:
    result = run_benchmark()
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kgraph", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("demo", help="run the bundled demo").set_defaults(func=cmd_demo)
    sub.add_parser("build", help="print extracted triples").set_defaults(func=cmd_build)

    query = sub.add_parser("query", help="run a pattern query")
    query.add_argument("pattern", help='e.g. "?x works_for Northwind Labs"')
    query.set_defaults(func=cmd_query)

    path = sub.add_parser("path", help="find a path between two entities")
    path.add_argument("start")
    path.add_argument("target")
    path.set_defaults(func=cmd_path)

    sub.add_parser("infer", help="print inferred triples with traces").set_defaults(func=cmd_infer)

    export = sub.add_parser("export", help="export the graph")
    export.add_argument("--format", choices=["json", "dot", "svg"], default="json")
    export.add_argument("--out", default=None)
    export.set_defaults(func=cmd_export)

    sub.add_parser("bench", help="run the gold benchmark").set_defaults(func=cmd_bench)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
