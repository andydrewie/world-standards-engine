"""Offline rendering checks for the two indexes, standalone SVGs and Mermaid diagrams."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
from xml.etree import ElementTree as ET

from playwright.sync_api import sync_playwright

from .build import INDEX, build
from .canvas import LINE
from .catalog import CODES, Graph, HERE, PLATES
from .plates import draw

# Test the actual, live SVG text. A line box includes ascenders and descenders. Allow
# two pixels of vertical overlap in that box, including CJK characters on adjacent lines.
LABELS = r"""async () => {
    await document.fonts.ready;
    const svg = document.querySelector("svg"), box = svg.getBoundingClientRect();
    const labels = [...svg.querySelectorAll("text")], errors = [];
    const dividers = [...svg.querySelectorAll('path[stroke="DIVIDER_COLOR"]')]
      .map(path => [path, path.getBoundingClientRect()]).filter(([, b]) => b.height < .05 || b.width < .05);
    const shapes = [...svg.querySelectorAll("path,circle,rect")].reverse()
      .filter(s => getComputedStyle(s).fill !== "none")
      .map(s => [s, s.getScreenCTM().inverse(), getComputedStyle(s).fill]);
    const luminance = color => {
        const [r,g,b] = color.match(/[0-9.]+/g).map(x => +x/255)
          .map(x => x <= 0.04045 ? x/12.92 : ((x+0.055)/1.055)**2.4);
        return 0.2126*r + 0.7152*g + 0.0722*b;
    };
    let minContrast = Infinity, minFont = Infinity;
    const seen = [];
    for (const label of labels) {
        const {left,top,right,bottom,width,height} = label.getBoundingClientRect();
        const style = getComputedStyle(label), text = label.textContent;
        minFont = Math.min(minFont, parseFloat(style.fontSize));
        if (left < box.left+10 || right > box.right-10 || top < box.top+2 || bottom > box.bottom-2 ||
            width <= 0 || height <= 0) errors.push([text, "padding",left,top,right,bottom]);
        for (const other of seen) {
            if (Math.min(other.right,right)-Math.max(other.left,left) > .05 &&
                Math.min(other.bottom,bottom)-Math.max(other.top,top) > 2)
                errors.push([text, "overlap", other.text]);
        }
        // A table rule or connector may be covered by a later, opaque label background.
        for (const [path, rule] of dividers) {
            if (rule.right <= left || rule.left >= right || rule.top >= bottom-2 || rule.bottom <= top+2)
                continue;
            const center = new DOMPoint((Math.max(left,rule.left)+Math.min(right,rule.right))/2,
                                        (Math.max(top,rule.top)+Math.min(bottom,rule.bottom))/2);
            const hit = shapes.find(([shape,inv]) => shape.isPointInFill(center.matrixTransform(inv)));
            if (!hit || !(path.compareDocumentPosition(hit[0]) & Node.DOCUMENT_POSITION_FOLLOWING))
                errors.push([text, "divider crossing", rule.x, rule.y]);
        }
        seen.push({text,left,top,right,bottom});
        for (const x of [3/width,0.5,1-3/width]) {
            const center = new DOMPoint(left+width*x, top+height*.5);
            const hit = shapes.find(([shape,inv]) => shape.isPointInFill(center.matrixTransform(inv)));
            if (!hit) { errors.push([text,"no background"]); continue; }
            const a = luminance(style.fill), b = luminance(hit[2]);
            const contrast = (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
            minContrast = Math.min(minContrast, contrast);
            if (contrast < 4.5) errors.push([text,"contrast",contrast,style.fill,hit[2]]);
        }
    }
    return {errors, minContrast, minFont, count: labels.length, width: box.width, height: box.height};
}""".replace("DIVIDER_COLOR", LINE)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def labels(browser, files):
    page = browser.new_page(offline=True, viewport={"width": 1200, "height": 1300})
    stats, problems = {}, []
    for name, source in files.items():
        svg = ET.fromstring(source)
        allowed = {"svg", "title", "desc", "g", "rect", "circle", "path", "text"}
        require(all(t.tag.split("}")[-1] in allowed for t in svg.iter()), name)
        require(not re.search(r"\son\w+=|href=|url\(", source, re.I), name)
        require(svg.attrib["role"] == "img" and svg.attrib["aria-labelledby"] == "title"
                and svg.attrib["aria-describedby"] == "description", name)
        require(svg.find("./{*}title").text and svg.find("./{*}desc").text, name)
        require(svg.attrib["lang"] == ("zh-Hant" if "-zh" in name else "en"), name)
        ids = [s.attrib["id"] for s in svg.iter() if "id" in s.attrib]
        require(len(set(ids)) == len(ids), f"Repeated identifier in {name}")
        for fallback in (False, True):
            data = source
            if fallback:
                data = data.replace("Liberation Sans,Arial", "DejaVu Sans")
                data = data.replace("Liberation Serif,Times New Roman", "DejaVu Serif")
            page.set_content('<style>body{margin:0}</style>' + data)
            result = page.evaluate(LABELS)
            if result["errors"]:
                problems.append([name, "fallback" if fallback else "default", result["errors"]])
            if not fallback:
                stats[name] = result
    page.close()
    require(not problems, f"SVG label checks failed\n{problems}")
    print(f'{len(stats)} SVGs × 2 font stacks, {sum(r["count"] for r in stats.values())} text labels per stack, '
          f'lowest sampled contrast {min(r["minContrast"] for r in stats.values()):.2f} to 1')
    return stats


def pictures(browser, files, stats):
    def serve(route):
        name = route.request.url.removeprefix("https://atlas.invalid/")
        if name in files:
            route.fulfill(content_type="image/svg+xml", body=files[name].encode("utf-8"))
        else:
            route.abort()

    selected, min_size = 0, float("inf")
    for width in [320, 390, 768, 1440]:
        page = browser.new_page(offline=True, viewport={"width": width, "height": 900}, is_mobile=width < 640)
        page.route("**/*", serve)
        for code, path in zip(CODES, INDEX, strict=True):
            markdown = (HERE / path).read_text("utf-8")
            html = "".join(re.findall(r"<picture>.*?</picture>", markdown, re.S))
            page.set_content('<base href="https://atlas.invalid/"><meta name="viewport" content="width=device-width">'
                             '<style>body{margin:0 33px;max-width:1012px} img{display:block;height:auto}</style>' + html)
            images = page.evaluate("""async () => {
                const result = [];
                for (const image of document.images) {
                    await image.decode();
                    const {width, height, left, right} = image.getBoundingClientRect();
                    result.push([image.currentSrc.split("/").pop(),width,height,left,right,image.alt]);
                }
                return result;
            }""")
            require(len(images) == len(PLATES), path)
            for p, (name, w, h, left, right, alt) in zip(PLATES, images, strict=True):
                g = Graph(p, code)
                require(name == g.slug + ("-small.svg" if width < 761 else ".svg"), f"{name} at {width}")
                require(alt == g.summary and left >= 33 and right <= width - 33, name)
                stat = stats[name]
                unit = w / stat["width"]
                require(abs(h - stat["height"]*unit) < 1, f"Distorted {name} at {width}")
                require(stat["minFont"]*unit >= 13, f"Small type in {name} at {width}")
                min_size = min(min_size, stat["minFont"]*unit)
                selected += 1
        page.close()
    print(f"{selected} picture selections, narrowest label size {min_size:.2f} CSS px")


def print_proofs(browser, files, destination):
    if destination:
        destination.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(offline=True)
    for small, orientation, w, h in [(True, "portrait", 188, 274), (False, "landscape", 274, 188)]:
        sources = [svg for name, svg in files.items() if name.endswith("-small.svg") == small]
        html = (f"<style>@page{{size:A4 {orientation};margin:10mm}} body{{margin:0}}"
                f"section{{width:{w}mm;height:{h}mm;display:grid;place-items:center;break-after:page}}"
                f"svg{{max-width:{w-2}mm;max-height:{h-2}mm}}</style>")
        page.set_content(html + "".join(f"<section>{svg}</section>" for svg in sources))
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        pdf = page.pdf(prefer_css_page_size=True, print_background=True)
        require(len(re.findall(rb"/Type\s*/Page\b", pdf)) == len(sources), f"Pagination failed for {orientation}")
        require(b"/Subtype /Image" not in pdf, f"Raster image in {orientation} print")
        if destination:
            (destination / f"{orientation}.pdf").write_bytes(pdf)
        print(f"{len(sources)} A4 {orientation} pages, no PDF image objects detected")
    page.close()


def mermaid(browser, bundle):
    page = browser.new_page(offline=True)
    page.add_script_tag(path=str(bundle.resolve()))
    page.evaluate("mermaid.initialize({startOnLoad:false,flowchart:{htmlLabels:false},securityLevel:'strict',htmlLabels:false})")
    count = 0
    for plate in PLATES:
        links = set()
        for code in CODES:
            graph = Graph(plate, code)
            nodes, edges, unsafe = page.evaluate("""async source => {
                const {svg} = await mermaid.render("diagram",source);
                const doc = new DOMParser().parseFromString(svg,"image/svg+xml");
                return [".node",".flowchart-link","foreignObject,script,image,parsererror"]
                  .map(s => doc.querySelectorAll(s).length);
            }""", graph.source)
            require(nodes == len(graph.nodes) and edges > 0 and unsafe == 0, f"Mermaid render failed for {graph.slug}")
            links.add(edges)
            count += 1
        require(len(links) == 1, f"Unequal Mermaid link counts in {plate.key}")
    page.close()
    print(f"{count} local Mermaid renders · bundle SHA-256 {sha256(bundle.read_bytes()).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mermaid", type=Path, required=True, help="Trusted local Mermaid browser bundle")
    parser.add_argument("--proof-dir", type=Path, help="Optional local folder for two print proofs")
    args = parser.parse_args()
    build(True)
    files = {f"{p.key}-{code}{'-small' if small else ''}.svg": draw(p, code, small)
             for p in PLATES for code in CODES for small in (False, True)}
    with sync_playwright() as pw:
        executable = os.getenv("WSE_CHROMIUM_BIN") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=executable)
        print(f"Chromium {browser.version}")
        stats = labels(browser, files)
        pictures(browser, files, stats)
        print_proofs(browser, files, args.proof_dir)
        mermaid(browser, args.mermaid)
        browser.close()


if __name__ == "__main__":
    main()
