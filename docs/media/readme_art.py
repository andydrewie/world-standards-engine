"""Publish font-independent README art. Sources stay editable and interactive.

Build with Inkscape 1.4 and Liberation/Noto CJK fonts. --check uses only
the standard library and binds every approved outline to its source.
"""
import argparse
from hashlib import sha256
import json
import re
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
LOCK = HERE / "readme-art.json"
SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", SVG[1:-1])


def labels(svg):
    return [e.text for e in svg.iter(SVG + "text")]


def export(source):
    raw = subprocess.check_output(["inkscape", str(source), "--export-type=svg",
                                   "--export-plain-svg", "--export-text-to-path",
                                   "--export-filename=-"])
    image = ET.fromstring(raw)
    for e in image.iter():
        if e.get("aria-label") and e.get("id", "").startswith("text"):
            e.set("data-lettering", "true")
    return ET.tostring(image, encoding="utf-8") + b"\n"


def verify(source, output):
    original, art = ET.parse(source).getroot(), ET.parse(output).getroot()
    words = [e.get("aria-label") for e in art.iter() if e.get("data-lettering")]
    if not words or words != labels(original) or labels(art):
        raise ValueError(f"Lettering differs from {source} or still relies on fonts")
    for attr in ["width", "height", "viewBox"]:
        assert art.get(attr) == original.get(attr)
    for name in ["title", "desc"]:
        assert art.findtext(SVG + name) == original.findtext(SVG + name)
    return {"source": sha256(source.read_bytes()).hexdigest(),
            "outlined": sha256(output.read_bytes()).hexdigest(), "lines": len(words)}


def check_reading_order(page):
    # Test the default scroll, without expanding any supplemental material.
    visible = re.sub(r"<details\b[^>]*>.*?</details>", "", page, flags=re.S)
    groups = ("media/before/posters/", "docs/standards/tasks.md#task-",
              "docs/media/decision-path/", "docs/media/decision-io/", "docs/media/chain/")
    positions = [visible.index(group) for group in groups]
    assert positions == sorted(positions), "Check the order of the film, standards and diagrams"
    tasks = set(re.findall(r"tasks.md#task-([a-z][a-z0-9-]*)", visible))
    site = (HERE.parents[1] / "media/sign/standards.html").read_text()
    assert tasks == set(re.findall(r'data-task="([a-z][a-z0-9-]*)"', site)) and len(tasks) == 26
    directory = (HERE.parent / "standards/tasks.md").read_text()
    assert tasks == set(re.findall(r'name="task-([a-z][a-z0-9-]*)"', directory))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    record = {}
    for lang, name in [("en", "README.md"), ("zh", "README.zh-Hant.md")]:
        page = (HERE.parents[1] / name).read_text()
        if check:
            check_reading_order(page)
        for chart in ("review", "report"):
            assert f"(docs/media/decision-flow/{chart}-{lang}.mmd)" in page
        for group in (
                "decision-path/flow", "decision-io/flow", "chain/route",
                "decision-flow/review", "decision-flow/report"):
            for size in ("", "-small"):
                stem = f"{group}-{lang}{size}"
                original = HERE / (stem + ".svg")
                output = HERE / (stem + "-print.svg")
                if not check:
                    output.write_bytes(export(original))
                record[stem] = verify(original, output)
                if check:
                    assert f'"docs/media/{stem}-print.svg"' in page, f"Missing {output} in {name}"
    history = "decision-flow/history"
    source, output = HERE / (history + ".svg"), HERE / (history + "-print.svg")
    if not check:
        output.write_bytes(export(source))
    record[history] = verify(source, output)
    if check:
        routing = (HERE.parent / "DECISION-ROUTING.md").read_text()
        assert f'"media/{history}-print.svg"' in routing and f"(media/{history}.mmd)" in routing
        if json.loads(LOCK.read_bytes()) != record:
            parser.error("Regenerate and inspect README art with python docs/media/readme_art.py")
    else:
        LOCK.write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(f'{len(record)} outlined diagrams, {sum(r["lines"] for r in record.values())} lines of lettering')


if __name__ == "__main__":
    main()
