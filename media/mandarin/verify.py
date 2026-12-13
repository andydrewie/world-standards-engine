"""Check narration, captions, release receipts and the player without downloading video."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def compact(text):
    return ''.join(text.split())


def validate():
    script = read("cues.json")
    original = read("../before/edit/voice.json")
    assert len(script) == 17 and [line[:3] for line in script] == [line[:3] for line in original]
    assert '合規' in script[5][3]
    lock = read("read.json")
    assert [take["cue"] for take in lock] == [0, 1, 2, *range(2, 17)]
    last = 0
    for take in lock:
        a, b = script[take["cue"]][:2]
        start = take["start"]
        end = start + take["trim"][1] - take["trim"][0]
        assert last <= start and round(24000*a) <= start < end <= round(24000*b)
        last = end

    def clock(seconds):
        return f"00:00:{seconds:06.3f}"

    for ext in ["srt", "vtt"]:
        data = (ROOT / f"cmn.{ext}").read_text()
        if ext == "vtt":
            assert data.startswith("WEBVTT\n\n")
            data = data[8:]
        for cue, (a, b, _, zh) in zip(data.strip().split("\n\n"), script, strict=True):
            _, interval, words = cue.split("\n", 2)
            assert interval.replace(",", ".") == f"{clock(a)} --> {clock(b)}"
            assert compact(words) == compact(zh)
    page = (ROOT.parent / "premiere/index.html").read_text()
    block, = re.findall(r'<div id="transcript-cmn"[^>]*>(.*?)</div>', page, re.S)
    assert compact(re.sub('<[^>]*>', '', block)) == compact(''.join(line[3] for line in script))
    expected = {"cmn.srt", "cmn.vtt"}
    for shape in ["landscape", "portrait"]:
        expected |= {shape + "-cmn.mp4", shape + "-cmn-zh-Hant.mp4"}
    assert set(re.findall('<a download href="([^"]+)"', page)) == expected | {
        f for f in read("../before/records/dist.json") if not f.endswith(".jpg")}
    audit = read("decoded.json")
    hashes = read("dist.json")
    assert audit["ok"] and expected == hashes.keys() == audit["files"].keys()
    audio = set()
    for name, row in audit["files"].items():
        assert row["sha256"] == hashes[name]
        if name.endswith(".mp4"):
            assert (row["frames"], row["seconds"], row["fps"]) == (1782, 59.4, 30)
            assert not row["blackFrames"]
            audio.add(row["audioADTS"])
            if name.endswith("-zh-Hant.mp4"):
                assert row["burn"]["cues"] == len(script)
        else:
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == row["sha256"]
    assert len(audio) == 1
    assert read("../before/records/decoded.json")["files"]["portrait.mp4"]["audioADTS"] not in audio
    print("Mandarin sample locks, bilingual timing, captions, player and release receipts agree")


if __name__ == "__main__":
    validate()
