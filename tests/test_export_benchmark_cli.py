import json

from kgraph.benchmark import build_graph, run_benchmark
from kgraph.cli import main
from kgraph.export import to_dot, to_json, to_svg
from kgraph.reasoner import infer


def test_json_export_round_trips():
    graph = build_graph()
    infer(graph)
    payload = json.loads(to_json(graph))
    assert payload["entities"]
    assert payload["triples"]
    inferred = [t for t in payload["triples"] if t["inferred"]]
    assert inferred
    assert all(t["trace"] for t in inferred)


def test_dot_export():
    graph = build_graph()
    dot = to_dot(graph)
    assert dot.startswith("digraph knowledge_graph")
    assert '"Ayesha Khan" -> "Northwind Labs"' in dot


def test_svg_export():
    graph = build_graph()
    infer(graph)
    svg = to_svg(graph)
    assert svg.startswith("<svg")
    assert "Ayesha Khan" in svg
    assert "stroke-dasharray" in svg  # inferred edges are dashed


def test_benchmark_scores():
    result = run_benchmark()
    assert result["extracted"] == result["gold"] == 31
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1"] == 1.0
    assert result["inferred"] > 0
    assert len(result["contradictions"]) == 1
    assert result["qa_correct"] == result["qa_total"] == 5
    assert result["qa_accuracy"] == 1.0


def test_cli_bench(capsys):
    assert main(["bench"]) == 0
    out = capsys.readouterr().out
    assert "f1: 1.0" in out


def test_cli_query(capsys):
    assert main(["query", "?x works_for Northwind Labs"]) == 0
    out = capsys.readouterr().out
    assert "Ayesha Khan" in out


def test_cli_path(capsys):
    assert main(["path", "Chen Wei", "Sara Malik"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("Chen Wei")
    assert "Riverdale University" in out or "Bluepeak Systems" in out
    assert "Sara Malik" in out


def test_cli_path_missing(capsys):
    assert main(["path", "Nobody Here", "Zarnia"]) == 1


def test_cli_export_json(capsys):
    assert main(["export", "--format", "json"]) == 0
    out = capsys.readouterr().out
    payload = json.loads(out)
    assert payload["triples"]
