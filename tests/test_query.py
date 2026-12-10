import pytest

from kgraph.benchmark import build_graph
from kgraph.query import explain_path, find_path, parse_pattern, run_pattern
from kgraph.reasoner import infer


@pytest.fixture(scope="module")
def graph():
    g = build_graph()
    infer(g)
    return g


def test_parse_pattern_known_predicate():
    assert parse_pattern("?x works_for Northwind Labs") == ("?x", "works_for", "Northwind Labs")


def test_parse_pattern_variable_predicate():
    assert parse_pattern("Ayesha Khan ?p Portside") == ("Ayesha Khan", "?p", "Portside")


def test_parse_pattern_rejects_garbage():
    with pytest.raises(ValueError):
        parse_pattern("just some words")


def test_pattern_query_subject_variable(graph):
    bindings = run_pattern(graph, "?x works_for Northwind Labs")
    names = {b["?x"] for b in bindings}
    assert names == {"Ayesha Khan", "Bilal Ahmed", "Omar Farooq"}


def test_pattern_query_predicate_variable(graph):
    bindings = run_pattern(graph, "Ayesha Khan ?p Portside")
    predicates = {b["?p"] for b in bindings}
    assert predicates == {"lives_in"}


def test_pattern_query_inferred_predicate(graph):
    bindings = run_pattern(graph, "?x located_in Zarnia")
    names = {b["?x"] for b in bindings}
    # Direct (provinces) plus transitive (cities, university, companies).
    assert {"North Province", "South Province", "Portside", "Lakeview"} <= names


def test_pattern_query_no_match(graph):
    assert run_pattern(graph, "?x works_for Riverdale University") == []


def test_path_direct(graph):
    path = find_path(graph, "Ayesha Khan", "Northwind Labs")
    assert len(path) == 1
    # Forward edges (works_for/founded) or their inferred inverses are
    # all equally valid one-hop answers.
    assert path[0]["predicate"] in {"works_for", "founded", "employs", "founded_by"}


def test_path_multi_hop(graph):
    path = find_path(graph, "Clockwork Garden", "Portside")
    assert path is not None
    assert len(path) == 3
    assert path[0]["from"] == "Clockwork Garden"
    assert path[-1]["to"] == "Portside"


def test_path_same_entity(graph):
    assert find_path(graph, "Zarnia", "Zarnia") == []


def test_path_unknown_entity(graph):
    assert find_path(graph, "Nobody Here", "Zarnia") is None
    assert find_path(graph, "Zarnia", "Nobody Here") is None


def test_path_is_shortest(graph):
    path = find_path(graph, "Bilal Ahmed", "Omar Farooq")
    assert len(path) == 2  # both work for Northwind Labs


def test_explain_path_format(graph):
    path = find_path(graph, "Chen Wei", "Sara Malik")
    text = explain_path(path)
    assert text.startswith("Chen Wei")
    # Two equally short routes exist: via their shared university, or
    # via Bluepeak Systems (Chen works there, Sara manages it).
    assert "Riverdale University" in text or "Bluepeak Systems" in text
    assert text.endswith("Sara Malik")
