"""Check that each recorded short extract occurs at its declared source anchor."""
import argparse
import json
from pathlib import Path


def compact(value):
    return " ".join(value.split())


def audit(anchors, notes):
    if not isinstance(anchors, dict) or not isinstance(notes, list) or not notes:
        raise ValueError("Expected an anchor object and a nonempty list of notes.")
    checked = []
    seen = set()
    for row in notes:
        if not isinstance(row, dict):
            raise ValueError("Each note must be an object.")
        note_id, anchor, quote = (row.get(key) for key in ("note_id", "anchor", "quote"))
        if not all(isinstance(v, str) and v.strip() for v in (note_id, anchor, quote)):
            raise ValueError("Each note needs note_id, anchor and quote.")
        if note_id in seen:
            raise ValueError(f"Reused note ID: {note_id}")
        seen.add(note_id)
        source = anchors.get(anchor)
        status = "missing_anchor"
        if isinstance(source, str):
            status = "matched" if compact(quote) in compact(source) else "quote_mismatch"
        checked.append({"note_id": note_id, "anchor": anchor, "status": status})
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anchors", type=Path)
    parser.add_argument("notes", type=Path)
    args = parser.parse_args()
    try:
        anchors = json.loads(args.anchors.read_text(encoding="utf-8-sig"))
        notes = json.loads(args.notes.read_text(encoding="utf-8-sig"))
        result = audit(anchors, notes)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2))
    return int(any(row["status"] != "matched" for row in result))


if __name__ == "__main__":
    raise SystemExit(main())
