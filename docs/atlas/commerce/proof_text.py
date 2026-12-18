"""Check the A4 PDFs from verify.py and optionally add bilingual navigation to private copies."""
import argparse
from datetime import date
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET

import pymupdf

from .catalog import CODES, Graph, HERE, PLATES


def simplify(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def check(folder, orientation, suffix):
    plates = [HERE / f"{p.key}-{code}{suffix}.svg" for p in PLATES for code in CODES]
    count, smallest = 0, float("inf")
    with pymupdf.open(folder / f"{orientation}.pdf") as doc:
        if len(doc) != len(plates):
            raise ValueError(f"Unexpected page count in {orientation}")
        for page, path in zip(doc, plates, strict=True):
            if page.get_images():
                raise ValueError(f"Embedded image in {path.name}")
            labels = ET.parse(path).findall(".//{http://www.w3.org/2000/svg}text")
            extracted = simplify(page.get_text())
            for label in labels:
                key = simplify(label.text)
                if key not in extracted:
                    raise ValueError(f"Missing printed text in {path.name}: {label.text}")
                count += 1
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if not page.rect.contains(span["bbox"]):
                            raise ValueError(f"Text exceeds page in {path.name}")
                        smallest = min(smallest, span["size"])
    if smallest < 12:
        raise ValueError(f"Small text in {orientation} print")
    print(f"{orientation} · {len(plates)} pages, {count} source labels found, "
          f"smallest span {smallest:.2f} pt, no image objects")


def booklet(folder, orientation, destination, edition):
    """Preserve the checked pages and add direct bookmarks to each language."""
    contents = []
    for number, plate in enumerate(PLATES, 1):
        for code, language in zip(CODES, ("EN", "繁中"), strict=True):
            title = Graph(plate, code).title
            contents.append([1, f"{number:02} {language} · {title}", len(contents)+1])
    with pymupdf.open(folder / f"{orientation}.pdf") as doc:
        original = [page.read_contents() for page in doc]
        doc.set_metadata({
            "title": "WSE Visual Atlas · Commerce / WSE 圖解導覽 · 交易審查",
            "subject": f"{edition} · English / 繁體中文 · A4 {orientation}",
            "creator": "WSE Visual Atlas",
            "producer": doc.metadata["producer"] + " / PyMuPDF",
            "creationDate": doc.metadata["creationDate"],
        })
        doc.set_toc(contents)
        doc.set_pagemode("UseOutlines")
        data = doc.tobytes()
    with pymupdf.open(stream=data, filetype="pdf") as copy:
        if copy.get_toc() != contents or len(copy) != len(contents):
            raise ValueError(f"Unexpected bookmarks in {orientation}")
        if [page.read_contents() for page in copy] != original or any(page.get_images() for page in copy):
            raise ValueError(f"Page content changed in {orientation}")
    destination.mkdir(parents=True, exist_ok=True)
    name = f"{edition}_WSE-Commerce-Atlas_en-zh-Hant_A4-{orientation}.pdf"
    (destination / name).write_bytes(data)
    print(f"{name} · {len(contents)} bookmarks, page streams preserved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof_dir", type=Path)
    parser.add_argument("--booklets", type=Path, help="Directory for private copies with PDF bookmarks")
    parser.add_argument("--edition", type=date.fromisoformat, help="Edition date for both copies, YYYY-MM-DD")
    args = parser.parse_args()
    if bool(args.booklets) != bool(args.edition):
        parser.error("Use --booklets and --edition together")
    check(args.proof_dir, "portrait", "-small")
    check(args.proof_dir, "landscape", "")
    if args.booklets:
        for layout in ("portrait", "landscape"):
            booklet(args.proof_dir, layout, args.booklets, args.edition)
