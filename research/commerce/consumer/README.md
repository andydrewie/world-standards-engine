# Inspecting a commerce decision in Node

[繁體中文](README.zh-Hant.md) · [Replay record](replay.md) · [Reader](inspect.mjs) · [Byte and schema checks](wire.mjs)

An internal reviewer receives a full JSON advisory report or a comparison. Can a separate program identify the case, match the request, check the handoff and locate a disputed finding? This example uses Node built-ins. It makes no evaluator calls, network requests, approvals or disclosures. The reader and its local schema files work independently of the Python environment.

## Run the saved example

From the repository root with Node 24, run

~~~sh
d=research/commerce/consumer
node "$d/check.mjs" "$d/export.report.json" \
  --request cases/commerce/export.json \
  --expect d44045e61f7b69147c10f46448d863f294f9b5543621fba340d5e098049075ee \
  --challenge end-user
node "$d/tests.mjs"
~~~

This synthetic case proposes the release of 800 accelerators. Its 37 findings have no listed open or blocking items. The handoff is `human-review`. All four permissions are false. The selected finding asks who operates and ultimately uses the hardware. It names two record IDs and assigns review to export counsel. Their reported agreement **cannot establish the actual operator**.

To challenge it, inspect the two sources and their provenance. Ask whether the records cover the same operator, ultimate user, site and revision, and whether both trace back to one declaration. Retain the original report, the request, the digest and the disputed check ID. Pass any correction through the responsible review process. The reader only returns a local extract with `sent: false`. No records change. The bundled digest is a demonstration pin available to anyone holding this repository. For reliance, obtain an expected report digest from a separately authenticated source.

## Integrate

The same check can run in a local application. Supply bytes so the parser can detect duplicate keys, invalid UTF-8 and unsafe integers before any information is lost.

~~~js
import {readFileSync} from 'node:fs'
import {inspect} from './research/commerce/consumer/inspect.mjs'

const receipt = inspect(readFileSync('research/commerce/consumer/export.report.json'), {
  request: readFileSync('cases/commerce/export.json'),
  challenge: 'end-user'
})
console.log(receipt.externalPin, receipt.handoff, receipt.challenge.current.reason)
// absent human-review corroborated
~~~

The CLI takes a report path first. `-` may replace one input path for standard input. Optional `--request FILE` checks the current request. `--previous FILE` checks the earlier request in a comparison. `--expect HEX` checks the outer report or comparison digest. `--challenge ID` selects a finding in either report. The JS option names are `request`, `previous`, `expect` and `challenge`. The first two accept byte arrays. The other two accept strings.

* On success the CLI exits 0 and emits one JSON receipt. `sourceVersion` and `sourceDigest` describe the input. The receipt has its own smaller shape. `requestMatched: false` means no request was supplied. `externalPin: absent` means no expected digest was supplied.
* A rejected input or option exits 2 with a short error on stderr. The library throws. Opposed evidence, an open issue or a proposed hold can appear in a successfully inspected report. A rejected report has no usable handoff. Preserve it for review in an appropriate private channel.
* The input and receipt can include confidential identifiers and untrusted text. Use a private destination. Render strings as text. Avoid forwarding them to a shell or publishing the receipt.

## Read both decisions in a comparison

With the project Python environment and the local commerce engine available, run

~~~sh
set -o pipefail
python3 -m wse.commerce pair network | \
  node research/commerce/consumer/check.mjs - --challenge ear.cloud
~~~

In this example the current report alone says `human-review`. The outer comparison says `seek-evidence` and carries `ear.cloud`, `ear.hq` and `ear.notice` in `unresolvedHistory`. Inspect the previous and current finding together. **Use the outer handoff when presenting a comparison.** The reader checks the declared history references. It cannot discover every omitted earlier adverse fact.

| Declared situation | Handoff | Internal response |
|---|---|---|
| Blocking or conflicting finding | `hold-proposal` | Preserve the conflicting material and refer the proposed action. |
| Open finding or unresolved comparison history with no blocker | `seek-evidence` | Reconcile the record with the named reviewer. |
| Clear listed checks, retrospective cutoff | `reassess` | Obtain a fresh review before a new decision. |
| Clear listed checks, prospective or same-day cutoff | `human-review` | Refer to a separately authorized person. |

The report status corresponds to `hold`, `investigate`, `reassess` or `human-review` respectively. The reader checks the disposition of the report's findings. It preserves distinctions such as an operations conflict that generates an open investigation and a bank examination that leaves the honor decision unset.

## What this reader verifies

* The supported surfaces are full `wse.commerce/1` reports from `commerce-review/1` under `merchant/2`, and `wse.commerce-change/1` comparisons. [request.json](request.json) and [change.json](change.json) are pinned CLI schema exports. The latter embeds the full result schema. The live test compares all three. Requests on their own, brief summaries, joint facilities and other command outputs are outside this reader.
* The byte reader accepts a bounded subset of JSON. It rejects duplicate decoded names, prototype-related keys, non-NFC strings, controls, format characters, lone surrogates, decimals, exponents, negative zero and unsafe integers. Local ceilings are 2,000,000 bytes per input, depth 24, 512 fields per object, 2,048 elements per array and 8,192 Unicode scalars per string. Schema limits can be tighter. A valid producer file outside the local profile requires a separate review.
* SHA-256 covers compact UTF-8 JSON with scalar-ordered keys and array order retained. A request includes every member. Each report omits its own root `digest` for hashing. A comparison includes both nested digests and omits its outer one. Reformatted input is acceptable. Decimal strings above the safe range for interruption and replacement are checked using `BigInt`. The receipt uses exact decimal text in cents or null when that calculation is present.
* The reader checks handoff precedence, review coverage, finding and graph links, named status vocabularies, permission fields, earlier and current hash changes and retained support. With a request it also checks header terms and visible observation linkage, including roots, corrections supplied by a record and withdrawal visibility. Hidden and future records cannot be read from the visible projection. A visible correction can itself mention a private predecessor's ID.
* The schema checker handles only the keywords used by these pinned exports. Some extension objects are deliberately open in the schemas. This reader checks selected fields there. It does not interpret arbitrary extensions, reproduce arithmetic or rule evaluation, authenticate the producer, establish source independence, audit access permissions or verify that the cited facts are true. New protocol versions, contracts and status tokens need explicit review before use.

The [replay record](replay.md) includes a falsified explanation that passes after a fresh digest is computed. An authenticated digest from before the edit catches it. That distinction also applies to source hashes and implementation identifiers printed by the producer.
