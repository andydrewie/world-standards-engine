# Follow a phone · verification and replay

[Open the investigation](../../research/chain/README.md) · [Download the standalone reader](phone.html?raw=true) · [Use a new order](../../docs/CHAIN.md) · [Frozen checks](../../research/chain/acceptance.md) · [Artifact and build hashes](build.json)

Start with [the original order](intake.json), [a proposed route change](order.json) or [a refusal after testing](change.json). All three use fictional parties. The research snapshot is dated **12 December 2026 UTC**. The modeled reviews in January 2027 and order date in February 2027 are scenario inputs. Publisher dates and planned activity dates are separate.

[Compare the order with its brief](https://andydrewie.github.io/world-standards-engine/?example=refused#executive) · [中文](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive). **Download input** saves the native review packet, including its history. **Download brief** saves the matching bilingual result. For **Refused**, compare [change.json](change.json) with [brief.json](brief.json). The two other replies are alternative scenarios.

## From decision to action

[The new task list](actions.json) keeps active requests separate from the entire change history. In the [independent desk lamp exercise](../../research/chain/transfer/README.md) the air proposal changed five evidence bindings but required only two tasks. All four original assessment digests must match after adding the projection. The buyer example keeps its own additional footprint commitment.

## What the checks establish

| Frozen check | Observed result on the review branch |
| --- | --- |
| 1 · Evidence | Eight stages, 37 source records. The builder checks source IDs, locators, digest format, dependency references and explicit absence of a verified lot. A reviewer must still inspect the underlying records and resolve the missing transfers. |
| 2 · Selection | Fresh orders start without approvals. All three modes retain commitments and changed-activity requirements. Broader review has its own result. The application stores no personal identity register. |
| 3 · Evidence changes | A supported order, missing records, stale approvals, same-day opposites, withdrawal and a refusal were exercised. No result grants authority. |
| 4 · Dependencies | A processor substitution reopens material and footprint. The air route reopens delivery and footprint. Both changes together reopen all three. The adhesive switch adds chemistry while the specified fiber calculation remains supported. Updated tests alone cannot clear consent. |
| 5 · Freight | The fictional shipment moves from 220 to 4,810 kg CO₂e, costs US$4,500 more and arrives 20 days earlier. Missing intensity stays unknown. Prices do not change technical bindings. |
| 6 · Replay | Export, command-line replay and an independent append of the same air revision produced byte-identical local outputs. A changed event, incompatible policy, altered source binding and corrupt packet were rejected. These checks detect drift against a trusted copy. They cannot authenticate records. |
| 7 · Interaction | Desktop and phone widths of 1,440 and 390 CSS pixels, English and Traditional Chinese, local and standalone modes passed in Chromium. The tests exercise keyboard and touch, all nine snapshots, local intake, edits, exports, recovery and replay. Additional inspection at 320 pixels and bilingual one-page A4 output used the refusal case. No physical-device or practitioner trial. See [PR 9](https://github.com/andydrewie/world-standards-engine/pull/9) for the exact candidate and CI. |

After [setup](../../docs/CHAIN.md), run these checks in the verification environment with the repository's browser dependencies. The [CI entry point](../../scripts/verify) runs the full suite.

~~~sh
python -m unittest tests.scope.test_chain tests.scope.test_freight tests.scope.test_chain_artifacts
python -m tests.scope.chain_ui
python -m docs.media.chain.render --check
python -m research.chain.publish --check
python -m research.chain.mp_check
python -m wse.chain runs/chain/order.json > impact.json
python -m wse.chain impact.json > replay.json
cmp impact.json replay.json
python -m wse.chain --actions impact.json > tasks.json
cmp tasks.json runs/chain/actions.json
~~~

The portable reader contains the evaluated snapshots, their public sources and the binary identities observed when generated. The build check re-evaluates the examples and compares their substantive results under the pinned policy. It retains the published binary IDs in the static copy. Local executions record their own binary hashes. Compare the substantive digest across platforms. The [existing Lean evaluator and evidence resolver](../../docs/CHAIN.md#who-decides) execute the rule conjunctions and dated evidence checks. This change adds no theorem about the Python mapping, freight, issuer documents or real-world fulfillment.

## Original filing and retained record

An offline Arelle 2.48.1 run processed the [original MP Materials filing](../../research/chain/mp-facts.json) and its taxonomy dependencies, 28 documents and 1,372 facts. Six Apple-specific facts were compared, with no non-informational diagnostics. The US$80 million current and noncurrent contract liability total does not establish delivery. Reconcile the July 14 and July 15 agreement dates against the signed original before depending on the precise date.

Routine CI checks the retained receipt. For a new original check, use permitted access to the pinned publisher files and the [provisioning and validation instructions](../../research/chain/upstream.md). No third-party filing bytes are distributed in the reader.

~~~sh
python -m research.chain.mp_check --provision --cache-dir /tmp/wse-mp
python -m research.chain.mp_check --validate --cache-dir /tmp/wse-mp
~~~

## Corrections retained

- An initial build tried to write a raw object as a file. The builder now serializes both JSON views and checks regeneration. A browser test then timed out during consecutive full and compact downloads. It now uses the repository’s paced download helper, retaining all nine scenarios and both compact export checks in each language, width and mode.
- [Production line and quote](../../research/chain/regressions/line.md) exposed stale consent after switching lines and an undetected gap in history. Scope changes to the line, processor or input now trigger a qualification review. The original sourcing controls retain all earlier gaps and add formula, test, notice and consent. Every digest includes the preceding digest.
- [Carton refusal](../../research/chain/regressions/carton.json) exposed an incorrect handoff when only fiber was selected. A change to the qualified packaging now triggers chemistry even without an adhesive edit. The test restores the market field introduced after the captured failure.
- [Two-field replay](../../research/chain/regressions/replay.json) depended on input key order. The same changes are now compared in canonical order. The baseline fixes party, market, order and shipment basis. The policy pins source receipts so a silently revised locator cannot be reused.
- During integration a Chinese stage label differed from the diagram and the dependency test expected a different display order. The label and order checks now agree. Neither change altered the commitments tested. Printed product shares remain as reported, including the less-than-one-percent category. Do not allocate a residual to manufacture a total.

A real order requires the signed terms and applicable edition from procurement, the actual lot and handoff records from suppliers and logistics, and review of the method, authority and local requirements by qualified people. Preserve the earlier packet and review each new record under its actual scope. The planned MP route, the Taiwan store listing and overseas collection programs cannot fill those gaps.
