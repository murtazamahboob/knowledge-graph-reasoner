from kgraph.corpus import DOCUMENTS, GOLD_TRIPLES
from kgraph.extractor import extract_documents, extract_sentence, split_sentences


def keys(result):
    return {t.key() for t in result.triples}


def test_works_for_pattern():
    result = extract_sentence("Bilal Ahmed works for Northwind Labs.")
    assert keys(result) == {("Bilal Ahmed", "works_for", "Northwind Labs")}


def test_compound_sentence_yields_two_triples():
    result = extract_sentence("Ayesha Khan works for Northwind Labs and lives in Portside.")
    assert keys(result) == {
        ("Ayesha Khan", "works_for", "Northwind Labs"),
        ("Ayesha Khan", "lives_in", "Portside"),
    }


def test_passive_founded_pattern():
    result = extract_sentence("Northwind Labs was founded by Ayesha Khan.")
    assert keys(result) == {("Ayesha Khan", "founded", "Northwind Labs")}


def test_employed_by_pattern():
    result = extract_sentence("Chen Wei is employed by Bluepeak Systems.")
    assert keys(result) == {("Chen Wei", "works_for", "Bluepeak Systems")}


def test_provenance_recorded():
    result = extract_sentence("Sara Malik manages Bluepeak Systems.", doc_id="docX", sentence_index=7)
    triple = result.triples[0]
    assert triple.doc_id == "docX"
    assert triple.sentence_index == 7
    assert triple.sentence == "Sara Malik manages Bluepeak Systems."
    assert 0 < triple.confidence <= 1


def test_negated_relation_not_extracted():
    result = extract_sentence("Bilal Ahmed does not work for Bluepeak Systems.")
    assert result.triples == []
    assert result.negated == ["Bilal Ahmed does not work for Bluepeak Systems."]


def test_distractor_sentence_extracts_nothing():
    result = extract_sentence("Ayesha Khan enjoys hiking near Lakeview.")
    assert result.triples == []


def test_paraphrase_outside_pattern_language_is_missed():
    # Documented limitation: rule-based extraction only sees its patterns.
    result = extract_sentence("Omar Farooq calls Lakeview home.")
    assert result.triples == []


def test_corpus_extraction_matches_gold():
    result = extract_documents(DOCUMENTS)
    assert keys(result) == GOLD_TRIPLES


def test_corpus_negated_sentence_recorded():
    result = extract_documents(DOCUMENTS)
    assert "Bilal Ahmed does not work for Bluepeak Systems." in result.negated
    assert ("Bilal Ahmed", "works_for", "Bluepeak Systems") not in keys(result)


def test_split_sentences():
    assert split_sentences("One here. Two there! Three?") == ["One here.", "Two there!", "Three?"]
