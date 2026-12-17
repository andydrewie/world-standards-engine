"""Optional independent text and image check of the temporary A4 PDFs from verify.py."""
import argparse
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET

import pymupdf

from .catalog import CODES, HERE, PLATES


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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof_dir", type=Path)
    directory = parser.parse_args().proof_dir
    check(directory, "portrait", "-small")
    check(directory, "landscape", "")
