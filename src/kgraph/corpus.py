"""Bundled fictional corpus with gold triples and gold path questions.

Everything here is invented for this project: the country Zarnia, its
provinces and cities, two fictional companies, a fictional university, a
fictional book, and six fictional people. No real documents, people or
places are used.

One document (``doc2``) is deliberately unreliable: it claims a second
capital for Zarnia, which the graph must flag as a contradiction, and it
gives Omar Farooq a second employer, which is *not* a contradiction
(``works_for`` is not a functional predicate).
"""

from __future__ import annotations

# Gazetteer used only to type entities. Relation extraction itself is
# pattern-based (see extractor.py) and does not need this list.
ENTITY_TYPES: dict[str, str] = {
    "Ayesha Khan": "person",
    "Bilal Ahmed": "person",
    "Sara Malik": "person",
    "Omar Farooq": "person",
    "Chen Wei": "person",
    "Fatima Noor": "person",
    "Northwind Labs": "company",
    "Bluepeak Systems": "company",
    "Zarnia Tech Group": "company",
    "Riverdale University": "university",
    "Clockwork Garden": "book",
    "Portside": "city",
    "Hillcrest": "city",
    "Lakeview": "city",
    "North Province": "region",
    "South Province": "region",
    "Zarnia": "country",
}

DOCUMENTS: dict[str, list[str]] = {
    "doc1": [
        "Northwind Labs is located in Portside.",
        "Portside is located in North Province.",
        "North Province is located in Zarnia.",
        "Ayesha Khan founded Northwind Labs.",
        "Ayesha Khan works for Northwind Labs and lives in Portside.",
        "Bilal Ahmed works for Northwind Labs.",
        "Bilal Ahmed lives in Hillcrest.",
        "Hillcrest is located in North Province.",
        "Sara Malik manages Bluepeak Systems.",
        "Bluepeak Systems is located in Lakeview.",
        "Lakeview is located in South Province.",
        "South Province is located in Zarnia.",
        "Omar Farooq works for Bluepeak Systems.",
        "Omar Farooq was born in Lakeview.",
        "Chen Wei works for Bluepeak Systems.",
        "Chen Wei studied at Riverdale University.",
        "Riverdale University is located in Portside.",
        "Fatima Noor authored Clockwork Garden.",
        "Fatima Noor lives in Lakeview.",
        "Fatima Noor is married to Omar Farooq.",
        "Ayesha Khan collaborates with Fatima Noor.",
        "Portside is the capital of Zarnia.",
        "Northwind Labs is part of Zarnia Tech Group.",
        "Zarnia Tech Group is located in Portside.",
        "Sara Malik was born in Portside.",
        "Sara Malik studied at Riverdale University.",
        "Chen Wei lives in Portside.",
        "Chen Wei was born in Hillcrest.",
        # Distractor: entities but no known relation pattern -> no triple.
        "Ayesha Khan enjoys hiking near Lakeview.",
        # Negated relation: must NOT be extracted as a positive triple.
        "Bilal Ahmed does not work for Bluepeak Systems.",
        # Paraphrase outside the pattern language: missed on purpose.
        # This is the documented recall limitation of rule-based extraction.
        "Omar Farooq calls Lakeview home.",
    ],
    "doc2": [
        # Deliberately conflicting claim: a country has one capital.
        "Lakeview is the capital of Zarnia.",
        # A second employer is allowed: works_for is not functional.
        "Omar Farooq works for Northwind Labs.",
    ],
}

# Gold extracted triples: (subject, predicate, object). Inferred triples
# are not part of the gold set; the benchmark scores extraction only.
GOLD_TRIPLES: set[tuple[str, str, str]] = {
    ("Northwind Labs", "located_in", "Portside"),
    ("Portside", "located_in", "North Province"),
    ("North Province", "located_in", "Zarnia"),
    ("Ayesha Khan", "founded", "Northwind Labs"),
    ("Ayesha Khan", "works_for", "Northwind Labs"),
    ("Ayesha Khan", "lives_in", "Portside"),
    ("Bilal Ahmed", "works_for", "Northwind Labs"),
    ("Bilal Ahmed", "lives_in", "Hillcrest"),
    ("Hillcrest", "located_in", "North Province"),
    ("Sara Malik", "manages", "Bluepeak Systems"),
    ("Bluepeak Systems", "located_in", "Lakeview"),
    ("Lakeview", "located_in", "South Province"),
    ("South Province", "located_in", "Zarnia"),
    ("Omar Farooq", "works_for", "Bluepeak Systems"),
    ("Omar Farooq", "born_in", "Lakeview"),
    ("Chen Wei", "works_for", "Bluepeak Systems"),
    ("Chen Wei", "studied_at", "Riverdale University"),
    ("Riverdale University", "located_in", "Portside"),
    ("Fatima Noor", "authored", "Clockwork Garden"),
    ("Fatima Noor", "lives_in", "Lakeview"),
    ("Fatima Noor", "married_to", "Omar Farooq"),
    ("Ayesha Khan", "collaborates_with", "Fatima Noor"),
    ("Portside", "capital_of", "Zarnia"),
    ("Northwind Labs", "part_of", "Zarnia Tech Group"),
    ("Zarnia Tech Group", "located_in", "Portside"),
    ("Sara Malik", "born_in", "Portside"),
    ("Sara Malik", "studied_at", "Riverdale University"),
    ("Chen Wei", "lives_in", "Portside"),
    ("Chen Wei", "born_in", "Hillcrest"),
    ("Lakeview", "capital_of", "Zarnia"),
    ("Omar Farooq", "works_for", "Northwind Labs"),
}

# Gold multi-hop questions, answered on the graph *after* inference.
# (start entity, target entity, expected shortest-path length in hops)
GOLD_PATHS: list[tuple[str, str, int]] = [
    ("Ayesha Khan", "Zarnia", 2),
    ("Bilal Ahmed", "Omar Farooq", 2),
    ("Chen Wei", "Sara Malik", 2),
    ("Fatima Noor", "Northwind Labs", 2),
    ("Clockwork Garden", "Portside", 3),
]
