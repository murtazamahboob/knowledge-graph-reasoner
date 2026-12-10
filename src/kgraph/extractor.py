"""Rule-based entity/relation extraction with provenance.

Extraction is deliberately transparent: a fixed list of sentence patterns
maps text to (subject, predicate, object) triples, and every extracted
triple records the document id, sentence index and exact sentence it came
from. Two guards keep precision honest:

* a negation guard — a relation stated with "not" / "never" /
  "no longer" before it is recorded as a negated mention, never as a
  positive triple;
* distractors simply match no pattern and produce nothing.

The known limitation is recall: a relation phrased outside the pattern
language (e.g. "Omar Farooq calls Lakeview home") is missed. That is
stated in the README and covered by a test, not hidden.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# A capitalised multi-word entity span, e.g. "Northwind Labs".
E = r"[A-Z][a-z]+(?: [A-Z][a-z]+)*"

# (predicate, pattern, confidence). Patterns are tried in order; the
# compound pattern runs first so one sentence can yield two triples.
PATTERNS: list[tuple[str, str, float]] = [
    ("works_for", rf"(?P<s>{E}) works for (?P<o>{E}) and lives in (?P<o2>{E})", 0.90),
    # The optional "does not" lets the negation guard see (and reject)
    # sentences like "Bilal Ahmed does not work for Bluepeak Systems."
    ("works_for", rf"(?P<s>{E})(?: does not)? works? for (?P<o>{E})", 0.95),
    ("works_for", rf"(?P<s>{E}) is employed by (?P<o>{E})", 0.90),
    ("founded", rf"(?P<s>{E}) founded (?P<o>{E})", 0.95),
    ("founded", rf"(?P<o>{E}) was founded by (?P<s>{E})", 0.90),
    ("lives_in", rf"(?P<s>{E}) lives in (?P<o>{E})", 0.95),
    ("born_in", rf"(?P<s>{E}) was born in (?P<o>{E})", 0.95),
    ("located_in", rf"(?P<s>{E}) is located in (?P<o>{E})", 0.95),
    ("located_in", rf"(?P<s>{E}) is based in (?P<o>{E})", 0.90),
    ("manages", rf"(?P<s>{E}) manages (?P<o>{E})", 0.95),
    ("authored", rf"(?P<s>{E}) authored (?P<o>{E})", 0.95),
    ("authored", rf"(?P<s>{E}) wrote (?P<o>{E})", 0.90),
    ("part_of", rf"(?P<s>{E}) is part of (?P<o>{E})", 0.95),
    ("capital_of", rf"(?P<s>{E}) is the capital of (?P<o>{E})", 0.95),
    ("married_to", rf"(?P<s>{E}) is married to (?P<o>{E})", 0.95),
    ("collaborates_with", rf"(?P<s>{E}) collaborates with (?P<o>{E})", 0.95),
    ("studied_at", rf"(?P<s>{E}) studied at (?P<o>{E})", 0.95),
]

_COMPILED = [(pred, re.compile(pat), conf) for pred, pat, conf in PATTERNS]
_NEGATION = re.compile(r"\b(not|never|no longer|does not|did not|doesn't)\b", re.IGNORECASE)


@dataclass
class ExtractedTriple:
    subject: str
    predicate: str
    object: str
    confidence: float
    doc_id: str
    sentence_index: int
    sentence: str

    def key(self) -> tuple[str, str, str]:
        return (self.subject, self.predicate, self.object)


@dataclass
class ExtractionResult:
    triples: list[ExtractedTriple] = field(default_factory=list)
    negated: list[str] = field(default_factory=list)


def split_sentences(text: str) -> list[str]:
    """Split a document string into sentences (simple, deterministic)."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def extract_sentence(sentence: str, doc_id: str = "doc", sentence_index: int = 0) -> ExtractionResult:
    """Extract triples from one sentence, honouring the negation guard."""
    result = ExtractionResult()
    seen: set[tuple[str, str, str]] = set()
    for predicate, pattern, confidence in _COMPILED:
        for match in pattern.finditer(sentence):
            # Negation guard: a negation word before the match means the
            # sentence denies this relation; record it, never assert it.
            if _NEGATION.search(sentence[: match.end()]):
                if sentence not in result.negated:
                    result.negated.append(sentence)
                continue
            groups = match.groupdict()
            triples = [(groups["s"], predicate, groups["o"])]
            if groups.get("o2"):
                triples.append((groups["s"], "lives_in", groups["o2"]))
            for subject, pred, obj in triples:
                key = (subject.strip(), pred, obj.strip())
                if key in seen:
                    continue
                seen.add(key)
                result.triples.append(
                    ExtractedTriple(
                        subject=key[0],
                        predicate=key[1],
                        object=key[2],
                        confidence=confidence,
                        doc_id=doc_id,
                        sentence_index=sentence_index,
                        sentence=sentence,
                    )
                )
    return result


def extract_documents(documents: dict[str, list[str]]) -> ExtractionResult:
    """Extract triples from a {doc_id: [sentences]} corpus."""
    combined = ExtractionResult()
    for doc_id in sorted(documents):
        for index, sentence in enumerate(documents[doc_id]):
            one = extract_sentence(sentence, doc_id=doc_id, sentence_index=index)
            combined.triples.extend(one.triples)
            combined.negated.extend(one.negated)
    return combined
