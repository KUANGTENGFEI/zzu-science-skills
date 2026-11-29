"""Extract real PDF page observations for downstream visual structure checks."""
import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--page", type=int, action="append")
    a = parser.parse_args()
    if a.output.resolve() == a.pdf.resolve():
        parser.error("Write to a separate output path.")
    try:
        from pypdf import PdfReader, mult
    except ImportError:
        parser.exit(2, "Requires pypdf with PDF visitor and layout support.\n")
    try:
        reader = PdfReader(a.pdf)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDF requires authorized access before extraction.")
        wanted = list(dict.fromkeys(a.page or range(1,len(reader.pages)+1)))
        if any(not 1 <= n <= len(reader.pages) for n in wanted):
            raise ValueError("Requested PDF page is out of range.")
        output = []
        for n in wanted:
            page = reader.pages[n-1]
            fragments = []

            def visitor(text, cm, tm, font_info, font_size):
                if not text.strip():
                    return
                pos = mult(tm, cm)
                fragments.append({"text":text, "x":round(float(pos[4]),2),
                                  "y":round(float(pos[5]),2), "font_size":round(float(font_size),2)})

            plain = page.extract_text(visitor_text=visitor) or ""
            layout = page.extract_text(extraction_mode="layout") or ""
            status = "text_observed" if plain.strip() else "needs_visual_or_ocr"
            output.append({"pdf_page":n,"text":plain,"layout":layout,"fragments":fragments,"status":status,
                           "rotation":page.rotation,"width":float(page.cropbox.width),"height":float(page.cropbox.height)})
        a.output.write_text(json.dumps({"source":a.pdf.name,"pages":output},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1,f"{error}\n")
    print(f"Extracted page observations: {len(output)}")
    
if __name__ == "__main__":
    main()
