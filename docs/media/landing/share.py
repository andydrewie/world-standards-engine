"""Render the optional GitHub share card with the browser used for UI tests."""

import os

from playwright.sync_api import sync_playwright

from .render import DARK, MINT, MUTED, OUT, dial, label, start


def card():
    art = start(1280, 640, "World Standards Engine", DARK)
    art.extend(
        [
            f'<rect width="1280" height="640" fill="{DARK}"/>',
            '<defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
            '<circle cx="2" cy="2" r="1.5" fill="#8bc7b5" opacity=".36"/></pattern></defs>',
            '<rect x="714" y="10" width="570" height="620" fill="url(#grid)"/>',
            dial(1000, 312, 2.05),
            label(75, 106, "World Standards Engine", 43, MINT, 700),
            label(70, 266, "What has to", 99, "white", 700),
            label(70, 370, "be true before", 99, "white", 700),
            label(70, 474, "we commit?", 99, "white", 700),
            label(75, 567, "Compare alternatives. Trace the evidence. Replay the decision.", 31, MUTED),
            "</svg>",
        ]
    )
    return "".join(art)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("WSE_CHROMIUM_BIN"))
        page = browser.new_page(viewport={"width": 1280, "height": 640})
        page.set_content("<style>body{margin:0}</style>" + card())
        page.screenshot(path=OUT / "social.png")
        browser.close()
