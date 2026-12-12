"""Audit a compiled reader against locally rebuilt semantics and both text projections."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from adapters.board_xbrl import zip_bytes
from apps.board.server import packet, library, NAMES
from wse.board import reopen
from wse.records import load, digest, canonical


def verify(root):
    catalog = load(root / "library.json")
    pins = catalog.pop("packets")
    if canonical(catalog) != canonical(library()) or set(pins) != set(NAMES):
        raise ValueError("Research register or example population differs")
    results = {}
    for key in sorted(NAMES):
        path = root / (key + ".json")
        if digest(path.read_bytes()) != pins[key]:
            raise ValueError("Packet digest differs: " + key)
        history = load(path)
        if len(history) != 5:
            raise ValueError("Incomplete meeting record: " + key)
        entries = []
        for index, data in enumerate(history):
            d = reopen(data["doc"])
            if d["executionAuthorized"] or canonical(data) != canonical(packet(d)):
                raise ValueError("Replay or brief mismatch: " + key)
            if index:
                old = history[index-1]["doc"]["events"]
                if len(old) >= len(d["events"]) or old != d["events"][:len(old)]:
                    raise ValueError("Prior history changed: " + key)
            version = d["versions"][-1]
            a = version["assessment"]
            report = zip_bytes(version["proposal"], a)
            with ZipFile(BytesIO(report)) as z:
                from wse.records import decode_json
                count = len(decode_json(z.read("assessment.json"))["facts"])
            entries.append(dict(head=d["head"], version=version["version"], options={
                opt["id"]: opt["status"] for opt in a["alternatives"]},
                recommended=a["recommendation"]["alternativeId"], validatedFacts=count,
                xbrlSha256=digest(report), changed=version["changes"],
                unchanged=version["unchangedFindings"]))
        results[key] = entries
    return dict(sha256={f.name:digest(f.read_bytes()) for f in sorted(root.iterdir()) if f.is_file()},
                histories=results)


if __name__=="__main__":
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(args.directory), indent=2, ensure_ascii=False))

