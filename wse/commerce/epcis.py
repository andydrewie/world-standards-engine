"""Offline, synthetic EPCIS 2.0 JSON observations for the merchant's staging leg.

The independently supplied inventory and reviewer records stay separate. Read
research/commerce/trace/README.md for the accepted subset and trust limits.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from . import schema
from .profile import PHYSICAL
from .wire import MAX_BYTES, day, decode, exact, need, sha, token

PROFILE = "staging-object-events/1"
DOMAIN = "https://epcis.example.com/"
CONTEXT = ["https://ref.gs1.org/standards/epcis/2.0.0/epcis-context.jsonld", {"ex": DOMAIN + "vocab/"}]
ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = {
    "cfabd8620cc4dd67a53e6aa397bc26379f8b05bb9147c8a37a60bbec69a62572": "2.0.0",
    "0f46ff694efffd8d8ce840a33dfde84228add11b516b8b258f3200740ae210af": "2.0.1",
}
# The merchant's existing E-1..3 crosswalk. A matching short ID, serial span
# or seal alone cannot recover an earlier binding. Only EPC list order and
# JSON formatting are immaterial. Never regenerate these pins from new input.
ALIASES = {
    "6024122a8954cf28b6318e6b533ed8824c4506bacfdda3484f50a525a783156a": "E-1",
    "2cdf363669d62d7656a27f92151149602a0d5eaaf5b6e5b6ffa771b549027399": "E-2",
    "86e0ea548b513ec806e6a4fdde0c444d1e876643a5d19caa5e4fea106e231e96": "E-3",
}
ORIGINAL_EVENTS = "3f2282879d0212f221f189aeab6a0ea82c24185542ea7b34dd545f02f511b984"
STEPS = {"commissioning": ("ADD", "commission"), "shipping": ("OBSERVE", "dispatch"),
         "receiving": ("OBSERVE", "receive")}
UUID4 = re.compile(r"urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
OFFSET = re.compile(r"[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00)")


@dataclass(frozen=True)
class Delivery:
    """Institutional receipt metadata supplied separately from the sender's document."""
    raw: bytes
    received_on: str
    access: str = "review"
    expected_sha256: str | None = None


def _publisher(raw):
    # The pinned Draft 7 schemas contain only fragment references. No remote
    # context, schema, event ID or location is ever fetched by this module.
    from jsonschema import Draft7Validator
    need(type(raw) is bytes and sha256(raw).hexdigest() in SCHEMAS, "unrecognized GS1 schema bytes")
    doc = json.loads(raw)
    Draft7Validator.check_schema(doc)
    return Draft7Validator(doc)


def _instant(value):
    need(type(value) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
                                           value), "expected UTC seconds")
    try:
        datetime.fromisoformat(value)
    except ValueError:
        raise ValueError("invalid UTC timestamp") from None
    return value


def _identifier(value, segment):
    prefix = DOMAIN + segment + "/"
    need(type(value) is str and value.startswith(prefix) and len(value) <= 128, "unsupported identifier")
    return token(value[len(prefix):], segment)


def _party(values, side):
    need(type(values) is list and len(values) == 1, "expected one possession endpoint")
    item = values[0]
    exact(item, ("type", side), side)
    need(item["type"] == "possessing_party", "expected possessing party")
    return _identifier(item[side], "sd")


def _units(values):
    need(type(values) is list and 1 <= len(values) <= 2048, "expected serialized objects")
    prefix = DOMAIN + "obj/"
    stock, serials = set(), set()
    for value in values:
        need(type(value) is str and value.startswith(prefix) and len(value) <= 128, "unsupported object URI")
        parts = value[len(prefix):].split("~")
        need(len(parts) == 3, "expected product, lot and serial")
        product, lot, serial = parts
        stock.add((token(product, "product"), token(lot, "lot")))
        need(re.fullmatch(r"[1-9][0-9]{0,11}", serial), "invalid stock serial")
        serials.add(int(serial))
    need(len(stock) == 1, "mixed product or lot cannot be projected")
    need(len(serials) == len(values), "repeated stock serial")
    values.sort()  # epcList has set semantics. The input bytes are retained separately.
    product, lot = stock.pop()
    first, last = min(serials), max(serials)
    # Counting the members separately prevents an interior gap from vanishing
    # when an event is projected onto the range-based WSE format.
    return dict(product=product, lot=lot, quantity=len(serials), serialFirst=first, serialLast=last)


def _parse(event, issuer, created, received):
    need(type(event) is dict and type(event.get("bizStep")) is str
         and event["bizStep"] in STEPS, "unsupported business step")
    action, step = STEPS[event["bizStep"]]
    keys = set("type eventID eventTime eventTimeZoneOffset recordTime epcList action bizStep readPoint ex:basis".split())
    keys.update(["ex:holder"] if step == "commission" else ["sourceList", "destinationList"])
    exact(event, keys | ({"ex:seal", "errorDeclaration"} & event.keys()), "ObjectEvent")
    need(event["type"] == "ObjectEvent" and event["action"] == action, "unsupported event or action")
    need(type(event["eventID"]) is str and UUID4.fullmatch(event["eventID"]), "expected UUIDv4 URI")
    offset = event["eventTimeZoneOffset"]
    need(type(offset) is str and OFFSET.fullmatch(offset) and offset != "-00:00", "invalid local offset")
    occurred, recorded = _instant(event["eventTime"]), _instant(event["recordTime"])
    need(occurred <= recorded <= created and created[:10] <= received, "impossible time sequence")
    need(event["ex:basis"] in ("reported-scan", "statement"), "unknown observation basis")
    seal = token(event["ex:seal"], "seal") if "ex:seal" in event else None
    exact(event["readPoint"], ("id",), "read point")
    site = _identifier(event["readPoint"]["id"], "loc")
    if step == "commission":
        source = recipient = _identifier(event["ex:holder"], "sd")
    else:
        source = _party(event["sourceList"], "source")
        recipient = _party(event["destinationList"], "destination")
        need(source != recipient, "internal transfers outside staging profile")
    need(issuer == (recipient if step == "receive" else source), "unexpected reporting party")
    return dict(step=step, source=source, recipient=recipient, site=site, seal=seal,
                observedOn=occurred[:10], recordedOn=received, access="review", **_units(event["epcList"]))


def _identity(event):
    return {k: v for k, v in event.items() if k not in ("recordTime", "errorDeclaration")}


def _notice(notice, previous, replacements, issuer, received):
    """Accept an exact reiteration and one same-document correction or a withdrawal."""
    original = previous["event"]
    need(previous["receipt"] < received and previous["issuer"] == issuer
         and _identity(notice) == _identity(original), "unmatched error declaration")
    error = notice["errorDeclaration"]
    need(type(error) is dict, "invalid declaration")
    exact(error, ["declarationTime", "reason"] + (["correctiveEventIDs"] if replacements else []),
          "error declaration")
    declared = _instant(error["declarationTime"])
    need(original["recordTime"] < declared <= notice["recordTime"], "invalid declaration time")
    if not replacements:
        need(error["reason"] == "did_not_occur", "correction requires a linked replacement")
        return "withdrawn"
    new = replacements[0]
    need(error["reason"] == "incorrect_data" and error["correctiveEventIDs"] == [new["eventID"]]
         and new["eventID"] != notice["eventID"] and new["bizStep"] == original["bizStep"]
         and new["eventTime"][:10] == original["eventTime"][:10] and new["recordTime"] >= declared
         and new["ex:basis"] == "reported-scan", "invalid corrective event")
    return "corrected"


def _document(delivery, validator):
    digest = sha256(delivery.raw).hexdigest()
    if delivery.expected_sha256 is not None:
        need(delivery.expected_sha256 == digest, "delivery differs from separate byte reference")
    doc = decode(delivery.raw)
    exact(doc, ("@context", "type", "schemaVersion", "creationDate", "sender", "epcisBody"), "document")
    need(doc["@context"] == CONTEXT and doc["type"] == "EPCISDocument" and doc["schemaVersion"] == "2.0",
         "unsupported context, document or schema version")
    exact(doc["epcisBody"], ("eventList",), "document body")
    events = doc["epcisBody"]["eventList"]
    need(type(events) is list and 1 <= len(events) <= 2, "one observation or one declaration group required")
    created = _instant(doc["creationDate"])
    issuer = _identifier(doc["sender"], "sd")
    pairs = [(event, _parse(event, issuer, created, delivery.received_on)) for event in events]
    if validator is not None:
        need(validator.is_valid(doc), "GS1 Draft 7 validation failed")
    notices = [event for event in events if "errorDeclaration" in event]
    fresh = [(event, row) for event, row in pairs if "errorDeclaration" not in event]
    need(len(notices) <= 1 and len(fresh) <= 1, "unsupported document grouping")
    return dict(receipt=delivery.received_on, issuer=issuer, creationDate=created, rawSha256=digest,
                normalizedSha256=sha(doc)), notices, fresh


def project(packet, deliveries, *, schema_bytes=None):
    """Produce a fresh custody timeline and its private audit. Never create reviewer assertions.

    Replay from the original stock declaration and the complete set of envelopes at
    each cutoff. Do not edit a projected timeline in place or reuse it at a new date.
    """
    request = deepcopy(schema.validate(packet))
    need(request["action"] in PHYSICAL, "custody requires a physical review")
    stock = request["custody"]
    if stock and stock["events"]:
        need(sha(sorted(stock["events"], key=lambda e: e["id"])) == ORIGINAL_EVENTS,
             "supply the original stock header with an empty timeline or the unmodified example events")
    need(type(deliveries) in (tuple, list) and len(deliveries) <= 64, "invalid delivery collection")
    validator = None if schema_bytes is None else _publisher(schema_bytes)
    admitted = []
    for delivery in deliveries:
        need(type(delivery) is Delivery, "require a dated delivery")
        if day(delivery.received_on) <= request["asOf"]:
            need(delivery.access in ("review", "private"), "unknown delivery grant")
            need(delivery.received_on <= request["actionDate"],
                 "post-action arrivals need separate dated reviews outside this projection")
            admitted.append(delivery)
    public = [d for d in admitted if d.access == "review"]
    need(all(type(d.raw) is bytes for d in public) and sum(len(d.raw) for d in public) <= MAX_BYTES,
         "expected at most two million bytes of accessible input")
    documents = [_document(d, validator) for d in public]
    documents.sort(key=lambda item: (item[0]["receipt"], item[0]["rawSha256"]))
    private = len(admitted) - len(public)
    active, seen, history = {}, set(), []
    statements = 0
    for meta, notices, fresh in documents:
        if notices:
            event = notices[0]
            key = event["eventID"]
            need(key in active, "no matching active observation for declaration")
            prior = active.pop(key)
            status = _notice(event, prior, [e for e, _ in fresh], meta["issuer"], meta["receipt"])
            history.append(dict(meta, eventID=key, status=status, declaration=event["errorDeclaration"]))
        if not fresh:
            continue
        event, row = fresh[0]
        key = event["eventID"]
        need(key not in seen, "reused event identity")
        seen.add(key)
        name = ALIASES.get(meta["normalizedSha256"], "EP-" + meta["normalizedSha256"])
        row["id"] = name
        statement = event["ex:basis"] == "statement"
        if statement:
            statements += 1
        else:
            active[key] = dict(event=event, row=row, **meta)
        history.append(dict(meta, eventID=key, status=event["ex:basis"], readPoint=row["site"],
                            eventTime=event["eventTime"], recordTime=event["recordTime"],
                            eventTimeZoneOffset=event["eventTimeZoneOffset"],
                            projectedId=None if statement else name, objectsSha256=sha(event["epcList"]),
                            units=row["quantity"], interiorGaps=row["serialLast"] - row["serialFirst"] + 1
                            - row["quantity"]))
    if stock:
        stock["events"] = sorted((v["row"] for v in active.values()), key=lambda e: (e["observedOn"], e["id"]))
    # Suspend only the proposed relationships relying on complete observations.
    # Erasing the asserted current holder could hide a known disagreement. Leave
    # the declaration, reviewer records and visible physical conflicts intact.
    reasons = (["restricted-delivery"] if private else []) + (["statement-only"] if statements else [])
    suspended = []
    if reasons:
        suspended = [link for link in request["links"] if link["id"] in ("custody", "warehouse")]
        request["links"] = [link for link in request["links"] if link not in suspended]
    audit = {
        "profile": PROFILE, "adapterSha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "asOf": request["asOf"], "actionDate": request["actionDate"],
        "publisherSchemaSha256": sha256(schema_bytes).hexdigest() if validator else None,
        "history": history, "restricted": private, "statements": statements,
        "suspensionReasons": reasons, "suspendedLinks": {l["id"]: sha(l) for l in suspended},
        "activeEventIDs": sorted(active), "originalCustodySha256": sha(packet["custody"]),
        "projectedCustodySha256": sha(stock), "requestSha256": sha(request),
        "limit": "Internal synthetic review. Issuer, physical occurrence and independence remain unverified.",
    }
    return {"packet": schema.validate(request), "trace": audit}


EXAMPLES = ("aligned", "corrected", "withdrawn", "altered", "statement", "private")


def demonstration(name="aligned"):
    """Read synthetic source documents only. The evaluator supplies all decisions."""
    from research.commerce.trace.fixtures import fixture
    need(name in EXAMPLES, "unknown example")
    receipt = {"altered": "alter", "statement": "declare"}.get(name, "receive")
    batch = [Delivery(fixture("commission"), "2026-11-10"), Delivery(fixture("dispatch"), "2026-11-11"),
             Delivery(fixture(receipt), "2026-11-13", "private" if name == "private" else "review")]
    if name in ("corrected", "withdrawn"):
        batch.append(Delivery(fixture("correct" if name == "corrected" else "withdraw"), "2026-12-14"))
    return batch


def _read(path):
    with path.open("rb") as fp:
        data = fp.read(MAX_BYTES + 1)
    need(len(data) <= MAX_BYTES, "file too large")
    return data


def main():
    from . import evaluate
    parser = argparse.ArgumentParser(description="Evaluate the offline staging exercise with dated EPCIS input.")
    parser.add_argument("--packet", type=Path, default=ROOT / "cases/commerce/export.json")
    parser.add_argument("--schema", type=Path, help="optional local pinned GS1 JSON Schema")
    parser.add_argument("--as-of", help="UTC date when evidence was available to the reviewer")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--example", choices=EXAMPLES)
    source.add_argument("--document", action="append", nargs=2, metavar=("RECEIVED", "PATH"),
                        help="repeat for each accessible offline document, with its receipt date")
    args = parser.parse_args()
    try:
        packet = schema.validate(decode(_read(args.packet)))
        if args.as_of:
            packet["asOf"] = day(args.as_of)
        if args.document:
            need(len(args.document) <= 64, "too many deliveries")
            deliveries, total = [], 0
            for received, path in args.document:
                if day(received) <= packet["asOf"]:
                    raw = _read(Path(path))
                    total += len(raw)
                    need(total <= MAX_BYTES, "documents exceed local size limit")
                    deliveries.append(Delivery(raw, received))
        else:
            deliveries = demonstration(args.example)
        out = project(packet, deliveries, schema_bytes=_read(args.schema) if args.schema else None)
        out["result"] = evaluate(out.pop("packet"))
        json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
        print()
    except OSError:
        parser.error("cannot read local input")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
