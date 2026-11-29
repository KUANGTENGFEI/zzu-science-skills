"""Validate exact source excerpts and serialize scoped claims into named RDF graphs."""
import argparse
import hashlib
import json
from pathlib import Path
import re


PREFIXES = """@prefix np: <http://www.nanopub.org/nschema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dct: <http://purl.org/dc/terms/> .
"""


def literal(text):
    return json.dumps(text, ensure_ascii=False)


def required(row, key):
    value = row.get(key) if isinstance(row, dict) else None
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 and c not in "\n\r\t" for c in value):
        raise ValueError(f"Provide a nonempty text value for {key}.")
    return value


def emit(sources, claims):
    if not isinstance(sources, dict) or not isinstance(claims, list) or not claims:
        raise ValueError("Provide a source map and a nonempty claim array.")
    graphs = [PREFIXES]
    ids = set()
    for row in claims:
        identity = required(row, "id")
        values = {key: required(row, key) for key in (
            "text", "subject", "relation", "object", "scope", "confidence_basis")}
        if identity in ids:
            raise ValueError(f"Duplicate claim ID: {identity}")
        ids.add(identity)
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{identity}: at least one checkable evidence item is required.")
        digest = hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        base = "urn:sha256:" + digest
        assertion = f"<{base}:assertion>"
        provenance = f"<{base}:provenance>"
        publication = f"<{base}:publication-info>"
        pub = f"<{base}>"
        graphs.append(
            f"<{base}:head> {{ {pub} a np:Nanopublication ; "
            f"np:hasAssertion {assertion} ; np:hasProvenance {provenance} ; "
            f"np:hasPublicationInfo {publication} . }}")
        graphs.append(
            f"{assertion} {{ <{base}:claim> rdfs:label {literal(values['text'])} ; "
            f"dct:identifier {literal(identity)} ; dct:description {literal(values['scope'])} ; "
            f"<urn:field:subject-label> {literal(values['subject'])} ; "
            f"<urn:field:relation-label> {literal(values['relation'])} ; "
            f"<urn:field:object-label> {literal(values['object'])} . }}")
        snippets = []
        for i, item in enumerate(evidence, start=1):
            locator, quote, label = (required(item, key) for key in ("locator", "quote", "source"))
            original = sources.get(locator)
            if not isinstance(original, str) or re.sub(r"\s+", " ", quote.strip()) not in re.sub(r"\s+", " ", original):
                raise ValueError(f"{identity}: quote not found at {locator!r}.")
            ev_id = f"<{base}:evidence:{i}>"
            snippets.append(f"  {assertion} prov:wasDerivedFrom {ev_id} .\n"
                            f"  {ev_id} dct:source {literal(label)} ; "
                            f"dct:identifier {literal(locator)} ; rdf:value {literal(quote)} .")
        graphs.append(f"{provenance} {{\n  {assertion} dct:description "
                      f"{literal(values['confidence_basis'])} .\n"
                      + "\n".join(snippets) + "\n}")
        graphs.append(f"{publication} {{ {pub} dct:identifier {literal(identity)} ; "
                      "dct:creator <urn:software:evidence-nanopublication:1> . }")
    return "\n\n".join(graphs) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources", type=Path)
    p.add_argument("claims", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.output.resolve() in {a.sources.resolve(), a.claims.resolve()}:
        p.exit(1, "Output must differ from the two input files.\n")
    try:
        sources = json.loads(a.sources.read_text(encoding="utf-8-sig"))
        claims = json.loads(a.claims.read_text(encoding="utf-8-sig"))
        a.output.write_text(emit(sources, claims), encoding="utf-8")
    except (OSError, ValueError) as error:
        p.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
