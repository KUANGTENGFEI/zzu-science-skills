"""Query the directed GraphML export with exact, evidence-preserving filters."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


NS = {"g": "http://graphml.graphdrawing.org/xmlns"}
FILTERS = {"source", "target", "relation", "polarity", "scope", "locator"}


def read_graph(path):
    root = ET.parse(path).getroot()
    graph = root.find("g:graph", NS)
    if graph is None or graph.get("edgedefault") != "directed":
        raise ValueError("Provide a directed GraphML graph.")
    attributes = {key.attrib["id"]: key.attrib["attr.name"] for key in root.findall("g:key", NS)}

    def row(element):
        data = dict(element.attrib)
        data.update((attributes[el.attrib["key"]], el.text or "") for el in element.findall("g:data", NS))
        if "evidence_json" in data:
            data["evidence"] = json.loads(data.pop("evidence_json"))
        return data

    nodes = {node.attrib["id"]: row(node) for node in graph.findall("g:node", NS)}
    return nodes, [row(edge) for edge in graph.findall("g:edge", NS)]


def run_queries(nodes, edges, specs):
    if not isinstance(specs, list) or not specs:
        raise ValueError("Provide a nonempty list of query objects.")
    seen = set()
    for spec in specs:
        if not isinstance(spec, dict):
            raise ValueError("Expected a query object.")
        name, filters = spec.get("id"), spec.get("where")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Expected a unique query ID.")
        seen.add(name)
        if not isinstance(filters, dict) or not filters or not filters.keys() <= FILTERS:
            raise ValueError(f"{name}: expected nonempty supported filters.")
        if any(not isinstance(value, str) or not value.strip() for value in filters.values()):
            raise ValueError(f"{name}: filter values must be nonempty strings.")
        if any(key in filters and filters[key] not in nodes for key in ("source", "target")):
            raise ValueError(f"{name}: unknown node ID.")
        matches = [edge for edge in edges if all(edge.get(k) == v for k, v in filters.items())]
        relevant = {edge[end] for edge in matches for end in ("source", "target")}
        yield {
            "id": name, "where": filters, "status": "matched" if matches else "not_in_graph",
            "nodes": [nodes[node] for node in sorted(relevant)], "edges": matches,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("queries", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() in {args.graph.resolve(), args.queries.resolve()}:
        parser.error("Use a distinct output file.")
    try:
        nodes, edges = read_graph(args.graph)
        specs = json.loads(args.queries.read_text(encoding="utf-8-sig"))
        results = list(run_queries(nodes, edges, specs))
        args.output.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
