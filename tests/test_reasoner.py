from kgraph.benchmark import build_graph
from kgraph.graph import GraphStore
from kgraph.reasoner import explain, infer


def test_inverse_rule():
    graph = GraphStore()
    graph.add_triple("Ayesha Khan", "works_for", "Northwind Labs")
    infer(graph)
    assert graph.has("Northwind Labs", "employs", "Ayesha Khan")
    triple = graph.get("Northwind Labs", "employs", "Ayesha Khan")
    assert triple.inferred
    assert triple.trace["rule"] == "inverse:works_for"


def test_symmetric_rule():
    graph = GraphStore()
    graph.add_triple("Fatima Noor", "married_to", "Omar Farooq")
    infer(graph)
    assert graph.has("Omar Farooq", "married_to", "Fatima Noor")


def test_transitive_located_in():
    graph = GraphStore()
    graph.add_triple("Portside", "located_in", "North Province")
    graph.add_triple("North Province", "located_in", "Zarnia")
    infer(graph)
    assert graph.has("Portside", "located_in", "Zarnia")
    triple = graph.get("Portside", "located_in", "Zarnia")
    assert triple.trace["rule"] == "transitive:located_in"
    assert len(triple.trace["premises"]) == 2


def test_transitive_part_of_chain_of_three():
    graph = GraphStore()
    graph.add_triple("A", "part_of", "B")
    graph.add_triple("B", "part_of", "C")
    graph.add_triple("C", "part_of", "D")
    infer(graph)
    assert graph.has("A", "part_of", "D")


def test_every_inferred_triple_has_a_trace():
    graph = build_graph()
    infer(graph)
    for triple in graph.inferred_triples():
        assert triple.trace is not None
        assert triple.trace["rule"]
        assert triple.trace["premises"]


def test_inference_is_idempotent():
    graph = build_graph()
    first = infer(graph)
    second = infer(graph)
    assert first
    assert second == []


def test_inferred_confidence_discounted():
    graph = GraphStore()
    graph.add_triple("A", "works_for", "B", confidence=0.95)
    infer(graph)
    assert graph.get("B", "employs", "A").confidence < 0.95


def test_no_self_loops_inferred():
    graph = build_graph()
    infer(graph)
    assert all(t.subject != t.object for t in graph.all_triples())


def test_explain_extracted_and_inferred():
    graph = build_graph()
    infer(graph)
    extracted = graph.get("Ayesha Khan", "founded", "Northwind Labs")
    assert "extracted from doc1" in explain(extracted)
    inferred = graph.get("Northwind Labs", "employs", "Ayesha Khan")
    assert "inverse:works_for" in explain(inferred)
