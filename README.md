# Knowledge Graph Builder & Reasoner

Turn plain text into a queryable knowledge graph — **from scratch** in
Python (standard library only, fully offline, no model, no API key).

- **Extraction:** rule-based entity/relation extraction over a fixed,
  documented pattern language (`works for`, `was born in`, `is the
  capital of`, …). Every triple carries provenance — document id,
  sentence index and the exact sentence it came from — plus a
  confidence score. A negation guard records denied relations
  ("does not work for") as negated mentions instead of asserting them.
- **Graph store:** typed entities and triples, confidence merging when
  independent sources agree, and contradiction detection for functional
  predicates (a person is born in one place; a country has one capital).
- **Reasoning:** inverse, symmetric and transitive inference rules run
  to a fixpoint. Every inferred triple carries an explanation trace
  naming the rule and its premises — nothing is inferred without one.
- **Queries:** pattern queries (`?x works_for Northwind Labs`,
  `Ayesha Khan ?p Portside`) and multi-hop path finding that answers
  "how is A connected to B?" with the shortest explained path.
- **Export:** JSON (with provenance and traces), Graphviz DOT, and a
  standalone SVG view (solid edges = extracted, dashed = inferred).
- **Deterministic:** the bundled corpus is fictional (the country
  Zarnia, its cities, two companies, six people), and every demo number
  below is identical on every run.

## Quick start

```bash
pip install -r requirements.txt
python examples/demo.py
```

Or use the CLI:

```bash
kgraph demo
kgraph query "?x works_for Northwind Labs"
kgraph path "Clockwork Garden" "Portside"
kgraph infer
kgraph export --format svg --out graph.svg
kgraph bench
```

## Demo results (verified)

| Metric | Result |
|---|---|
| Triples extracted from bundled corpus | 31 (gold: 31) |
| Extraction precision / recall / F1 | 1.000 / 1.000 / 1.000 |
| Triples added by inference | 53 (84 total) |
| Contradictions detected | 1 (two capitals claimed for Zarnia) |
| Multi-hop QA (5 gold questions) | 5/5, accuracy 1.000 |
| Test suite | 50/50 passing |

Sample path answer — "How is Clockwork Garden connected to Portside?":
`Clockwork Garden <-authored- Fatima Noor -collaborates_with-> Ayesha Khan <-has_resident- Portside`

The perfect extraction score is on a corpus written in the extractor's
own pattern language (see Honest limitations); the seeded distractor,
negated and paraphrased sentences in that corpus all correctly produce
no triple.

## Honest limitations

- Extraction only sees relations phrased in its pattern language. A
  paraphrase such as "Omar Farooq calls Lakeview home" is missed —
  this is covered by a test, not hidden. Recall on free-form text
  would be far below the bundled-corpus score.
- Entity typing uses a bundled gazetteer; unknown entities are typed
  `entity`.
- Contradiction detection covers the two functional predicates
  (`born_in`, `capital_of`); conflicting non-functional facts (two
  employers) are kept, by design.

## Architecture

```
src/kgraph/
  corpus.py     bundled fictional documents, gold triples, gold questions
  extractor.py  pattern-based extraction with provenance + negation guard
  graph.py      typed triple store, confidence merging, contradictions
  reasoner.py   inverse / symmetric / transitive inference with traces
  query.py      pattern queries + shortest-path explanations
  export.py     JSON / Graphviz DOT / SVG export
  benchmark.py  extraction P/R/F1 + multi-hop QA against gold data
  cli.py        demo / build / query / path / infer / export / bench
```

## Tech stack

Python 3.10+, standard library only at runtime. Tests use pytest.

## License

MIT — see `LICENSE`.
