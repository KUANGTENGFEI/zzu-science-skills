"""Render selected PDF pages and record Tesseract text and word positions."""

import argparse
import csv
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def run(command):
    result = subprocess.run(
        command, capture_output=True, encoding="utf-8", errors="replace", timeout=60
    )
    if result.returncode:
        message = result.stderr.strip() or f"exit {result.returncode}"
        raise ValueError(f"{Path(command[0]).name}: {message}")
    return result.stdout


def observe_page(pdf, page, thumbnail, renderer, engine, language, segmentation):
    png = thumbnail.with_suffix(".png")
    try:
        run([
            renderer, "-f", str(page), "-l", str(page), "-singlefile", "-cropbox",
            "-scale-to", "3000", "-png", str(pdf), str(thumbnail),
        ])
        if not png.is_file():
            raise ValueError("Renderer returned no page image. Verify the page range.")
        output = run([engine, str(png), "stdout", "-l", language,
                      "--psm", str(segmentation), "tsv"])
        rows = list(csv.DictReader(io.StringIO(output), delimiter="\t"))
        frame = next((row for row in rows if row["level"] == "1"), None)
        if frame is None:
            raise ValueError("Tesseract returned no page geometry.")
        words = []
        lines = {}
        for row in rows:
            if row["level"] != "5" or not row["text"].strip():
                continue
            line = (int(row["block_num"]), int(row["par_num"]), int(row["line_num"]))
            word = row["text"].strip()
            lines.setdefault(line, []).append(word)
            words.append({
                "text": word,
                "bbox_px": [int(row[key]) for key in ("left", "top", "width", "height")],
                "confidence": float(row["conf"]),
                "line": line,
            })
        return {
            "pdf_page": page,
            "status": "ocr_observed" if words else "no_text_detected",
            "image_px": [int(frame["width"]), int(frame["height"])],
            "text": "\n".join(" ".join(tokens) for tokens in lines.values()),
            "words": words,
        }
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        return {"pdf_page": page, "status": "ocr_failed", "error": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--page", type=int, action="append", required=True)
    parser.add_argument("--lang", default="eng")
    parser.add_argument("--psm", type=int, choices=(3, 4, 6, 11), default=3)
    args = parser.parse_args()
    if not args.pdf.is_file() or any(page < 1 for page in args.page):
        parser.error("Specify an existing PDF and positive PDF page numbers.")
    if args.output.exists():
        parser.error("Specify a new output file.")
    renderer = shutil.which("pdftoppm")
    engine = shutil.which("tesseract")
    if not renderer or not engine:
        parser.exit(2, "Requires pdftoppm, tesseract and the specified language data.\n")
    with tempfile.TemporaryDirectory(prefix="page-ocr-") as temp:
        folder = Path(temp)
        pages = [
            observe_page(args.pdf.resolve(), page, folder / f"page-{page}",
                         renderer, engine, args.lang, args.psm)
            for page in dict.fromkeys(args.page)
        ]
    report = {"source": args.pdf.name, "method": "pdftoppm + tesseract tsv",
              "language": args.lang, "segmentation_mode": args.psm, "pages": pages}
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return int(any(page["status"] == "ocr_failed" for page in pages))


if __name__ == "__main__":
    raise SystemExit(main())
