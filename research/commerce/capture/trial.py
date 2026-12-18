"""Replay or inspect the exploratory local capture trial. Synthetic sources only."""
from __future__ import annotations

import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from research.commerce.capture import samples
from wse.commerce import capture

DESIGN = "b14a599c6d45522f3de5e87ea5ee8116997add99843576169a2aaafb431eab63"
REFERENCE = "2fcc8aa9e846d7831f493155735d9ff45c57a747fe79c8a98a6b37f857993cca"


def digest(data):
    return sha256(data).hexdigest()


def check(ok, what):
    if not ok:
        raise ValueError(what)


def configuration():
    data = (HERE/"design.json").read_bytes()
    check(digest(data) == DESIGN, "different trial specification")
    return json.loads(data)


def tools():
    import pocketsphinx

    base = Path(pocketsphinx.get_model_path()) / "en-us"
    files = {p.relative_to(base).as_posix():digest(p.read_bytes()) for p in sorted(base.rglob("*")) if p.is_file()}
    signatures = {}
    for cmd in (["ffmpeg","-version"], ["ffprobe","-version"], ["pdftotext","-v"],
                ["pdfimages","-v"], ["pdftoppm","-v"], ["tesseract","--version"]):
        line = subprocess.check_output(cmd, stderr=subprocess.STDOUT, timeout=6).splitlines()[0]
        signatures[cmd[0]] = line.decode()
    return {"versions":signatures, "pocketsphinx":version("pocketsphinx"), "enUsModel": files,
            "engTraineddata":digest(Path("/usr/share/tesseract-ocr/5/tessdata/eng.traineddata").read_bytes()),
            "font":digest(Path(samples.FONT).read_bytes())}


def measure(data, kind):
    try:
        passages = capture.read_bytes(data, kind)
    except ValueError:
        passages = []
    return {"sha256":digest(data), "bytes":len(data), "kind":kind, "passages":passages}


def inspect_frame(recording, frame):
    # The reference reads a specific decoded frame number. Normal extraction
    # instead asks for the first frame on/after a two-second grid.
    picture = capture._tool(
        [*capture._FFMPEG, *capture._MOV, "-map", "0:v:0", "-vf", f"select=eq(n\\,{frame})",
         "-frames:v", "1", "-c:v", "png", "-threads", "1", "-f", "image2pipe", "pipe:1"],
        recording, limit=capture.MAX_PIXELS*2)
    return {"index":frame, **measure(picture, "image")}


def words(clip):
    return " ".join(p["text"] for p in clip["passages"])


def heard(text, phrase):
    return " " + phrase + " " in " " + text + " "


def summary(a, spec):
    speech = a["speech"]
    metrics = {}
    for label, reference in spec["prompts"].items():
        rows = [r for r in speech if r["prompt"] == label]
        check([r["voice"] for r in rows] == spec["voices"], "voice coverage")
        transcripts = [words(row) for row in rows]
        metrics[label] = {
            "n":len(rows), "failed":transcripts.count(""), "exactText":transcripts.count(reference),
            "smallerAlone":sum(heard(t,"fourteen thousand") and not heard(t,"forty thousand") for t in transcripts),
            "largerAlone":sum(heard(t,"forty thousand") and not heard(t,"fourteen thousand") for t in transcripts),
            "both":sum(heard(t,"forty thousand") and heard(t,"fourteen thousand") for t in transcripts),
            "doNot":sum(heard(t,"do not") for t in transcripts),
            "cancel":sum(heard(t,"cancel") for t in transcripts),
        }
    check(len(speech) == len(spec["voices"])*len(spec["prompts"]), "matrix size")
    return metrics


def run():
    spec = configuration()
    data = {
        "version":"capture-local-results/1", "design":DESIGN, "sources":"synthetic",
        "environment":tools(), "speech":[], "examples":{}, "frames":{},
        "generatorSha256":digest((HERE/"samples.py").read_bytes()),
        "extractorSha256":digest(Path(capture.__file__).read_bytes()),
    }
    for label, prompt in spec["prompts"].items():
        for voice in spec["voices"]:
            clip = samples.speech(prompt, voice)
            data["speech"].append({"voice":voice, "prompt":label, **measure(clip, "audio")})
    examples = data["examples"]
    for name, kind, raw in [
        ("literal", "text", "請核對 USD 40,000 與口述金額。".encode()),
        ("pdf", "pdf", samples.document()),
        ("mixed", "pdf", samples.document("Supplier advance", None)),
        ("previousOCR", "pdf", samples.document(None,previous_ocr=True)),
        ("png", "image", samples.screen()),
        ("jpeg", "image", samples.screen(codec="mjpeg")),
        ("cent", "image", samples.screen("one-cent")),
        ("clip", "video", samples.recording()),
        ("resample", "audio", samples.speech(rate=44100)),
        ("silence", "audio", samples.wav(bytes(32_000))),
    ]:
        examples[name] = measure(raw, kind)
    for edit, frame in (("brief",8), ("persistent",16)):
        m = samples.recording(edit, None)
        examples[edit] = measure(m, "video")
        data["frames"][edit] = inspect_frame(m, frame)
    data["metrics"] = summary(data,spec)
    return data


def verify(data):
    check(data["extractorSha256"] == digest(Path(capture.__file__).read_bytes()), "extractor changed")
    check(data["generatorSha256"] == digest((HERE/"samples.py").read_bytes()), "generator changed")
    check(data["metrics"] == summary(data, configuration()), "derived counts")
    for item in [*data["speech"], *data["examples"].values(), *data["frames"].values()]:
        for passage in item["passages"]:
            check(set(passage) == {"text","locator","method","machine"}, "passage keys")
            check(passage["text"] and passage["locator"] and passage["method"].isascii(), "empty passage")
            check(passage["machine"] == (passage["method"] not in ("utf8","pdftotext")), "reading type")
    e = data["examples"]
    check(not e["silence"]["passages"], "silence")
    for name in ("png","jpeg","pdf","mixed","previousOCR","clip","cent"):
        check("USD 40,000" in words(e[name]), "missing test amount " + name)
    check("USD 14,000" in words(e["previousOCR"]), "native layer lost")
    check("USD 40,000.01" in words(e["cent"]), "one cent lost")
    check("fourteen thousand" in words(e["clip"]), "embedded speech lost")
    for n in ("brief","persistent"):
        check("USD 14,000" in words(data["frames"][n]), "bad reference frame")
    check("USD 14,000" not in words(e["brief"]) and "USD 14,000" in words(e["persistent"]),
          "sampling control changed")
    check(any(x["prompt"]=="fourteen" and "forty thousand" in words(x) for x in data["speech"]),
          "expected false agreement absent")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--measure", action="store_true", help="print a new local measurement")
    mode.add_argument("--replay", action="store_true", help="require exact reproduction with local tools")
    args = parser.parse_args()
    if args.measure:
        print(json.dumps(run(), indent=2, ensure_ascii=False))
        return
    raw = (HERE/"result.json").read_bytes()
    check(digest(raw)==REFERENCE, "reference changed")
    result = json.loads(raw)
    verify(result)
    if args.replay:
        check(run()==result, "measurement changed, inspect --measure separately")
    print(f"Capture {'replayed' if args.replay else 'reference checked'}. "
          f"{len(result['speech'])} synthetic clips, {len(result['examples'])} examples, "
          f"{len(result['frames'])} reference frames.")


if __name__ == "__main__":
    main()
