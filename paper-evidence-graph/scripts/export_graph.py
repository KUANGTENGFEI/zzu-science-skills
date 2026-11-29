"""Validate endpoints and exact evidence anchors before producing a directed GraphML graph."""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


NODE_KEYS = ("label","type")
EDGE_KEYS = ("relation","polarity","scope","locator","quote")
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*")


def text(row, key):
    value = row.get(key) if isinstance(row,dict) else None
    if not isinstance(value,str) or not value.strip() or any(ord(c)<32 and c not in "\n\r\t" for c in value):
        raise ValueError(f"Expected text {key}.")
    return value


def identifier(row, identities):
    key = text(row,"id")
    if not ID.fullmatch(key) or key in identities:
        raise ValueError(f"Invalid or duplicate ID: {key}")
    identities.add(key)
    return key


def check_passage(anchors, locator, quote, identity):
    actual = anchors.get(locator)
    if not isinstance(actual, str) or " ".join(quote.split()) not in " ".join(actual.split()):
        raise ValueError(f"{identity}: passage not found at {locator}.")


def build(items, anchors, require_node_evidence=False):
    if not isinstance(items,dict) or not isinstance(anchors,dict):
        raise ValueError("Provide graph and anchor objects.")
    if not all(isinstance(items.get(k),list) for k in ("nodes","edges")) or not items["nodes"]:
        raise ValueError("Expected node and edge arrays.")
    root=ET.Element("graphml",{"xmlns":"http://graphml.graphdrawing.org/xmlns"})
    for tag, keys in (("node",NODE_KEYS),("edge",EDGE_KEYS)):
        for k in keys:
            ET.SubElement(root,"key",{"id":f"{tag}_{k}","for":tag,"attr.name":k,"attr.type":"string"})
    ET.SubElement(root, "key", {"id": "node_evidence_json", "for": "node",
                               "attr.name": "evidence_json", "attr.type": "string"})
    out=ET.SubElement(root,"graph",{"id":"g","edgedefault":"directed"})
    known=set()
    used_ids=set()
    for row in items["nodes"]:
        key=identifier(row,used_ids)
        known.add(key)
        node=ET.SubElement(out,"node",{"id":key})
        for k in NODE_KEYS:
            ET.SubElement(node,"data",{"key":f"node_{k}"}).text=text(row,k)
        evidence = row.get("evidence")
        if require_node_evidence or evidence is not None:
            if not isinstance(evidence, list) or not evidence:
                raise ValueError(f"{key}: expected node evidence.")
            checked = []
            for item in evidence:
                locator, quote = (text(item, field) for field in ("locator", "quote"))
                check_passage(anchors, locator, quote, key)
                checked.append({"locator": locator, "quote": quote})
            ET.SubElement(node, "data", {"key": "node_evidence_json"}).text = json.dumps(
                checked, ensure_ascii=False
            )
    for row in items["edges"]:
        key=identifier(row,used_ids)
        left,right=(text(row,k) for k in ("source","target"))
        if left not in known or right not in known:
            raise ValueError(f"{key}: unresolved endpoint.")
        anchor=text(row,"locator")
        phrase=text(row,"quote")
        check_passage(anchors, anchor, phrase, key)
        edge=ET.SubElement(out,"edge",{"id":key,"source":left,"target":right})
        for k in EDGE_KEYS:
            ET.SubElement(edge,"data",{"key":f"edge_{k}"}).text=text(row,k)
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("graph",type=Path)
    p.add_argument("anchors",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--require-node-evidence", action="store_true")
    a=p.parse_args()
    if a.output.resolve() in (a.graph.resolve(),a.anchors.resolve()):
        p.error("Use a distinct output file.")
    try:
        data=json.loads(a.graph.read_text(encoding="utf-8-sig"))
        anchors=json.loads(a.anchors.read_text(encoding="utf-8-sig"))
        a.output.write_bytes(build(data,anchors,a.require_node_evidence))
    except (OSError,ValueError) as error:
        p.exit(1,f"{error}\n")


if __name__=="__main__":
    main()
