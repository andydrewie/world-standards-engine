# Did the depot receive the same 800 units?

[繁體中文](README.zh-Hant.md) · [Standards and interpretation](sources.md) · [Source receipts](receipts.json) · [Failed trials and repairs](repairs.md) · [Importer](../../../wse/commerce/epcis.py)

**Hold the proposal after the correction reaches the reviewer.** A fictional depot first reported seal `SEAL-8` on lot `LOT-08`. Its correction reports `SEAL-9`. The factory dispatch still says `SEAL-8`. Logistics needs the original dispatch and receipt, seal inspection records, any authorized resealing record and an independent recount. A disagreement between records does not establish a physically broken seal or wrongdoing.

The [export case](../../../cases/commerce/export.json) proposes a later movement from the United States to Singapore. These observations cover only staging in the United States. They cannot establish export, end use, ownership, acceptance by an overseas buyer, absence of prior liens, authenticity or permission to proceed. All entities, records and reviewer judgments in this exercise are fictional.

## Replay the decision

Run from the repository root with the private commerce toolchain, Python 3.12, the repository's pinned dependencies and the local Lean 4.24.0 `wse-commerce` executable. The importer uses no network. Each command prints an internal `trace` and the complete `result` from the [shared evaluator](../../../wse/commerce/engine.py). Read `result.handoff`, `result.blocking`, `result.open` and `result.permissions`. All four permissions are false.

~~~sh
python -m wse.commerce.epcis --example corrected --as-of 2026-12-13
python -m wse.commerce.epcis --example corrected --as-of 2026-12-14
python -m unittest discover -s tests/commerce -p test_epcis.py -v
~~~

| Date in 2026 | Record available to the reviewer |
| --- | --- |
| 10 November | Maker reports commissioning serials 30101 through 30900, product AC-8, lot LOT-08 at FAB-1. |
| 11 November | Maker reports dispatch under seal SEAL-8 to the depot. |
| 13 November | Depot reports receipt at DEPOT-4 under SEAL-8. |
| 14 November | Separate fictional records attest to the original custody relationship. |
| 11 December | Depot issues a correction concerning the 13 November observation. The institution has yet to receive it. |
| 13 December | The original documents still support referral for human review. |
| 14 December | The correction reaches the institution. A new evaluation changes `custody` to open and `custody-chain` to conflict. The earlier decision remains reproducible. |
| 15 December | Proposed action day. The corrected case remains on hold. |

### Challenge one assumption

Use `--example` with any row below. The six [engineering expectations](expectations.json) refer to the default action date and cutoff. The examples are regression controls developed alongside this code.

| Example | Change | Handoff | Decisive question |
| --- | --- | --- | --- |
| `aligned` | Original records | `human-review` | Both the chain and existing separate attestations match. |
| `corrected` | Linked replacement receipt | `hold-proposal` | Why do the two seals differ? |
| `withdrawn` | Depot says the receipt never occurred | `seek-evidence` | Who has the goods after dispatch? |
| `altered` | Same receipt UUID, different seal in the only submitted copy | `hold-proposal` | Reconcile the mismatch and compare with a separately trusted reference. |
| `statement` | Depot offers only a statement | `seek-evidence` | Obtain a separately sourced observation. |
| `private` | The reviewer cannot inspect the receipt | `seek-evidence` | Ask an authorized reviewer to examine it. |

The [14 test methods](../../../tests/commerce/test_epcis.py) also exercise a fully consistent replacement seal. The physical comparison succeeds. The old reviewer evidence is still scoped to an earlier event, so the handoff is `seek-evidence`. Only the institution can collect a new review. No step in the importer issues a new attestation or grants permission. The [seven common evaluator regressions and one importer failure](repairs.md) remain separate from any blinded study.

## Inspect and import native files

[The fixture generator](fixtures.py) preserves the complete identifier list in every native event. Generate files in a new local directory. The date beside each document is the date of institutional receipt. The exact files are reproducible from the generator and the hashes in the [schema run](validation.json).

~~~sh
d=$(mktemp -d)
python -m research.commerce.trace.fixtures commission > "$d/commission.json"
python -m research.commerce.trace.fixtures dispatch > "$d/dispatch.json"
python -m research.commerce.trace.fixtures receive > "$d/receive.json"
python -m research.commerce.trace.fixtures correct > "$d/correct.json"
python -m wse.commerce.epcis --document 2026-11-10 "$d/commission.json" \
  --document 2026-11-11 "$d/dispatch.json" --document 2026-11-13 "$d/receive.json" \
  --document 2026-12-14 "$d/correct.json"
~~~

The command prints `hold-proposal` in the result. Additional document names are `withdraw`, `alter` and `declare`. The CLI assumes its file arguments are accessible. For access controls, a separate byte reference or programmatic replay, use the Python API.

~~~python
from pathlib import Path
from wse.commerce import evaluate
from wse.commerce.epcis import Delivery, demonstration, project
from wse.commerce.wire import decode

packet = decode(Path("cases/commerce/export.json").read_bytes())
deliveries = demonstration('corrected')
review = project(packet, deliveries)
result = evaluate(review["packet"])
assert review["trace"]["requestSha256"] == result["requestSha256"]
~~~

To read an authorized local file, construct each entry with `Delivery(Path(path).read_bytes(), day)` where `day` is the institution's receipt day. Supply `Delivery(b"", day, access="private")` for a known but withheld document. Its bytes are never parsed or fingerprinted. An optional `expected_sha256` on an accessible delivery checks the exact bytes against an independently supplied reference. The sender's own checksum is insufficient. A mismatch stops import. Keep all originals, dated grants, receipts, audit output, original template, package revision and independently trusted references. Rebuild from that set for each cutoff. The audit alone cannot reconstruct the full native data.

### Profile and information loss

`staging-object-events/1` is a deliberately narrow agreement under `merchant/2`. The [source analysis](sources.md) separates GS1 semantics from local restrictions. The default packet is the existing export case. `--packet` also accepts a conforming physical review for inventory or purchase-order finance. Supply the original stock declaration with an empty timeline or the unmodified example events. The importer will not silently replace a different timeline. A missing stock declaration remains missing.

| Native input | Effect and limits |
| --- | --- |
| EPCISDocument 2.0, context array fixed to the GS1 2.0.0 context and local `ex` namespace | The reader decodes bounded UTF-8 JSON and rejects duplicate keys, unknown fields, contexts and unsupported events. No identifier is dereferenced. Up to 64 deliveries and two million accessible bytes per batch, one ObjectEvent per document, except for a declaration paired with one replacement. |
| UUIDv4 `eventID`, issuer in `sender`, repository `recordTime`, `creationDate`, `eventTime`, `eventTimeZoneOffset` | UTC seconds and an explicit local offset are retained in the internal trail. `observedOn` is the UTC event day. `recordedOn` is the independently supplied receipt day. The reported event precedes or equals repository entry, which precedes or equals creation. Creation cannot fall on a later UTC day than receipt. Receipt after the cutoff contributes nothing. No local-day conversion or within-day custody order is inferred. |
| `epcList` of 1–2,048 proprietary URIs such as `https://epcis.example.com/obj/AC-8~LOT-08~30101` | Decode one product, one lot and unique positive decimal serials without leading zeroes. Preserve minimum, maximum, actual count, gap count and the hash of the sorted list. The packet keeps endpoints and actual count. Given distinct integers within an expected interval of length N, a count of N with matching endpoints forces equality to that interval. A gap, duplicate or mixed lot cannot silently pass. Only the source lists locate every missing member. |
| `commissioning/ADD`, `shipping/OBSERVE`, `receiving/OBSERVE` | Map to commission, dispatch and receive. The `/loc/` read point identifies the site. `ex:holder` identifies the commissioning party. Each transfer has one `possessing_party` source and destination using `/sd/`. The reporting party must match the commissioning holder, dispatcher or recipient respectively. This is a field comparison. No issuer authentication is performed. |
| Local `ex:seal` and `ex:basis` | A missing seal leaves a gap. A reported scan supplies a provisional observation. A statement stays in the audit. If any admitted delivery is private or statement-only, suspend the relevant custody and warehouse links in the working copy and report their digests and the reason. Preserve the submitted holder, all reviewer evidence and visible contradictions. |
| Error declaration | Match a previously admitted active event, its sender and all earlier fields except record time and the declaration itself. The later delivery must be on a strictly later UTC day. `did_not_occur` retires it without a corrective ID. `incorrect_data` must link to a new UUID, same step and event day, with a reported scan in that same document. Preserve both records and the effective set. Reusing a UUID for a second ordinary observation fails. |
| Existing reviewer bindings | Only the three pinned normalized documents recover `E-1` to `E-3`. All others carry a new `EP-` digest identifier. JSON formatting, object-key order and the order of unit identifiers do not change event meaning. Reordered bytes still produce a different raw hash. A timestamp change within one day reopens the prior review even when the range still matches. |

**Clock limit.** This is a pre-commitment importer. An admitted delivery later than the action day is rejected. The flat custody timeline cannot represent both sides of an error declaration during the engine's internal retrospective rewind. Preserve the historical packet and use a separately dated new proposal for later decisions. Do not change a date to make a record eligible. Same-day observed steps remain ambiguous in the shared engine. This exercise has no mechanism for authenticating event completeness or correction authority.

**Other unsupported cases** include split or merged lots, multiple staged senders in one event, aggregations, class quantities, returns, real resealing, unknown JSON-LD aliases and production GS1 keys. A profile error produces no finding. The local rule can reject a document another EPCIS implementation legitimately accepts. Neither the reader nor a malformed file establishes non-applicability.

## What the checks establish

* The [GS1 experiment](validation.json) exercised both published schemas under `jsonschema` 4.26.0, Draft 7. Each accepted seven of seven fixtures and rejected two structural defects. Each also accepted a different context, a missing interior unit and an altered seal. The adapter rejects that context and the full evaluator holds both physical mismatches. The structural test used no optional format extensions. The importer checks its own restricted URI and timestamp forms. No SHACL or JSON-LD conformance test was run.
* In the [serial experiment](comparison.md), checking only the endpoints detected 2/800 deletions and 2/800 substitutions. The actual object extraction and physical check flagged 800/800 deletions, rejected 800/800 duplicated serials as invalid and accepted 800/800 rotations. A capable inventory checklist did equally well on this dimension. [Counts](comparison.json) give no evidence of staff time saved or physical authenticity.
* The [Lean results](../formal/README.md) constrain the handling of supplied findings. The Python importer, stock comparison, source judgments and real-world events remain outside their proof boundary. No XBRL assertion or hardware certificate is generated by this adapter. Keep any later financial assertion linked to its own inventory population and period.

Run the finite inventory comparison with `python -m research.commerce.trace.compare_serials`. To repeat the publisher check, obtain the two [official schema files](sources.md) separately under the applicable terms. With local copies named as below, run the following commands. The optional `--schema` check accepts only pinned local bytes. Without that flag, the importer checks its strict profile and the WSE contract, and reports a null publisher-schema digest.

~~~sh
python -m research.commerce.trace.validation schema-v20.json schema.json
python -m wse.commerce.epcis --schema schema.json --example corrected
~~~

All checks ran locally. Operational use would require qualified review of the scope, rights, acquisition path, authenticated sender and issuer authority, instrument and site evidence, access controls, independently stored references, stock-count procedures and contract terms. The role labels describe who should perform those checks. They confer no appointment or approval.
