"""Apply versioned playback to a verified immutable Twin Pinions site snapshot.

Use a separate output folder. The initial distribution remains a public fallback.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sys
from distribution import ENTRY, EXPORTS, HERE, PIN, PORTRAIT, REV

SITE_ID = "7245bd1ba4df1e41e6a22ade2df8622503b831abcc731fdf770aadad176f29e2"


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return sha256(data).hexdigest()


def once(src, old, new):
    if src.count(old) != 1:
        raise ValueError(f"Review the delivery source before replacing {old[:50]}")
    return src.replace(old, new)


def theater():
    template = (HERE / "theater.html").read_text()
    page = template.replace("@@PIN@@", PIN).replace("@@PORTRAIT@@", PORTRAIT)
    return once(page, "@@HASHES@@", canonical(EXPORTS).decode())


def home(html):
    html = once(html, 'media-src \'self\';', f"media-src 'self' {PIN};")
    html = once(html, '(max-width: 640px) and (orientation: portrait)', PORTRAIT)
    html = once(html, 'film.src = "before/" + edition', f'film.src = "{PIN}" + edition')
    return once(html, '<a id="review-index"', '<a id="standards-index" class="quiet button" '
                'href="standards/${t("","?lang=zh-Hant")}">${t("Standards","規範")}</a><a id="review-index"')


def player(js):
    # Preserve explicit overrides. Let the display drive the default only.
    js = once(js, 'const aspect = ["landscape", "portrait"].includes(requested)',
              f'const display = matchMedia("{PORTRAIT}");\n  let manual = ["landscape", "portrait"].includes(requested);\n  const aspect = manual')
    js = once(js, 'matchMedia("(max-width:640px)").matches', 'display.matches')
    js = once(js, "else showCut(button.id, page.dataset.audio);",
              "else { manual = true; showCut(button.id, page.dataset.audio); }")
    js = once(js, 'selectLanguage(chinese);', '''display.addEventListener("change", () => {
    if (!manual) showCut(display.matches ? "portrait" : "landscape", page.dataset.audio);
  });
  selectLanguage(chinese);''')
    js = once(js, 'video.src = shape +', f'video.src = "{PIN}" + shape +')
    return once(js, 'byId("open-mp4").href = page.dataset.aspect',
                f'byId("open-mp4").href = "{PIN}" + page.dataset.aspect')


def film_page(html):
    html = once(html, 'A packaging line could cost up to NT$710 million. The buyer’s approval is on file. Why is the budget on hold? Watch in English or Mandarin.',
                'A buyer approved one revision. The factory plans to build another. Follow the records from a budget hold to a signature.')
    html = once(html, 'NT$710 million at stake. One letter puts the budget on hold. Would you sign?',
                'The buyer approved one revision. The factory plans to build another. Would you sign?')
    html = once(html, '預估最高要花新臺幣 7.1 億元，你會簽嗎？">NT$710 million at stake. Would you sign?',
                '客戶核准的是哪一版？">Which revision did the buyer approve?')
    html = once(html, 'src="player.js"', f'src="player.js?release={REV[:12]}"')
    return re.sub(r'href="([a-zA-Z0-9-]+\.mp4)"', lambda m: f'href="{PIN}{m[1]}"', html)


def order_view(html):
    """Use the same order/brief component as the local and standalone readers."""
    root = HERE.parents[1]
    ui = root / "apps/scope/ui"
    js = (ui / "chain.js").read_text()
    css = (ui / "chain.css").read_text()
    # Reject unrelated versions of the underlying example data.
    offline = (root / "runs/chain/phone.html").read_bytes()
    lock = json.loads((root / "runs/chain/build.json").read_bytes())
    if digest(offline) != lock["htmlSha256"]:
        raise ValueError("Regenerate the supply reader before staging")
    def examples(page):
        tag = '<script type="application/json" id="data">'
        return json.loads(page.split(tag, 1)[1].split("</script>", 1)[0])["examples"]
    if examples(offline.decode()) != examples(html):
        raise ValueError("Order examples differ across releases")
    component = js[js.index("// Both panes read"):js.index("function executive(){")]
    # Keep the reader's click, history and startup code together. Reusing the
    # archived click handler would leave a changed buyer reply at the old URL.
    start = html.index('document.addEventListener("click",async e=>{')
    archived_actions = html[start:html.index("</script>", start)]
    actions = js[js.index("// Only published examples"):]
    insert = css[css.index("/* Input and structured decision output */"):]
    html = once(html, "</style>", insert + "\n</style>")
    html = once(html, "function executive(){", component + "function executive(){")
    html = once(html, '    <div class="conclusions">',
                '    ${packetView()}\n    <div class="conclusions">')
    html = once(html, archived_actions, actions)
    html = once(html, 't("Compare the next steps.","比較下一步。")',
                't("See the brief and JSON update below.","查看下方的決策摘要與 JSON。")')
    html = once(html, '/blob/${esc(commit)}/docs/EXECUTIVE.md#', '/blob/main/docs/EXECUTIVE.md#')
    html = once(html, "The buyer’s reply</span> <span data-zh=\"下一步就不同。\">changes the next step.",
                "One order.</span> <span data-zh=\"三種回覆。\">Three possible replies.")
    html = once(html, 'data-zh="買方回覆不同，"', 'data-zh="同一筆訂單，"')
    # Leave the historical film homepage reproducible. Update the reader edition
    # in its title, link preview, script-controlled language switch and visible copy.
    old_title = "Does approval still apply?"
    if html.count(old_title) != 3:
        raise ValueError("Review page titles before updating the reader")
    html = html.replace(old_title, "Would you sign this?")
    html = once(html, "換了材料，原核准還有效嗎？", "這份提案，你會簽嗎？")
    html = once(html, "Review a supplier change with World Standards Engine. Compare three buyer responses to see which requirements still hold and who should act next.",
                "What has to be true before you sign? Change one buyer response and see the decision brief, evidence and structured output an AI agent can use.")
    heading = html.split('<h1 id="sign-title">', 1)[1].split('</h1>', 1)[0]
    html = once(html, heading, '<span data-zh="這份提案，">Would you</span> '
                '<span><em data-zh="你會簽">sign</em> <span data-zh="嗎？">this?</span></span>')
    lead = html.split('<div class="invitation">', 1)[1].split('</p>', 1)[0]
    html = once(html, lead[lead.index('<p '):] + '</p>',
                '<p data-zh="供應商換了零件或收款人，原先的核准還有效嗎？World Standards Engine 是決策模型，依據你提供的規則與紀錄，列出仍然有效的佐證、待補的資料和下一位負責人。">'
                'A supplier changes the part or the payee. Does yesterday’s approval still count? World Standards Engine is a decision model. It checks your proposal against the rules and records you supply, then shows what still holds and who needs to act.</p>')
    intro = html.split('<div id="bridge">', 1)[1].split("</div>", 1)[0]
    old = intro[intro.index("<p "):intro.index("</p>")+4]
    html = once(html, old,
                '<p data-zh="在這筆模擬訂單中，新黏著劑 A2 通過了測試。買方原先核准的卻是 A1。切換買方回覆，比對團隊的下一步和 AI 代理可讀的 JSON。範例已預先計算，自己的訂單請在本機審查。">'
                'In this fictional order, adhesive A2 passed testing. The buyer originally approved A1. Change the buyer’s reply and compare the team’s next step with the JSON an agent can use. These results were calculated in advance. Keep private records on your own computer.</p>')
    html = once(html, '查看訂單範例">Review the sample order', '比較買方回覆">Compare buyer replies')
    html = once(html, '<a href="#executive" id="try-brief">', '<div class="first-steps"><a href="#executive" id="try-brief">')
    html = once(html, '↓</span></a>', '↓</span></a><a id="find-case" href="reviews/" data-zh="選擇決策案例 →">Choose a decision →</a></div>')
    capital = HERE.parents[1] / "apps/diligence"
    guide = (HERE / "decision-flow.html").read_text() + (HERE / "standards.html").read_text()
    html = once(html, '<div id="bridge">', guide + '<div id="bridge">')
    html = once(html, '</main>', (HERE / "evidence-sharing.html").read_text() + '</main>')
    html = once(html, "</style>", (HERE / "decision-flow.css").read_text() + "</style>")
    html = once(html, '</main>', (capital / "capital.html").read_text() + '</main>')
    html = once(html, "</style>", (capital / "capital.css").read_text() + "</style>")
    html = once(html, '"#opening [data-zh]"', '"#opening [data-zh], #capital [data-zh], #evidence-sharing [data-zh]"')
    html = once(html, 'addEventListener("hashchange", redirect);', """addEventListener("hashchange", redirect);
  addEventListener("hashchange", () => {
    if (location.hash === "#capital") document.querySelector("#capital details").open = true;
  });""")
    html = once(html, 'data-zh="模擬提案・國語旁白">Illustrative proposal · English narration',
                'data-zh="模擬提案・預算核准後，開工仍須另行核准。">Simulation · The signature approves the budget. Starting work needs separate approval.')
    html = once(html, "</style>", (HERE / "standards.css").read_text() + "</style>")
    html = once(html, '    const url = "before/" + t("", "?lang=zh-Hant");', '''
    if (location.hash === "#capital") $("#capital details").open = true;
    $("#find-case").href = "reviews/" + t("", "zh-Hant.html");
    for (const a of document.querySelectorAll("#opening [data-match]")) {
      a.href = "match/?case=" + a.dataset.match + t("", "&lang=zh-Hant");
    }
    for (const a of document.querySelectorAll("#opening [data-review]")) {
      a.href = a.dataset.review + "/" + t("", "?lang=zh-Hant");
    }
    for (const a of document.querySelectorAll("#decision-flow [data-deal], #capital [data-deal]")) {
      a.href = "diligence/?case=" + a.dataset.deal + t("", "&lang=zh-Hant");
    }
    $("#guide-all").href = "standards/" + t("", "?lang=zh-Hant");
    for (const a of document.querySelectorAll("#guide [data-task], #evidence-sharing [data-task]")) {
      a.href = "standards/?task=" + a.dataset.task + t("", "&lang=zh-Hant");
    }
    const url = "before/" + t("", "?lang=zh-Hant");''')
    return html, {"offlineSha256": lock["htmlSha256"], "componentSha256": digest(component.encode()),
                  "actionsSha256": digest(actions.encode()), "cssSha256": digest(insert.encode())}


def build(base, output, link=False, compact=False, reader=False):
    if output.exists() or output.resolve().is_relative_to(base.resolve()):
        raise ValueError("Choose a new, separate staging folder")
    raw = json.loads((base / "site-manifest.json").read_bytes())
    if digest(canonical(raw["files"])) != SITE_ID or raw["artifactId"] != SITE_ID:
        raise ValueError("Use distribution " + REV)
    output.mkdir(parents=True)
    files = {}
    for name, sha in raw["files"].items():
        src = base / name
        if src.is_symlink() or digest(src.read_bytes()) != sha:
            raise ValueError(f"Snapshot mismatch in {name}")
        if compact and name.startswith("before/") and name.endswith(".mp4"):
            continue
        dest = output / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        if link:
            dest.hardlink_to(src)
        else:
            shutil.copyfile(src, dest)
        files[name] = sha
    for name, sha in EXPORTS.items():
        if raw["files"]["before/" + name] != sha:
            raise ValueError(f"Unapproved export {name}")

    def put(name, content):
        if isinstance(content, str):
            content = content.encode()
        tmp = output / (name + ".new")
        tmp.write_bytes(content)
        tmp.replace(output / name)
        files[name] = digest(content)

    def read(name):
        return (base / name).read_text()

    # Ship the same self-contained source finder as the reviewed GitHub download.
    # Verify regeneration with python -m wse.atlas_docs --check before staging.
    finder = HERE.parents[1] / "docs/standards/WSE.html"
    (output / "standards").mkdir(exist_ok=True)
    put("standards/index.html", finder.read_bytes())
    # Use the same dated explanation as the local reader. Keep the mounted
    # /scope/ navigation and the original public documents and assessments.
    scoped = (HERE.parents[1] / "apps/scope/ui/app.js").read_text()
    scoped = once(scoped, ' : "./";', ' : "../";')
    scoped = once(scoped, 'location.replace("./portfolio/', 'location.replace("../portfolio/')
    put("scope/app.js", scoped)
    from wse.diligence_site import page as diligence_page
    (output / "diligence").mkdir(exist_ok=True)
    put("diligence/index.html", diligence_page())
    from wse.advance_site import page as advance_page
    from wse.capacity_site import page as capacity_page
    from wse.match_site import page as match_page
    from wse.trial_site import page as trial_page
    from wse.receipt_site import page as receipt_page
    from wse.community_site import page as community_page
    from apps.scope.chooser import assets as review_index
    from operations import treasury_site
    for path, render in (("advance", advance_page), ("capacity", capacity_page),
                         ("match", match_page), ("trial", trial_page),
                         ("receipt", receipt_page), ("community", community_page)):
        (output / path).mkdir(exist_ok=True)
        put(path + "/index.html", render())
    for name, content in review_index(False, "main", reader=True).items():
        put(name, content)
    for name, content in treasury_site.assets().items():
        (output / name).parent.mkdir(parents=True, exist_ok=True)
        put(name, content)
    landing = home(read("index.html"))
    extra = {}
    if reader:
        landing, extra["orderReader"] = order_view(landing)
        landing = treasury_site.landing(landing)
    put("index.html", landing)
    put("before/index.html", film_page(read("before/index.html")))
    put("before/player.js", player(read("before/player.js")))
    put("before/twin-pinions.html", theater())
    refs = {"mediaCommit": REV, "entry": ENTRY, "distribution": PIN, "distributionFiles": EXPORTS}
    release = json.loads(read("before/release.json"))
    player_files = {k[7:]: v for k, v in files.items() if k.startswith("before/") and k != "before/release.json"}
    put("before/release.json", canonical({**release, **refs, "files": player_files}))
    site = {**raw, **refs, **extra, "routes": [*raw["routes"], "/standards/", "/diligence/", "/advance/", "/capacity/", "/match/", "/trial/", "/receipt/", "/community/", *treasury_site.ROUTES],
            "standards": {"source": "docs/standards/WSE.html",
                                       "sha256": files["standards/index.html"]}, "files": files, "artifactId": digest(canonical(files))}
    (output / "site-manifest.json").write_bytes(canonical(site))
    print(site["artifactId"], len(files), "files")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1]))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--link", action="store_true", help="Use hard links to immutable input files")
    ap.add_argument("--compact", action="store_true", help="Serve the movies from the distribution only")
    ap.add_argument("--reader", action="store_true", help="Include the synchronized order input and brief")
    ap.add_argument("--treasury-overlay", action="store_true",
                    help="Write only changed paths for the pinned Pages tree. See operations/treasury_site.py")
    args = ap.parse_args()
    if args.treasury_overlay:
        if args.link or args.compact or args.reader:
            ap.error("Use --treasury-overlay alone for a partial build")
        from operations.treasury_site import overlay
        overlay(args.base, args.output)
    else:
        build(args.base, args.output, args.link, args.compact, args.reader)
