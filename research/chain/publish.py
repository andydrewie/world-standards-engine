"""Build the same prepared supply review for the standalone reader and local workspace."""
import argparse
import json
from pathlib import Path
import re
import sys

from wse import chain
from wse.records import ROOT, load, digest, canonical, index_unique
from .mp_check import receipt
from .scenarios import cases

UI = ROOT / "apps/scope/ui"
MEDIA = ROOT / "docs/media/chain"
OUT = ROOT / "runs/chain"
LOCK = OUT / "build.json"
OFFLINE = OUT / "phone.html"


def reference():
    atlas = load(chain.RESEARCH / "map.json")
    model = load(chain.RESEARCH / "phone.json")
    company = receipt()
    docs = chain.sources()
    assert [s["id"] for s in atlas["stages"]] == "ore refine parts build ship sell use recover".split()
    links = index_unique([edge for s in atlas["stages"] for edge in s["links"]], "edge")
    for row in docs.values():
        assert set(row) == set("id title issuer date url locator sha256 finding limit".split())
        assert re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) and row["url"].startswith("https://")
        assert row["locator"] and row["limit"] and row["finding"]
    for edge in links.values():
        assert edge["kind"] in {"reported","terms","method","planned","listing","filing"}
        assert edge["lotVerified"] is False and edge["sources"] and set(edge["sources"]) <= docs.keys()
    for promise in chain.PROMISES.values():
        assert promise["needs"] and set(promise["needs"]) <= chain.CHECKS.keys()
    assert set(chain.CHECKS) == {k for r in chain.PROMISES.values() for k in r["needs"]}
    assert all(c["stage"] in {s["id"] for s in atlas["stages"]} for c in chain.CHECKS.values())
    assert model["region"] == "US" and model["storageGB"] == "256" and model["kgCO2e"] == "55"
    assert model["shares"]["endOfLife"] == "<1%" and model["otherConfiguration"]["shares"] is None
    assert model["packaging"]["weightExclusionIsSubstanceExemption"] is False
    assert set(model["packaging"]["excluded"]) == {"adhesives", "inks", "coatings"}
    return dict(atlas=atlas, product=model, filing=company, sources=docs,
                scope="Distinct public records. No continuous lot, obligation or buyer approval is inferred.")


def prepared(lock=None):
    research = reference()
    art = {name:(MEDIA / f"route-{name}.svg").read_text()
           for name in ("en","zh","en-small","zh-small")}
    reviews = cases()
    example = reviews["base"]["history"][0]["execution"]
    built = {k:example[k] for k in ("binarySha256","evidenceBinarySha256")}
    if lock:
        # The executing environment can differ. Preserve the observed build for the published snapshots.
        built = lock["publishedBinaries"]
    snapshots, reports = {}, {}
    for name, report in reviews.items():
        result = report["history"][-1]
        for h in report["history"]:
            h["execution"].update(built)
            snapshots[h["digest"]] = h
        reports[name] = {k:report[k] for k in ("packet","ledger","limits","actions","brief")}
        if name == "refused":
            assert result["promises"]["chemistry"]["evaluation"] == "blocked"
            assert result["promises"]["fiber"]["evaluation"] == "satisfied"
        if name == "air":
            assert result["freight"]["deltaKg"] == "4590" and result["freight"]["daysSaved"] == 20
    data = dict(research=research, policy=chain.POLICY, drawings=art,
                snapshots=snapshots, examples=reports)
    manifest = dict(policy=chain.VERSION, policySha256=chain.POLICY_HASH,
                    publishedBinaries=built, asOf=research["atlas"]["observed"],
                    evidenceSha256=digest(canonical(research)),
                    scenarios={k:v["packet"]["steps"][-1]["digest"] for k,v in reports.items()})
    return data, manifest


def html(data):
    shell = (UI / "chain.html").read_text()
    js = (UI / "chain.js").read_text()
    css = (UI / "chain.css").read_text()
    safe = canonical(data).decode().replace("<",r"\u003c")
    return (shell.replace('data-mode="local"', 'data-mode="prepared"')
            .replace('<!--offline-->', '''<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">''')
            .replace('<link rel="stylesheet" href="chain.css">', '<style>'+css+'</style>')
            .replace('<script defer src="chain-form.js"></script>', '')
            .replace('<script defer src="chain.js"></script>',
                     '<script type="application/json" id="data">'+safe+'</script>')
            .replace('</body>', '<script>'+js+'</script></body>'))


def local_data():
    # Use only published results for the initial examples. New reviews execute on the loopback server.
    page = OFFLINE.read_bytes()
    if digest(page) != load(LOCK)["htmlSha256"]:
        raise ValueError("Mismatched prepared supply reader")
    return page.split(b'<script type="application/json" id="data">',1)[1].split(b'</script>',1)[0]


def run(check):
    data, manifest = prepared(load(LOCK) if check else None)
    body = html(data)
    manifest["htmlSha256"] = digest(body.encode())
    examples = data["examples"]
    inputs = {"phone.html":body}
    artifacts = {"build.json":manifest, "order.json":examples["air"]["packet"],
                 "change.json":examples["refused"]["packet"],
                 "intake.json":dict(case=examples["base"]["packet"]["case"],
                                    step=examples["base"]["packet"]["steps"][0]["input"])}
    artifacts["actions.json"] = examples["air"]["actions"]
    artifacts["brief.json"] = examples["refused"]["brief"]
    inputs.update({name:json.dumps(value,ensure_ascii=False,indent=2)+"\n" for name,value in artifacts.items()})
    for name,value in inputs.items():
        path = OUT / name
        if check:
            if path.read_bytes() != value.encode():
                sys.exit("Changed supply review artifact: "+name)
        else:
            path.write_bytes(value.encode())
    assert json.loads(local_data()) == data
    print(f"{len(data['research']['sources'])} sources, {len(examples)} scenarios, {manifest['htmlSha256']}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
