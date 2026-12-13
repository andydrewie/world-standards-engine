"""Replay the MP Materials receipt, provision its cache, or validate the original 10-Q."""

import argparse
from datetime import timedelta
from decimal import Decimal
from importlib.metadata import version
from importlib.resources import files
import json
from pathlib import Path
import tempfile
import time
from urllib.request import Request, urlopen

from adapters.company_ixbrl import MANIFEST, PLUGIN_FILES, _read_pinned, artifact_path, matches_pin
from adapters.company_ixbrl.__main__ import USER_AGENT, _fetch
from adapters.xbrl import ARELLE_VERSION, _PROCESSOR_LOCK
from wse.records import canonical, digest, index_unique, load


HERE = Path(__file__).resolve().parent
RECEIPT = "4e57eaeca6b26eb9f4c8c8110c801006084c9c193b14b801565db96de6ff0217"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def receipt():
    r = load(HERE / "mp-facts.json")
    require(digest(canonical(r)) == RECEIPT, "MP filing receipt changed")
    source = index_unique(load(HERE / "upstream.json"), "upstream source")[r["source"]]
    entry = next(item for item in r["documents"] if item["url"] == r["entryPoint"])
    require((entry["url"], entry["sha256"], r["filedOn"]) ==
            (source["url"], source["sha256"], source["date"]), "Source receipt mismatch")
    require(r["processor"]["transformCommit"] == MANIFEST["processor"]["pluginCommit"],
            "Unexpected SEC transform version")
    rows = index_unique(r["observations"], "MP fact")
    total, current, later = (rows[k] for k in ("f-948", "f-949", "f-950"))
    require(all(x["context"] == "c-174" and x["unit"] == "iso4217:USD" for x in (total, current, later))
            and Decimal(total["value"]) == Decimal(current["value"]) + Decimal(later["value"]),
            "Apple liability split does not reconcile")
    return r


def provision(r, root):
    # This private graph is pinned by RECEIPT. Never follow arbitrary filing links.
    for item in r["documents"]:
        if item["acquisition"] == "arelle":
            continue
        url = item["url"]
        require(url.startswith(("https://www.sec.gov/Archives/edgar/data/1801368/000180136826000057/",
                                "https://xbrl.fasb.org/", "https://xbrl.sec.gov/")), "Unexpected host")
        path = artifact_path(root / "cache", url)
        if path.exists():
            _read_pinned(path, item)
            continue
        print("GET", url, flush=True)
        with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=35) as response:
            body = response.read(item["size"] + 1)
            require(response.url == url and matches_pin(body, item), f"Publisher bytes changed at {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(body)
        time.sleep(0.2)
    for item in PLUGIN_FILES:
        print("Check SEC transform", item["url"], flush=True)
        _fetch(item, root / "sec-transform" / item["filename"])


def verify_facts(model, r):
    from arelle.XmlValidateConst import VALID

    def qualified(q):
        require(q.namespaceURI == r["namespaces"][q.prefix], "Unexpected namespace")
        return str(q)

    def context(c):
        require(c.entityIdentifier == (r["entity"]["scheme"], r["entity"]["identifier"]), "Wrong issuer")
        # Arelle exposes the exclusive end instant. Restore the date in the instance.
        end = (c.endDatetime - timedelta(days=1)).date().isoformat()
        dates = {"instant": end} if c.isInstantPeriod else {
            "startDate": c.startDatetime.date().isoformat(), "endDate": end}
        dates["dimensions"] = {qualified(k): qualified(v.memberQname) for k, v in c.qnameDims.items()}
        require(dates == r["contexts"][c.id], f"Wrong dimensions or period in {c.id}")
        return c.id

    cover, observed = {}, {}
    for f in model.facts:
        if f.id not in r["cover"] and not any(
            d.isExplicit and d.memberQname.localName == "AppleMember"
            for d in f.context.qnameDims.values()
        ):
            continue
        require(f.xValid >= VALID and not f.isNil and f.id not in observed and f.id not in cover,
                f"Invalid or duplicate fact {f.id}")
        if f.id in r["cover"]:
            require(context(f.context) == "c-1" and f.unit is None, "Wrong cover context")
            cover[f.id] = [qualified(f.qname), str(f.xValue)]
            continue
        numerator, denominator = f.unit.measures
        require(len(numerator) == 1 and not denominator, "Unsupported monetary unit")
        observed[f.id] = dict(id=f.id, context=context(f.context), concept=qualified(f.qname),
                              unit=qualified(numerator[0]), value=format(f.xValue, "f"),
                              decimals=int(f.decimals), scale=int(f.get("scale")))
    require(cover == r["cover"] and observed == index_unique(r["observations"], "MP fact"),
            "Issuer, report identity or Apple facts differ from the retained extract")


def validate(r, root):
    from arelle.api.Session import Session
    from arelle.ModelDocumentType import ModelDocumentType
    from arelle.RuntimeOptions import RuntimeOptions

    require(version("arelle-release") == ARELLE_VERSION == r["processor"]["version"], "Wrong Arelle release")
    builtin = Path(str(files("arelle") / "resources" / "cache"))
    with tempfile.TemporaryDirectory(prefix="wse-mp-") as folder:
        stage = Path(folder)
        plugin = stage / "sec_transform"
        plugin.mkdir()
        for item in PLUGIN_FILES:
            name = item["filename"]
            (plugin / name).write_bytes(_read_pinned(root / "sec-transform" / name, item))
        for item in r["documents"]:
            source = builtin if item["acquisition"] == "arelle" else root / "cache"
            content = _read_pinned(artifact_path(source, item["url"]), item)
            destination = artifact_path(stage / "cache", item["url"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
        options = RuntimeOptions(
            entrypointFile=r["entryPoint"], cacheDirectory=str(stage / "cache"),
            internetConnectivity="offline", disablePersistentConfig=True, logFile="logToBuffer",
            logLevel="INFO", keepOpen=True, requireInlineXbrl=True, validate=True,
            utrValidate=True, validateDuplicateFacts="inconsistent", plugins=str(plugin),
        )
        with _PROCESSOR_LOCK, Session() as processor:
            completed = processor.run(options)
            issues = [e["code"] for e in json.loads(processor.get_logs("json"))["log"]
                      if e["level"] not in ("debug", "info")]
            require(completed and not issues, f"Arelle validation failed {issues}")
            model, = processor.get_models()
            require(model.modelDocument.type == ModelDocumentType.INLINEXBRL and
                    set(model.urlDocs) == {item["url"] for item in r["documents"]} and
                    len(model.facts) == r["processor"]["processedFacts"], "Unexpected graph or fact count")
            verify_facts(model, r)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--provision", action="store_true", help="Fetch publisher bytes under their terms")
    mode.add_argument("--validate", action="store_true", help="Run Arelle offline on provisioned bytes")
    parser.add_argument("--cache-dir", type=Path, default=Path.home() / ".cache" / "wse" / "mp-20260930")
    args = parser.parse_args()
    try:
        r = receipt()
        if args.provision:
            provision(r, args.cache_dir)
            print("Checked local publisher and SEC transform files. Run --validate to process the filing.")
        elif args.validate:
            validate(r, args.cache_dir)
            print("Arelle validated the original 10-Q, its 28 documents and six Apple monetary facts.")
        else:
            print("Retained MP receipt and deferred revenue split checked. No original filing processed.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
