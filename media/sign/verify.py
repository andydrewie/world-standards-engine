"""Fast, standard-library integrity checks for the partner budget edition.

This checks the committed script, sidecars, source labels and decode receipts.
Use check.py on the actual exports to regenerate those measurements.
"""

import ast
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
SIZES = {"landscape": (1920, 1080), "portrait": (1080, 1920)}
EDITIONS = {"en": ("", ("", "-en", "-zh-Hant")), "cmn": ("-cmn", ("", "-zh-Hant"))}
SUBS = {f"{lang}.{ext}": 2 if lang == "en" else 3
        for lang in ("en", "zh-Hant", "cmn") for ext in ("vtt", "srt")}
MOVIES = {shape + dub + caption + ".mp4" for shape in SIZES
          for dub, captions in EDITIONS.values() for caption in captions}
POSTERS = {shape + ".jpg" for shape in SIZES}
FLOOR_DB = -48
SPEECH_FLOOR = .25
# Published ADTS identities in before/records/decoded.json and mandarin/decoded.json.
PREVIOUS_MIXES = {
    # Rejection cue before the two answering chimes and new Mandarin read (1fa6b71).
    "bb9b21e582612affc48f73f7954e0759960f5575169f384f6daa2b380ff42675",
    "d056cfad5b6dca82f1928d5a9408a5cf2529f4d542095f0890e09c08982ce8e5",

    # Partner budget cut before the B/C rejection cue (9de8a10).
    "ca98d0d58b2091b43a10dc4ac9edc0eb857bd14ac2a4dafbd239cf33a478eab7",
    "a6f72445347bf6358c4623ecd7585170bc8548e8128c5473b61ba3fe06af2626",

    "a1a08cda64c0198a66f6e54549e641a06bc8b8497e9de58b301a606212bc435d",
    "28524a6cad2f10b48d9c9d577ade725ee145bd16d6facdff3c8754bbc9c7e57d",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    def unique(pairs):
        require(len(pairs) == len(dict(pairs)), f"Duplicate key in {name}")
        return dict(pairs)

    return json.loads((ROOT / name).read_bytes(), object_pairs_hook=unique)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def cues():
    rows = load("cues.json")
    require(len(rows) == 17 and all(0 <= a < b <= 59.4 and en.strip() and zh.strip()
                                   for a, b, en, zh in rows), "Expected 17 complete bilingual cues")
    require(all(a[1] <= b[0] for a, b in zip(rows, rows[1:])), "Overlapping cues")
    return rows


def speech_timing(script):
    cmn = []
    for cue in load("read.json"):
        left, right = cue["trim"]
        start = cue["start"]
        require(0 <= left < right, "Invalid Mandarin trim")
        cmn.append((cue["cue"], start, start + right - left))
    for takes, rate in ((load("en.json"), 48000), (cmn, 24000)):
        require([row[0] for row in takes] == list(range(len(script))), "Narration cue order")
        for i, start, end in takes:
            a, b = script[i][:2]
            require(round(rate * a) <= start < end <= round(rate * b), f"Speech outside cue {i+1}")


def check_sidecars(folder, script):
    for ext in ("srt", "vtt"):
        require((folder / f"cmn.{ext}").read_bytes() == (folder / f"zh-Hant.{ext}").read_bytes(),
                f"Mandarin and Traditional Chinese {ext} must match")
    for name, column in SUBS.items():
        blocks = re.split(r"\n\s*\n", (folder / name).read_text(encoding="utf-8-sig").strip())
        vtt = name.endswith(".vtt")
        if vtt:
            require(blocks.pop(0) == "WEBVTT", f"{name} header")
        require(len(blocks) == len(script), f"{name} count")
        for i, (block, row) in enumerate(zip(blocks, script), 1):
            lines = block.splitlines()
            if not vtt or lines[0].isdigit():
                require(lines.pop(0) == str(i), f"{name} cue {i} number")
            clock = " --> ".join(f"00:00:{t:06.3f}" for t in row[:2])
            require(lines.pop(0) == (clock if vtt else clock.replace(".", ",")), f"{name} cue {i} time")
            joiner = " " if column == 2 else ""
            require(joiner.join(" ".join(lines).split()) == joiner.join(row[column].split()),
                    f"{name} cue {i} text")


def check_player(script):
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    for marker, column in (('id="transcript-cmn"', 3), ('class="script" lang="en"', 2),
                           ('class="script" lang="zh-Hant"', 3)):
        blocks = re.findall(fr'<div {marker}[^>]*>(.*?)</div>', page, re.S)
        require(len(blocks) == 1, f"Missing or duplicated transcript {marker}")
        actual = unescape(re.sub(r"<[^>]*>", " ", blocks[0]))
        expected = " ".join(row[column] for row in script)
        joiner = " " if column == 2 else ""
        require(joiner.join(actual.split()) == joiner.join(expected.split()),
                f"Transcript differs from spoken script {marker}")
    downloads = re.findall(r'<a\b[^>]*\bdownload\b[^>]*\bhref="([^"]+\.(?:mp4|vtt|srt))"', page)
    require(set(downloads) == MOVIES | SUBS.keys(), "Missing or stale player downloads")


def check_labels(script):
    # Inspect the actual bilingual edit table without requiring the rendering
    # machine's fonts or importing its image libraries in CI.
    tree = ast.parse((ROOT / "titles.py").read_text(encoding="utf-8"))
    table, = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "TITLES" for t in node.targets)]
    last = 0
    for start, end, en, detail, zh, translation in table:
        require(last <= start < end <= 55 and en and zh and bool(detail) == bool(translation),
                f"Title timing or missing translation at {start}")
        last = end
    for when, english, chinese in (
        (1, ("LINE-07", "SIMULATION"), ("LINE-07", "模擬")),
        (15, ("NO APPROVAL ON FILE FOR C",), ("尚無客戶同意C版",)),
        (17, ("ORIGINAL DEADLINE 31 JAN", "4 FEB"), ("原期限1月31日", "2月4日")),
        (34, ("LEAN", "ELIGIBILITY BEFORE COST"), ("LEAN", "先看資格")),
        (38, ("REV C ACCEPTED", "ONLY THE PARTNER"), ("同意C版", "只有協力方案")),
        (41, ("10 FEB",), ("2月10日",)),
        (44, ("20 DEC", "EVIDENCE WITHDRAWN", "71"), ("12月20日", "佐證", "撤回", "71")),
        (47, ("21 DEC", "NEW EVIDENCE", "10 FEB", "CONSENT"), ("12月21日", "新佐證", "2月10日", "同意")),
        (50, ("PARTNER BUDGET ONLY",), ("核准協力方案預算",)),
    ):
        row, = [r for r in table if r[0] <= when < r[1]]
        en = " ".join(row[2:4]).upper()
        zh = "".join("".join(row[4:]).split()).upper()
        require(all(s in en for s in english) and all(s in zh for s in chinese), f"Title at {when}s")
    # Separate from the renderer and its formatting arithmetic. Keep the
    # same currency, magnitude, precision and physical flip in both languages.
    if __package__:
        from . import amounts
    else:
        import amounts
    require(all(end <= 19 or start >= 31.5 for start, end, *_ in table),
            "Second overlay covers the amount plates")
    require(amounts.TIMES == (19, 21.30, 24.50, 28.63) and amounts.END == 31.5,
            "Amount labels drifted from the clock")
    require(amounts.LEGENDS == (
        ("UPPER COST ESTIMATE", "預估成本上限"),
        ("UPPER COST ESTIMATE", "預估成本上限"),
        ("XBRL   /   GROUP ASSETS", "XBRL   /   合併資產"),
        ("ASSUMED CAP   /   0.01%", "假設成本上限   /   0.01%")),
        "Missing estimate, XBRL context or assumption on the drum")
    require(amounts.AMOUNTS == (
        (("NT$", "760", "MILLION"), ("新臺幣", "7.6", "億元")),
        (("NT$", "710", "MILLION"), ("新臺幣", "7.1", "億元")),
        (("≈ NT$", "7.93", "TRILLION"), ("約新臺幣", "7.93", "兆元")),
        (("≈ NT$", "793.3", "MILLION"), ("約新臺幣", "7.933", "億元"))),
        "Wrong financial caption, denomination or rounding")
    for cue, en, zh in (
        (4, "The buyer approved B. You’re proposing C.", "客戶同意 B 版，提案卻是 C 版。"),
        (6, "The estimate drops. Consent is still missing.", "預估成本降低了，仍缺客戶同意的佐證。"),
        (7, "XBRL keeps reported facts in context.", "XBRL 保留申報數據的脈絡。"),
        (8, "Group assets aren’t cash you can spend.", "集團資產，不等於可用現金。"),
    ):
        require(script[cue][2:] == [en,zh], f"Financial cue drift at {cue}")
    record = load("restore.json")
    require(all(v["partnerHighTWD"] < record["preferenceTWD"] for v in record["versions"][:2]),
            "The estimates no longer both fit the planning assumption")
    strings = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)}
    require(script[-1][2] in strings and script[-1][3] in strings, "End titles differ from closing cues")
    require("February tenth" in script[12][2] and "二月十日" in script[12][3], "Missing date confirmation")
    require("Approve the budget" in script[14][2] and "核准預算" in script[14][3], "Missing budget choice")
    history = (ROOT / "restore_scene/restore.cpp").read_text(encoding="utf-8")
    require(all(text in history for text in ("14 DEC", "20 DEC", "21 DEC", "10 FEB", "CHECK DATE", "REVIEWED")),
            "Missing physical dates or replacement evidence label")
    pen = (ROOT / "pen/return.cpp").read_text(encoding="utf-8")
    opening, closing = pen.split("namespace decision {", 1)
    require('label("HOLD BUDGET"' in opening and "BUDGET APPROVED" not in opening, "Wrong opening paper")
    labels = {" ".join(s.split()) for s in re.findall(r'\b(?:label|text)\("([^"]+)"', closing)}
    require({"LINE-07", "DECISION", "BUDGET APPROVED", "PARTNER LINE REV C", "SIGNATURE"} <= labels
            and "HOLD BUDGET" not in labels, "Closing paper must approve only the partner budget")


def check_story():
    edit = load("timeline.json")
    camera = json.loads((ROOT.parent / "before/edit/cut.json").read_bytes())
    require([shot[:3] for shot in edit] == [shot[:3] for shot in camera],
            "Revised timeline no longer matches the camera negatives")
    require(edit[0][1] == 0 and edit[-1][2] == 1782
            and all(a[2] == b[1] for a, b in zip(edit, edit[1:])), "Gaps in the film timeline")
    receipt = load("restore.json")
    versions = receipt["versions"]
    prior = ROOT.parent / "before/truth/receipt.json"
    require(receipt["originalReceiptSha256"] == digest(prior)
            and versions[:4] == load(prior)["versions"], "Original film receipts changed")
    require(len(versions) == 5 and [v["eligible"] for v in versions] == [[], [], ["relay"], [], ["relay"]],
            "Expected the conditional meeting, withdrawal and restoration")
    for version, date, result in ((versions[3], "2026-12-20", ["withdrawn", "unresolved"]),
                                  (versions[4], "2026-12-21", ["matched", "satisfied"])):
        require(version["cutoff"] == date and version["environmentDeadline"] == result
                and version["changes"] == ["relay/environment.deadline/evaluation"]
                and version["unchangedFindings"] == 71 and version["buyer"] == ["matched", "satisfied"],
                f"Incorrect water or buyer evidence at {date}")
    require(receipt["extension"]["revised"] == "2027-02-10" and receipt["executionAuthorized"] is False
            and receipt["meeting"]["receipt"] is None and receipt["needsReview"] is True
            and receipt["budgetApproval"] == "illustrative-human-choice-only",
            "The illustrated budget approval cannot grant execution authority")


def check_gap(row, name):
    require((row["start"], row["end"], row["windowMs"], row["stepMs"], row["windows"]) ==
            (11, 13, 100, 50, 39), f"{name} continuity interval")
    require(FLOOR_DB <= row["minRmsDbFS"] <= 0 and 11 <= row["quietestAt"] <= 12.9,
            f"{name} audio gap")


def check_burn(row, name):
    require(row["cues"] == 17 and row["minCaptionPixels"] >= 32 and
            0 <= row["maxGapPixels"] < row["minCaptionPixels"] * .5, f"{name} burn evidence")


def check_decoded(report):
    files = report["files"]
    require(files.keys() == MOVIES | SUBS.keys(), "Missing or unexpected media checks")
    require(report["cueSha256"] == digest(ROOT / "cues.json"), "Script changed after decoding")
    require(report["music"]["sha256"] == digest(ROOT / "sound/music.flac"), "Music changed after decoding")
    check_gap(report["music"]["continuity"], "music stem")
    for name, row in files.items():
        require(0 < row["bytes"] < 100_000_000 and re.fullmatch("[a-f0-9]{64}", row["sha256"]), name)
        if name in SUBS:
            require(row["cues"] == 17, f"{name} cue count")
    require(len({files[n]["sha256"] for n in MOVIES}) == 10, "Duplicate movie bytes")
    audio = set()
    for language, (dub, editions) in EDITIONS.items():
        master = files["landscape" + dub + ".mp4"]
        audio.add(master["audioADTS"])
        require(re.fullmatch("[a-f0-9]{64}", master["audioADTS"]), f"{language} AAC hash")
        check_gap(master["continuity"], language)
        dialogue = master["dialogue"]
        require(dialogue["language"] == language and
                dialogue["stemSha256"] == digest(ROOT / (language + ".flac")), f"{language} stem mismatch")
        scores = dialogue["cueCorrelations"]
        require(len(scores) == 17 and all(SPEECH_FLOOR <= c <= 1 for c in scores), f"{language} missing cue")
        require(-17 <= master["lufs"] <= -15 and master["truePeakDb"] <= -1 and
                0 < master["samplePeak"] < 1 and 0 <= master["last20msPeak"] < .0032, f"{language} mix")
        for shape, size in SIZES.items():
            for variant in editions:
                name = shape + dub + variant + ".mp4"
                row = files[name]
                require((row["width"], row["height"]) == size and
                        (row["frames"], row["fps"], row["seconds"]) == (1782, 30, 59.4), name)
                require(row["video"] == "H.264 yuv420p BT.709" and row["audio"] == "stereo AAC 48000 Hz", name)
                require(not row["blackFrames"] and all(55.8 * 30 <= a < b <= 1782 for a, b in row["holdFrames"]),
                        f"{name} unintended hold or black frame")
                require(all(row[key] == master[key] for key in
                            ("audioADTS", "lufs", "truePeakDb", "samplePeak", "last20msPeak", "continuity", "dialogue")),
                        f"{name} changed soundtrack")
                require(("burn" in row) == bool(variant), f"{name} clean/captioned designation")
                if variant:
                    check_burn(row["burn"], name)
                if language == "en" and variant == "-zh-Hant":
                    check_burn(row["vsEnglish"], name)
    require(len(audio) == 2, "English and Mandarin share identical AAC")
    require(audio.isdisjoint(PREVIOUS_MIXES), "Historical soundtrack reused")


def validate():
    script = cues()
    speech_timing(script)
    check_sidecars(ROOT, script)
    check_player(script)
    check_labels(script)
    check_story()
    report = load("decoded.json")
    require(report["ok"] is True, "Decoder reported a failure")
    check_decoded(report)
    hashes = load("dist.json")
    expected = set(report["files"])
    require(set(hashes) in (expected, expected | POSTERS), "Unexpected distribution manifest")
    for name, row in report["files"].items():
        require(hashes[name] == row["sha256"], f"{name} differs from decode receipt")
        if name in SUBS:
            require(digest(ROOT / name) == hashes[name], f"Changed sidecar {name}")
    for name in POSTERS & hashes.keys():
        require(re.fullmatch("[a-f0-9]{64}", hashes[name]), f"Invalid poster digest {name}")
    print("Partner budget edition · 17 cues, 6 sidecars, 2 soundtracks, 10 movie receipts checked")


if __name__ == "__main__":
    validate()
