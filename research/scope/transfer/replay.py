"""Reproduce the independently frozen transfer with an authorized local original."""

import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
from subprocess import PIPE, run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
COMMITMENT = "1057cdef65288e29348ced6153d2d523297fb6b29d81d408f24d6ea15839fefd"


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(data):
    return sha256(data).hexdigest()


def cli(*args):
    return run([sys.executable, "-m", "wse.scope", *args], capture_output=True)


def output(*args):
    result = cli(*args)
    check(result.returncode == 0, f"{args[0]} failed. Verify the local setup and the reviewed version.")
    return result.stdout


def replay(original, work):
    frozen = (HERE / "adjudication.json").read_bytes()
    check(digest(frozen) == COMMITMENT, "Independent adjudication changed.")
    record = json.loads(frozen)
    check(digest(record["orderArtifact"].encode()) == record["orderSha256"], "Selection order changed.")
    case = record["primary"]
    source = case["source"]
    first = json.loads((HERE / "receipt.json").read_bytes())
    raw = (HERE / "mapping.json").read_bytes()
    check(digest(raw) == first["mappingSha256"], "Reviewed mapping changed.")
    data = json.loads(raw)
    # Normalize only the frozen names for the CLI contract. Never derive the request from PDF suggestions.
    translated = {"entity": "name", "relyingParty": "party", "assurance": "level"}
    request = {translated.get(k, k): v for k, v in case["target"].items() if k not in ("id", "scope")}
    request.update(
        scheme="https://www.sec.gov/CIK",
        identifier=case["target"]["id"].split(":")[1],
        metric=case["target"]["scope"].replace(" ", ""),
    )
    check(
        request == {k: v for k, v in data["target"].items() if k != "preparer"},
        "Request differs from the frozen assertion.",
    )
    native = original.read_bytes()
    check(digest(native) == source["sha256"] == first["nativeSha256"], "Different publisher version.")
    path = work / "original.pdf"
    path.write_bytes(native)
    rejected = cli("extract", path, "--kind", "pdf")
    check(rejected.returncode == 2 and b"12 MiB" in rejected.stderr, "Whole-file size response changed.")
    # Match the pre-adjudication extraction exactly, including whitespace and blank lines.
    text = run(["pdftotext", "-layout", path, "-"], check=True, stdout=PIPE).stdout
    check(digest(text) == source["sourceTextHash"], "Text differs. Check Poppler 25.03.0 and original.")
    pages = text.split(b"\f")
    check(len(pages) == source["pages"] + 1 and pages[-1] == b"", "Page count differs.")
    excerpt = work / "statement.txt"
    excerpt.write_bytes(b"".join(pages[103:105]))
    x = json.loads(output("extract", excerpt, "--kind", "text"))
    check({k: v for k, v in x.items() if k != "pages"} == first["extraction"], "Excerpt or proposal changed.")
    doc = data["candidates"][0]
    doc["extraction"] = x
    for rows in doc["fields"].values():
        for row in rows:
            lines = x["pages"][row["page"] - 1].split("\n")
            check(
                1 <= row["line"] <= row["end"] <= len(lines)
                and "".join(lines[row["line"] - 1 : row["end"]]).strip()
                and row["note"],
                "Missing citation.",
            )

    draft, packet = work / "draft.json", work / "packet.json"
    draft.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    packet.write_bytes(output("assess", draft))
    version = json.loads(packet.read_bytes())["versions"][0]
    result = version["result"]
    candidate = result["candidates"][0]
    expected = case["expect"]
    ids = {
        "issuer": "entity",
        "direct-verification": "direct",
        "boundary": "population",
        "inventory-criteria": "inventory",
        "level": "assurance",
    }
    states = {row["id"]: row["state"] for row in candidate["facets"]}
    for key, state in states.items():
        if key == "document-available":
            check(state == "yes", "Dated receipt should be visible by the acquisition cutoff.")
        else:
            check(
                {"yes": "match", "no": "mismatch", "unknown": "unknown"}.get(state)
                == expected[ids.get(key, key)],
                f"Adjudication differs on {key}.",
            )
    check(
        states == first["facets"]
        and candidate["technical"] == expected["technical"]
        and expected["reliance"].startswith("unsupported")
        and candidate["reliance"] == "restricted"
        and result["permissionGranted"] is False,
        "Scope or reliance differs.",
    )
    check(
        result["build"]["inputSha256"] == first["result"]["build"]["inputSha256"]
        and result["bundleSha256"] == first["result"]["bundleSha256"],
        "Lean input or policy changed.",
    )
    check(output("reopen", packet) == packet.read_bytes(), "Reopened packet differs.")
    check(json.loads(output("verify-source", packet, "c1", excerpt))["bytesAndTextMatch"], "Source differs.")
    exports = {fmt: output("export", packet, "--format", fmt) for fmt in ("en", "zh-Hant", "json", "zip")}
    check(json.loads(exports["json"]) == json.loads(packet.read_bytes()), "Exported packet differs.")
    for lang, labels in [("en", ["Mismatch", "Use restricted"]), ("zh-Hant", ["不符", "使用受限"])]:
        check(
            all(word in exports[lang].decode() for word in [*labels, version["hash"], x["sha256"]]),
            f"{lang} brief differs.",
        )

    archive = work / "review.zip"
    archive.write_bytes(exports["zip"])
    with ZipFile(archive) as z:
        receipt = json.loads(z.read("validation.json"))
        facts = json.loads(z.read("review.json"))["facts"]
        assertion = z.read("assertion.json")
    check(
        receipt["valid"]
        and receipt["mappingMatched"]
        and receipt["loadedFacts"] == 8
        and facts["technical-1"]["value"] == candidate["technical"]
        and facts["reliance-1"]["value"] == candidate["reliance"],
        "Projection differs.",
    )
    claim = work / "assertion.json"
    claim.write_bytes(assertion)
    imported = json.loads(output("assertion", claim))
    check(
        imported["receipt"]["valid"] and all(data["target"][k] == v for k, v in imported["fields"].items()),
        "Transformed claim failed validation.",
    )
    data["xbrl"] = base64.b64encode(assertion).decode()
    draft.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    reapplied = json.loads(output("assess", draft))["versions"][0]["result"]
    check(reapplied["candidates"] == result["candidates"], "Reimport changed the assessed result.")
    print(
        json.dumps(
            dict(
                technical=candidate["technical"],
                reliance=candidate["reliance"],
                facets=states,
                build=result["build"],
                revision=version["hash"],
                processor=receipt["processor"],
                firstRevisionIdentical=version["hash"] == first["revision"],
                exportHashes={k: digest(v) for k, v in exports.items()},
                originalExportsIdentical=all(
                    digest(v) == first["privateOutputSha256"]["export." + k] for k, v in exports.items()
                ),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Path to the legitimately acquired original PDF.")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        replay(args.original, Path(tmp))
