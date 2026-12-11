"""Check public-source provenance against a separately acquired publisher cache."""

import argparse
from decimal import Decimal
from hashlib import file_digest
import json
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from lxml import etree


ROOT = Path(__file__).resolve().parent
IX = "http://www.xbrl.org/2013/inlineXBRL"
XBRL = "http://www.xbrl.org/2003/instance"
XBRLDI = "http://xbrl.org/2006/xbrldi"
PUBLISHER_HOSTS = frozenset(("www.sec.gov", "www.umc.com", "investor.tsmc.com", "esg.tsmc.com"))
USER_AGENT = "World Standards Engine https://github.com/andydrewie/world-standards-engine"


def expanded(node, lexical):
    prefix, local_name = lexical.split(":", 1)
    return {"namespace": node.nsmap[prefix], "localName": local_name}


def fetch_source(url, destination):
    """Acquire a missing source. The main verifier still checks its version and facts."""
    target = urlsplit(url)
    if target.scheme != "https" or target.hostname not in PUBLISHER_HOSTS:
        raise ValueError("Source must use a listed HTTPS publisher")
    with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=60) as response:
        target = urlsplit(response.url)
        if target.scheme != "https" or target.hostname not in PUBLISHER_HOSTS:
            raise ValueError("Source redirected away from listed HTTPS publishers")
        with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
            path = Path(temporary.name)
            try:
                copyfileobj(response, temporary)
                temporary.close()
                path.replace(destination)
            finally:
                path.unlink(missing_ok=True)


def check_inline(report, company):
    """Check selected inline assertions lexically. Arelle tests processor validity separately."""
    document = etree.parse(str(report), etree.XMLParser(no_network=True, resolve_entities=False))
    contexts = {node.get("id"): node for node in document.iter(f"{{{XBRL}}}context")}
    units = {node.get("id"): node for node in document.iter(f"{{{XBRL}}}unit")}
    facts = {node.get("id"): node for node in document.iter(f"{{{IX}}}nonFraction") if node.get("id")}
    errors = []
    for declared in company["financialFacts"]:
        identifier = declared["factId"]
        try:
            fact = facts[identifier]
            original_context = fact.get("contextRef")
            context = contexts[original_context]
            period = context.find(f"{{{XBRL}}}period")
            entity = context.find(f".//{{{XBRL}}}identifier")
            measure = units[fact.get("unitRef")].find(f"{{{XBRL}}}measure")
            lexical = "".join(fact.itertext()).strip()
            scale = int(fact.get("scale", 0))
            sign = -1 if fact.get("sign") == "-" else 1
            if fact.get("format") != "ixt:num-dot-decimal":
                raise ValueError("Unsupported literal transform in pinned fact")
            value = Decimal(lexical.replace(",", "")) * 10**scale * sign
            period_values = {
                {"startDate": "start", "endDate": "end", "instant": "instant"}[etree.QName(child).localname]:
                    child.text
                for child in period
            }
            dimensions = [
                child.tag for child in context.iter()
                if child.tag in (f"{{{XBRLDI}}}explicitMember", f"{{{XBRLDI}}}typedMember")
            ]
            actual = {
                "contextRef": original_context,
                "entity": {"scheme": entity.get("scheme"), "identifier": entity.text},
                "concept": expanded(fact, fact.get("name")),
                "measure": expanded(measure, measure.text),
                "value": str(int(value)) if value == value.to_integral_value() else format(value, "f"),
                "sourceLexicalValue": lexical,
                "scale": scale,
                "decimals": int(fact.get("decimals")),
                "period": period_values,
                "dimensions": dimensions,
            }
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            errors.append(f"{identifier}: {error}")
            continue
        errors.extend(f"{identifier}: {field} differs" for field, value in actual.items() if value != declared[field])
    return {"assertionsChecked": len(company["financialFacts"]), "selectedAssertionsMatch": not errors, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", required=True, type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download missing publisher files for manual/local use")
    args = parser.parse_args()
    if args.fetch:
        args.cache_dir.mkdir(parents=True, exist_ok=True)
    output = {}
    status = 0
    for issuer in ("tsmc", "umc"):
        company = json.loads((ROOT / issuer / "company.json").read_text())
        sources = []
        for source in company["sources"]:
            path = args.cache_dir / source["cacheFile"]
            record = {"id": source["id"], "version": source["version"]}
            if args.fetch and not path.is_file():
                try:
                    fetch_source(source["url"], path)
                except (OSError, ValueError) as error:
                    sources.append({**record, "byteMatch": False, "error": str(error)})
                    status = 1
                    continue
            if not path.is_file():
                sources.append({**record, "byteMatch": False, "error": "Cache file unavailable"})
                status = 1
                continue
            with path.open("rb") as stream:
                digest = file_digest(stream, "sha256").hexdigest()
            record["observedSha256"] = digest
            record["byteMatch"] = digest == source["content"]["sha256"] and path.stat().st_size == source["content"]["sizeBytes"]
            if source["kind"] == "sec-filing":
                try:
                    record.update(check_inline(path, company))
                except etree.XMLSyntaxError:
                    record.update({"selectedAssertionsMatch": False, "errors": ["Filing XML could not be parsed"]})
            else:
                record["selectedAssertionsMatch"] = None
            if not record["byteMatch"] or record["selectedAssertionsMatch"] is False:
                status = 1
            sources.append(record)
        output[issuer] = sources
    print(json.dumps(output, indent=2))
    raise SystemExit(status)


if __name__ == "__main__":
    main()
