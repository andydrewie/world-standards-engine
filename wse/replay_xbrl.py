"""Export the complete UMC parent retrospective as WSE-transformed xBRL-JSON."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from adapters.board_xbrl import _process
from adapters.xbrl import (
    ARELLE_VERSION, DOCUMENT_TYPE, XBRL_OIM, XbrlValidationError, _diagnostic, _finish,
)
from .records import ROOT, canonical, decode_json, digest

BASE = ROOT / "research/replay"
PROFILE = "wse-parent-electricity@1.0.0"
NS = "https://github.com/andydrewie/world-standards-engine/replay/electricity/1.0.0"
SCHEME = "https://github.com/andydrewie/world-standards-engine/entity/tw-business-number"
ENTRY = "electricity-1.0.0.xsd"
SCHEMA_HASH = "0bbf27dc7e48cbdf75c95dbf0b285aabcedec21d49f0c0f7e7ad25a0bac5a47d"
SOURCE_HASH = "472dcc148556dc0b9861a346479bd59a4c0336a4d0060d8032f2faca8a7e3dd7"


def _pinned(path, checksum):
    data = (BASE / path).read_bytes()
    if digest(data) != checksum:
        raise ValueError(f"Review the changed electricity mapping input {path} before export")
    return data


def _projection():
    source_bytes = _pinned("value/sources.json", SOURCE_HASH)
    index = decode_json(source_bytes)
    info = {
        "documentType": DOCUMENT_TYPE,
        "namespaces": {"company": SCHEME, "wse": NS, "xbrl": XBRL_OIM,
                       "utr": "http://www.xbrl.org/2009/utr"},
        "taxonomy": [ENTRY], "features": {"xbrl:allowedDuplicates": "none"},
    }
    facts, lineage = {}, {}
    sources = index["sources"]

    def source(key, page, pointer):
        return {"kind": "transformed issuer disclosure", "pointer": f"/sources/{key}/parent/{pointer}",
                "url": sources[key]["url"] + f"#page={page}", "knownBy": sources[key]["knownBy"]}

    for year, key, page in ((2024, "fy24", 105), (2025, "fy25", 111)):
        parent = sources[key]["parent"]
        base = {"entity": "company:" + index["businessId"],
                "period": f"{year}-01-01T00:00:00/{year+1}-01-01T00:00:00"}
        purchased = parent["purchasedExcludingRenewablesMWh"]
        renewable = parent["renewableMWh"]
        # Both market-based comparisons use the FY25 chart's UMC segment.
        market = sources["fy25"]["parent"]["scope2MarketTonnesCO2e"][str(year)]
        entries = [
            ("purchased", "PurchasedElectricityExcludingRenewables", purchased, "MWh",
             source(key, page, "purchasedExcludingRenewablesMWh")),
            ("renewable", "RenewableElectricity", renewable, "MWh", source(key, page, "renewableMWh")),
            ("use", "ReconstructedElectricityUse", purchased + renewable, "MWh",
             {"kind": "WSE sum", "addends": [f"purchased-{year}", f"renewable-{year}"],
              "knownBy": sources[key]["knownBy"]}),
            ("market", "Scope2MarketBasedEmissions", market, "tCO2e",
             source("fy25", 105, f"scope2MarketTonnesCO2e/{year}")),
        ]
        for tag, concept, value, unit, mapping in entries:
            fact_id = f"{tag}-{year}"
            dims = {**base, "concept": "wse:" + concept, "unit": "utr:" + unit}
            facts[fact_id] = {"value": str(value), "decimals": 0, "dimensions": dims}
            lineage[fact_id] = mapping

    mapping = {
        "profile": PROFILE, "issuer": index["issuer"], "boundary": index["boundaries"]["parent"],
        "basis": "WSE-transformed retrospective. Market-based Scope 2 uses the FY25 chart for both years.",
        "issuerFiling": False, "assurance": "none", "executionAuthorized": False,
        "completeAsOf": sources["fy25"]["knownBy"], "knownByBasis": index["knownByBasis"],
        "sourceFile": "sources.json", "sourceSha256": SOURCE_HASH, "facts": lineage,
    }
    return {"documentInfo": info, "facts": facts}, mapping, source_bytes


def validate_report(content: bytes) -> dict:
    """Check the fixed offline profile, Arelle result and exact parent mapping independently."""
    expected, _, _ = _projection()
    schema = _pinned("xbrl/" + ENTRY, SCHEMA_HASH)
    issues = []
    receipt = {
        "profile": PROFILE, "reportDigest": digest(content), "diagnostics": issues,
        "processor": {"name": "Arelle", "version": ARELLE_VERSION, "offline": True, "unitTypeRegistry": True},
        "taxonomy": {"entryPoint": ENTRY, "namespace": NS, "sha256": {ENTRY: SCHEMA_HASH}},
        "processorCompleted": False, "taxonomyResolved": False, "mappingMatched": False,
    }
    # Reject external selectors and linked documents before the shared offline loader.
    try:
        if len(content) > 64 * 1024:
            raise ValueError("Report exceeds the two-year profile")
        doc = decode_json(content)
        if (not isinstance(doc, dict) or set(doc) != {"documentInfo", "facts"}
                or doc["documentInfo"] != expected["documentInfo"]
                or not isinstance(doc["facts"], dict)
                or any(not isinstance(v, dict) or set(v) - {"value", "dimensions", "decimals"}
                       for v in doc["facts"].values())):
            raise ValueError("Expected the pinned electricity taxonomy and simple numeric facts")
    except (ValueError, RecursionError) as exc:
        issues.append(_diagnostic("replay:profile", str(exc)))
        return _finish(receipt)

    _process(content, {ENTRY: schema}, receipt)
    if receipt.get("loadedFacts") != len(doc["facts"]):
        issues.append(_diagnostic("replay:factCount", "Arelle did not load every submitted fact"))
    receipt["mappingMatched"] = canonical(doc["facts"]) == canonical(expected["facts"])
    if not receipt["mappingMatched"]:
        issues.append(_diagnostic("replay:factMismatch", "Report differs from the dated parent projection"))
    return _finish(receipt)


def zip_bytes() -> bytes:
    """Return a deterministic research ZIP only after processor and mapping checks."""
    document, mapping, sources = _projection()
    report = canonical(document) + b"\n"
    receipt = validate_report(report)
    if not receipt["valid"]:
        raise XbrlValidationError(receipt)
    files = {"report.json": report, ENTRY: _pinned("xbrl/" + ENTRY, SCHEMA_HASH),
             "sources.json": sources, "mapping.json": canonical(mapping) + b"\n"}
    receipt["mappingSha256"] = digest(files["mapping.json"])
    files["validation.json"] = canonical(receipt) + b"\n"
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        for name, content in files.items():
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return data.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Destination ZIP for the full FY24–25 retrospective")
    output = parser.parse_args().output
    if output.suffix.lower() != ".zip":
        parser.error("Destination must be a .zip file")
    bundle = zip_bytes()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(bundle)
    print(f"Arelle {ARELLE_VERSION} and parent mapping passed. SHA-256 {digest(bundle)}  {output}")
