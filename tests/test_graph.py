from kgraph.benchmark import build_graph
from kgraph.graph import GraphStore, Provenance


def test_add_and_match():
    graph = GraphStore()
    graph.add_triple("A", "works_for", "B")
    graph.add_triple("C", "works_for", "B")
    assert graph.has("A", "works_for", "B")
    assert len(graph.match(predicate="works_for", object="B")) == 2
    assert len(graph.match(subject="A")) == 1


def test_duplicate_triple_merges_confidence_and_provenance():
    graph = GraphStore()
    graph.add_triple("A", "works_for", "B", confidence=0.9, provenance=Provenance("d1", 0, "s1"))
    graph.add_triple("A", "works_for", "B", confidence=0.9, provenance=Provenance("d2", 0, "s2"))
    assert len(graph.all_triples()) == 1
    triple = graph.get("A", "works_for", "B")
    assert triple.confidence > 0.9
    assert len(triple.provenance) == 2


def test_confidence_capped():
    graph = GraphStore()
    for i in range(10):
        graph.add_triple("A", "works_for", "B", confidence=0.95)
    assert graph.get("A", "works_for", "B").confidence <= 0.99


def test_entity_types_from_gazetteer():
    graph = build_graph()
    assert graph.entity_type("Ayesha Khan") == "person"
    assert graph.entity_type("Zarnia") == "country"
    assert graph.entity_type("Unknown Thing") == "entity"


def test_neighbors_sorted_and_directional():
    graph = GraphStore()
    graph.add_triple("A", "works_for", "B")
    graph.add_triple("C", "works_for", "B")
    neighbors = graph.neighbors("B")
    assert ("works_for", "A", "<-") in neighbors
    assert ("works_for", "C", "<-") in neighbors
    assert neighbors == sorted(neighbors)


def test_capital_contradiction_detected():
    graph = build_graph()
    conflicts = graph.contradictions()
    assert len(conflicts) == 1
    conflict = conflicts[0]
    assert conflict["predicate"] == "capital_of"
    assert conflict["object"] == "Zarnia"
    assert conflict["subjects"] == ["Lakeview", "Portside"]


def test_born_in_contradiction_detected():
    graph = build_graph()
    graph.add_triple("A", "born_in", "X")
    graph.add_triple("A", "born_in", "Y")
    conflicts = graph.contradictions()
    assert len(conflicts) == 1
    assert conflicts[0]["kind"] == "multiple_objects"


def test_second_employer_is_not_a_contradiction():
    graph = GraphStore()
    graph.add_triple("A", "works_for", "X")
    graph.add_triple("A", "works_for", "Y")
    assert graph.contradictions() == []
